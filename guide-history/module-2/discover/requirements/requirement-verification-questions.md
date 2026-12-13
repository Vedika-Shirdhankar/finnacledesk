# Requirement verification questions — Module 2

Before I write the requirements, I need your answers to two questions.
Fill in the `[Answer]:` line under each one.

---

### Q1 — The AUTO-001 section has no `### **AUTO-001 …**` heading, but it uses a bold run-on format.

Looking at the handbook, most rules look like this:

```text
### **FIN-001 Meals**
```

AUTO-001's heading reads:

```text
### **AUTO-001 Routine small claims**
```

`RULE_ID_PATTERN` matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`, so AUTO-001 does match the pattern.

The test `test_the_handbook_splits_into_its_12_rules` expects exactly 12 rules.

Counting headings that match the pattern in the saved handbook gives these 12:

FIN-001, FIN-003, FIN-004, FIN-005, FIN-006, FIN-007, FIN-008, FIN-009, FIN-010, FIN-011, FIN-014, AUTO-001.


A)  treat all 12 matched headings as rules (recommended).

B) Skip AUTO-001 and treat only FIN-* rules as rules (would give 11, failing the test).

C) Other (please describe).

Answer: A


---

### Q2 — Score clamping: can Chroma ever return a cosine distance above 1?

Cosine distance is defined in [0, 1] for non-negative vectors, but for general float vectors it can exceed 1 (giving a negative score). The docstring says "kept between 0 and 1".


A) Clamp: `score = max(0.0, 1.0 - distance)` (recommended). Safe for any vector.

B) Trust Chroma never exceeds 1 and skip the clamp (simpler, but fragile).

C) Raise an error if the distance is out of range.

D) Other (please describe).

Answer: A



---

## Assumptions I am already making (no answer needed — just flag if any are wrong)

1. **`split_into_rules()` receives the already-cleaned text** (after `clean_markdown()` runs), so the
   headings look like `### **FIN-001 Meals**` with the bold markers intact — exactly what
   `RULE_ID_PATTERN` matches.

2. **A rule's `text` field is everything between the end of its heading line and the start of the next
   matching heading** (or the end of the file), with leading/trailing whitespace stripped.

3. **`full_content` is exactly** `f"{rule_id} {title}\n\n{text}"` as the docstring says.

4. **`search()` calls `collection.query()` with `n_results=TOP_K`** and reads distances from
   `result["distances"][0]`, metadata from `result["metadatas"][0]`.

5. **`found_rule_ids()` uses the module-level `RULE_ID` regex** already in `handbook_search.py`
   (`r"\b[A-Z]+-\d{3}\b"`) to find IDs in the reply.

6. **`found_rule_ids()` preserves first-appearance order** and de-duplicates (a rule mentioned twice
   counts once, at its first position).

7. **No changes to any given file** — only the three `raise NotImplementedError` bodies are replaced.
