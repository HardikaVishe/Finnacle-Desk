# Requirements Verification Questions - Module 5

## Question 1: Token structure validation
When `check_token()` receives a token, what level of validation should it perform on the claim ID format?

A. Accept any claim ID format as long as the signature is valid  
B. Check that the claim ID matches the pattern `EXP-` followed by digits (e.g., EXP-0035) (**Recommended**)  
C. Check both the EXP- pattern and also verify the claim exists in the database  
D. Only validate that it's a non-empty string  
E. Other (please describe)

**Why B:** The test file shows claim IDs like "EXP-0035", and the docstring says "claim IDs look like EXP-0035". This tells us to validate the format, but `check_token()` shouldn't touch the database—that's `approvals.py`'s job.

[Answer]:B

---

## Question 2: Expiry timestamp boundary
When a token's expiry timestamp equals the current time (`now == expires_at`), should the token be considered expired or still valid?

A. Still valid (expired only when `now > expires_at`)  
B. Expired (expired when `now >= expires_at`) (**Recommended**)  
C. Other (please describe)

**Why B:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` (clearly expired) and `NOW` (equals expiry), and expects both to return "expired". This matches common security practice: once the expiry moment arrives, the token is done.

[Answer]:B

---

## Question 3: Decision value validation
Should `check_token()` validate that the decision field is exactly "approve" or "reject"?

A. Yes, reject tokens with any other decision value (**Recommended**)  
B. No, accept any decision value as long as the signature is valid  
C. Other (please describe)

**Why A:** The docstring says "the decision is approve or reject", and the token pattern in `approvals.py` has only two links, Approve and Reject. Any other value means the token was forged or corrupted.

[Answer]:A

---

## Question 4: Handling whitespace in tokens
Should `check_token()` strip whitespace from the token before processing?

A. Yes, strip leading and trailing whitespace (**Recommended**)  
B. No, treat any whitespace as making the token invalid  
C. Other (please describe)

**Why A:** `approvals.py`'s `check_token()` wrapper and `token_from_link()` both call `.strip()` before passing the token to `links.check_token()`. We should do the same to handle tokens copied from emails or web pages.

[Answer]:A

---

## Question 5: Empty or None token handling
When `check_token()` receives an empty string or None, what should it return?

A. `("invalid", "", "")`  (**Recommended**)  
B. Raise a ValueError  
C. Other (please describe)

**Why A:** The test `test_a_badly_formed_token_is_refused()` expects `check_token("", KEY, NOW)` to return `("invalid", "", "")`. Invalid tokens return this triple, not exceptions.

[Answer]:A

---

## Question 6: Expiry digits validation
The token format specifies that expiry is "digits" (up to 12 of them, based on the regex pattern). Should we reject tokens where the expiry contains non-digit characters?

A. Yes, reject if expiry contains anything other than digits (**Recommended**)  
B. Try to parse it anyway and reject only if parsing fails  
C. Other (please describe)

**Why A:** The docstring says "the expiry is digits", and the TOKEN_PATTERN regex in `approvals.py` is `\d{1,12}`, which means 1 to 12 digits only. Anything else is malformed.

[Answer]:A

---

## Assumptions

1. The secret key passed to `sign()`, `make_token()`, and `check_token()` is always 32 bytes (the tests use `b"k" * 32`, and `approvals.py` creates 32 random bytes).

2. The timestamp values (`expires_at`, `now`) are Unix timestamps in seconds (integers), not milliseconds or datetime objects.

3. All string inputs (claim_id, decision, token) are UTF-8 encoded when we need bytes for HMAC.

4. The claim_id in a token can include the hyphen (e.g., "EXP-0035"), so the regex pattern should be `EXP-\d+`.

5. The signature in the token is always lowercase hexadecimal (64 characters), matching Python's default `.hexdigest()` output.

6. `record_decision()` updates the `claims` table, setting `status` to the new_status ("approved" or "rejected") and `decided_by` to the string "manager".

7. When `record_decision()` returns False (not first), it doesn't change the database at all—the WHERE clause fails to match any rows.
