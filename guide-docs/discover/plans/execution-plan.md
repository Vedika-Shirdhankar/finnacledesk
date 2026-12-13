# Execution plan — Module 3a: the claims tool

## Files that change

| File | What changes |
|---|---|
| `finnacle_mcp_server/server.py` | Add `GetMyExpenseClaimsInput` Pydantic model (empty, forbids extra fields) and `get_my_expense_claims` tool function |

No other file is touched. `mcp_runtime.py`, `handler.py`, `data/expense_claims.csv`, 
`tests/test_module3a.py`, and all given files stay as they are.

---

## Work, in one unit

### Unit 1 — Add `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`

**Step 1:** Add the input model after `SearchHandbookInput`:
```python
class GetMyExpenseClaimsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
```
No fields — the model cannot pass an employee ID.

**Step 2:** Add the tool function after the `search_handbook` tool, following the same pattern:

1. Decorated with `@mcp.tool()`.
2. Signature: `def get_my_expense_claims(ctx: Context) -> str:` — no input parameters, just `ctx`.
3. Docstring for the AI model: what it returns (JSON list of claims), field formats (dates YYYY-MM-DD, 
   amount in rupees), that it takes no input.
4. Read `asker_id` with `asker_id_from(ctx)`.
5. If `asker_id is None`, raise `ValueError("No asker ID provided in request metadata")`.
6. Build path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`.
7. If the file doesn't exist, raise `FileNotFoundError` with a clear message.
8. Open the CSV with `csv.DictReader`, read all rows.
9. Filter to rows where `row["employee_id"] == asker_id`.
10. For each matching row, build a dict with all 9 fields; convert `row["amount"]` to `float()`.
11. Sort by `submitted_on` descending (newest first).
12. Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`.
13. Return `json.dumps(claims, ensure_ascii=False)`.

**Why this structure:**  
- The empty Pydantic model blocks all arguments, so the AI cannot name an employee.
- Reading `asker_id` from `ctx.request_context.meta` (not from arguments) means the system controls 
  who is asking, never the model.
- Raising `ValueError` for missing asker fails clearly rather than returning stale or wrong data.
- Using `csv.DictReader` keeps the code simple and matches the dict format we return.
- Reading fresh each time keeps the tool simple and always current (6 rows, local file — performance 
  is not a concern).

---

## Tests

Run `uv run pytest tests/test_module3a.py` after the tool is added.

---

## What this plan does not do

- No new dependencies (csv and json are stdlib).
- No caching, no database, no API calls.
- No changes to `handler.py` — the agent that calls this tool comes in Module 3b.
