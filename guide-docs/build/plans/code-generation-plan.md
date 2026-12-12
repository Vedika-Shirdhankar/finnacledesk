# Code Generation Plan — Module 1

## Steps

- [x] **Step 1 — Define the inner attempt function**
  Write a nested function `_attempt()` (or inline with tenacity's `@retry` decorator directly on
  `call_gemini`) that:
  - Creates `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
  - Calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
  - Returns the raw response object.

- [x] **Step 2 — Wrap with tenacity retry**
  Apply `tenacity.retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.
  Any exception from `_attempt()` triggers a retry. After 3 failures tenacity raises its own
  `RetryError`; catch that and re-raise as `GeminiAPIError("Gemini did not respond after 3 attempts.")`.

- [x] **Step 3 — Measure wall-clock duration**
  Record `start = time.time()` before the first attempt. After success, set
  `duration = time.time() - start`. This covers all retries and waits.

- [x] **Step 4 — Read token counts from the response**
  Read `response.usage_metadata.prompt_token_count`, `candidates_token_count`, and
  `total_token_count`. Map them to `input_tokens`, `output_tokens`, `total_tokens`.
  No fallback values.

- [x] **Step 5 — Read the reply text safely**
  Use `getattr(response, "text", "") or ""` so that a safety-blocked response with no text
  returns `""` rather than raising `AttributeError`.

- [x] **Step 6 — Return the dict**
  Return `{"reply": reply, "usage_metadata": {...}, "duration": duration}`.

- [x] **Step 7 — Run the tests**
  Run `uv run pytest tests/test_module1.py` and confirm all non-live tests pass.

- [x] **Step 8 — Run ask.py and check.py**
  Run `uv run ask.py "What is FinnacleDesk?" --as E012` and `uv run check.py`.
  Quote the real output.
