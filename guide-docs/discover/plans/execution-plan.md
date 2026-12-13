# Execution plan — Module 3b: the guard and the agent

## Files that change

| File | What changes |
|---|---|
| `guard.py` | Replace the `raise NotImplementedError` body of `refusal_for()` |
| `agent.py` | Replace the `raise NotImplementedError` body of `answer()` |

No other file is touched. `handler.py`, `model_tools.py`, `mcp_runtime.py`, `main.py`,
`tests/test_module3b.py`, and all given files stay as they are.

---

## Work, in order

### Unit 1 — `refusal_for()` in `guard.py`

1. Use regex `re.compile(r"\bE\d{3}\b", re.IGNORECASE)` to find all staff IDs in `text`.
2. For each match, check if `match.group().upper() != asker_id.upper()`.
3. If any other ID is found, return `{"title": "Cannot show another employee's information", "reason": "You can only see your own claims and expenses."}`.
4. Otherwise return `None`.

**Why case-insensitive?**  
People might type "e012" instead of "E012". The guard must catch both.

**Why `\bE\d{3}\b`?**  
The word boundary `\b` ensures "E012" matches but "BE0123" doesn't. Staff IDs are always
E + exactly 3 digits.

---

### Unit 2 — `answer()` in `agent.py`

**Step 1:** Define the state TypedDict with these fields:
- `conversation`: list (the Content messages)
- `steps`: list (the "What I did" lines)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: int
- `tool_results`: list (for `_add_citations()`)
- `last_reply`: str (the final answer text)
- `tools`: list (cached from `list_tools()`)
- `tool_calls`: list (from the model, for routing)
- `session`: the MCP ClientSession
- `asker_id`: str

**Step 2:** Define `model_step(state)`:
1. Increment `ai_calls`.
2. Call `await call_model(state["conversation"], state["tools"])`.
3. Append `result["content"]` to `conversation`.
4. Append `ai_step(state["ai_calls"], result)` to `steps`.
5. Add `result["usage_metadata"]` to the token counts.
6. Save `result["text"]` as `last_reply`.
7. Save `result["tool_calls"]` as `tool_calls`.
8. Return the dict of changed fields.

**Step 3:** Define `tool_step(state)`:
1. For each tool call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`.
2. Append `{"name": call.name, "data": result}` to `tool_results`.
3. Append `tool_step(call.name, result, seconds)` to `steps`.
4. Build `tool_reply(calls_and_results)` and append it to `conversation`.
5. Return the dict of changed fields.

**Step 4:** Define `route_after_model(state)`:
- If `state["tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tool"`.
- Otherwise return `END`.

**Step 5:** Build the graph:
1. Create `StateGraph(StateDict)`.
2. Add nodes: `graph.add_node("model", model_step)`, `graph.add_node("tool", tool_step)`.
3. Add edges: `graph.add_edge(START, "model")`, `graph.add_conditional_edges("model", route_after_model, {"tool": "tool", END: END})`, `graph.add_edge("tool", "model")`.
4. Compile: `app = graph.compile()`.

**Step 6:** Invoke the graph:
1. Call `await list_tools(session)` once.
2. Build initial state with `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`, tools, session, asker_id, and zeroed counters.
3. Call `await app.ainvoke(initial_state)`.
4. Return the final dict with `reply`, `steps`, token counts, and `tool_results`.

**Why this structure?**  
- LangGraph requires all state changes to happen in nodes, not edges. The edge only chooses where to go.
- `list_tools()` is called once per message (not per AI call) to avoid repeated MCP queries.
- The state tracks everything the return dict needs, plus the conversation and routing data for the loop.

---

## Tests

Run `uv run pytest tests/test_module3b.py` after both units are done.

---

## What this plan does not do

- No conversation memory across messages (each message starts fresh).
- No questions back to the user (the agent always tries to answer directly).
- No YAML allow-list of tools (the agent sees all tools the MCP server has).
