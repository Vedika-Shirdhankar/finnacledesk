# Module 5: Code Generation Plan

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` 
- [x] Add `import re`

## Step 2: Implement sign() function
- [x] Create the HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Get the digest and convert to lowercase hex using `.hexdigest()`
- [x] Return the 64-character hex string

## Step 3: Implement make_token() function
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token() function
- [x] Split the token on dots; expect exactly 4 parts
- [x] Validate the form:
  - [x] claim_id matches pattern `^EXP-\d+$` using re.match()
  - [x] decision is "approve" or "reject"
  - [x] expires_at is all digits
  - [x] signature is exactly 64 characters and all hex (0-9a-f)
- [x] If form is invalid, return `("invalid", "", "")`
- [x] Reconstruct the payload from the first three parts
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if `now >= int(expires_at)`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision() function
- [x] Execute UPDATE with: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)`
- [x] Get the cursor's `rowcount`
- [x] Return `True` if rowcount == 1, `False` otherwise

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` to confirm no regression in earlier tests
- [x] Run `uv run check.py` to verify code quality
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<link>"` to test decision recording
