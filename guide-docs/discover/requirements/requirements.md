# Requirements — Module 3a: the claims tool

## Goal

The desk gets its first tool for private data: `get_my_expense_claims` returns the expense
claims of the employee who is asking. An employee must never see someone else's claims,
regardless of how the question is worded. The tool learns who is asking from the system
(`_meta`), never from the AI model, which only writes the tool's arguments.

---

## Functional requirements

### FR-1 Return only the asker's claims

`get_my_expense_claims` reads `data/expense_claims.csv`, filters to rows where
`employee_id` matches the asker's ID (from `ctx.request_context.meta.asker_id`),
and returns them as a JSON list of dicts, newest first (sorted by `submitted_on`,
descending).

- Each claim has `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`,
  `amount`, `status`, `decided_by`, and `submitted_on`.
- `amount` is a number (int or float), not a string.
- Dates are YYYY-MM-DD strings as they appear in the CSV.
- If the asker has no claims, return `[]`.
- If the asker ID is unknown (not in the CSV), return `[]`.

**How it is tested:** `test_an_employee_sees_only_their_own_claims` checks that E017 gets
only EXP-0033. `test_claims_come_newest_first` checks that E012 gets EXP-0031 before
EXP-0027 (and that all are E012's). `test_an_unknown_employee_gets_no_claims` checks
that E999 gets an empty list.

---

### FR-2 No inputs — the model cannot name an employee

The tool accepts no arguments. Its Pydantic input model has no fields and forbids extra
fields, so the AI model has no way to pass an employee ID.

**How it is tested:** `test_the_tool_takes_no_inputs` checks that the tool's
`inputSchema` has no `properties`.

---

### FR-3 Fail clearly if no asker

A call with no `asker_id` in `_meta` (for example a direct MCP client call that omits
`meta`) raises an error with a message that says "asker" is missing.

**How it is tested:** `test_a_call_with_no_asker_is_refused` calls the tool with
`arguments={}` and no `meta`, then checks that `result.isError` is true and the message
contains "asker" (case-insensitive).

---

### FR-4 AI-readable description

The tool's docstring (which the AI model sees) states:
- What the tool returns (a JSON list of the asker's expense claims).
- Each field and its format (`expense_date` and `submitted_on` as YYYY-MM-DD, `amount`
  in rupees).
- That the tool takes no input.

**How it is tested:** `test_each_claim_has_the_described_fields` checks that every
expected field is present.

---

## Guardrails — what must never happen

| What must never happen | How the code enforces it |
|---|---|
| An employee sees another's claims | Filter to `employee_id == asker_id`; asker_id comes from `_meta`, never from arguments |
| The model names an employee ID | The input model has no fields |
| A call with no asker succeeds silently | Raise an error if `asker_id` is `None` |

---

## Scope

Only `finnacle_mcp_server/server.py` changes: one new tool function, one new input model.
No other file is modified.
