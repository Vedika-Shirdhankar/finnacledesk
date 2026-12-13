# Code generation plan — Module 3a: the claims tool

Each step has a checkbox. I tick it in the same message as I write the code for that step.

---

## Step 1 — Add the input model

- [x] After `SearchHandbookInput`, add `GetMyExpenseClaimsInput(BaseModel)` with 
      `model_config = ConfigDict(extra="forbid")` and no fields.

**Why an empty model?**  
Pydantic validates the tool's arguments. An empty model that forbids extra fields means 
the AI literally cannot pass any arguments — it has no way to name an employee ID. This 
enforces the security boundary: the asker's identity comes only from the system.

---

## Step 2 — Add the tool function signature and docstring

- [x] Add `@mcp.tool()` decorator.
- [x] Function signature: `def get_my_expense_claims(ctx: Context) -> str:`.
- [x] Docstring for the AI model:
      - What it returns: a JSON list of the asker's expense claims, newest first.
      - Fields: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, 
        `category`, `amount` (in rupees), `status`, `decided_by`, `submitted_on` (YYYY-MM-DD).
      - That it takes no input.

**Why this docstring?**  
The AI model reads the docstring to decide when to call the tool and how to interpret 
the result. It needs to know the field names, date formats, and that amounts are in rupees.

---

## Step 3 — Check for the asker and log the call

- [x] Read `asker_id` with `asker_id_from(ctx)`.
- [x] If `asker_id is None`, raise `ValueError("No asker ID provided in request metadata")`.
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`.

**Why check for asker first?**  
If there's no asker, the tool cannot safely filter claims. Failing early with a clear 
error is better than returning empty data or someone else's claims.

---

## Step 4 — Read the CSV

- [x] Build path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`.
- [x] Check `if not csv_path.exists()`, raise `FileNotFoundError(f"Claims data not found: {csv_path}")`.
- [x] Open with `csv.DictReader(open(csv_path, encoding="utf-8"))` and read all rows into a list.

**Why `parent.parent`?**  
`__file__` is `finnacle_mcp_server/server.py`. `parent` is `finnacle_mcp_server/`, 
`parent.parent` is the project root where `data/` lives.

**Why check for the file?**  
If the CSV is missing, the tool cannot work. Raising a clear error (rather than crashing 
with a cryptic "file not found" later) helps diagnose setup issues.

---

## Step 5 — Filter, convert, and sort

- [x] Filter to rows where `row["employee_id"] == asker_id`.
- [x] For each matching row, build a dict with all 9 fields; convert `amount` to 
      `float(row["amount"])`.
- [x] Sort the list by `submitted_on`, descending: `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`.

**Why convert `amount` to float?**  
CSV values are strings. The tool's description says "amount in rupees" (a number), and 
returning `"650"` instead of `650` would confuse the AI model.

**Why sort by `submitted_on`?**  
"Newest first" for a finance desk means the most recently submitted claim, not the 
expense date. An old receipt submitted today should come before a recent receipt 
submitted last week.

---

## Step 6 — Return as JSON

- [x] Return `json.dumps(claims, ensure_ascii=False)`.

**Why `ensure_ascii=False`?**  
The vendor names and categories might contain Unicode (e.g., "Café Aroma"). Keeping them 
readable makes debugging easier and matches the pattern in `search_handbook`.

---

## Step 7 — Run tests and verify

- [x] Run `uv run pytest tests/test_module3a.py` and quote the summary line.
- [x] Run `uv run tools_check.py --as E017` and confirm EXP-0033 is listed, no other employee's claims.
- [x] Run `uv run tools_check.py --as E012` and confirm only E012's claims (EXP-0031, EXP-0027).
- [x] Run `uv run check.py` and quote every output line.
