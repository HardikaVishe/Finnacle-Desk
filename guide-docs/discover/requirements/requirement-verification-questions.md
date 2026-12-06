# Module 2 Requirements: Verification Questions

Before I write the requirements document, I need to clarify a few design decisions. Please answer these questions to help me understand exactly what you want.

## 1. How should `split_into_rules()` handle the section headings?

The handbook has level-2 headings like "## **Expense rules**" and level-3 headings for individual rules like "### **FIN-001 Meals**". Should the section headings be:

A. **Ignored completely** (only extract the 12 rule paragraphs that match the pattern)  
B. Included as separate passages in the index  
C. Merged into the rule text that follows them  
D. Other (please describe)

**Recommended:** A — The section headings are organizational structure and don't match `RULE_ID_PATTERN`, so we skip them. Each rule is self-contained.

**Reason:** The pattern only matches level-3 headings with rule IDs. Section headings don't add searchable content.

[Answer]:A

---

## 2. What should happen if Chroma returns a negative distance?

Cosine distance should be 0 to 2, but implementations can vary. When we calculate `score = 1 - distance`, should we:

A. **Clamp the score to [0, 1]** using `max(0, min(1, score))`  
B. Trust that Chroma always returns valid distances and use `1 - distance` directly  
C. Raise an error if the score is outside [0, 1]  
D. Other (please describe)

**Recommended:** A — Defensive programming. Clamp the score to guarantee it's always between 0 and 1.

**Reason:** The requirements say the score must be from 0 to 1, so we enforce it.

[Answer]:A

---

## 3. How should `found_rule_ids()` handle duplicate mentions?

If Gemini's reply says "Per FIN-001... and later FIN-001 again", should the returned list:

A. **Include FIN-001 only once** (deduplicated, keeping the first mention's position)  
B. Include FIN-001 twice (every occurrence)  
C. Other (please describe)

**Recommended:** A — Each rule ID appears at most once, in the order it first appears in the reply.

**Reason:** The desk shows each source once. Repeating the same ID doesn't add information.

[Answer]:A

---

## 4. Should `found_rule_ids()` be case-sensitive?

If the reply says "fin-001" (lowercase) but the search found "FIN-001" (uppercase), should we:

A. **Match case-insensitively** (fin-001 matches FIN-001)  
B. Match exactly (fin-001 does not match FIN-001)  
C. Other (please describe)

**Recommended:** A — Match case-insensitively, since rule IDs have a standard format and Gemini might vary the case.

**Reason:** The rule is about whether the ID is real, not about its capitalization.

[Answer]:A

---

## 5. What if `search()` is called but the index doesn't exist?

The given `open_collection()` raises `FileNotFoundError` if the index is missing. Should `search()`:

A. **Let the exception bubble up** (the caller handles it)  
B. Catch it and return an empty list  
C. Catch it and log a warning, then return an empty list  
D. Other (please describe)

**Recommended:** A — Let the exception bubble up. The given code already raises this, and `handler.py` already has error handling.

**Reason:** The existing code expects this behavior, and the handler wraps the search in a try-except.

[Answer]:A

---

## 6. Should the full_content in `split_into_rules()` preserve the original heading format?

The handbook has headings like `### **FIN-001 Meals**` (with bold markers). After cleaning, they become `### FIN-001 Meals`. Should `full_content` be:

A. **"{rule_id} {title}\n\n{text}"** without the heading prefix (e.g., "FIN-001 Meals\n\n...")  
B. "### {rule_id} {title}\n\n{text}" (with the heading prefix)  
C. Other (please describe)

**Recommended:** A — The docstring specifies this format exactly. It's clean and focused on the content.

**Reason:** The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`.

[Answer]:A

---

## Assumptions

Based on the code and tests, I'm making these assumptions:

1. **The cleaned handbook has exactly 12 rules** that match `RULE_ID_PATTERN`.
2. **Each rule starts with a level-3 heading** (`### FIN-001 Title`) after cleaning.
3. **A rule's text ends where the next level-3 heading starts** (or at the end of the document).
4. **Chroma returns the `distances` field** in its query results, which we convert to scores.
5. **The TOP_K constant** (5) might return fewer results if the handbook has fewer than 5 rules, but we have 12.
6. **The RULE_ID pattern** (`[A-Z]+-\d{3}`) matches IDs like FIN-001, AUTO-001, HR-017, etc.

Please confirm these are correct, or let me know what I've misunderstood.
