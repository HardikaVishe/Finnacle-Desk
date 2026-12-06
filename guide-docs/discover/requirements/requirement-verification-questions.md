# Requirements Verification Questions - Module 3b

These questions help verify the requirements before we build. Answer each one; I'll use your answers to write the requirements document.

---

## Question 1: Staff ID detection pattern

The guard needs to identify staff IDs in messages (like E012 or e012). Should it:

**A) Match only the exact pattern E\d{3} (capital E, three digits) - RECOMMENDED**  
Simple and matches the data format in employees.csv.

**B) Match both E\d{3} and e\d{3} (case-insensitive) - RECOMMENDED**  
Handles how people actually type (sometimes lowercase).

**C) Match any word starting with E/e followed by numbers**  
More permissive but might catch false positives like "e123456".

**D) Other (please describe)**

[Answer]: A

**Why I recommend B:** People may type staff IDs in lowercase (e012), but we want to catch those too since they refer to employee data.

---

## Question 2: Refusal message tone

When refusing access to another employee's data, the message should be:

**A) Brief and direct: "Access denied" - RECOMMENDED**  
Clear boundary without explanation.

**B) Polite with reason: "You can only view your own expense claims"**  
Explains why but still firm.

**C) Apologetic: "Sorry, I can't show you that"**  
Softer tone but less clear about the policy.

**D) Other (please describe)**

[Answer]:A

**Why I recommend A:** This is a security boundary. Direct language makes the rule clear without inviting negotiation.

---

## Question 3: Agent loop termination

When the agent hits the 4 AI call limit without getting an answer, should it:

**A) Return empty string "" - RECOMMENDED**  
Signals "no answer" clearly; handler.py will substitute "Contact Finance team".

**B) Return a specific message like "I need more steps to answer this"**  
Tells the user what happened but handler.py already has fallback logic.

**C) Return the last partial response from the model**  
Might be incomplete or confusing.

**D) Other (please describe)**

[Answer]:A

**Why I recommend A:** The handler already substitutes a proper message when reply is empty, so we don't need duplicate logic.

---

## Question 4: Tool error handling

When a tool call fails (e.g., MCP server error), should the agent:

**A) Record the error and let the model try to answer anyway - RECOMMENDED**  
The model can say "I couldn't retrieve that information."

**B) Stop immediately and return an error**  
Might fail on transient errors that could be worked around.

**C) Retry the tool call once**  
Adds complexity and delay.

**D) Other (please describe)**

[Answer]:A

**Why I recommend A:** The model can handle tool failures gracefully in its response, and the step will show what failed.

---

## Question 5: Multiple tool calls in one turn

If the model requests multiple tools in a single response (e.g., both search_handbook and get_my_expense_claims), should we:

**A) Call all requested tools before going back to the model - RECOMMENDED**  
More efficient; the model gets all results at once.

**B) Call them one at a time, returning to the model after each**  
More turns but simpler logic.

**C) Only call the first tool and ignore the rest**  
Prevents confusion but limits model capability.

**D) Other (please describe)**

[Answer]:A

**Why I recommend A:** Gemini can request multiple tools, and calling them all in one step is what tool_reply() expects (it takes a list).

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **Staff IDs are always E followed by exactly 3 digits** (from employees.csv format)
2. **The guard runs synchronously** (it's not async in handler.py)
3. **The agent runs async** (handler.py calls it via run_with_mcp)
4. **LangGraph version 1.2.16** is correct (as pinned in pyproject.toml)
5. **Model responses may contain tool requests, text, or both** (from model_tools.py structure)
6. **Each tool call gets the asker_id in _meta** (never in arguments, per mcp_runtime.py)

---

Please fill in your [Answer]: for each question, or tell me to proceed with the recommended options.
