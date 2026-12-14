# Requirement verification questions — Module 4

Fill in the `[Answer]:` line under each question.

---

## Q1 — Rule order: does FIN-008 (duplicate) check before or after FIN-003 (deadline)?

The docstring says "in this order" listing FIN-001, FIN-003, FIN-008. But `test_a_duplicate_wins_over_the_deadline` checks that a claim that is both duplicate AND late is refused with decided_by "FIN-008", not "FIN-003".

This means:
- All three checks must run (to populate the `checks` list)
- But the first FAILED check determines `decided_by`

So the order is: check FIN-001, check FIN-003, check FIN-008. If FIN-008 fails (duplicate), that takes precedence as the refusal reason even if FIN-003 also failed.

A) Run checks in order FIN-001, FIN-003, FIN-008. The first failed check sets decided_by (recommended).
B) Run checks in reverse order so FIN-008 failure wins.
C) Other (please describe).

[Answer]:A

---

## Q2 — Normalizing vendors: what exactly does "ignoring capitals and extra spaces" mean?

The test `test_a_duplicate_is_refused_by_fin_008` has:
- Earlier claim: `"CAFE AROMA"`
- New claim: `"Cafe  Aroma "` (double space, trailing space)
- Result: refused as duplicate

My plan: normalize with `.upper().split()` then rejoin with single spaces. So:
- `"CAFE AROMA"` → `"CAFE AROMA"`
- `"Cafe  Aroma "` → `"CAFE AROMA"`
- Match!

A) " ".join(vendor.upper().split())` (recommended). Removes leading/trailing/multiple spaces, uppercases.
B) `vendor.upper().strip()` only. Doesn't handle double spaces inside.
C) Other (please describe).

[Answer]:A

---

## Q3 — Date comparison: how to convert `expense_date` string to `date`?

`claim["expense_date"]` is a string "YYYY-MM-DD". The docstring says "Compare dates as dates (datetime.date), never as text."

A)`date.fromisoformat(claim["expense_date"])` (recommended).Parses ISO format "2026-12-07" → `date(2026, 12, 7)`.
B) Parse manually with `int()` and date constructor.
C) Other (please describe).

[Answer]:A
---

## Q4 — Age calculation: how is "30 days old" defined?

`test_thirty_days_old_passes`: expense_date `"2026-11-09"`, today `2026-12-09` → passes.
`test_thirty_one_days_old_is_refused_by_fin_003`: expense_date `"2026-11-08"`, today `2026-12-09` → refused.

Nov 9 to Dec 9 is exactly 30 days. Nov 8 to Dec 9 is 31 days.

So the rule is: `(today - expense_date).days <= max_age_days`.

A)`(today - expense_date).days <= rules["max_age_days"]` (recommended).
B) `(today - expense_date).days < rules["max_age_days"]` (would fail the 30-day test).
C) Other (please describe).

[Answer]:A

---

## Q5 — Manager review: when does a claim go to manager_review vs refused?

Refused cases (from tests):
- Duplicate (FIN-008)
- Past deadline (FIN-003)

Manager review cases (from tests):
- Over the meal limit (not refused, goes to manager)
- Grade has no limit in the rules dict (not refused, goes to manager)

The pattern: **refusals are clear violations** (duplicate, too late). **Manager review is "needs human judgment"** (over limit, unknown grade).

A) Refused: FIN-008 or FIN-003 failure. Manager review: FIN-001 failure or no known limit (recommended).
B) All failures are refused.
C) Other (please describe).

[Answer]:A

---

## Q6 — The `checks` list: what goes in the "checked" field?

`test_each_check_says_what_was_compared` checks that every check has a truthy `checked` string.

For FIN-001: compare amount against limit → `checked = "₹2,600 against limit ₹2,500 for grade 3"`
For FIN-003: compare age against max_age_days → `checked = "31 days old, deadline 30 days"`
For FIN-008: compare (vendor, date) against earlier set → `checked = "Cafe Aroma on 2026-12-07"`

A)Human-readable comparison with numbers/dates/vendors (recommended). Shows what was actually checked.
B) Just the rule name.
C) Other (please describe).

[Answer]:A

---

## Q7 — Approved: what exactly must be true?

`test_a_claim_that_passes_all_three_rules_is_approved`: all checks pass → `decision = "approved"`, `decided_by = "AUTO-001"`.

But the docstring says `"approved"` only if all three rules pass. Any unclear case → `"manager_review"`.

A) All three checks pass → "approved" / "AUTO-001". Any check fails or unknown grade → "refused" or "manager_review" (recommended).
B) Any passing case is approved.
C) Other (please describe).

[Answer]:A

---

## Assumptions I am already making (flag any that are wrong)

1. **The three checks always run**, even if one fails, so the `checks` list always has 3 items.

2. **Return dict has keys: `decision`, `decided_by`, `checks`**. Each check has `rule_id`, `name`, `checked`, `passed`.

3. **Build the earlier_claims set once at the start**: `{(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

4. **Check FIN-001 first, then FIN-003, then FIN-008**. Track which checks pass/fail. The first failed check determines the refusal reason.

5. **If all pass → "approved" / "AUTO-001". If FIN-008 or FIN-003 fail → "refused" / that rule ID. If FIN-001 fails or grade unknown → "manager_review" / "".**

6. **Vendor normalization is case-insensitive and space-insensitive**: `" ".join(vendor.upper().split())`.

7. **Date strings are parsed with `date.fromisoformat()`**, compared as `date` objects.

8. **Age is `(today - expense_date).days`**, checked with `<= max_age_days`.

