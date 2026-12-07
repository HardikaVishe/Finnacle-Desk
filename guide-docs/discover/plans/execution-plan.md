# Module 4: Execution Plan

## Files to Change

### `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules:
1. FIN-001: Check meal limit by grade
2. FIN-003: Check 30-day deadline
3. FIN-008: Check for duplicates using a set of (normalized_vendor, date) pairs

The function will:
- Parse the expense date from string to `date` object
- Build a set of (normalized_vendor, date) from `earlier_claims` for fast duplicate lookup
- Run each check in order, building the checks list
- Determine the decision and decided_by based on which checks passed
- Return the result dictionary

## Tests to Write

No new test file needed. The existing `tests/test_module4.py` has 11 locked tests that cover:
- All three rules passing → approved
- Exactly at the meal limit → passes
- One rupee over the limit → manager_review
- Different grades have different limits
- Unknown grade → manager_review
- 30 days old → passes
- 31 days old → refused (FIN-003)
- Duplicate → refused (FIN-008)
- Same vendor, different date → not a duplicate
- Duplicate wins over deadline failure
- Each check records what was compared

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module4.py` — the locked module 4 tests
2. `uv run pytest` — all tests including earlier modules (regression check)
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test, should give "Approved automatically (AUTO-001)"
4. `uv run check.py` — linting, formatting, type checks

## What Will Not Be Done

- No changes to the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py`
- No new database tables or schema changes
- No new API endpoints or routes
- No changes to the receipt reading logic or AI prompts
- No additional rules beyond FIN-001, FIN-003, and FIN-008
