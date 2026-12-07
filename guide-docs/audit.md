# Module 4 Audit Trail

## Start, 2026-12-07T09:46:33Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md. Read claim_rules.py, claim_decision.py, test_module4.py, rule_card.csv, and module-4 checklist.

**Decision:** Starting Module 4. The existing receipt flow and AI reading are already working. My job is to fill in decide_claim() with three rules in pure Python: meal limit by grade (FIN-001), 30-day deadline (FIN-003), and duplicate detection (FIN-008).

## Requirements (questions), 2026-12-07T09:48:12Z
**Student said:** "done with the answers"
**Done:** Read the student's answers to all six questions
**Decision:** All answers are A (the recommended options). Proceeding to write requirements.md.

## Requirements (approval), 2026-12-07T09:49:04Z
**Student said:** "approved"
**Done:** Wrote requirements.md covering the goal, five functional requirements (FR1-FR5), three guardrails (GR1-GR3), and test approach. Verified against checklist: all four items PASS.
**Decision:** Requirements approved. Proceeding to execution plan.

## Execution plan (approval), 2026-12-07T09:50:24Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md covering the single file to change (claim_rules.py), tests to run, and what will not be done. Verified against checklist: both items PASS.
**Decision:** Execution plan approved. Proceeding to code generation plan.

## Code generation plan (approval), 2026-12-07T09:51:12Z
**Student said:** "yes"
**Done:** Wrote code-generation-plan.md with seven steps: parse date, build duplicate set, check FIN-001/003/008, determine decision, return result. Verified against checklist: all three items PASS.
**Decision:** Code generation plan approved. Proceeding to implement the code.

## Code and test run (approval), 2026-12-07T09:54:37Z
**Student said:** "yes"
**Done:** Implemented decide_claim() with all seven steps. Ran tests: 11/11 module 4 tests passed, 43/43 total tests passed, RC-14 integration test approved automatically (AUTO-001), check.py 8/8 passed. All checklist items PASS.
**Decision:** Code and test run complete. Student has done the manual checks. Proceeding to Finish.

## Finish, 2026-12-07T09:54:50Z
**Student said:** "yes"
**Done:** Module 4 complete. Implemented decide_claim() with three rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) in pure Python. The function uses a set-based duplicate lookup with normalized vendors (uppercase, collapsed spaces), compares dates as date objects, and returns a full audit trail. All tests pass: 11/11 module tests, 43/43 total tests, RC-14 integration approved (AUTO-001), check.py 8/8 passed.
**Decision:** Ready to stage files and commit when the student provides the commit message.
