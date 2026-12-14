# Module 5: Requirements

## Goal
Enable the manager to approve or reject claims that need manual review through secure, signed links that can't be forged and where only the first decision is recorded.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
The `sign()` function computes an HMAC-SHA256 signature of a payload string using a secret key. The signature is returned as 64 lowercase hexadecimal characters. This creates unforgeable tokens: changing any character in the payload produces a completely different signature.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected 64-character hex string from the test. Verify that signing different payloads or using different keys produces different signatures.

### FR2: Token creation
The `make_token()` function builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is computed over the first three parts joined by dots. The token uniquely identifies a claim, decision type, expiry time, and proves it came from the desk.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token starts with "EXP-0035.approve." and has exactly three dots. Verify `check_token()` returns "ok" for this token.

### FR3: Token validation
The `check_token()` function validates a token and returns `(outcome, claim_id, decision)`. It checks:
- **Form**: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is digits, signature is 64 hex characters
- **Signature**: the signature matches what `sign()` would produce for those three parts
- **Expiry**: the current time is before the expiry timestamp

Outcome is "invalid" (bad form or signature), "expired" (time >= expiry), or "ok". For invalid tokens, claim_id and decision return as empty strings. Signatures are compared with `hmac.compare_digest()` to prevent timing attacks that could reveal partial signature matches.

**Test:** Verify a valid token returns "ok". Change one character in the token (in signature, decision, claim_id, or expiry) and verify it returns "invalid". Create a token with expiry before NOW and verify it returns "expired". Create a token with another key and verify it returns "invalid".

### FR4: Atomic first-click-wins decision recording
The `record_decision()` function records the manager's decision only if the claim is still waiting for review. It uses a single UPDATE statement with WHERE clause `claim_id = ? AND status = 'manager_review'`. The function returns True if the UPDATE changed exactly 1 row (first click), or False if it changed 0 rows (already decided). This guarantees that even if two clicks arrive simultaneously, only one will succeed.

The function sets `status` to the new_status ("approved" or "rejected") and `decided_by` to "manager". It does not commit; the caller manages the transaction.

**Test:** Create a database with a claim in status "manager_review". Call `record_decision()` and verify it returns True and the claim's status changes to the new status with decided_by="manager". Call it again with a different status and verify it returns False and the status doesn't change. Test with a claim not in "manager_review" status and verify it returns False.

## Guardrails

### G1: Signature comparison must be timing-safe
**What must never happen:** Using `==` to compare signatures, which would allow an attacker to measure how long the comparison takes and deduce correct signature characters one by one.

**How code enforces it:** The `check_token()` function uses `hmac.compare_digest()`, which compares every byte regardless of mismatches, so timing is constant.

**Test:** Code review confirms `hmac.compare_digest()` is used, never `==`.

### G2: Race conditions must not allow double decisions
**What must never happen:** Two simultaneous clicks both recording decisions, causing the claim to be approved-then-rejected or vice versa.

**How code enforces it:** The UPDATE statement's WHERE clause includes `status = 'manager_review'`. After the first UPDATE succeeds, status is no longer "manager_review", so the second UPDATE's WHERE clause matches zero rows.

**Test:** Call `record_decision()` twice in sequence. The second call returns False and the status remains what the first call set it to.

### G3: The secret key must never leak
**What must never happen:** The signing key appearing in logs, printed output, or committed to version control.

**How code enforces it:** The key is passed as a parameter to functions and never printed or logged. The key file `data/approval.key` is already in `.gitignore`.

**Test:** Visual inspection of code confirms no print or log statements with the key. The finish checklist confirms the key file is not staged and no key patterns appear in staged files.
