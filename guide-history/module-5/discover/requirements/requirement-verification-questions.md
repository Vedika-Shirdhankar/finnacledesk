# Module 5: Requirements Verification Questions

## Question 1: Token validation order
When checking a token, what order should the checks happen in?

A. Check form first, then expiry, then signature (recommended)
B. Check signature first (most secure operation), then form, then expiry
C. Check expiry first (fastest), then signature, then form
D. Check all aspects simultaneously
E. Other (please describe)

**Recommendation:** A. Check form first, then expiry, then signature. This follows the principle of failing fast on cheap checks before doing expensive cryptographic operations on malformed input.

[Answer]:A

---

## Question 2: What counts as "invalid form"?
Which of these should make a token invalid?

A. Claim ID doesn't match pattern EXP-\d+ only (recommended)
B. Claim ID doesn't match pattern, OR decision is not "approve" or "reject", OR expiry is not digits, OR signature is not exactly 64 hex characters (recommended)
C. Same as B, but also validate that expiry is a reasonable future date
D. Only check that the signature is 64 hex characters; let the signature check catch everything else
E. Other (please describe)

**Recommendation:** B. The docstring specifies all these checks: claim ID pattern, decision value, expiry format, and signature format. We should validate the form completely before attempting cryptographic verification.

[Answer]:B

---

## Question 3: Timing of "expired" check
When should we determine if a token is expired?

A. During signature validation (before comparing)
B. After confirming the signature is valid (recommended)
C. Before any other checks
D. Other (please describe)

**Recommendation:** B. The docstring says to return "expired" for a token that has the wrong form OR a bad signature as "invalid", and only return "expired" if the form and signature are both correct. This protects against timing attacks on expired tokens.

[Answer]:B

---

## Question 4: record_decision return value
What should record_decision() return when the claim_id doesn't exist in the database?

A. Return False (the update changed 0 rows, so this click wasn't first) (recommended)
B. Return True (no row was there, so this is the first time anyone tried)
C. Raise an exception
D. Other (please describe)

**Recommendation:** A. The WHERE clause includes both claim_id and status checks. If claim_id doesn't exist, the UPDATE touches 0 rows, so rowcount is 0, meaning False. The docstring says "Return True if this click was first" and that happens only when rowcount is 1.

[Answer]:A
---

## Assumptions

1. The `hmac` module's `new()` function and `hashlib.sha256` are the standard way to compute HMAC-SHA256 in Python.

2. The signature should be computed over the UTF-8 bytes of the payload string.

3. The token parts are always joined with literal dots (`.`), and we'll split on dots to parse tokens.

4. The decided_by value should always be set to the literal string "manager" when recording a decision.

5. We'll use a regular expression to validate claim IDs match the pattern EXP-\d+ (EXP- followed by one or more digits).

6. The WHERE clause in record_decision will be: `WHERE claim_id = ? AND status = 'manager_review'` exactly as specified in the rules.
