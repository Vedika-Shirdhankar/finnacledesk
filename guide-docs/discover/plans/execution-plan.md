# Execution Plan — Module 1

## File changes
| File | Action |
|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()` only. The decorator, imports, `MODEL_NAME`, and `GeminiAPIError` are untouched. |

All other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) are not changed.

## Implementation order
1. Write the retry wrapper using tenacity (`stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`).
2. Inside it: record `start_time`, call `genai.Client` and `generate_content`, read `usage_metadata`, build and return the dict.
3. On exhausted retries: raise `GeminiAPIError`.

## Tests to run
1. `uv run pytest tests/test_module1.py` — six tests, live test skipped.
2. `uv run ask.py "What is FinnacleDesk?" --as E012` — real Gemini call; usage counts must be > 0.
3. `uv run check.py` — every line must print PASS.

## What I will not do
- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, or any test file.
- No logging of the API key.
- No extra features beyond what the docstring and rules specify.
