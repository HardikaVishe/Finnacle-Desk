# Module 2 Test Report

## Summary
All tests passed. The three functions (`split_into_rules()`, `search()`, `found_rule_ids()`) work correctly, the index builds with 12 rules, real questions cite the correct rules, and made-up rule IDs are never shown as sources.

## Test results

### 1. Unit tests (locked test file)
**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ PASS — 6 passed, 1 skipped

**Output:**
```
======================== 6 passed, 1 skipped in 1.78s =========================
```

The live test was skipped as expected (requires `RUN_LIVE=1`). All other tests passed:
- `test_the_handbook_splits_into_its_12_rules` — Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` — Verified FIN-001 has correct content, stops before FIN-003
- `test_the_closest_rule_comes_first` — Verified best match first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` — Verified scores descending and in [0, 1]
- `test_only_rule_ids_the_search_found_are_kept` — Verified filtering works
- `test_a_made_up_rule_is_never_shown_as_a_source` — Verified FIN-099 not shown when reply mentions it

---

### 2. Build index
**Command:** `uv run build_index.py`

**Result:** ✅ PASS — Index built with 12 rules

**Final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

---

### 3. Real question: Meal limit
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS — FIN-001 cited, only FIN-001 shown

**Reply excerpt:**
```json
"reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The limits per meal (the whole bill) are:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)"
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

The reply mentions FIN-001 and HR-017. Only FIN-001 appears in citations because:
- FIN-001 was found by the search (score 0.72)
- HR-017 was not in the top 5 search results, so it's filtered out by `found_rule_ids()`

This is correct behavior: only rules the search actually found are shown as sources.

---

### 4. Real question: Made-up rule FIN-099
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ PASS — FIN-099 NOT cited

**Reply:**
```json
"reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this."
```

**Citations:** None (no "citations" field in response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

Perfect! Gemini correctly stated that FIN-099 is not covered in the handbook, and the system shows no citation for it. The confidence level is "unsure" because no rule IDs were cited.

---

### 5. Code quality checks
**Command:** `uv run check.py`

**Result:** ✅ PASS — All 8 checks passed

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed:
- Environment variables configured
- Web endpoints working
- Chat API returning correct structure
- Gemini integration working
- LangSmith tracing configured
- Handler returning replies
- Handbook index exists

---

## Success criteria verification

| Criterion | Status | Evidence |
|-----------|--------|----------|
| 1. `uv run pytest tests/test_module2.py` passes | ✅ PASS | "6 passed, 1 skipped in 1.78s" |
| 2. `uv run build_index.py` ends with "Rules indexed: 12" | ✅ PASS | "Rules indexed: 12" in final output |
| 3. Meal question cites FIN-001, shows only named rules | ✅ PASS | Reply mentions FIN-001, citations list shows only FIN-001 |
| 4. FIN-099 question shows no citation for FIN-099 | ✅ PASS | No "citations" field in response, confidence is "unsure" |
| 5. `uv run check.py` passes every line | ✅ PASS | "8/8 checks passed" |

---

## How the three functions work

### `split_into_rules()` (build_index.py)
**Purpose:** Parse the cleaned handbook into 12 individual rule passages.

**How it works:**
1. Uses `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### FIN-001 Meals")
2. Extracts rule_id (group 1) and title (group 2) from each match
3. For each rule, slices text from the end of its heading to the start of the next heading
4. Strips whitespace and builds `full_content = f"{rule_id} {title}\n\n{text}"`
5. Returns list of dicts with all four fields

**Example:** FIN-001 gets title "Meals" and text starting with "A meal for FinWorks staff only..." and stopping before "### FIN-003".

---

### `search()` (handbook_search.py)
**Purpose:** Find the TOP_K (5) closest handbook passages to a question.

**How it works:**
1. Calls `embed_question()` to convert the question to a vector using Gemini embeddings
2. Calls `open_collection()` to get the Chroma collection
3. Queries Chroma with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. For each result, calculates `score = max(0, min(1, 1 - distance))` to convert cosine distance to similarity score
5. Returns list of passage dicts with rule_id, title, text, source, and score

**Example:** "What is my meal limit?" finds FIN-001 with score 0.72 (fairly similar), plus 4 other rules with lower scores.

---

### `found_rule_ids()` (handbook_search.py)
**Purpose:** Filter rule IDs from Gemini's reply to only those the search actually found.

**How it works:**
1. Uses `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
2. Builds a set of lowercase rule IDs from the passages for case-insensitive matching
3. For each ID in the reply, checks if it's in the passages set
4. Adds it to result list only if found and not already added (deduplication)
5. Returns deduplicated, ordered list

**Example:** Reply mentions "FIN-001" and "HR-017". Search found FIN-001 but not HR-017. Result: `["FIN-001"]`.

---

## Conclusion

All three functions work correctly. The desk now answers questions from the company handbook instead of Gemini's general knowledge, and only real rule IDs found by the search are shown as sources. Made-up IDs like FIN-099 are never displayed, meeting the guardrail requirement.
