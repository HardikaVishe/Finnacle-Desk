# Requirement Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini returns a response, should we handle cases where the response object exists but has no text (empty answer)?

A. Return an empty string "" for the reply field (recommended - keeps the function simple and lets the handler decide what to tell the user)
B. Raise GeminiAPIError when text is missing
C. Retry the call assuming it's a temporary issue
D. Other (please describe)

**Recommended:** A
**Reason:** The handler already manages user-facing messages, so the client should just report what Gemini sent.

[Answer]:A


## Question 2: Error Types to Retry
Which types of errors should trigger a retry? Network errors and API overload are clear, but what about other failures?

A. Retry on any exception (recommended - covers network issues, 503s, timeouts, etc.)
B. Only retry on specific HTTP status codes (503, 429)
C. Only retry on RuntimeError and network-related exceptions
D. Other (please describe)

**Recommended:** A
**Reason:** The test uses RuntimeError for overload simulation, and real issues could be various exception types. After 3 attempts we give up anyway.

[Answer]:A


## Question 3: Duration Measurement
The function must return how long the call took. Should this include retry wait times?

A. Yes, include all retry waits (recommended - shows the actual time the user waited)
B. No, only count the time spent in actual API calls
C. Report both separately
D. Other (please describe)

**Recommended:** A
**Reason:** The desk shows this to employees, so total wait time is what matters.

[Answer]:A


## Question 4: Logging During Retries
Should the function log retry attempts, or stay silent and only log through LangSmith?

A. Silent - no logging in call_gemini() (recommended - keeps logs clean; LangSmith traces each attempt)
B. Log each retry attempt at INFO level
C. Log only the final failure at ERROR level
D. Other (please describe)

**Recommended:** A
**Reason:** The existing logger is already configured, but LangSmith captures the attempts. Extra logs may clutter output during testing.

[Answer]:A


## Question 5: GeminiAPIError Message
When all 3 attempts fail, what message should GeminiAPIError contain?

A. A generic message like "Gemini API unavailable after 3 attempts" (recommended)
B. The last exception's message from Gemini
C. A detailed message with all attempt errors
D. Other (please describe)

**Recommended:** A
**Reason:** handler.py already provides a friendly message to users, so this is for logging. Simple is better.

[Answer]:A


## Assumptions

Based on the task description and existing code, I'm assuming:

1. **The API key is already in `.env`** - The setup check validates this, so call_gemini() can assume it exists.

2. **The tenacity decorator will be applied to an internal helper function** - This is the standard pattern since we need to track total duration including retries, which means wrapping the actual API call separately.

3. **LangSmith tracing captures token metadata automatically** - The @traceable decorator receives our return dict with usage_metadata, so LangSmith can read token counts from there.

4. **Empty response text is valid** - Some Gemini responses might have no text content, so we'll return "" rather than failing.

5. **The GenerateContentConfig object is imported as `types.GenerateContentConfig`** - This matches the import already in gemini_client.py.

Please confirm these assumptions are correct, or let me know what needs adjustment.
