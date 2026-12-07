# Execution Plan - Module 5

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()`: Use Python's `hmac` module with `hashlib.sha256` to create the signature, then convert to hex
- `make_token()`: Join the three parts with dots, sign them, and append the signature
- `check_token()`: Strip whitespace, validate format with a regex, split the token, verify each part's format, check the signature with `hmac.compare_digest()`, and check expiry
- `record_decision()`: Execute one UPDATE statement with WHERE clause including `status = 'manager_review'`, check the row count, and return True or False

No other application files will be changed.

## Tests to run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify all eight locked tests pass:
- `test_the_signature_is_hmac_sha256_in_hex`
- `test_a_good_link_works`
- `test_a_changed_letter_is_refused`
- `test_a_link_signed_with_another_key_is_refused`
- `test_a_badly_formed_token_is_refused`
- `test_an_expired_link_is_refused`
- `test_the_first_click_records_the_decision`
- `test_a_second_click_changes_nothing`
- `test_a_claim_that_is_not_waiting_is_never_changed`

### All tests
Run `uv run pytest` to verify earlier modules' tests still pass.

### Integration tests
1. Run `uv run approvals.py list` to verify it shows waiting claims with Approve and Reject links
2. Run `uv run approvals.py decide "<approve link>"` to verify it records the decision
3. Run the same command again to verify "Decision already recorded" message

### Code quality
Run `uv run check.py` to verify all quality checks pass.

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- We will not add web routes or modify the FastAPI application
- We will not change how the secret key is generated or stored
- We will not add logging to the four functions (the key must never appear in logs)
- We will not modify the token format or add new fields
- We will not add database migrations or change the schema
- We will not create new test files (the locked tests are sufficient for this module)
