# Execution plan — Module 2: RAG over the handbook

## Files that change

| File | What changes |
|---|---|
| `build_index.py` | Replace the `raise NotImplementedError` body of `split_into_rules()` |
| `handbook_search.py` | Replace the `raise NotImplementedError` bodies of `search()` and `found_rule_ids()` |

No other file is touched. `handler.py`, `main.py`, `gemini_client.py`, `ui/`, `tests/test_module2.py`,
`check.py`, and `ask.py` are all given and stay as they are.

---

## Work, in order

### Unit 1 — `split_into_rules()` in `build_index.py`

Use `RULE_ID_PATTERN.finditer(text)` to find every rule heading.
Each match gives the start position in the text, the rule ID (group 1), and the title (group 2).
The rule's text starts at the end of the heading line (`match.end()`) and ends at the start of
the next match (or at the end of the string for the last rule). Strip whitespace from that slice.
Build the dict: `rule_id`, `title`, `text`, `full_content`.

### Unit 2 — `search()` in `handbook_search.py`

1. Call `embed_question(question)` → a list of floats.
2. Call `open_collection()` → the Chroma collection.
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])`.
4. Zip the metadata dicts and distances from `result["metadatas"][0]` and `result["distances"][0]`.
5. For each pair build a passage dict from the metadata (`rule_id`, `title`, `text`, `source`) and add
   `score = max(0.0, 1.0 - distance)`.
6. Return the list (Chroma already returns them best-first).

### Unit 3 — `found_rule_ids()` in `handbook_search.py`

1. Build a set of the rule IDs that are in `passages`.
2. Find all IDs in `reply` with `RULE_ID.findall(reply)`.
3. Walk that list in order, keeping only IDs in the set, and de-duplicate (keep first occurrence).
4. Return the resulting list.

---

## Tests

Run `uv run pytest tests/test_module2.py` after Unit 1 finishes (the split tests), then again after
all three units are done (the search and found-IDs tests).

---

## What this plan does not do

- No new handbook rules, no changes to the embedding model or distance metric.
- No changes to `handler.py`'s citation or confidence logic (already written).
- No new UI, no new routes, no new dependencies.
