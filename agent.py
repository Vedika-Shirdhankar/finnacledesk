"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class StateDict(TypedDict):
    conversation: list
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    last_reply: str
    tools: list
    tool_calls: list
    session: ClientSession
    asker_id: str


async def model_step(state: StateDict) -> dict:
    """Call the AI model, append its reply to the conversation, and track tokens."""
    ai_calls = state["ai_calls"] + 1
    result = await call_model(state["conversation"], state["tools"])
    
    return {
        "conversation": state["conversation"] + [result["content"]],
        "steps": state["steps"] + [ai_step(ai_calls, result)],
        "ai_calls": ai_calls,
        "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
        "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
        "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
        "last_reply": result["text"],
        "tool_calls": result["tool_calls"],
    }


async def tool_step(state: StateDict) -> dict:
    """Call each requested tool and build the results message."""
    calls_and_results = []
    new_tool_results = []
    new_steps = []
    
    for call in state["tool_calls"]:
        start = time.time()
        result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        seconds = round(time.time() - start, 2)
        
        calls_and_results.append((call, result))
        new_tool_results.append({"name": call.name, "data": result})
        new_steps.append(make_tool_step(call.name, result, seconds))
    
    tool_message = tool_reply(calls_and_results)
    
    return {
        "conversation": state["conversation"] + [tool_message],
        "tool_results": state["tool_results"] + new_tool_results,
        "steps": state["steps"] + new_steps,
    }


def route_after_model(state: StateDict) -> str:
    """Route to tool step if the model asked for tools and we haven't hit the limit, otherwise end."""
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tool"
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
    # Get the tools once at the start
    tools = await list_tools(session)
    
    # Build initial state
    initial_state: StateDict = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_reply": "",
        "tools": tools,
        "tool_calls": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(StateDict)
    graph.add_node("model", model_step)
    graph.add_node("tool", tool_step)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tool": "tool", END: END})
    graph.add_edge("tool", "model")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["last_reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
