# Code generation plan — Module 3b: the guard and the agent

Each step has a checkbox. I tick it in the same message as I write the code for that step.

---

## Step 1 — `refusal_for()` in `guard.py`

- [x] Import `re` at the top.
- [x] Compile the regex: `STAFF_ID = re.compile(r"\bE\d{3}\b", re.IGNORECASE)`.
- [x] Find all matches: `found = STAFF_ID.findall(text)`.
- [x] Loop through matches; if any `match.upper() != asker_id.upper()`, return the refusal dict.
- [x] If the loop finishes without returning, return `None`.

**Why this logic?**  
The guard's job is to catch questions about other employees before the AI sees them. If the message
says "Show me E012's claims" and the asker is E017, the guard refuses. If it says "Show me my claims"
or "Show me E017's claims" (asker's own ID), it returns None and the agent runs.

---

## Step 2 — Import and define the state in `agent.py`

- [x] Import at the top: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, START, END`.
- [x] Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`.
- [x] Define the TypedDict:
  ```python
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
  ```

**Why TypedDict?**  
LangGraph 1.2.16 requires a typed state schema. The TypedDict defines what fields exist and their types,
so LangGraph knows how to merge updates from each node.

---

## Step 3 — `model_step(state)` in `agent.py`

- [x] Increment `ai_calls = state["ai_calls"] + 1`.
- [x] Call `result = await call_model(state["conversation"], state["tools"])`.
- [x] Build the updated fields dict
- [x] Return the dict.

**Why return only the changed fields?**  
LangGraph merges the returned dict into the state. Returning only what changed is clearer and avoids
accidentally overwriting fields that other nodes update.

---

## Step 4 — `tool_step(state)` in `agent.py`

- [x] Build `calls_and_results = []` list.
- [x] For each `call` in `state["tool_calls"]`: call tool, track timing, build results.
- [x] Build `tool_message = tool_reply(calls_and_results)`.
- [x] Return dict with updated conversation, tool_results, steps.

**Why track timing in this step?**  
`call_tool()` doesn't return timing info, but we need it for the "What I did" line. We measure it
here and pass it to `tool_step()`.

---

## Step 5 — `route_after_model(state)` in `agent.py`

- [x] Check: `if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:`.
- [x] If true, return `"tool"`.
- [x] Otherwise, return `END`.

**Why check both conditions?**  
The model might ask for tools, but if we've already hit the limit (4 calls), we stop instead of
making a 5th call. This enforces the cost guardrail.

---

## Step 6 — Build and invoke the graph in `answer()` in `agent.py`

- [x] Call `tools = await list_tools(session)` once at the start.
- [x] Build `initial_state: StateDict` with all fields.
- [x] Create `graph = StateGraph(StateDict)`.
- [x] Add nodes and edges.
- [x] Compile: `app = graph.compile()`.
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`.
- [x] Return dict built from `final_state`.

**Why list_tools once?**  
The tools don't change during one message. Calling `list_tools()` once and storing in state avoids
repeated MCP queries (a 2-turn agent would otherwise query 3 times: twice in model steps, once at start).

**Why conditional_edges with a dict?**  
LangGraph 1.2.16 requires a mapping from the routing function's return value to node names. We map
`"tool"` → `"tool"` node and `END` → END.

---

## Step 7 — Run tests and verify

- [x] Run `uv run pytest tests/test_module3b.py` and quote the summary line.
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm FIN-001 is cited.
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and confirm EXP-0033 is mentioned.
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and confirm it's refused with no AI or tool call.
- [x] Run `uv run check.py` and quote every output line.
