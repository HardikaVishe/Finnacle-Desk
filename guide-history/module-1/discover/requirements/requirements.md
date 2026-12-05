# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini()` to send a message to Google's Gemini AI model and return the response with accurate token counts. The function must retry when Gemini is temporarily unavailable, ensuring reliable service for FinnacleDesk employees.

## Functional Requirements

### FR1: Call Gemini API
The function accepts a message text and system instruction, creates a Gemini client using the API key from environment variables, and calls `client.models.generate_content()` with the specified model name, message content, and system instruction configuration.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed to Gemini.

### FR2: Return Response with Token Counts
The function returns a dictionary containing:
- `reply`: The text from Gemini's response (empty string if no text)
- `usage_metadata`: A dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `prompt_token_count`, `candidates_token_count`, and `total_token_count`
- `duration`: Total seconds elapsed including any retries

**Test:** `test_it_returns_the_answer` checks the reply text, `test_it_returns_the_real_token_counts` verifies exact token counts from the response, and `test_it_reports_how_long_the_call_took` confirms duration is reported.

### FR3: Retry on Failure
When a call fails with any exception, retry automatically with exponential backoff. Allow at most 3 attempts total, waiting 1 second minimum and 4 seconds maximum between attempts, with exponential growth (multiplier=1).

**Test:** `test_a_failure_is_retried` confirms a single failure triggers a retry that succeeds.

### FR4: Raise Error After Exhausting Retries
After 3 failed attempts, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts". The handler catches this and shows employees a friendly message.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the error.

## Guardrails

### G1: Never Expose the API Key
The API key is read from `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call). The key must never be printed, logged, or written to any file.

**Enforcement:** Code reads the key only via `os.getenv()` and passes it directly to the client. No logging or print statements include the key. The finish checklist includes a grep check on staged files to detect accidental key exposure.

### G2: Use Real Token Counts Only
Token counts must come from Gemini's `usage_metadata` in the response object. Never estimate, calculate, or invent token values, as LangSmith uses these for cost tracking.

**Enforcement:** Code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` directly from the response object and returns them unchanged. Test validates these exact values.

### G3: Preserve LangSmith Tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged, ensuring LangSmith captures each call with its token usage and cost.

**Enforcement:** Code implements only the function body. The decorator line and imports stay as given.

## Implementation Constraints

- Modify only `gemini_client.py` function body (the decorator, imports, MODEL_NAME, and GeminiAPIError remain unchanged)
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Keep library versions in `pyproject.toml` unchanged
- Do not modify locked test file `tests/test_module1.py`

## Success Verification

The implementation is complete when:
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
