# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why this file:** This is the MCP server that exposes tools to the AI model. The existing `search_handbook` tool shows the exact pattern to follow.

**Changes:**
1. Create a Pydantic model `GetMyExpenseClaimsInput` with no fields (similar to `SearchHandbookInput` but empty)
2. Add the `@mcp.tool()` decorated function `get_my_expense_claims`
3. Inside the function:
   - Get asker_id using `asker_id_from(ctx)`
   - Raise an error if asker_id is None
   - Read `data/expense_claims.csv` using Python's `csv.DictReader`
   - Filter claims where `employee_id == asker_id`
   - Sort by `expense_date` in descending order (newest first)
   - Log the call to stderr using `logger.info()`
   - Return JSON string of the claims list

## Tests to Run

### Unit tests
`uv run pytest tests/test_module3a.py` - The locked test suite with 7 tests covering:
- Tool exists in MCP server
- Privacy: employees see only their own claims
- Sorting: newest first
- Fields: all 8 CSV columns present
- Zero inputs: no way for model to name an employee
- Error handling: missing asker fails gracefully
- Empty result: unknown employee gets empty list

### Manual verification
1. `uv run tools_check.py --as E017` - Should show only EXP-0033
2. `uv run tools_check.py --as E012` - Should show EXP-0031 and EXP-0027 in that order
3. `uv run check.py` - Project-wide checks

### Integration test
Not needed for this module. Module 3b will test the tool through the chat page once the agent is built.

## What We Will NOT Do

- **Don't change `mcp_runtime.py`** - It already passes asker_id correctly
- **Don't change `tests/test_module3a.py`** - It's locked
- **Don't modify the CSV files** - They're synthetic data for testing
- **Don't add caching** - Reading the CSV fresh is simpler for learning
- **Don't validate employee_id exists** - We trust the runtime provides valid IDs
- **Don't add pagination** - The dataset is small (6 claims total)
- **Don't create any new files** - Everything fits in `server.py`

## Estimated Scope
One unit of work: add approximately 40 lines to `server.py` following the existing `search_handbook` pattern.
