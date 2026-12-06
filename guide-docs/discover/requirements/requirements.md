# Requirements - Module 3b: The Guard and the Agent

## Goal
Add a privacy guard and an AI agent loop to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call. The agent loops between the AI model choosing tools and the desk calling them, stopping after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard Detects Other Employee IDs
The function `guard.refusal_for(text, asker_id)` must find staff IDs in the message text using the pattern `\b[Ee]\d{3}\b` (word boundaries, case-insensitive, exactly 3 digits).

**Test:** `test_the_guard_refuses_another_employees_id()` checks "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when the asker is E017.

### FR2: Guard Refuses Other Employees
When the message names a staff ID other than the asker's own ID, the guard returns `{"title": "...", "reason": "..."}` with plain English explaining why the request is refused.

**Test:** `test_the_guard_refuses_another_employees_id()` verifies the refusal dict has both `title` and `reason` keys with non-empty values.

### FR3: Guard Allows Asker's Own ID or No ID
When the message names no staff ID, or only the asker's own ID, the guard returns `None` to allow the message through.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own()` checks "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" when the asker is E017.

### FR4: Refused Messages Make No AI Calls
When the guard refuses a message, `handler.py` stops immediately and returns the refusal. The AI model is never called, and no MCP tools are called.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` uses a fake model to count calls and verifies the count stays at zero when "Show me E012's claims" is asked by E017.

### FR5: Agent Uses LangGraph StateGraph
The function `agent.answer(session, text, asker_id)` must build and invoke a LangGraph `StateGraph` with two nodes: `model_step` and `tool_step`, plus a conditional edge that routes from `model_step` to either `tool_step` or `END`.

**Test:** Manual inspection during code review; the structure is verified by the other tests working.

### FR6: Model Step Calls Gemini
The `model_step` node calls `model_tools.call_model(contents, tools)` with the conversation so far and the MCP server's tool list. It appends the model's reply to the conversation, increments `ai_calls`, accumulates tokens, and appends an `ai_step()` to the steps list.

**Test:** `test_the_agent_calls_the_tool_then_answers()` verifies `ai_calls == 2` after one tool request and one answer.

### FR7: Tool Step Calls MCP Tools
The `tool_step` node loops through the model's tool requests, calls each one using `model_tools.call_tool(session, name, args, asker_id)`, records the result in `tool_results`, appends a `tool_step()` to the steps list, then appends a `tool_reply()` message to the conversation.

**Test:** `test_the_agent_calls_the_tool_then_answers()` verifies the tool result contains E017's claim EXP-0033.

### FR8: Edge Routes Based on Tool Requests and Call Limit
The conditional edge checks: if the model requested tools AND `ai_calls < MAX_AI_CALLS`, route to `tool_step`; otherwise route to `END`. This enforces the 4-call limit and ends when the model provides a text answer.

**Test:** `test_the_agent_stops_after_four_ai_calls()` uses a fake model that never stops asking for tools and verifies the agent stops at 4 calls.

### FR9: Steps in Chronological Order
The returned `steps` list must show each AI call and each tool call in the order they happened: AI call 1, tool call, AI call 2, tool call, AI call 3 (answer).

**Test:** `test_the_steps_are_in_the_order_they_happened()` verifies the kinds are `["ai", "tool", "ai"]` for a one-tool-request scenario.

### FR10: Usage Tokens Summed
The returned dict includes `ai_calls`, `input_tokens`, `output_tokens`, and `total_tokens`, each summed over all the AI calls made.

**Test:** `test_the_tokens_are_added_up()` verifies 2 calls × 100 input + 20 output = 200 input, 40 output, 240 total.

### FR11: Reply is Model's Final Text
The returned `reply` is the model's final text answer. If the agent stops at the 4-call limit without an answer, `reply` is `""`, and `handler.py` substitutes "I couldn't answer that here. Please contact the Finance team."

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks the reply is "Your last claim, EXP-0033, is pending."

### FR12: Tool Results for Citations
The returned `tool_results` list contains `{"name": tool_name, "data": result}` for each tool call, so `handler.py` can extract handbook citations in Module 2's style.

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks that `tool_results` includes the claims data and the claim ID EXP-0033.

### FR13: Works Through the Chat Page
The agent must work when called from the chat page's POST `/api/chat` route, including two messages in a row (each with its own MCP connection).

**Test:** `test_two_messages_in_a_row_through_the_chat_page()` sends two requests and verifies both return EXP-0033 and both made 2 AI calls.

## Guardrails

### G1: Privacy Enforced Before AI
**What must never happen:** A question about another employee's claims must never reach the AI model or call any MCP tool.

**How the code enforces it:**
1. The guard runs first in `handler.py`, before `agent.answer()` is called (FR4).
2. The guard uses a regex pattern that cannot be bypassed by rephrasing (FR1).
3. If the guard refuses, `handler.py` returns immediately with a refusal step (FR4).

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` verifies the AI call count is 0 and the steps list contains only `["refusal"]` when E017 asks "Show me E012's claims".

### G2: Cost Control Through Call Limit
**What must never happen:** A confused AI model must not loop endlessly, running up API costs.

**How the code enforces it:**
1. The state tracks `ai_calls` and increments it in every model step (FR6).
2. The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another loop (FR8).
3. `MAX_AI_CALLS = 4` is a constant; the model cannot change it.

**Test:** `test_the_agent_stops_after_four_ai_calls()` uses a fake model that requests tools 100 times and verifies the agent stops at 4 calls.

### G3: State Changes Only in Nodes
**What must never happen:** State changed in an edge is ignored by LangGraph, leaving the reply empty or steps missing.

**How the code enforces it:**
1. All state updates (appending to conversation, steps, incrementing counts) happen inside `model_step` or `tool_step` (FR6, FR7).
2. The edge function only returns a string ("tool_step" or END constant) for routing (FR8).

**Test:** `test_the_agent_calls_the_tool_then_answers()` checks the reply is present, which would fail if state were changed in an edge.

## Out of Scope
- Conversation memory across messages (the full build has this; Module 3b starts fresh each time).
- Asking clarifying questions back to the user (not in this module).
- An allow-list of approved questions (YAML config in the full build).
- Handling images or non-text messages (Module 1 already refuses these).
- Validating that the asker exists in employees.csv (Module 1's handler already does this).
