# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in the `refusal_for(text, asker_id)` function.

**How:** Use a regular expression to find all staff IDs in the text (pattern: `\b[Ee]\d{3}\b` for case-insensitive matching). Normalize both the found IDs and the asker's ID to uppercase for comparison. If any found ID differs from the asker's ID, return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}`. Otherwise return None.

**Why this order:** The guard must work before we build the agent, since handler.py calls it first.

### 2. `agent.py`
**What:** Fill in the `answer(session, text, asker_id)` function with a LangGraph StateGraph.

**How:** 
- Define a TypedDict state with: conversation (list of Content), tools (list), asker_id, reply, steps, ai_calls, token counts, and tool_results
- Create two node functions: `model_step` (calls the AI and updates state) and `tool_step` (calls requested tools and updates state)
- Create a routing function `should_continue` that checks if the model requested tools and if we're under the 4-call limit
- Build a StateGraph with entry at model_step, conditional edge to tool_step or END, and edge from tool_step back to model_step
- Invoke the graph and return the final state as a dict

**Why this approach:** LangGraph handles the loop logic cleanly. State changes happen only in nodes (steps), and the edge only routes. This matches the requirement that "LangGraph ignores state changed in an edge."

## Tests to Write

None. The locked test file `tests/test_module3b.py` already has all the tests we need:
- Guard refusal of other employee IDs (uppercase and lowercase)
- Guard allows own ID or no ID
- Refused message makes no AI or tool calls
- Agent calls tool then answers
- Steps in correct order
- Token counting
- 4 AI call limit
- Two messages through the chat route

If we want to add extra tests (like testing error handling or multiple simultaneous tool calls), those would go in a new test file, but they're not required for this module.

## What We Will NOT Do

Following the module's scope and the checklist guidance:

1. **Conversation memory** - Not building; the full system has this but it's not in this module
2. **Questions back to the user** - Not building; this module is single-turn only
3. **YAML allow-list for tools** - Not building; mentioned in the rules but not in this module's scope
4. **Retry logic for failed tools** - Not building; we record the error and let the model handle it
5. **Change any given files** - Not touching mcp_runtime.py, model_tools.py, handler.py, or the locked test file
6. **Add validation for MAX_AI_CALLS value** - Already defined as a constant; no need to make it configurable

## Order of Work

1. Implement `guard.refusal_for()` in guard.py
2. Implement `agent.answer()` in agent.py
3. Run tests and verify all success criteria pass

This is one unit of work (two related functions) that together enforce the security and cost guardrails.
