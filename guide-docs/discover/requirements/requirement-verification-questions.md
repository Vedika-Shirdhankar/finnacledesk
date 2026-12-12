# Requirement Verification Questions — Module 1

These questions cover the only decisions where your answer changes what I build.
Mark your answer by replacing the `[ ]` next to your choice with `[x]`, or write in the Other field.
My recommended option is marked ★.

---

## Q1: What should `call_gemini()` return when Gemini's response has no text?

The response object has a `.text` attribute. Occasionally Gemini returns a finish reason (e.g. safety block)
with no text. The docstring says `reply` should be `""` in that case.

- [A] Return `""` as the reply and still return the real token counts. ★ (matches the docstring; handler.py handles empty replies gracefully)
- [B] Raise `GeminiAPIError` immediately on an empty reply.
- [C] Retry on an empty reply the same way we retry on an exception.
- [D] Other (please describe):

[Answer]:[A] Return "" as the reply and still return the real token counts.



---

## Q2: Should `duration` include the total wall-clock time across all retry attempts, or only the last successful call?

- [A] Total wall-clock time from first attempt to final result, including any waits between retries. ★ (most useful for cost/performance analysis; what LangSmith's "latency" column will show)
- [B] Only the time of the final successful call.
- [C] Other (please describe):

[Answer]: [A] Measure total wall-clock time from the first attempt to the final result, including waits between retries.

---

## Q3: The test `test_a_failure_is_retried` raises a plain `RuntimeError`. The retry decorator should catch all exceptions and retry. Should we catch every `Exception`, or only specific Gemini SDK exceptions?

- [A] Catch every `Exception` — simpler, matches what tenacity does by default, and the tests use plain `RuntimeError`. ★
- [B] Catch only `google.api_core.exceptions.GoogleAPIError` or similar SDK-specific types.
- [C] Other (please describe):

[Answer]:[A] Catch every Exception and retry.



---

## Assumptions I am making (no answer needed — tell me if any are wrong)

1. **Return-dict key names are fixed.** `handler.py` reads `result["reply"]`, `result["duration"]`, and `result["usage_metadata"]` with sub-keys `"input_tokens"`, `"output_tokens"`, `"total_tokens"`. I will not rename them.
2. **`@traceable` stays untouched.** The decorator is above the `def` line in the given file; I will not move or rewrap it.
3. **Only `gemini_client.py` changes.** No other given file will be touched.
4. **The retry waits are `wait_exponential(multiplier=1, min=1, max=4)` exactly** as the rules say, so the unit tests (which mock `time.sleep`) are not slowed down.
5. **The live test (`@pytest.mark.live`) is skipped** unless `RUN_LIVE=1` is set; I will not set that flag during the automated test run.
