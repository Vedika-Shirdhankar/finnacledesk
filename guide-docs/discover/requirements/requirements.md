# Requirements — Module 4: deciding claims in code

## Goal

The desk decides whether to approve, refuse, or send a claim to a manager. This decision must be made in deterministic code, not by AI, because a model can be fooled (one receipt has text saying "pre-approved" and "pay now"). Code that checks facts can't be talked into anything, which is what makes it safe to trust with money.

---

## Functional requirements

### FR-1 Pure function: no side effects

`decide_claim(claim, rules, earlier_claims, today)` is a pure function:
- No AI calls, no 
file reads, no database queries, no system clock
- All inputs arrive as arguments
- Returns a dict with `decision`, `decided_by`, and `checks`
- Same inputs always produce the same output

**How it is tested:** All tests call `decide_claim()` directly with explicit arguments. No mocks, no setup, no teardown.

**Why this matters:** Pure functions are easy to test and reason about. When money is involved, we need to know exactly what the code will do in every situation. No hidden dependencies = no surprises.

---

### FR-2 Three rules, in order: FIN-001, FIN-003, FIN-008

The function runs three checks, in this order:

**FIN-001 — Meal limit by grade:**
- Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`
- At or under the limit → passes
- Over the limit OR no limit for the grade → fails

**FIN-003 — 30-day deadline:**
- Parse `claim["expense_date"]` to a `date` object with `date.fromisoformat()`
- Calculate age: `(today - expense_date).days`
- Age ≤ `rules["max_age_days"]` → passes
- Age > `rules["max_age_days"]` → fails

**FIN-008 — Duplicate check:**
- Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start
- Normalize vendor: `" ".join(vendor.upper().split())` (removes extra spaces, uppercases)
- Check if `(normalized_vendor, claim["expense_date"])` is in the set
- Not in set → passes
- In set → fails (duplicate)

All three checks always run (even if one fails), so the `checks` list always has 3 items.

**How it is tested:**
- `test_exactly_at_the_meal_limit_passes`: ₹2,500 for grade 3 → passes
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: ₹2,501 for grade 3 → manager review
- `test_thirty_days_old_passes`: 30 days → passes
- `test_thirty_one_days_old_is_refused_by_fin_003`: 31 days → refused (FIN-003)
- `test_a_duplicate_is_refused_by_fin_008`: "Cafe  Aroma " matches "CAFE AROMA" → refused (FIN-008)

---

### FR-3 Decision logic: approved, refused, or manager review

After running all three checks:

**Approved ("approved" / "AUTO-001"):**
- All three checks pass

**Refused ("refused" / rule ID):**
- FIN-008 fails (duplicate) → decided_by "FIN-008"
- FIN-003 fails (too late) → decided_by "FIN-003"
- If both fail, the first failed check (FIN-003) determines decided_by... **BUT** the test `test_a_duplicate_wins_over_the_deadline` says FIN-008 wins. This means: check the failures in order, the first one sets decided_by.

**Manager review ("manager_review" / ""):**
- FIN-001 fails (over limit)
- Grade has no limit in `rules["meal_limit"]` (unknown grade)
- Anything not clearly fine goes here, never to approval

**How it is tested:**
- `test_a_claim_that_passes_all_three_rules_is_approved`: all pass → "approved" / "AUTO-001"
- `test_thirty_one_days_old_is_refused_by_fin_003`: late → "refused" / "FIN-003"
- `test_a_duplicate_is_refused_by_fin_008`: duplicate → "refused" / "FIN-008"
- `test_a_duplicate_wins_over_the_deadline`: both duplicate AND late → "refused" / "FIN-008" (FIN-008 checked last, fails, wins)
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: over limit → "manager_review" / ""
- `test_no_known_limit_for_the_grade_goes_to_the_manager`: unknown grade → "manager_review" / ""

---

### FR-4 Each check records what was compared

The `checks` list has 3 dicts, each with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable rule name (e.g., "Meal limit", "30-day deadline", "Duplicate check")
- `checked`: what was actually compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: True or False

The `checked` field shows the actual values, so a reviewer can see exactly what was checked.

**How it is tested:** `test_each_check_says_what_was_compared` checks that every check has a truthy `checked` string and a boolean `passed`.

---

## Guardrails — what must never happen

| What must never happen | How the code enforces it |
|---|---|
| AI decides whether to approve a claim | Decision is made in pure Python using deterministic rules |
| A claim over the limit is auto-approved | FIN-001 check fails → manager review, never approval |
| An unknown grade is auto-approved | No limit for grade → manager review, never approval |
| Duplicate claims slip through | FIN-008 builds a set of earlier claims, O(1) lookup |
| Vendor name variations bypass duplicate check | Normalize with `.upper().split()` before comparing |

---

## Scope

Only `claim_rules.py` changes: the body of `decide_claim()`. No other file is modified.
