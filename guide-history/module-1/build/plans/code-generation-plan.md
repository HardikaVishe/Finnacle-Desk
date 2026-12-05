# Code Generation Plan - Module 1: Gemini API Call

## File: `gemini_client.py`

### Step 1: Create the retry-decorated helper function
- [x] Add `_make_gemini_request()` function above `call_gemini()`
- [x] Apply `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] Parameters: `message_text: str`, `system_instruction: str`
- [x] Create Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config: `types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object
- [x] This function will raise exceptions which tenacity will catch and retry

### Step 2: Implement call_gemini() function body
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the helper call in try-except to catch failures after all retries
- [x] In try block: call `response = _make_gemini_request(message_text, system_instruction)`
- [x] In except block (catches any Exception): raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 3: Extract response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`

### Step 4: Build and return the result dictionary
- [x] Create result dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`
- [x] Return the dict

## Verification Steps

### Step 5: Run automated tests
- [x] Execute: `uv run pytest tests/test_module1.py`
- [x] Verify all 6 tests pass (1 live test skipped)
- [x] Check output shows: "6 passed, 1 skipped"

### Step 6: Test with real Gemini API
- [x] Execute: `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify JSON response contains:
  - `"reply"` field with text content
  - `"usage"` field with `input_tokens`, `output_tokens`, `total_tokens` all > 0
  - `"steps"` array with one AI call

### Step 7: Run full system check
- [x] Execute: `uv run check.py`
- [x] Verify all 7 checks pass:
  - Environment Settings
  - Chat Page (GET /)
  - Employees Endpoint (GET /api/employees)
  - Chat Endpoint (POST /api/chat)
  - Gemini API
  - LangSmith Tracing
  - Handler Function

### Step 8: Write test report
- [x] Document test results with actual output quotes
- [x] Confirm all success criteria are met
