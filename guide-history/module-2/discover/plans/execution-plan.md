# Module 2 Execution Plan

## Files to change

### 1. `build_index.py` — Implement `split_into_rules()`
**What:** Fill the function that parses the cleaned handbook text into 12 rule passages.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (positions and groups)
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, slice text from the end of its heading to the start of the next heading
- Strip whitespace and build the `full_content` string
- Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**Test:** `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`

---

### 2. `handbook_search.py` — Implement `search()`
**What:** Fill the function that finds the TOP_K closest handbook passages to a question.

**How:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract `ids`, `metadatas`, and `distances` from the result
- For each result, build a dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list (already best-first from Chroma)

**Test:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`

---

### 3. `handbook_search.py` — Implement `found_rule_ids()`
**What:** Fill the function that filters rule IDs from the reply to only those the search found.

**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of lowercase rule IDs from the passages: `{p["rule_id"].lower() for p in passages}`
- Iterate through the found IDs in order; for each one:
  - Check if its lowercase version is in the passages set
  - If yes and not already in the result list, append it (preserving original case from reply)
- Return the deduplicated, ordered list

**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`

---

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module2.py` (the locked tests that verify the three functions)
2. **Build index:** `uv run build_index.py` (should end with "Rules indexed: 12")
3. **Real question:** `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
4. **Made-up ID:** `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no FIN-099 citation)
5. **Code quality:** `uv run check.py` (all lines pass)

---

## What I will NOT do

- Change the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`
- Modify `handler.py`, `main.py`, or the UI
- Change the locked test file `tests/test_module2.py`
- Add extra features beyond the three functions (I'll suggest any ideas at Finish)
- Change the pinned library versions (chromadb stays at 1.5.9)

---

## Summary

This is a small, focused module: three functions in two files. The work is split into one unit per function, tested individually, then verified end-to-end with the real desk. The given infrastructure (download, embed, store, handler) stays unchanged.
