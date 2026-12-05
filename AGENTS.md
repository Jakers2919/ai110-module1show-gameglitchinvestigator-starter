# AGENTS

This repository is a small educational bug-fix project for a number-guessing game built with Streamlit.

## Start here

- Project overview: [README.md](README.md)
- App UI: [app.py](app.py)
- Game logic to keep pure and testable: [logic_utils.py](logic_utils.py)
- Existing tests: [tests/test_game_logic.py](tests/test_game_logic.py)

## Core workflow

1. Install dependencies:
   - `python3 -m pip install -r requirements.txt`
2. Run the app locally:
   - `python -m streamlit run app.py`
3. Run the automated checks:
   - `pytest`

## Repo conventions

- Keep UI concerns in [app.py](app.py) and reusable game logic in [logic_utils.py](logic_utils.py).
- Prefer pure functions for validation, comparison, and score updates so they are easy to test.
- Follow the bug-fix mission in [README.md](README.md): the app intentionally has state and hint logic problems.
- If debugging Streamlit behavior, check session state lifetime and rerun behavior before changing interface structure.
- If a logic fix changes behavior, update or add tests in [tests/test_game_logic.py](tests/test_game_logic.py) to confirm the fix.

## Expected project behavior

- The game should let the user guess within a valid range for the selected difficulty.
- The app should not reset the secret number unexpectedly between button clicks.
- Hint messages should be accurate (`Too High` vs `Too Low` vs `Win`).
- Score updates should follow the project rules described in the README and app logic.

## Guardrails

- Do not add unrelated frameworks or dependencies unless the task explicitly requires them.
- Keep fixes focused on the described bug and the related tests.
- Prefer small, testable changes over large refactors.
