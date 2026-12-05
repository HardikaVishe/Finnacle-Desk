# Execution Plan - Module 1: Gemini API Call

## Overview
Implement the `call_gemini()` function body in `gemini_client.py`. This is a single-file change with one function to complete.

## Files to Modify

### 1. `gemini_client.py`
**Change:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** Function raises `NotImplementedError`.

**After implementation:**
- Create a helper function `_make_gemini_request()` that wraps the actual API call with tenacity retry logic
- In `call_gemini()`, record start time, call the helper, extract response data, calculate duration
- Return dict with `reply`, `usage_metadata`, and `duration`

**Why this approach:** Separating the retryable API call into a helper function allows tenacity to manage retries while the outer function tracks total duration across all attempts. This is cleaner than trying to time around a decorator.

## Tests to Run

### Automated tests (no API key needed)
1. `uv run pytest tests/test_module1.py` - Runs 6 tests with fake Gemini client:
   - Returns the answer text
   - Returns real token counts from response
   - Sends correct model, message, and system instruction
   - Reports call duration
   - Retries after a failure
   - Gives up after 3 attempts

### Manual verification (requires API key in .env)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - Tests through CLI with real Gemini
3. `uv run check.py` - Runs 7 integration checks including real Gemini call and endpoint tests

## What We Will NOT Do

- Not modifying any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/*`, or `tests/test_module1.py`)
- Not changing the `@traceable` decorator, imports, or `MODEL_NAME` constant
- Not changing library versions in `pyproject.toml`
- Not adding logging inside `call_gemini()` (keeping it simple per requirements)
- Not adding new features beyond what the docstring specifies

## Implementation Strategy

The implementation follows this logic:

1. **Helper function with retry:** Create `_make_gemini_request()` decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` that:
   - Creates the Gemini client
   - Calls `generate_content()` with the specified parameters
   - Returns the response object (tenacity handles retries on any exception)

2. **Main function tracks timing:** `call_gemini()`:
   - Records start time with `time.time()`
   - Calls `_make_gemini_request()` (which may retry)
   - Catches all exceptions after 3 attempts and raises `GeminiAPIError`
   - Extracts reply text (or "" if none), token counts from `usage_metadata`
   - Calculates total duration
   - Returns the dict

This keeps concerns separated: the helper handles API calls and retries, the main function handles timing and data extraction.
