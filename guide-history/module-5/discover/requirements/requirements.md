# Requirements - Module 5: Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` that allow the manager to approve or reject expense claims through secure, time-limited links. The system prevents link forgery through cryptographic signatures and prevents race conditions by ensuring only the first decision is recorded.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates a signature of the payload string using HMAC-SHA256 with the secret key. The signature is returned as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format, that different inputs produce different signatures, and that the same input with different keys produces different signatures.

### FR2: Token assembly
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** `test_a_good_link_works()` verifies the token has the correct format with four dot-separated parts and that it passes validation.

### FR3: Token validation
`check_token(token, key, now)` validates a token and returns a tuple `(outcome, claim_id, decision)`. The outcome is "ok" if the token is valid and not expired, "expired" if the token is valid but past its expiry time, or "invalid" if the token has the wrong format, a mismatched signature, or invalid fields. For invalid tokens, claim_id and decision are empty strings.

**Token format rules:**
- Claim ID must match the pattern `EXP-` followed by digits (e.g., "EXP-0035")
- Decision must be exactly "approve" or "reject"
- Expiry must be digits only (1 to 12 characters)
- Signature must be exactly 64 hexadecimal characters
- The token must have exactly four dot-separated parts
- Leading and trailing whitespace is stripped before validation

**Expiry check:** A token is expired when `now >= expires_at` (the boundary moment counts as expired).

**How tested:** 
- `test_a_changed_letter_is_refused()` verifies that any modification to the token makes it invalid
- `test_a_link_signed_with_another_key_is_refused()` verifies signature validation
- `test_a_badly_formed_token_is_refused()` verifies format validation
- `test_an_expired_link_is_refused()` verifies expiry checking, including the boundary case

### FR4: First click wins
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still in `manager_review` status. It returns `True` if this was the first decision (the update succeeded), or `False` if a decision was already recorded (the update matched zero rows). The function uses a single UPDATE statement with a WHERE clause that includes `status = 'manager_review'`, ensuring atomicity even if two clicks arrive simultaneously.

**How tested:**
- `test_the_first_click_records_the_decision()` verifies the first click updates the status and sets decided_by to "manager"
- `test_a_second_click_changes_nothing()` verifies a second click returns False and leaves the database unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies that claims not in manager_review status are never updated

## Guardrails

### G1: Signatures prevent forgery
Any change to a token's claim ID, decision, or expiry breaks the signature, making the token invalid. This prevents an attacker from creating valid links without knowing the secret key.

**How enforced:** `check_token()` recalculates the signature from the token's first three parts and compares it to the provided signature using `hmac.compare_digest()`, which is timing-attack resistant. The comparison returns False if even one character differs.

### G2: Timing attacks cannot reveal signature information
Comparing signatures with `==` would allow an attacker to learn how many characters match by measuring comparison time. Using `hmac.compare_digest()` ensures constant-time comparison.

**How enforced:** All signature comparisons in `check_token()` use `hmac.compare_digest()`, never `==`.

### G3: Race conditions cannot create duplicate decisions
If two people click links for the same claim at the same moment, only one decision is recorded. Reading the status first and then writing would allow both clicks to pass the read; instead, one guarded UPDATE handles both check and update atomically.

**How enforced:** `record_decision()` uses a single UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The database's transaction isolation ensures only one UPDATE succeeds; the other finds zero matching rows.

### G4: Decisions are recorded within transactions only
`record_decision()` doesn't commit, leaving transaction control to the caller. This allows `approvals.py` to update both the `claims` table and the `approval_requests` table in a single transaction, ensuring they stay consistent even if the program crashes between updates.

**How enforced:** `record_decision()` has no `conn.commit()` call. The docstring states this explicitly, and the caller (`approvals.decide()`) manages the transaction.

### G5: The secret key never appears in logs or output
The key is used only for signature operations and is never printed, logged, or returned from any function.

**How enforced:** None of the four functions in `links.py` print, log, or return the key. The key is passed as a parameter and used only for `hmac.new()`.
