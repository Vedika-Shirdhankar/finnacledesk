"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase, single spaces. So 'Cafe  Aroma ' becomes 'CAFE AROMA'."""
    return " ".join(vendor.upper().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build the duplicate-detection set
    earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Step 3: Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 4: Run the three checks
    checks = []
    
    # FIN-001: Meal limit
    grade = claim["grade"]
    if grade and grade in rules["meal_limit"]:
        limit = rules["meal_limit"][grade]
        passed = claim["amount"] <= limit
        checked = f"₹{claim['amount']:,.0f} against limit ₹{limit:,.0f} for grade {grade}"
    else:
        # No limit known for this grade
        limit = None
        passed = False
        checked = f"grade {grade or '(unknown)'}: no meal limit found"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked,
        "passed": passed,
    })
    
    # FIN-003: Deadline
    age = (today - expense_date).days
    max_age = rules["max_age_days"]
    passed_deadline = age <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "30-day deadline",
        "checked": f"{age} days old, deadline {max_age} days",
        "passed": passed_deadline,
    })
    
    # FIN-008: Duplicate
    normalized = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized, claim["expense_date"]) in earlier_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"{claim['vendor']} on {claim['expense_date']}",
        "passed": not is_duplicate,
    })
    
    # Step 5: Determine the decision
    if all(c["passed"] for c in checks):
        decision, decided_by = "approved", "AUTO-001"
    elif is_duplicate:  # FIN-008 failed
        decision, decided_by = "refused", "FIN-008"
    elif not passed_deadline:  # FIN-003 failed
        decision, decided_by = "refused", "FIN-003"
    else:  # FIN-001 failed or grade unknown
        decision, decided_by = "manager_review", ""
    
    # Step 6: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks,
    }
