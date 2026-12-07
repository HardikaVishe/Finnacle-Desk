# Module 4: Code Generation Plan

## Steps to Implement `decide_claim()`

### Step 1: Parse the expense date
- [x] Convert `claim["expense_date"]` from string (YYYY-MM-DD) to `date` object using `date.fromisoformat()`
- [x] Store as `expense_date` variable for use in deadline check

**Why:** The docstring says "Compare dates as dates (datetime.date), never as text." Using `date.fromisoformat()` is Python's standard method for ISO date strings.

---

### Step 2: Build the duplicate detection set
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that converts to uppercase and collapses whitespace
- [x] Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] Loop through `earlier_claims`, normalizing each vendor and pairing it with the claim's expense_date

**Why:** Building the set once at the start makes each duplicate check O(1) instead of O(n). The docstring says "Build a set of (vendor, date) pairs from earlier_claims, so each check is one lookup."

---

### Step 3: Check FIN-001 (meal limit by grade)
- [x] Get the meal limit for the claim's grade from `rules["meal_limit"].get(claim["grade"])`
- [x] If no limit found (grade unknown), mark check as failed
- [x] If limit exists, compare `claim["amount"] <= limit`
- [x] Build the check dict with `rule_id="FIN-001"`, `name="Meal limit"`, `checked="<amount> against limit <limit> for grade <grade>"`, `passed=<boolean>`

**Why:** FR1 says "If the grade is unknown (empty string or not in the dictionary), the check fails." Using `.get()` safely handles missing grades.

---

### Step 4: Check FIN-003 (deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]` (30)
- [x] Age <= 30 passes, age > 30 fails
- [x] Build the check dict with `rule_id="FIN-003"`, `name="Expense age"`, `checked="<age> days old, limit <max_age_days> days"`, `passed=<boolean>`

**Why:** FR2 says "An expense exactly 30 days old passes; 31 days old fails." The `.days` attribute of a `timedelta` gives us the integer day count.

---

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the current claim's vendor
- [x] Create the tuple `(normalized_vendor, expense_date)`
- [x] Check if the tuple exists in the duplicate detection set
- [x] If found, mark as failed (duplicate); otherwise passed
- [x] Build the check dict with `rule_id="FIN-008"`, `name="Duplicate check"`, `checked="<vendor> on <date> against <n> earlier claims"`, `passed=<boolean>`

**Why:** FR3 says "Build a set of (normalized_vendor, date) pairs from earlier_claims, so each check is a single lookup." The `in` operator on a set is O(1).

---

### Step 6: Determine decision and decided_by
- [x] Check if FIN-008 failed (duplicate): return `decision="refused"`, `decided_by="FIN-008"`
- [x] Check if FIN-003 failed (deadline): return `decision="refused"`, `decided_by="FIN-003"`
- [x] Check if FIN-001 failed (meal limit or unknown grade): return `decision="manager_review"`, `decided_by=""`
- [x] If all three passed: return `decision="approved"`, `decided_by="AUTO-001"`

**Why:** FR5 says "duplicates win over other failures" and "Anything else (over the limit, unknown grade) goes to manager_review." The docstring confirms this priority order.

---

### Step 7: Return the result dictionary
- [x] Build the return dict with `decision`, `decided_by`, and `checks` (list of three check dicts)
- [x] Ensure the checks list is in order: FIN-001, FIN-003, FIN-008

**Why:** FR4 says the function returns this structure. The tests expect the checks in this order (confirmed by `test_a_claim_that_passes_all_three_rules_is_approved`).

---

## Implementation Notes

- **Vendor normalization:** Use `" ".join(vendor.split()).upper()` to collapse all whitespace runs to single spaces, strip leading/trailing spaces, and convert to uppercase. This handles "Cafe  Aroma " = "CAFE AROMA".

- **Check message format:** Show actual values in the `checked` field for auditability. Example: "₹2600 against limit ₹2500 for grade 3" or "31 days old, limit 30 days".

- **Pure function:** No imports beyond `date` (already imported at the top), no file I/O, no database calls, no AI calls. Everything comes from the four arguments.
