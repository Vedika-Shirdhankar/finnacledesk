# Code generation plan — Module 2: RAG over the handbook

Each step has a checkbox. I tick it in the same message as I write the code for that step.

---

## Step 1 — `split_into_rules()` in `build_index.py`

- [x] Use `RULE_ID_PATTERN.finditer(text)` to collect all matches into a list.
- [x] Loop over the matches by index. For match `i`, the rule body starts at `match.end()`
      and ends at the start of match `i+1` (or the end of `text` for the last rule).
- [x] Strip the body, then build the dict:
      `rule_id = m.group(1)`, `title = m.group(2)`, `text = body`,
      `full_content = f"{rule_id} {title}\n\n{text}"`.
- [x] Return the list of dicts in handbook order.

**Why `finditer` and slicing?**  
The regex marks every heading's position. By knowing where heading `i` ends and where heading
`i+1` starts, we get each rule's body in one string slice — no splitting on newlines, no risk
of one rule's text bleeding into the next.

---

## Step 2 — `search()` in `handbook_search.py`

- [x] Call `embed_question(question)` to get the question vector.
- [x] Call `open_collection()` to get the Chroma collection.
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K,
      include=["metadatas", "distances"])`.
- [x] Zip `result["metadatas"][0]` and `result["distances"][0]`.
- [x] For each pair: copy `rule_id`, `title`, `text`, `source` from the metadata dict, then add
      `score = max(0.0, 1.0 - distance)`.
- [x] Return the list (Chroma returns results best-first; no re-sorting needed).

**Why `include=["metadatas", "distances"]`?**  
We only need those two fields. Omitting `documents` and `embeddings` keeps the response small
and avoids pulling the full text twice (it is already in `metadata["text"]`).

---

## Step 3 — `found_rule_ids()` in `handbook_search.py`

- [x] Build `found = {p["rule_id"] for p in passages}` — the set of IDs the search returned.
- [x] Call `RULE_ID.findall(reply)` to get every ID string the reply mentions, in order.
- [x] Walk that list: if the ID is in `found` and not yet in the output list, append it.
- [x] Return the output list.

**Why a set for `found` and a list for the output?**  
The set gives O(1) membership checks. The list preserves the reply's first-mention order and
naturally de-duplicates because we only append when the ID isn't already there.

---

## Step 4 — Run tests and verify

- [x] Run `uv run pytest tests/test_module2.py` and quote the summary line.
- [x] Run `uv run build_index.py` and confirm the last log line says "Rules indexed: 12".
- [x] Run `uv run check.py` and quote every output line.
- [x] (The `ask.py` live checks are for the student to run by hand at Finish.)
