# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Fill in the four functions that are currently raising `NotImplementedError`:

1. **`sign(payload, key)`** - Compute HMAC-SHA256 signature and return as 64 hex characters
2. **`make_token(claim_id, decision, expires_at, key)`** - Build the token string with signature
3. **`check_token(token, key, now)`** - Validate form, signature, and expiry; return outcome tuple
4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE and return whether first click

Each function is independent and can be implemented in order. The imports needed (`hmac`, `hashlib`, `re`) will be added at the top of the file.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - The locked tests for this module, covering:
   - Signature generation (HMAC-SHA256 hex output)
   - Token creation and validation with good inputs
   - Detection of changed characters, wrong keys, bad forms
   - Expiry detection
   - First-click-wins logic with database

2. **`uv run pytest`** - All tests including earlier modules, to ensure no regression

3. **`uv run approvals.py list`** - Show waiting claims with their Approve and Reject links

4. **`uv run approvals.py decide "<link>"`** - Test decision recording from the terminal

5. **`uv run check.py`** - Project-wide checks (style, imports, etc.)

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- We will not add web routes or modify the FastAPI application
- We will not change the token format or signature algorithm (HMAC-SHA256 is specified)
- We will not add transaction management to `record_decision()` (the caller manages transactions)
- We will not add logging or error messages beyond what the return values convey
- We will not create `data/approval.key` manually (approvals.py creates it on first use)
