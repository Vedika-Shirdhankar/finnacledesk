# Requirements — Module 3b: the guard and the agent

## Goal

The desk gets an AI agent that decides which tool to call, calls it, and answers from the result.
Two guardrails are enforced in code (not just prompts, which can be talked around):
- A message naming another employee's staff ID is refused before any AI call.
- The agent stops after at most 4 AI calls per message, so a confused model cannot loop and spend money.

---

## Functional requirements

### FR-1 Guard: refuse questions about other employees

`guard.refusal_for(text, asker_id)` scans `text` for staff IDs (pattern `E\d{3}`, case-insensitive).
If it finds any ID other than `asker_id`, it returns `{"title": "Cannot show another employee's information", "reason": "You can only see your own claims and expenses."}`.
Otherwise (no ID found, or only the asker's own ID), it returns `None`.

**How it is tested:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims",
"show me e012's claims", and "What did E013 claim?" are all refused when the asker is E017.
`test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?",
"Show me E017's claims", and "show me e017's claims" return `None` for E017.
`test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model is never called.

---

### FR-2 Agent: LangGraph StateGraph with model step, tool step, and routing

`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph`:
- **State schema (TypedDict):** `conversation` (list of Content), `steps` (list of dicts),
  `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list of dicts),
  `last_reply` (str), `tools` (list of tool dicts), `session`, `asker_id`.
- **Nodes:** `model_step` and `tool_step`.
- **Edges:** after `model_step`, a conditional edge goes to `tool_step` if the model asked for
  tools AND `ai_calls < MAX_AI_CALLS`, otherwise END. After `tool_step`, always back to `model_step`.

The conversation starts with `[types.Content(role="user", parts=[types.Part(text=text)])]`.
The tools are listed once at the start with `await list_tools(session)`.

The function returns a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`,
`total_tokens`, and `tool_results`.

**How it is tested:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI
calls, runs the tool, and returns the reply. `test_the_steps_are_in_the_order_they_happened` checks
`["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks totals. `test_the_agent_stops_after_four_ai_calls`
uses a fake model that never stops asking for tools, and confirms the agent stops at 4 calls.

---

### FR-3 Model step: call AI, track tokens, append to conversation

The model step:
1. Increments `ai_calls`.
2. Calls `await call_model(state["conversation"], state["tools"])`.
3. Appends `result["content"]` to `conversation`.
4. Appends `ai_step(ai_calls, result)` to `steps`.
5. Accumulates `result["usage_metadata"]` into the token counts.
6. Saves `result["text"]` as `last_reply` (may be empty if model only asked for tools).
7. Saves `result["tool_calls"]` for the routing edge.

**How it is tested:** Token counts checked by `test_the_tokens_are_added_up`. Steps order checked
by `test_the_steps_are_in_the_order_they_happened`.

---

### FR-4 Tool step: call each tool, build results, append to conversation

The tool step:
1. For each tool call in the state, calls `await call_tool(session, call.name, call.args, asker_id)`.
2. Appends each `{"name": call.name, "data": result}` to `tool_results`.
3. Appends `tool_step(call.name, result, seconds)` to `steps`.
4. Builds `tool_reply(calls_and_results)` and appends it to `conversation`.

**How it is tested:** `test_the_agent_calls_the_tool_then_answers` checks that `tool_results`
contains the claims data for E017 (EXP-0033).

---

### FR-5 Routing: stop at answer or at 4 AI calls

After `model_step`:
- If `result["tool_calls"]` is not empty AND `ai_calls < MAX_AI_CALLS`, route to `tool_step`.
- Otherwise, route to END.

After `tool_step`: always route to `model_step`.

**How it is tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for
tools 100 times; the agent stops after 4 AI calls.

---

## Guardrails — what must never happen

| What must never happen | How the code enforces it |
|---|---|
| A message about another employee's claims reaches the AI model | `guard.refusal_for()` runs before any AI call; if it returns a dict, `handler.py` skips the agent |
| The agent loops forever and spends money | The routing edge checks `ai_calls < MAX_AI_CALLS` and goes to END if the limit is reached |
| State changes in an edge are ignored, leaving the reply empty | All state changes happen only in the nodes (`model_step`, `tool_step`) |

---

## Scope

Only `guard.py` and `agent.py` change. No other file is modified.
Conversation memory, questions back to the user, and a YAML allow-list are not built (they are in
the full build, not part of this module).
