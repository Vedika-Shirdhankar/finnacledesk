# Requirement verification questions — Module 3a

Fill in the `[Answer]:` line under each question.

---

## Q1 — Which column is used to sort "newest first"?

The CSV has two date columns: `expense_date` (the date of the expense) and `submitted_on`
(the date the claim was filed). "Newest first" could mean either.

The locked test checks:
```python
assert [c["claim_id"] for c in claims] == ["EXP-0031", "EXP-0027"]
```
EXP-0031 has `expense_date = 2026-12-02` and `submitted_on = 2026-12-02`.
EXP-0027 has `expense_date = 2026-11-20` and `submitted_on = 2026-11-21`.

Both columns give the same order for E012, so the test doesn't settle this.
My recommendation is **`submitted_on`**, because that is when the system received
the claim — the most natural "newest" for a finance desk. But either would pass the test.

A) Sort by `submitted_on`, descending (recommended).
B) Sort by `expense_date`, descending.
C) Other (please describe).

[Answer]: A

---

## Q2 — Where does the CSV live at runtime?

The server runs as a subprocess launched from the project root (see `mcp_runtime.py`:
`cwd=str(PROJECT_FOLDER)`). The path `data/expense_claims.csv` is relative to the
project root, which is also where `Path(__file__).parent` of `server.py` resolves to
(`finnacle_mcp_server/` is one level down).

I plan to build the path as:
```python
Path(__file__).parent.parent / "data" / "expense_claims.csv"
```
(`__file__` is `finnacle_mcp_server/server.py`, so `parent.parent` is the project root.)

A)Path(__file__).parent.parent / "data" / "expense_claims.csv"` (recommended).
B) Use a path relative to the working directory: `Path("data/expense_claims.csv")`.
C) Other (please describe).

[Answer]:A

---

## Q3 — How should the CSV be read?

Python has several ways to read CSV files. The choice affects error handling and type conversion.

A) Use `csv.DictReader` (recommended).** Each row becomes a dict with column names as keys. Simple and matches the return format. `amount` needs manual conversion to float.
B) Use `pandas.read_csv`. Powerful but adds a heavy dependency for a simple read.
C) Read manually with `open()` and `str.split(',')`. Fragile if any field contains a comma.
D) Other (please describe).

[Answer]:A

---

## Q4 — What if the CSV file is missing or unreadable?

The tool might be called before `data/expense_claims.csv` exists, or the file could be corrupted.

A) Raise an error that says the file is missing (recommended).** The desk can't function without claims data, so fail loudly.
B) Return an empty list `[]`. Silently degrades; the user thinks they have no claims.
C) Log a warning and return `[]`. Better than silent failure, but still misleading.
D) Other (please describe).

[Answer]:A

---

## Q5 — Should `decided_by` be included in the returned claims?

The CSV has 9 columns. The test checks for 8 specific fields (`claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`). The 9th field is `decided_by` (who approved or rejected the claim, or empty if pending).

A) Include `decided_by` (recommended).** It's useful data and the test only checks the 8 required fields are *present*, not that *only* those 8 exist.
B) Exclude `decided_by`. Return only the 8 fields the test explicitly checks.
C) Other (please describe).

[Answer]:A

---

## Q6 — How should the "no asker" error be raised?

When `asker_id` is `None`, the tool must fail with an error message containing "asker".

A) `raise ValueError("No asker ID provided in request metadata")` (recommended).Clear message, appropriate exception type for missing required data.
B) `raise RuntimeError("Missing asker")`. Works but RuntimeError is less specific.
C) `raise PermissionError("Asker required")`. Semantic but heavier than needed.
D) Other (please describe).

[Answer]:A

---

## Q7 — Should the CSV be cached between calls, or read fresh each time?

The tool will be called many times. Reading the CSV on every call is slower but always current.

A) Read fresh each time (recommended).Simple, always current. Performance is fine for 6 rows and a local file. Caching adds complexity for minimal gain in a training module.
B) Cache the CSV in a module-level variable on first read. Faster but stale if the file changes.
C) Use a time-based cache (e.g., reload every 60 seconds). Complexity not justified here.
D) Other (please describe).

[Answer]:A
---

## Assumptions I am already making (flag any that are wrong)

1. **The tool's return type is a JSON string**, as `search_handbook` does — `json.dumps(list)`.

2. **All fields are returned as-is from the CSV** except `amount`, which is converted to float.

3. **The `ctx: Context` parameter** is listed last in the function signature, following the pattern of `search_handbook`.

4. **Logging goes to `logger` (stderr), never `print`** — the server talks over stdout.

5. **The tool's docstring is written for the AI model**, explaining what it returns, field formats, and that it takes no input.
