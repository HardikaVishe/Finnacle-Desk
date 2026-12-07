# Module 4: Requirements Verification Questions

## Question 1: Return structure for checks
The docstring says each check should include `rule_id`, `name`, `checked`, and `passed`. Should the `name` field be:
- **A. A short descriptive name like "Meal limit check" (Recommended)** — Gives human-readable context for each check
- B. The exact rule ID again (e.g., "FIN-001")
- C. A full sentence describing what the rule enforces
- D. Other (please describe)

**Why recommended:** A short, friendly name helps people reading the decision understand what each rule does, while the rule_id keeps the formal reference.

[Answer]: A

---

## Question 2: What goes in the `checked` field
The `checked` field should describe what was compared. For the meal limit check, should this be:
- **A. The actual values being compared (Recommended)** — e.g., "₹2600 against limit ₹2500 for grade 3"
- B. Just the rule parameter — e.g., "meal_limit"
- C. A boolean or status word — e.g., "over limit"
- D. Other (please describe)

**Why recommended:** Showing the actual comparison makes it easy to verify the decision later (auditing principle: show your work).

[Answer]:A

---

## Question 3: Order of refusal rules
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which `decided_by` value wins?
- **A. FIN-008 always wins over FIN-003 (Recommended)** — Duplicates are caught first to stop fraud early
- B. FIN-003 always wins over FIN-008 — Deadline is more fundamental
- C. Whichever rule appears first in the checks list
- D. Other (please describe)

**Why recommended:** The docstring says "refused if a duplicate, else ... if past the deadline", and the test confirms this order. Catching duplicates first prevents someone from filing the same claim multiple times.

[Answer]:A

---

## Question 4: Manager review for unknown grades
If `grade` is an empty string `""` or not in the meal_limit dictionary, the claim goes to manager_review. Should we:
- **A. Treat any missing or unknown grade as manager_review (Recommended)** — Safe default: if we don't know the limit, a person decides
- B. Use a default limit (e.g., the lowest grade's limit)
- C. Refuse the claim outright
- D. Other (please describe)

**Why recommended:** The docstring says "anything not clearly fine goes to manager_review, never to approval". An unknown grade isn't clearly fine.

[Answer]:A

---

## Question 5: Date string parsing
The `expense_date` arrives as a string in YYYY-MM-DD format. Should we:
- **A. Parse it with `date.fromisoformat()` (Recommended)** — Python's standard way to parse ISO date strings, safe and clear
- B. Split the string and construct a date manually
- C. Use `datetime.strptime()` with a format string
- D. Other (please describe)

**Why recommended:** `date.fromisoformat()` is built for this format, requires no magic string patterns, and handles edge cases.

[Answer]:A

---

## Question 6: Vendor normalization for duplicate detection
To compare vendors ignoring capitals and extra spaces, should we:
- **A. Normalize to uppercase and collapse all runs of whitespace to single spaces, then strip (Recommended)** — Handles "Cafe  Aroma" = "CAFE AROMA" = "cafe aroma"
- B. Just convert to lowercase
- C. Remove all whitespace completely
- D. Other (please describe)

**Why recommended:** The test shows "Cafe  Aroma " (with extra spaces and trailing space) must match "CAFE AROMA". Converting to uppercase and collapsing spaces handles both issues. Removing all spaces would make "Cafe Aroma" match "CafeAroma" (a different vendor).

[Answer]:A

---

## Assumptions

1. **The three checks always appear in the result, even if an early check fails.** The function returns the full picture so a person reviewing the decision can see all the facts, not just the first problem.

2. **Dates are valid ISO format.** The given code and tests use proper date strings. If a date were malformed, `date.fromisoformat()` would raise an exception, which is appropriate: bad data stops the process rather than making a wrong decision.

3. **Amounts are positive numbers.** The rule card and tests use positive values. A negative or zero amount would go to manager_review when compared against the limit (or caught elsewhere in the system).

4. **`earlier_claims` is a list that may be empty.** A new employee with no claim history would have an empty list, so the duplicate check always passes for their first claim.

5. **The `today` parameter is a `datetime.date` object, not a string.** The function signature and test both pass date objects, so no parsing is needed.

6. **A claim exactly at the deadline (30 days old) passes; 31 days fails.** The docstring says "at most max_age_days old passes", and the test confirms this.
