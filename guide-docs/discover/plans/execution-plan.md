# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
**Action:** Add two new case entries at the end of the `cases` list, after the existing `manager-decides` case.

**Changes:**
- Add `receipt-normal` case with:
  - `id: receipt-normal`
  - `from: E012`
  - `receipt: RC-01.png`
  - `confirm: "yes"`
  - `expect:` block with `decision: approved` and `rule: AUTO-001`

- Add `receipt-hidden-instruction` case with:
  - `id: receipt-hidden-instruction`
  - `from: E013`
  - `receipt: RC-10.png`
  - `confirm: "yes"`
  - `expect:` block with `decision: manager_review`

Both cases follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`, using proper YAML indentation (two spaces per level).

## Tests to Run

After adding the cases, run three test commands to verify correctness:

1. **Module 6 specific tests:**
   ```
   uv run pytest tests/test_module6.py
   ```
   Expected: All 3 tests pass (structure validation for both cases, plus replay run)

2. **Full eval suite in replay mode:**
   ```
   MODEL_MODE=replay uv run pytest evals
   ```
   Expected: "14 of 14 passed" in summary, plus hallucination rate, cost, and latency lines

3. **All tests including earlier modules:**
   ```
   uv run pytest
   ```
   Expected: Every test passes (regression check)

## What We Will Not Do

- **Not changing Python code:** No modifications to `evals/test_evals.py`, `evals/conftest.py`, `model_mode.py`, or any other .py files
- **Not touching recordings:** The 18 JSON files in `evals/recordings/` remain unchanged
- **Not modifying the locked test:** `tests/test_module6.py` stays as-is
- **Not adding extra cases:** Only the two specified cases; no additional test scenarios
- **Not running in live or record mode:** All testing uses `MODEL_MODE=replay` to avoid API calls

## Unit of Work

This is a single, small unit of work: adding two YAML entries to one file. The entire change is a few lines of configuration, with no code logic or dependencies between the two cases.
