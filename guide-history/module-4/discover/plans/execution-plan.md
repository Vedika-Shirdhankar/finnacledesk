# Execution plan — Module 4: deciding claims in code

## Files that change

| File | What changes |
|---|---|
| `claim_rules.py` | Replace the `raise NotImplementedError` body of `decide_claim()` |

No other file is touched. `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, 
`claims_store.py`, `handler.py`, `tests/test_module4.py`, and all given files stay as they are.

---

## Work, in one unit

### Unit 1 — `decide_claim()` in `claim_rules.py`

**Step 1:** Helper to normalize vendor names:
```python
def normalize_vendor(vendor: str) -> str:
    return " ".join(vendor.upper().split())
```

**Step 2:** Build the duplicate-detection set once:
```python
earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
```

**Step 3:** Parse the expense date:
```python
expense_date = date.fromisoformat(claim["expense_date"])
```

**Step 4:** Run the three checks:

- **FIN-001:** Check if `claim["grade"]` exists in `rules["meal_limit"]`. If yes, check if 
  `claim["amount"] <= rules["meal_limit"][claim["grade"]]`. Record the check with `checked` 
  showing amount vs limit.

- **FIN-003:** Calculate `age = (today - expense_date).days`. Check if `age <= rules["max_age_days"]`.
  Record the check with `checked` showing age vs deadline.

- **FIN-008:** Normalize the claim's vendor, check if `(normalized_vendor, claim["expense_date"])` 
  is in `earlier_set`. Record the check with `checked` showing vendor and date.

**Step 5:** Determine the decision:
- If all three checks pass → `("approved", "AUTO-001")`
- If FIN-003 fails → `("refused", "FIN-003")`
- If FIN-008 fails → `("refused", "FIN-008")`
- Otherwise (FIN-001 fails or no limit for grade) → `("manager_review", "")`

**Step 6:** Return the dict with `decision`, `decided_by`, and `checks`.

**Why this structure:**

- **Normalize vendors once:** The helper function keeps the normalization logic in one place and 
  makes the duplicate check clean.

- **Build the set once:** Converting `earlier_claims` to a set at the start makes each duplicate 
  check O(1), no matter how many earlier claims there are. This scales well.

- **Parse dates as dates:** Using `date.fromisoformat()` and subtracting dates gives us day counts 
  directly, avoiding error-prone text parsing.

- **Check all three rules:** Even if one fails, we run all three and record them in `checks`. This 
  gives complete transparency: a reviewer sees every check that was run.

- **Refusal vs manager review:** Duplicates and late claims are clear violations → refused. 
  Over-limit or unknown-grade needs human judgment → manager review. This distinction keeps the 
  system conservative: when in doubt, ask a person.

---

## Tests

Run `uv run pytest tests/test_module4.py` after the function is complete.

---

## What this plan does not do

- No validation of the input format (assume `claim` has all required fields).
- No logging, no metrics, no audit trail (that's in `claim_decision.py` and `claims_store.py`).
- No special handling for edge cases beyond what the tests require (e.g., negative amounts, 
  future dates) — the tests define the contract.
