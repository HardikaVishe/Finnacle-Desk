# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` (modify)
Fill in `refusal_for(text, asker_id)`:
- Use regex `\b[Ee]\d{3}\b` to find staff IDs in the text
- Extract all matches and check if any differ from the asker_id (case-insensitive comparison)
- If another employee's ID is found, return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}`
- Otherwise return `None`

### 2. `agent.py` (modify)
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import typing for state: `from typing import TypedDict`
- Define `AgentState` TypedDict with: conversation (list), tools (list), asker_id (str), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Create two node functions: `model_step(state)` and `tool_step(state, config)`
- Create routing edge function: `should_continue(state)` that returns "tool_step" if tools requested and ai_calls < MAX_AI_CALLS, else END
- Build the graph: add nodes, add conditional edge from model_step, add edge from tool_step back to model_step, set entry point
- Compile and invoke the graph with initial state
- Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

The model_step:
- Call `await list_tools(session)` to get tool list
- Call `await call_model(state["conversation"], state["tools"])`
- Append the model's Content to conversation
- Increment ai_calls, accumulate tokens
- Append `ai_step(ai_calls, result)` to steps
- Extract reply text if present

The tool_step:
- Get the last message's tool requests from conversation
- For each tool call, call `await call_tool(session, name, args, asker_id)`
- Append each result to tool_results as `{"name": name, "data": result or exception}`
- Append `tool_step(name, result, seconds)` to steps
- Append `tool_reply(calls_and_results)` to conversation

## Tests to Write

No new tests needed; `tests/test_module3b.py` is locked and complete.

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — All tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — Should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — Should refuse with no AI or tool call
5. `uv run check.py` — All checks must pass

## What Will Not Be Done

- No new test files (unless I find a gap during testing)
- No changes to given files: `handler.py`, `mcp_runtime.py`, `model_tools.py`, `tests/test_module3b.py`
- No conversation memory (out of scope for this module)
- No question-back mechanism (out of scope)
- No YAML allow-list (out of scope)

## Order of Work

1. Write `guard.refusal_for()` — straightforward regex check
2. Write `agent.answer()` — more complex LangGraph setup
3. Run the tests
4. Fix any issues
5. Run all success criteria checks
