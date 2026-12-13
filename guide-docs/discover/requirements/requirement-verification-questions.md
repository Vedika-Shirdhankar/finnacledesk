# Requirement verification questions — Module 3b

Fill in the `[Answer]:` line under each question.

---

## Q1 — Staff ID pattern: case-insensitive match?

The tests check that "E012" and "e012" and "E013" are all refused when the asker is E017.
The employee CSV uses uppercase (E012, E017), but people might type lowercase.

Should the guard match staff IDs case-insensitively?

A) Yes, case-insensitive (recommended). `E012` and `e012` both trigger the guard.
B) Case-sensitive only. Only `E012` triggers it; `e012` slips through.
C) Other (please describe).

[Answer]:A

---

## Q2 — Guard regex: what pattern matches staff IDs?

Staff IDs are a capital E followed by exactly 3 digits (E012, E017, E999).
The handbook uses `\b[A-Z]+-\d{3}\b` for rule IDs (FIN-001), but staff IDs have no hyphen.

A) `\bE\d{3}\b` with case-insensitive flag (recommended). Matches E012 or e012 as a whole word.
B) `\b[A-Z]\d{3}\b` with case-insensitive flag. Matches any letter + 3 digits (E012, A999).
C) Other (please describe).

[Answer]:A

---

## Q3 — Refusal wording: what should the title and reason say?

When the guard refuses a message like "Show me E012's claims" (asker is E017), what should the
refusal say? The tests check that `refusal["title"]` and `refusal["reason"]` are truthy strings.

A) Title: "Cannot show another employee's information", Reason: "You can only see your own claims and expenses." (recommended). Clear and privacy-focused.
B) Title: "Access denied", Reason: "E012 is not your employee ID."
C) Other (please describe).

[Answer]:A

---

## Q4 — LangGraph state: what fields does the state TypedDict hold?

The agent needs to track the conversation (list of Content), the steps, the token counts, the tool
results, and the AI call count. LangGraph requires a TypedDict to define the state schema.

A) `conversation`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (recommended). Covers everything the return dict needs.
B) Add a `tools` field to avoid re-listing them.
C) Other (please describe).

[Answer]:A

---

## Q5 — Routing edge: when does it go to END vs back to model vs to tool?

After the model step:
- If the model asked for tools AND `ai_calls < MAX_AI_CALLS`, go to tool step.
- Otherwise (model answered, or hit the limit), go to END.

After the tool step:
- Always go back to model step.

Does that logic sound right?

A) Yes (recommended). Tool step always loops back; model step ends when done or at limit.
B) Tool step should also check the limit and go to END if hit.
C) Other (please describe).

[Answer]:A

---

## Q6 — The model step: does it call `list_tools()` every time, or cache the list?

`list_tools(session)` is async and queries the MCP server. The tests create a fresh MCP session
for each message, so the tools don't change during one message.

A) Call `list_tools()` once at the start, store in state (recommended). One query per message; the model step reads from state.
B) Call `list_tools()` fresh in every model step. Simpler but slower (3 queries for a 2-turn agent).
C) Other (please describe).

[Answer]:A

---

## Q7 — The final reply: where does it come from?

After the last AI call, the reply is in `result["text"]` from `call_model()`. If the agent hits
MAX_AI_CALLS without getting a reply, the return dict's `"reply"` should be `""` (handler.py
replaces that with FINANCE_TEAM_REPLY).

A) Track `last_reply` in state; return it at the end (recommended). Clear and matches the test's expectation.
B) Walk backward through the conversation to find the last model Content with text.
C) Other (please describe).

[Answer]:A

---

## Assumptions I am already making (flag any that are wrong)

1. **LangGraph is used with `StateGraph`, `START`, `END`, and `add_node`/`add_edge`/`add_conditional_edges`**.
   The pattern is: define a TypedDict for state, create the graph, add nodes (functions that take and
   return state dicts), add edges, compile, and invoke.

2. **The conversation starts with one user Content**: `[types.Content(role="user", parts=[types.Part(text=text)])]`.

3. **After `call_model()`, append `result["content"]` to the conversation**; after the tool step, append
   `tool_reply(calls_and_results)`.

4. **The model step increments `ai_calls` before checking the limit**, so if `ai_calls` reaches 4,
   the edge goes to END (no 5th call).

5. **`tool_results` is a list of `{"name": tool_name, "data": result}`**, built in the tool step, returned
   at the end. `handler.py` uses it for `_add_citations()`.

6. **The edge function is `def route_after_model(state) -> str:`**, returning `"tool"` or `END`.

7. **Each step returns a dict with the fields it changed**; LangGraph merges that into the state.

8. **The final return value is a plain dict** (not a LangGraph state), built from the state's fields
   after `invoke()`.
