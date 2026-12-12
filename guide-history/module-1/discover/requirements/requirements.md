# Requirements — Module 1: the Gemini call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that
FinnacleDesk can send a question to Gemini and get back an answer, the real token counts, and the
time the call took. This is the only function that touches the Gemini API.

---

## Functional requirements

### FR-1 — One question in, one answer out
`call_gemini` must call `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and then
`client.models.generate_content(model=MODEL_NAME, contents=message_text,
config=types.GenerateContentConfig(system_instruction=system_instruction))`.
It must return a dict with:
- `reply`: the answer text, or `""` if the response contains no text.
- `usage_metadata`: `{"input_tokens": <prompt_token_count>, "output_tokens": <candidates_token_count>, "total_tokens": <total_token_count>}`, read directly from the response's `usage_metadata`; never estimated.
- `duration`: total wall-clock seconds (float) from the first attempt to the final result, including any retry waits.

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

### FR-2 — Retry on failure, give up after three attempts
If `generate_content` raises any exception, the function must try again, up to 3 attempts in total.
Between attempts it must wait using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`.
If all 3 attempts fail, it must raise `GeminiAPIError` with a short message.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

---

## Guardrails (what must never happen)

| What must never happen | How the code prevents it |
|---|---|
| The API key is printed, logged, or written to any file | The key is read with `os.getenv()` only; never stored in a variable that is logged or returned |
| Token counts are made up | They are read from `response.usage_metadata` attributes; there is no fallback value |
| More than 3 attempts are made | `stop_after_attempt(3)` is the hard ceiling |
| The given `@traceable` decorator is removed or changed | It stays on the line above `def call_gemini` as given |

---

## Scope
Only the body of `call_gemini()` in `gemini_client.py` changes. No other file is touched.
