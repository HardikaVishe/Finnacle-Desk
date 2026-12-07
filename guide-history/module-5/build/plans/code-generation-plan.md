# Code Generation Plan - Module 5

## Implementation steps

### Step 1: Import required modules at the top of links.py
- [x] Add `import hmac` for HMAC signature creation
- [x] Add `import hashlib` for SHA256 hashing
- [x] Add `import re` for token format validation

### Step 2: Implement sign() function
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest (automatically lowercase, 64 characters)

### Step 3: Implement make_token() function
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the joined string and key
- [x] Return the payload with the signature appended: `f"{payload}.{signature}"`

### Step 4: Implement check_token() function
- [x] Strip whitespace from token
- [x] Check for empty or None token, return `("invalid", "", "")`
- [x] Define regex pattern for validation: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] Use `re.match()` to validate the token format
- [x] If format is invalid, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from regex groups
- [x] Convert expiry_str to integer
- [x] Check if `now >= expiry`: if yes, return `("expired", claim_id, decision)`
- [x] Reconstruct the payload (first three parts) and calculate expected signature using `sign()`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 5: Implement record_decision() function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to the UPDATE
- [x] Get the row count using `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` if rowcount is 0 (not first)

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all tests pass
- [x] Run `uv run pytest` to verify all earlier tests still pass
- [x] Run `uv run check.py` to verify code quality

### Step 7: Integration testing
- [x] Run `uv run approvals.py list` to check for waiting claims
- [x] If no claims are waiting, file RC-10 as E013
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"
