# Code Generation Plan - Module 3b

## Implementation Steps

### Step 1: Implement `guard.refusal_for()` in guard.py
- [x] Import `re` module at the top
- [x] Define the staff ID regex pattern: `r'\b[Ee]\d{3}\b'`
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Normalize asker_id to uppercase for comparison
- [x] Loop through found IDs, normalize each to uppercase
- [x] If any found ID != asker_id (uppercase), return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}`
- [x] If no mismatched IDs found, return `None`

### Step 2: Import required modules in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing`
- [x] Import `types` from `google.genai`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

### Step 3: Define AgentState TypedDict
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation: list` (list of types.Content)
  - `tools: list` (tool definitions)
  - `asker_id: str`
  - `reply: str`
  - `steps: list` (list of step dicts)
  - `ai_calls: int`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `tool_results: list` (list of {"name": str, "data": any})

### Step 4: Implement `model_step` node function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the result's `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Return the modified state

### Step 5: Implement `tool_step` node function
- [x] Define `async def tool_step(state: AgentState, config) -> AgentState`
- [x] Get the session from `config["configurable"]["session"]`
- [x] Get the last message from `state["conversation"][-1]`
- [x] Extract tool_calls: `[p.function_call for p in last_msg.parts if p.function_call]`
- [x] Create empty `calls_and_results = []`
- [x] Loop through each tool call:
  - Record start time with `time.time()`
  - Try calling `await call_tool(session, call.name, call.args, state["asker_id"])`
  - Catch exceptions and store as result
  - Calculate duration
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Append `tool_step(call.name, result, duration)` to `state["steps"]`
  - Append `(call, result)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the modified state

### Step 6: Implement `should_continue` routing function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Get the last message: `last_msg = state["conversation"][-1]`
- [x] Check if it's from model and has tool calls: `has_tool_calls = (last_msg.role == "model" and any(p.function_call for p in last_msg.parts))`
- [x] Check if under limit: `under_limit = state["ai_calls"] < MAX_AI_CALLS`
- [x] If both true, return `"tool_step"`, else return `END`

### Step 7: Implement the main `answer` function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Get tools: `tools = await list_tools(session)`
- [x] Create initial_state with:
  - `conversation: [types.Content(role="user", parts=[types.Part(text=text)])]`
  - `tools: tools`
  - `asker_id: asker_id`
  - All counters at 0 and lists empty
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Add edge from tool_step back: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state, config={"configurable": {"session": session}})`
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

### Step 8: Verify implementation
- [x] Run `uv run pytest tests/test_module3b.py -v` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool steps
- [x] Run `uv run check.py` and confirm all checks pass
