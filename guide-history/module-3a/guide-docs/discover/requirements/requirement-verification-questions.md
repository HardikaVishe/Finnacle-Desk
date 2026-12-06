# Requirements Verification Questions - Module 3b

Before I write the requirements, I need to clarify a few design choices. Each question has options A to D and a last option for your own answer. I've marked my recommended choice with ★.

---

## Question 1: Staff ID Pattern Matching
The guard must refuse messages that name another employee's staff ID (like E012 or e012). How should it match staff IDs?

A. ★ **Use a regex that matches E or e, followed by digits (e.g., `\b[Ee]\d{3}\b`)** — Matches the actual format used in the data files and is case-insensitive as the task specifies.

B. **Only match uppercase E followed by digits** — Simpler but misses lowercase variants like "e012" which the task explicitly mentions.

C. **Check against the full employee list from employees.csv** — More precise but adds file I/O to every guard check and couples it to the data file.

D. **Match any letter followed by digits** — Too broad, could false-positive on things like "A1" or "B23".

Other (please describe):

[Answer]:A

---

## Question 2: What Counts as "Naming" Another Employee's ID?
When should the guard refuse? Should it refuse partial matches or only complete staff IDs?

A. ★ **Only refuse complete staff ID patterns with word boundaries** — The task examples are "E012" and "e012", which are complete IDs. This avoids false positives on things like "Phase E012" or "Section E".

B. **Refuse any mention of E followed by digits, even without word boundaries** — More cautious but could catch false positives.

C. **Also refuse if the message contains a name from employees.csv** — Not in scope; names are ambiguous and common.

D. **Only refuse if the message starts with 'show me' or 'get'** — Too narrow; people ask in many ways.

Other (please describe):

[Answer]:A

---

## Question 3: Edge Routing in LangGraph
After the model step, the edge should route to either the tool step or END. What's the routing logic?

A. ★ **If model requested tools AND ai_calls < MAX_AI_CALLS, go to tool step; otherwise END** — This enforces the 4-call limit and handles both the answer case and the loop case.

B. **If model requested tools, go to tool step; otherwise END** — Doesn't enforce the 4-call limit on its own.

C. **Always go to tool step if tools were requested, check limit inside the step** — The task says the edge routes; checking limits in a step means the model step runs but state doesn't update (LangGraph ignores state changes in edges).

D. **Go to END after exactly 4 AI calls, to tool step if fewer** — What if the model answers on call 2? This would route to tool step even without a tool request.

Other (please describe):

[Answer]:A

---

## Question 4: State Structure for the Agent
What should the agent's state TypedDict contain?

A. ★ **conversation (list of Content), tools (list of tool dicts), asker_id (str), reply (str), steps (list), ai_calls (int), tokens (dict with input/output/total), and tool_results (list)** — Covers everything the return dict needs plus what the nodes need to do their work.

B. **Just conversation and reply** — Too minimal; doesn't track AI calls for the limit, doesn't track steps or usage.

C. **Everything in A plus the session** — The session can't be pickled and doesn't belong in state; pass it as a config value.

D. **Separate state for each node** — LangGraph uses one shared state dict for the whole graph.

Other (please describe):

[Answer]:A

---

## Question 5: When to Stop the Agent
The agent must stop after 4 AI calls. If the model keeps asking for tools, what should the reply be?

A. ★ **Return reply as empty string "" and let handler.py substitute FINANCE_TEAM_REPLY** — The handler already has logic for empty replies: "I couldn't answer that here. Please contact the Finance team." No duplication.

B. **Return a custom message like "I reached my call limit"** — More informative but duplicates handler logic and adds a string the student didn't ask for.

C. **Raise an exception** — The handler catches it but then returns a generic error, losing context.

D. **Just return the last tool result as text** — Doesn't make sense; a tool result is data, not an answer.

Other (please describe):

[Answer]:A

---

## Question 6: Order of Steps
The return dict must include steps "in the order they happened." Should tool_step() be appended in the model_step or the tool_step node?

A. ★ **Append tool_step lines inside the tool_step node, after calling each tool** — Matches the actual order: AI call happens, then each tool call happens. The model_step appends ai_step, the tool_step appends tool_step entries.

B. **Append all steps in the model_step, predicting what the tool_step will do** — Breaks if tool_step changes or if a tool fails; steps would be wrong.

C. **Append all steps at the very end, after the graph finishes** — Loses the order if the graph stops mid-loop.

D. **Let the edge append steps** — The task says edges don't change state; LangGraph ignores changes made in edges.

Other (please describe):

[Answer]:A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **The staff ID pattern is E followed by exactly 3 digits** (based on employees.csv showing E012, E013, etc.).

2. **The guard should be case-insensitive** as the task explicitly mentions "e012" alongside "E012".

3. **The agent returns immediately if the guard refuses**, so the agent never sees a refused message (handler.py already does this check before calling the agent).

4. **The agent should use `invoke()` to run the graph synchronously** since handler.py and the tests don't use `ainvoke()` or async patterns in the agent module itself (mcp_runtime already handles async).

5. **Tool results are kept as the actual data returned**, not stringified, so handler.py can inspect them for citations.

6. **If a tool call fails, it should be recorded in tool_results with the exception** so the agent doesn't crash but the model can see the error and respond.

Please review the questions and assumptions. Fill in your `[Answer]:` for each question, or just say "approved" if the recommended choices (★) all work for you.
