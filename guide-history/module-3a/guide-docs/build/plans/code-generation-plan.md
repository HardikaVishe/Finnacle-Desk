# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Define the staff ID pattern: `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
- [x] In `refusal_for(text, asker_id)`:
  - Find all staff IDs in the text using `STAFF_ID_PATTERN.findall(text)`
  - Normalize the asker_id to uppercase for comparison
  - Check if any found ID (uppercased) differs from the asker's ID
  - If yes, return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}`
  - Otherwise return `None`

## Step 2: Import dependencies in agent.py
- [x] Add imports at the top:
  - `import time` (for timing tool calls)
  - `from typing import TypedDict`
  - `from google.genai import types`
  - `from langgraph.graph import StateGraph, END`
  - `from mcp import ClientSession`
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define AgentState TypedDict
- [x] Create a TypedDict class with these fields:
  - `conversation`: list (of types.Content objects)
  - `tools`: list (of tool dicts from list_tools)
  - `asker_id`: str
  - `reply`: str
  - `steps`: list (of step dicts)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (of {"name": str, "data": any} dicts)

## Step 4: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Call the model: `result = await call_model(state["conversation"], state["tools"])`
- [x] Append the model's Content to conversation: `state["conversation"].append(result["content"])`
- [x] Increment ai_calls: `state["ai_calls"] += 1`
- [x] Accumulate tokens:
  - `state["input_tokens"] += result["usage_metadata"]["input_tokens"]`
  - `state["output_tokens"] += result["usage_metadata"]["output_tokens"]`
  - `state["total_tokens"] += result["usage_metadata"]["total_tokens"]`
- [x] Append the AI step: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] If result has text, update reply: `if result["text"]: state["reply"] = result["text"]`
- [x] Return the modified state

## Step 5: Implement tool_step function
- [x] Define `async def tool_step(state: AgentState, config: dict) -> AgentState:`
- [x] Get the session from config: `session = config["configurable"]["session"]`
- [x] Get the last message's tool calls from the conversation (the last Content's parts with function_call)
- [x] Create an empty list for calls_and_results
- [x] For each tool call:
  - Record start time: `start = time.time()`
  - Try to call the tool: `result = await call_tool(session, call.name, call.args, state["asker_id"])`
  - Catch exceptions and store them as the result
  - Calculate duration: `duration = time.time() - start`
  - Append to tool_results: `state["tool_results"].append({"name": call.name, "data": result})`
  - Append to steps: `state["steps"].append(tool_step(call.name, result, duration))`
  - Add to calls_and_results: `calls_and_results.append((call, result))`
- [x] Append the tool reply to conversation: `state["conversation"].append(tool_reply(calls_and_results))`
- [x] Return the modified state

## Step 6: Implement routing edge function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Get the last message from conversation: `last_msg = state["conversation"][-1]`
- [x] Check if it's from the model and has tool calls: `has_tool_calls = last_msg.role == "model" and any(p.function_call for p in last_msg.parts)`
- [x] Check if we're under the limit: `under_limit = state["ai_calls"] < MAX_AI_CALLS`
- [x] If both are true, return `"tool_step"`, otherwise return `END`

## Step 7: Build and invoke the graph in answer()
- [x] Make `answer` an async function: `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get the tool list: `tools = await list_tools(session)`
- [x] Create initial state dict with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - tools: the tool list
  - asker_id: the passed asker_id
  - reply: `""`
  - steps: `[]`
  - ai_calls: `0`
  - input_tokens, output_tokens, total_tokens: all `0`
  - tool_results: `[]`
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke with session in config: `final_state = await app.ainvoke(initial_state, config={"configurable": {"session": session}})`
- [x] Return dict extracted from final_state: `{"reply": final_state["reply"], "steps": final_state["steps"], "ai_calls": final_state["ai_calls"], "input_tokens": final_state["input_tokens"], "output_tokens": final_state["output_tokens"], "total_tokens": final_state["total_tokens"], "tool_results": final_state["tool_results"]}`

## Step 8: Verify langgraph version
- [x] Confirm pyproject.toml has `langgraph==1.2.16` (don't change it)
