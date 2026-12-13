# Code generation plan — Module 4: deciding claims in code

Each step has a checkbox. I tick it in the same message as I write the code for that step.

---

## Step 1 — Helper function to normalize vendor names

- [x] Add `normalize_vendor(vendor: str) -> str` inside `decide_claim()` (or at module level).
- [x] Implementation: `return " ".join(vendor.upper().split())`.

**Why at module level?** Makes it reusable if we add more claim functions later. But keeping it 
inside `decide_claim()` is fine too — the tests don't care.

---

## Step 2 — Build the duplicate-detection set

- [x] At the start of `decide_claim()`, create:
  ```python
  earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
  ```

**Why a set comprehension?** One pass through `earlier_claims`, O(n) to build, O(1) per lookup. 
Efficient and clear.

---

## Step 3 — Parse the expense date

- [x] Convert the expense date string to a date object:
  ```python
  expense_date = date.fromisoformat(claim["expense_date"])
  ```

**Why `fromisoformat`?** It's built for "YYYY-MM-DD" strings. Clean, standard, no manual parsing.

---

## Step 4 — Run the three checks

- [x] **FIN-001 (Meal limit):** Check grade, limit, build check dict.
- [x] **FIN-003 (Deadline):** Calculate age, check against max_age, build check dict.
- [x] **FIN-008 (Duplicate):** Normalize vendor, check against earlier_set, build check dict.
- [x] Store all three checks in a list: `checks = [check1, check2, check3]`.

**Why all three always run?** Transparency. Even if FIN-001 fails, we still check the deadline and 
duplicates. The `checks` list shows everything we looked at.

---

## Step 5 — Determine the decision

- [ ] Logic:
  ```python
  if all(c["passed"] for c in checks):
      decision, decided_by = "approved", "AUTO-001"
  elif not checks[2]["passed"]:  # FIN-008 (duplicate)
      decision, decided_by = "refused", "FIN-008"
  elif not checks[1]["passed"]:  # FIN-003 (deadline)
      decision, decided_by = "refused", "FIN-003"
  else:  # FIN-001 failed or grade unknown
      decision, decided_by = "manager_review", ""
  ```

**Why this order?** The test `test_a_duplicate_wins_over_the_deadline` says that when both 
FIN-003 and FIN-008 fail, FIN-008 is the `decided_by`. Checking FIN-008 first after "all pass" 
ensures that.

---

## Step 6 — Return the result

- [ ] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

**Why this exact structure?** The tests and `claim_decision.py` expect these keys. Matching the 
contract exactly keeps the system working.

---

## Step 7 — Run tests and verify

- [ ] Run `uv run pytest tests/test_module4.py` and quote the summary line.
- [ ] Run `uv run pytest` (all modules) and quote the summary line.
- [ ] Run the receipt + file flow: 
  ```
  uv run ask.py --receipt receipts/RC-14.png --as E012
  uv run ask.py "Yes, file it" --as E012
  ```
  Confirm output says "Approved automatically (AUTO-001)".
- [ ] Run `uv run check.py` and quote every output line.
