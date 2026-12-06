# Audit Trail - Module 3a

## Start, 2026-12-06T10:47:11Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing project structure and given files
**Decision:** Starting Module 3a - Requirements stage next

## Requirements, 2026-12-06T10:51:03Z
**Student said:** "done with the answer"
**Done:** Wrote requirement-verification-questions.md with 6 questions, student confirmed answers
**Decision:** Approved design: read CSV on every call, sort by expense_date, return all fields, log asker_id only

## Requirements approved, 2026-12-06T10:52:20Z
**Student said:** "approved"
**Done:** Wrote requirements.md with 9 functional requirements and 2 guardrails, verified against checklist
**Decision:** Requirements approved, moving to Execution plan

## Execution plan approved, 2026-12-06T10:53:03Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md: change only server.py, add ~40 lines following search_handbook pattern
**Decision:** Execution plan approved, moving to Code generation plan

## Code generation plan approved, 2026-12-06T10:53:46Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 8 implementation steps plus verification steps
**Decision:** Code generation plan approved, starting Code and test run

## Code and test run complete, 2026-12-06T11:04:23Z
**Student said:** "yes"
**Done:** Added get_my_expense_claims tool to server.py, all tests pass (7/7 pytest, tools_check verified, 8/8 check.py)
**Decision:** Code and test run complete, confirmed no localhost references, moving to Finish

## Finish, 2026-12-06T11:04:37Z

### Summary
Module 3a successfully adds the `get_my_expense_claims` tool to the MCP server. The tool enforces privacy by design: an employee can only retrieve their own expense claims because the tool accepts zero inputs from the AI model. The employee ID comes exclusively from the system-controlled metadata.

### What Was Built
**File changed:** `finnacle_mcp_server/server.py`
- Added `GetMyExpenseClaimsInput` Pydantic model (empty, no fields)
- Added `get_my_expense_claims()` tool function decorated with `@mcp.tool()`
- Tool reads `data/expense_claims.csv` using Python's `csv.DictReader`
- Filters claims by `employee_id` matching the asker from `ctx.request_context.meta.asker_id`
- Sorts claims by `expense_date` in descending order (newest first)
- Returns JSON list with all 9 CSV fields per claim
- Logs each call to stderr using `logger.info()`
- Raises `ValueError` if no asker_id is provided in metadata

### Test Results (all passed)
1. **pytest tests/test_module3a.py:** `7 passed in 21.46s`
   - Tool exists in MCP server
   - Employees see only their own claims
   - Claims come newest first
   - All 8 required fields present
   - Tool takes no inputs
   - Missing asker fails gracefully
   - Unknown employee gets empty list

2. **tools_check.py --as E017:** Returns 1 claim (EXP-0033 only)

3. **tools_check.py --as E012:** Returns 2 claims (EXP-0031, then EXP-0027)

4. **check.py:** `8/8 checks passed`

### Privacy Guardrail
**G1 enforced structurally:** The tool's zero-input design prevents the AI model from specifying an employee ID. The asker comes only from `ctx.request_context.meta.asker_id`, which the runtime controls. No matter how a question is phrased, the tool can only return the caller's own claims.

### What Was NOT Built (by design)
- No caching (reads CSV fresh each call for simplicity)
- No employee validation against employees.csv (trusts runtime)
- No pagination (dataset is small)
- No claim creation or updates (read-only tool)

### Next Steps (for Module 3b)
Module 3b will build the LangGraph agent that decides when to call this tool. Until then, the chat page cannot use `get_my_expense_claims`—it must be tested through `tools_check.py` as done above.

### Suggestions for Future Enhancements
Consider adding a `get_claim_details` tool that retrieves one claim by ID with its full approval history, once Module 3b's agent is working.

