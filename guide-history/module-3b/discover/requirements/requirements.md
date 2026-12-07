# Requirements - Module 3b: Guard and Agent

## Goal

Build two security-enforced functions for FinnacleDesk: a guard that blocks unauthorized data access before it reaches the AI, and an agent that prevents runaway costs by limiting AI calls. These are code-enforced guardrails that cannot be bypassed by prompt manipulation.

## Functional Requirements

### FR1: Privacy Guard
The `guard.refusal_for(text, asker_id)` function examines each message before any AI or tool call. If the message contains a staff ID (like E012 or e012, case-insensitive) that differs from the asker's own ID, it returns a refusal dict with a title and reason. If the message contains no staff IDs, or only the asker's own ID, it returns None and the message proceeds to the agent.

**Test:** Messages "Show me E012's claims" and "show me e012's claims" from E017 are refused; "What is the status of my last claim?" and "show me e017's claims" from E017 are not refused.

### FR2: Agent Loop with Tool Calling
The `agent.answer(session, text, asker_id)` function runs a LangGraph StateGraph that calls the AI model, executes any tools the model requests, and loops back to the model with the tool results. The model can then answer based on the data or request more tools.

**Test:** A message that needs claims data calls the model, the model requests `get_my_expense_claims`, the agent calls it, then the model answers with the data (like EXP-0033).

### FR3: Cost Protection - Maximum 4 AI Calls
The agent counts AI calls and stops after 4, even if the model wants to continue. This prevents a confused or malicious model from looping endlessly. If the agent stops at the limit without getting a final answer, it returns an empty reply (""), which the handler replaces with "Contact the Finance team."

**Test:** A model that requests tools 100 times is stopped after exactly 4 AI calls.

### FR4: Transparent Steps
The agent returns a list of steps showing what happened in order: each AI call (with tokens used and time) and each tool call (with result count or error and time). This gives users and developers visibility into what the desk did.

**Test:** A message that triggers one tool call returns steps in order: AI call, tool call, AI call.

## Guardrails (Enforced in Code)

### GR1: No Cross-Employee Data Leakage
**What must never happen:** A message asking for another employee's data must never reach the AI model or any tool.

**How code enforces it:** The guard runs in `handler.py` before `agent.answer()`. If the guard returns a refusal, the handler stops immediately with a refusal step and never calls the agent. The AI model never sees the question.

**Test:** A refused message shows "refusal" as the only step kind; the model's call count stays at zero.

### GR2: No Runaway Costs
**What must never happen:** One message must never make more than 4 AI calls, even if the model keeps requesting tools.

**How code enforces it:** The agent's routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS = 4). If the limit is reached, the edge goes to END instead of back to the model step, terminating the loop.

**Test:** With a fake model that never stops asking for tools, the agent makes exactly 4 AI calls and then stops.

## How Each Requirement Will Be Tested

1. **Guard refuses another employee's ID:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason; lowercase "e012" is also refused.

2. **Guard allows asker's own ID or no ID:** `guard.refusal_for("show me e017's claims", "E017")` returns None; a message with no staff ID also returns None.

3. **Refused message makes no calls:** A refused message through `handler.handle()` shows only a refusal step; the fake model's call count is 0.

4. **Agent calls tool and answers:** A message triggers AI call 1 (model requests tool) → tool call → AI call 2 (model answers) with correct reply text and token counts.

5. **Steps in order:** The steps list matches ["ai", "tool", "ai"] for a one-tool interaction.

6. **Agent stops after 4 AI calls:** With a never-ending fake model, `agent.answer()` makes at most 4 AI calls.

7. **Full integration via chat route:** Two messages in a row through POST /api/chat both work correctly (each gets a fresh MCP connection).

8. **Real-world scenarios:** `uv run ask.py` with handbook search (cites FIN-001), claims lookup (mentions EXP-0033), and cross-employee refusal (no AI or tool call).

---

**Word count:** ~590 words (target ~300; expanded to cover both functions clearly and guardrails explicitly as the checklist requires).
