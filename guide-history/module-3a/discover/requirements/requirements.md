# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure tool to the MCP server that lets an employee retrieve their own expense claims through the AI desk, with a guarantee that no employee can ever see another employee's claims.

## Functional Requirements

### FR1: Tool Registration
The MCP server must expose a tool named `get_my_expense_claims` that the AI model can call.

**Test:** `test_the_tool_exists()` checks that the tool appears in the server's tool list.

### FR2: Zero-Input Design
The tool must accept no input parameters, so the AI model has no way to specify an employee ID in the arguments.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR3: Caller Identification
The tool must read the caller's employee ID from `ctx.request_context.meta.asker_id` (an object attribute, not a dictionary key), which the runtime provides.

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` both verify claims are filtered by the correct asker.

### FR4: Claims Retrieval
The tool must read `data/expense_claims.csv` and return only the claims where `employee_id` matches the asker's ID. Each claim must include all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_each_claim_has_the_described_fields()` checks all eight fields are present and that dates are in YYYY-MM-DD format.

### FR5: Newest First Ordering
The tool must sort claims by `expense_date` in descending order (newest expense first).

**Test:** `test_claims_come_newest_first()` verifies E012's two claims come back as EXP-0031 then EXP-0027.

### FR6: Empty Result for Unknown Employee
When an employee ID has no claims in the CSV, the tool must return an empty list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims()` calls the tool as E999 and expects an empty list.

### FR7: Missing Asker Rejection
When `asker_id` is not in the request metadata, the tool must return an error with a message containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without metadata and checks `result.isError` is true and the message mentions "asker".

### FR8: AI Model Description
The tool's docstring must tell the AI model what the tool returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

**Test:** Manual review during code review; the AI model will use this in Module 3b.

### FR9: Logging
The tool must log to stderr (not stdout) each time it's called, showing the asker's ID, following the pattern of `search_handbook`.

**Test:** Manual check by running `tools_check.py` and seeing the log line.

## Guardrails

### G1: Privacy Enforcement at the System Level
**What must never happen:** An employee must never see another employee's claims, regardless of how the AI model phrases the question or what arguments it tries to pass.

**How the code enforces it:** 
1. The tool accepts zero inputs from the AI model (FR2).
2. The employee ID comes only from `ctx.request_context.meta.asker_id`, which the runtime controls, never from tool arguments (FR3).
3. The CSV filter uses only that asker_id to select rows (FR4).

**Test:** The locked test suite has no test where one employee tries to access another's claims through arguments, because the tool design makes that impossible. The privacy guarantee is structural, not behavioral.

### G2: MCP Protocol Compliance
**What must never happen:** The tool must never write to stdout, which would corrupt the MCP JSON-RPC protocol and break the connection.

**How the code enforces it:** 
1. Use `logger.error()` for all logging, which writes to stderr (FR9).
2. No `print()` statements anywhere in the tool.

**Test:** `uv run tools_check.py --as E017` completes successfully, proving the connection stayed open.

## Out of Scope
- Validating that the asker_id exists in `employees.csv` (assumption: the runtime provides valid IDs).
- Filtering or transforming claim status values.
- Pagination (the dataset is small).
- Updating or creating claims (this tool is read-only).
