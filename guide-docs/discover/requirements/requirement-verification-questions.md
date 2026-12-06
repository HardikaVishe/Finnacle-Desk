# Requirement Verification Questions - Module 3a

## Question 1: CSV Reading Approach
Should the tool read the CSV file fresh on every call, or cache the data in memory at server startup?

Options:
- A. Read the CSV file on every tool call (simpler, always current if the file changes)
- B. Load the CSV once at server startup and keep it in memory (faster, but won't see file changes)
- C. Cache with a time-based refresh mechanism
- D. Other (please describe)

**Recommended:** A - Read on every call. The file is small (6 claims), and reading it fresh keeps the code simple for learning purposes.

**Reason:** For a teaching module, simplicity matters more than performance. The overhead is negligible with this data size.

[Answer]: A

---

## Question 2: Error Handling for Missing asker_id
When there's no `asker_id` in the request meta, what should the error message say?

Options:
- A. "No asker_id provided in request metadata"
- B. "Missing asker information"
- C. "Authentication required"
- D. Other (please describe)

**Recommended:** A - Be specific about what's missing so the error is easy to debug.

**Reason:** This helps you understand exactly what went wrong if the runtime fails to pass the asker_id.

[Answer]: A

---

## Question 3: Return Value for Unknown Employee
When an employee ID exists in the meta but has no claims in the CSV (like E999 in the test), should the tool:

Options:
- A. Return an empty list `[]`
- B. Return an error saying "No claims found"
- C. Return `null`
- D. Other (please describe)

**Recommended:** A - Return an empty list. The test expects this, and it's the natural representation of "zero claims."

**Reason:** An empty list is clean data that the AI model can work with easily ("You have no expense claims").

[Answer]: A

---

## Question 4: Date Sorting
The requirement says "newest first" by which date field?

Options:
- A. Sort by `expense_date` (when the expense happened)
- B. Sort by `submitted_on` (when the claim was submitted)
- C. Use the row order from the CSV
- D. Other (please describe)

**Recommended:** B - Sort by `submitted_on`, newest first. That's when the employee took action, and it matches how most expense systems work.

**Reason:** Employees typically care about "what did I submit most recently" rather than "what expense happened most recently."

[Answer]: A

---

## Question 5: Field Filtering
Should the tool return all CSV columns, or only specific ones?

Options:
- A. Return all columns from the CSV
- B. Exclude internal fields like `decided_by`
- C. Add computed fields like `days_pending`
- D. Other (please describe)

**Recommended:** A - Return all columns. The CSV is already designed for this tool, and the AI model might need any field to answer questions.

**Reason:** Keeping all fields simple and complete. If `decided_by` is in the CSV, someone might ask "who approved my claim?"

[Answer]: A

---

## Question 6: Logging
What should the tool log to stderr?

Options:
- A. Just the asker_id: `"get_my_expense_claims called by E017"`
- B. The asker_id and the number of claims returned: `"get_my_expense_claims called by E017, returned 1 claims"`
- C. No logging at all
- D. Other (please describe)

**Recommended:** A - Log just who called the tool, matching the pattern from `search_handbook`.

**Reason:** Consistency with the existing tool, and it helps you see that the tool was called when you're learning how MCP works.

[Answer]: A

---

## Assumptions

1. **CSV format is stable:** The expense_claims.csv file has the exact columns shown in the sample, and they won't change during this module.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The CSV uses uppercase.

3. **No authentication beyond asker_id:** The tool trusts that the runtime correctly identifies the asker. We're not validating that the employee exists in employees.csv.

4. **Amounts are in rupees:** The description will state this explicitly for the AI model.

5. **Status values are from the CSV as-is:** We won't translate "pending" or "approved" into other formats.

6. **The tool is read-only:** It doesn't update claim statuses or create new claims—that would need separate tools.

Please fill in your [Answer]: lines, or write "use recommended" if all the recommendations work for you.
