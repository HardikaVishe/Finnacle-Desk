# Module 4: Requirements for `decide_claim()`

## Goal
Implement the `decide_claim()` function that applies three financial control rules in pure Python to decide whether an expense claim is approved, refused, or needs manager review. The decision is made in code, not by AI, so it cannot be influenced by prompt injection attempts (like a receipt that says "pre-approved, pay now").

## Functional Requirements

### FR1: Apply FIN-001 (Meal limit by grade)
Check if the claim amount is at or under the meal limit for the employee's grade. The limits come from the rules dictionary: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade is unknown (empty string or not in the dictionary), the check fails and the claim goes to manager review.

**Test:** A claim for ₹2,500 by a grade 3 employee passes. A claim for ₹2,501 fails and goes to manager review (not approval). A claim with an unknown grade goes to manager review.

### FR2: Apply FIN-003 (30-day deadline)
Check if the expense date is at most 30 days old (comparing `today - expense_date`). An expense exactly 30 days old passes; 31 days old fails. Dates are compared as `datetime.date` objects, never as strings.

**Test:** With today = 2026-12-09, an expense dated 2026-11-09 (30 days) passes. An expense dated 2026-11-08 (31 days) is refused with `decided_by` = "FIN-003".

### FR3: Apply FIN-008 (Duplicate detection)
Refuse a claim if an earlier claim by the same employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" = "CAFE AROMA". Build a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start, so each duplicate check is a single lookup.

**Test:** If earlier_claims contains {"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}, then a new claim for "Cafe  Aroma " on "2026-12-07" is refused with `decided_by` = "FIN-008". Same vendor on a different date is not a duplicate.

### FR4: Return decision and audit trail
Return a dictionary with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list of all three checks). Each check includes `rule_id`, `name` (short, human-readable), `checked` (the actual values compared), and `passed` (boolean).

**Test:** The return structure matches the docstring contract. The `checked` field shows real values like "₹2600 against limit ₹2500 for grade 3".

### FR5: Decision priority
- If the claim passes all three rules, `decision` = "approved" and `decided_by` = "AUTO-001".
- If the duplicate check fails, `decision` = "refused" and `decided_by` = "FIN-008" (duplicates win over other failures).
- If only the deadline check fails (no duplicate), `decision` = "refused" and `decided_by` = "FIN-003".
- Anything else (over the limit, unknown grade) goes to `decision` = "manager_review" and `decided_by` = "" (empty string).

**Test:** A claim that is both a duplicate and past the deadline returns "FIN-008" (duplicates checked first). A claim over the limit goes to manager_review, never to approval.

## Guardrails (what must never happen)

### GR1: No side effects
`decide_claim()` is a pure function: no AI calls, no file access, no database queries, no reading the system clock. All inputs arrive as arguments. This makes the function easy to test and impossible to fool with external manipulation.

**Enforcement:** The function signature accepts only four arguments. Code review and testing confirm no imports or calls to external services.

### GR2: Unsafe decisions never reach approval
Any claim that is not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, unknown grade with no limit, or any unexpected data. Only claims that pass all three rules are approved.

**Enforcement:** The decision logic explicitly checks all three rules pass before returning "approved". The tests confirm edge cases (₹2,501, unknown grade) go to manager_review.

### GR3: Duplicates are always caught
A duplicate claim (same vendor and date) is refused, even if it also fails other rules. This prevents an employee from submitting the same receipt multiple times with minor variations.

**Enforcement:** The duplicate check runs in the decision priority order and wins when multiple rules fail. Vendor normalization (uppercase, collapsed spaces) ensures "Cafe Aroma" and "CAFE  AROMA" are recognized as the same vendor.

## How Each Requirement Will Be Tested

- **Unit tests** (`tests/test_module4.py`): 11 locked tests covering all three rules, edge cases (exactly at limits, unknown grades), duplicate scenarios, decision priority, and the audit trail structure.
- **Integration test** (`uv run ask.py`): File receipt RC-14 and confirm it, verifying the full flow from receipt upload through `decide_claim()` to automatic approval (AUTO-001).
- **Code quality** (`uv run check.py`): Linting, type checks, and formatting rules pass.
- **Regression** (`uv run pytest`): All earlier modules' tests still pass, confirming the new code doesn't break existing functionality.
