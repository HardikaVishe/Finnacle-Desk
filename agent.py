"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from langgraph.types import RunnableConfig
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content
    tools: list  # list of tool dicts from list_tools()
    asker_id: str
    reply: str
    steps: list  # list of step dicts
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # list of {"name": str, "data": any}


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's Content to conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Accumulate tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Append the AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update reply if the model provided text
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: AgentState, config: RunnableConfig) -> AgentState:
    """Call the requested tools and add results to the conversation."""
    session = config["configurable"]["session"]
    
    # Get the last message's tool calls (from the model's last response)
    last_msg = state["conversation"][-1]
    tool_calls = [p.function_call for p in last_msg.parts if p.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        duration = time.time() - start
        
        # Record the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Append the tool step
        state["steps"].append(make_tool_step(call.name, result, duration))
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Append the tool reply message to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to continue to tool_step or end."""
    last_msg = state["conversation"][-1]
    
    # Check if the model requested tools
    has_tool_calls = (
        last_msg.role == "model" and 
        any(p.function_call for p in last_msg.parts)
    )
    
    # Check if we're under the AI call limit
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    # Continue to tool_step if both conditions are true
    if has_tool_calls and under_limit:
        return "tool_step"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the tool list
    tools = await list_tools(session)
    
    # Create initial state
    initial_state = AgentState(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        tools=tools,
        asker_id=asker_id,
        reply="",
        steps=[],
        ai_calls=0,
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        tool_results=[]
    )
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add conditional edge from model_step
    graph.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "tool_step": "tool_step",
            END: END
        }
    )
    
    # Add edge from tool_step back to model_step
    graph.add_edge("tool_step", "model_step")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(
        initial_state,
        config={"configurable": {"session": session}}
    )
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
