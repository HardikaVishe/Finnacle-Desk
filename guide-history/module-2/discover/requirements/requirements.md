# Module 2 Requirements: RAG over the Finance handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company's handbook instead of from Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up IDs like FIN-099 that Gemini might invent.

## Functional requirements

### FR1: Parse the handbook into searchable rules
**What:** `split_into_rules()` in `build_index.py` splits the cleaned handbook text into 12 individual rule passages, one per rule.

**How:** Use the given `RULE_ID_PATTERN` regex (matches `### FIN-001 Meals` style headings after cleaning). Each rule has:
- `rule_id` — the ID from the heading, e.g. "FIN-001"
- `title` — the title from the heading, e.g. "Meals"  
- `text` — the paragraph(s) from the end of the heading to the start of the next heading (or document end), with leading/trailing whitespace trimmed
- `full_content` — the text that gets embedded: `f"{rule_id} {title}\n\n{text}"`

Section headings like "## Expense rules" are ignored (they don't match the pattern).

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. `uv run build_index.py` ends with "Rules indexed: 12".

---

### FR2: Find the closest rules by meaning
**What:** `search(question)` in `handbook_search.py` returns the TOP_K (5) handbook passages most similar to the question, ordered best-first by cosine similarity.

**How:** 
1. Convert the question to a vector using the given `embed_question()` (Gemini embeddings with task type RETRIEVAL_QUERY)
2. Open the Chroma collection using the given `open_collection()`
3. Query the collection with `query(query_embeddings=[...], n_results=TOP_K)`
4. For each result, calculate `score = max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance
5. Return a list of dicts with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (0 to 1)

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. The live test (`RUN_LIVE=1`) confirms real searches work.

---

### FR3: Show only real rule IDs as sources
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` extracts the rule IDs that Gemini's reply mentions AND that the search actually found, in the order the reply first mentions them.

**How:**
1. Find all rule IDs in the reply using the `RULE_ID` regex pattern (`[A-Z]+-\d{3}`)
2. Build a set of rule IDs from the passages the search returned
3. For each ID in the reply (in order), if it's in the search results (case-insensitive match) and not already in the output list, add it
4. Return the list (each ID appears at most once)

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

---

## Guardrails: What must never happen

### G1: A made-up rule ID must never be shown as a source
**Risk:** Gemini might hallucinate rule IDs like FIN-099 that don't exist in the handbook.

**How code prevents it:** `found_rule_ids()` only returns IDs that are present in the `passages` list (the actual search results). The ID is matched case-insensitively against the passages' `rule_id` field. If an ID isn't in the search results, it's never added to the output list.

**Test:** `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` passes, and `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

---

### G2: A rule's text must not swallow the next rule
**Risk:** If parsing is wrong, one rule's text could include the next rule's heading and content, losing a rule.

**How code prevents it:** `split_into_rules()` uses `RULE_ID_PATTERN.finditer()` to locate all rule headings. For each rule, the text is extracted from the end of its heading to the start position of the next heading (or the document end for the last rule). No overlap is possible.

**Test:** `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` checks that FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule).

---

### G3: Scores must always be between 0 and 1
**Risk:** Cosine distance values outside the expected range could produce invalid scores.

**How code prevents it:** `search()` clamps the score using `max(0, min(1, 1 - distance))`, guaranteeing the result is in [0, 1] regardless of what Chroma returns.

**Test:** `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

## How each requirement is tested

| Requirement | Test method | Expected result |
|-------------|-------------|-----------------|
| FR1: Parse handbook | Unit test with saved handbook | 12 rules, each with id/title/text/full_content. FIN-001 has "2,500", not "FIN-003". |
| FR2: Search by meaning | Unit test with fake embedder and 4-rule index | Closest rule first, scores descending, all in [0, 1]. |
| FR3: Real IDs only | Unit test with mock search and Gemini | Reply mentions FIN-001 and FIN-099; only FIN-001 returned. |
| G1: No made-up IDs | Integration test with handler | FIN-099 question shows no FIN-099 citation. |
| G2: No rule overlap | Unit test of FIN-001 text | Contains own content, stops before FIN-003. |
| G3: Valid scores | Unit test of search results | All scores pass `0.0 <= s <= 1.0`. |
| All together | `uv run build_index.py` and `uv run ask.py` | 12 rules indexed; meal question cites FIN-001. |
| Code quality | `uv run check.py` | All linting/type checks pass. |
