# Code Generation Plan - Module 3a

## File: finnacle_mcp_server/server.py

### Step 1: Import csv module
- [x] Add `import csv` at the top with other imports
- [x] Add `from pathlib import Path` if not already present

**Why:** We need `csv.DictReader` to parse the CSV file, and `Path` to build the file path relative to the project root.

### Step 2: Create the input model
- [x] After `SearchHandbookInput`, add `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body or just `pass`)

**Why:** This Pydantic model validates that the tool accepts no input parameters, satisfying FR2 and preventing the AI model from specifying an employee ID.

### Step 3: Define the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring describing what the tool returns, field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

**Why:** The decorator registers the tool with FastMCP. The docstring is what the AI model sees (FR8), so it must be clear and complete.

### Step 4: Get and validate the asker
- [x] Call `asker = asker_id_from(ctx)` to read the asker from metadata
- [x] If `asker is None`, raise `ValueError("No asker_id provided in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker)`

**Why:** This enforces FR3 and FR7. The asker must come from the system (the metadata), never from the model's arguments. Logging to stderr (via logger) satisfies FR9.

### Step 5: Read and filter the CSV
- [x] Build the CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with `open(csv_path, encoding="utf-8")`
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Filter rows where `row["employee_id"] == asker`
- [x] Collect matching rows into a list

**Why:** FR4 requires returning only the asker's claims. Reading fresh on every call keeps it simple (design decision from Q1). `DictReader` gives us the column names automatically.

### Step 6: Sort by expense_date
- [x] Sort the claims list by `expense_date` in descending order using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** FR5 requires newest first. The student chose to sort by `expense_date` (Question 4, Answer A).

### Step 7: Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to a JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The runtime will parse this JSON and pass it to the AI model. `ensure_ascii=False` preserves non-ASCII characters in vendor names if present.

### Step 8: Verify the checklist items
- [x] Confirm `getattr(ctx.request_context.meta, "asker_id", None)` is used (via `asker_id_from`)
- [x] Confirm the Pydantic model has no fields
- [x] Confirm the docstring describes all fields and formats
- [x] Confirm no `print()` statements exist (only `logger.info()`)
- [x] Confirm `mcp` version stays 1.30.0 in `pyproject.toml`

**Why:** These are the "Must" items from the Code generation plan checklist.

---

## After Code Completion

### Run the tests
- [x] `uv run pytest tests/test_module3a.py` - expect all 7 tests to pass
- [x] `uv run tools_check.py --as E017` - expect to see only EXP-0033
- [x] `uv run tools_check.py --as E012` - expect to see EXP-0031, then EXP-0027
- [x] `uv run check.py` - expect all checks to pass

### Write the test report
- [x] Quote the actual pytest summary line
- [x] Quote the actual output from both tools_check.py commands
- [x] Quote the check.py result showing every line passes

**Why:** The workflow requires quoting real output, not summaries or expectations (Rule 4).
