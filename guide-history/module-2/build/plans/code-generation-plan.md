# Module 2 Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
- [x] Calculate text slice: from end of current heading to start of next heading (or document end)
- [x] Strip whitespace from the text slice
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with all four fields to the results list
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `ids[0]`, `metadatas[0]`, and `distances[0]` from the result
- [x] Loop through the results (zip ids, metadatas, distances)
- [x] For each result, calculate `score = max(0, min(1, 1 - distance))`
- [x] Build dict with `rule_id`, `title`, `text`, `source` from metadata, plus `score`
- [x] Return the list of passage dicts

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- [x] Build a set of lowercase rule IDs from passages: `{p["rule_id"].lower() for p in passages}`
- [x] Initialize empty result list
- [x] Loop through each ID found in the reply
- [x] Check if `id.lower()` is in the passages set AND not already in result list
- [x] If yes, append the ID (original case) to result list
- [x] Return the deduplicated, ordered list

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Quote the pytest summary line

## Step 5: Build the index with real handbook
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Quote the final output lines

## Step 6: Test with real questions through ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 is cited
- [x] Verify only rules the reply mentions are shown as citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 is NOT shown as a citation

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify every line passes
- [x] Quote the final summary

## Step 8: Write test report
- [x] Document test results with real output quotes
- [x] Confirm all success criteria are met
