# Requirements — Module 2: RAG over the handbook

## Goal

The desk answers Finance questions from the company handbook instead of from Gemini's memory.
Every answer must cite only rules that the handbook search actually found, so the Finance team
can verify it. A rule ID Gemini invents (e.g. FIN-099) must never appear as a source.

---

## Functional requirements

### FR-1 Split the handbook into rules

`split_into_rules(text)` in `build_index.py` splits the cleaned handbook text into exactly one
passage per rule heading that matches `RULE_ID_PATTERN`.

- Each passage is a dict with `rule_id`, `title`, `text`, and
  `full_content = f"{rule_id} {title}\n\n{text}"`.
- A rule's `text` runs from the end of its heading line to the start of the next matching
  heading (or to the end of the file), with leading/trailing whitespace stripped.
- No rule's text includes any part of the next rule.
- The handbook has 12 such headings (FIN-001 through FIN-014 with gaps, plus AUTO-001);
  the function returns all 12 in handbook order.

**How it is tested:** `test_the_handbook_splits_into_its_12_rules` checks `len == 12` and
that every ID matches `[A-Z]+-\d{3}`. `test_each_rule_has_its_id_title_and_text` checks
FIN-001's title, that "2,500" is in its text, that "FIN-003" is not in its text, and that
`full_content` starts with "FIN-001 Meals".

---

### FR-2 Search by meaning

`search(question)` in `handbook_search.py` returns at most `TOP_K` (5) passages, ordered
best-first. Each passage is a dict with `rule_id`, `title`, `text`, `source`, and `score`.

- `score` is `max(0.0, 1.0 − cosine_distance)`, where `cosine_distance` comes from Chroma.
  It is always in `[0.0, 1.0]`.
- The function uses the given `embed_question()` and `open_collection()` helpers; it does not
  call the Gemini API itself.

**How it is tested:** `test_the_closest_rule_comes_first` sends a fake question whose embedding
points directly at FIN-003 and checks that FIN-003 is `passages[0]` with `score > 0.99`.
`test_passages_are_best_first_with_all_their_fields` checks descending scores, all fields
present, all scores in `[0, 1]`, and `len ≤ TOP_K`.

---

### FR-3 Return only found rule IDs

`found_rule_ids(reply, passages)` in `handbook_search.py` returns the rule IDs that appear
in `reply` **and** in `passages`, in the order the reply first names them.

- An ID not in `passages` (e.g. FIN-099 invented by Gemini) is never returned.
- An ID mentioned more than once counts once, at its first position.
- No AI call is made; this is plain Python using the `RULE_ID` regex already in the module.

**How it is tested:** `test_only_rule_ids_the_search_found_are_kept` checks that FIN-099 is
excluded and FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source` runs the full
`handler.handle()` path with a mock that returns FIN-001 and FIN-011, then checks that the
response's `citations` list contains only FIN-001 (the only real one the reply names) and that
`confidence.level == "verified"`.

---

## Guardrails — what must never happen

| What must never happen | How the code enforces it |
|---|---|
| A made-up rule ID appears as a citation | `found_rule_ids()` filters to IDs in `passages` only |
| One rule's text includes the next rule's content | `split_into_rules()` ends each rule at the next heading |
| A negative or >1 score reaches the caller | Score is clamped with `max(0.0, 1.0 − distance)` |

---

## Scope

Only these three function bodies change. No other file is modified.
