# Module 2 audit trail

## Start, 2026-12-06T09:05:33Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code, created guide-docs structure, started audit trail.
**Decision:** Starting Module 2, proceeding to Requirements stage.

## Requirements, 2026-12-06T09:07:48Z
**Student said:** "done with the answers"
**Done:** Student answered all six verification questions, all with option A (the recommended choices).
**Decision:** Proceeding to write requirements.md with the confirmed design.

## Requirements, 2026-12-06T09:08:52Z
**Student said:** "approved"
**Done:** Wrote requirements.md covering 3 functional requirements (parse, search, filter IDs) and 3 guardrails (no made-up IDs, no rule overlap, scores 0-1). All checklist items PASS.
**Decision:** Requirements approved. Proceeding to Execution plan.

## Execution plan, 2026-12-06T09:09:49Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md listing 3 functions to fill in 2 files, tests to run, and what won't change. All checklist items PASS.
**Decision:** Execution plan approved. Proceeding to Code generation plan.

## Code generation plan, 2026-12-06T09:11:07Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 8 steps: fill 3 functions, run unit tests, build index, test with ask.py, run check.py, write report. All checklist items PASS.
**Decision:** Code generation plan approved. Proceeding to Code and test run.

## Code and test run, 2026-12-06T09:15:14Z
**Student said:** "approved"
**Done:** Implemented 3 functions, all tests passed: pytest (6 passed, 1 skipped), build_index (12 rules), meal question (cites FIN-001), FIN-099 question (no citation), check.py (8/8). Wrote test report. All checklist items PASS.
**Decision:** Code and test run approved. Proceeding to Finish.

## Finish, 2026-12-06T09:15:25Z
**Module 2 completion summary:**

**What was built:** Three functions implementing RAG (retrieval-augmented generation) over the Finance handbook:
1. `split_into_rules()` in `build_index.py` — Parses the handbook into 12 rule passages
2. `search()` in `handbook_search.py` — Finds the 5 closest rules using embeddings and cosine similarity
3. `found_rule_ids()` in `handbook_search.py` — Filters rule IDs to show only those the search found

**How it works:** When a user asks a Finance question, the desk now searches the handbook for the most relevant rules, gives those passages to Gemini as context, and shows only the rules the search actually found as sources. Made-up rule IDs like FIN-099 are never shown.

**What was tested:**
- Unit tests: 6 passed, 1 skipped (all three functions tested with fake data)
- Index building: 12 rules indexed from the handbook
- Real questions: Meal question cites FIN-001; FIN-099 question shows no citation
- Code quality: All 8 checks passed

**Documents created:**
- `guide-docs/discover/requirements/requirement-verification-questions.md` — 6 design questions, all answered with option A
- `guide-docs/discover/requirements/requirements.md` — 3 functional requirements, 3 guardrails, test methods
- `guide-docs/discover/plans/execution-plan.md` — 3 functions to fill, tests to run, what won't change
- `guide-docs/build/plans/code-generation-plan.md` — 8 steps with checkboxes (all ticked)
- `guide-docs/build/test-report.md` — Test results with real output quotes, success criteria verification

**Files changed:**
- `build_index.py` — Filled `split_into_rules()` (40 lines)
- `handbook_search.py` — Filled `search()` (37 lines) and `found_rule_ids()` (19 lines)

**Success criteria met:**
1. ✅ `uv run pytest tests/test_module2.py` — 6 passed, 1 skipped
2. ✅ `uv run build_index.py` — Ends with "Rules indexed: 12"
3. ✅ Meal question cites FIN-001, shows only FIN-001
4. ✅ FIN-099 question shows no citation for FIN-099
5. ✅ `uv run check.py` — 8/8 checks passed

**Ready for commit.** Waiting for student's commit message.
