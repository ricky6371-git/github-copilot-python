# Sudoku Game

## 1. Project Title

Sudoku Game

## 2. Project Overview

A modular Flask Sudoku application. It generates uniquely solvable 9×9 puzzles, provides three clue-count levels, validates moves, and includes hints, a timer, a browser-local leaderboard, persistent themes, and responsive layouts.

## 3. Application Screenshots

Screenshots are genuine project captures stored in [`Screenshots/`](Screenshots/).

![Sudoku game in dark mode](Screenshots/dark_mode.png)

![Alternating 3×3 subgrid backgrounds](Screenshots/alternating_subgrids.png)

![Completed game and leaderboard](Screenshots/leaderboard_completion.png)

## 4. Features

- Randomized backtracking generation with exactly one solution per puzzle.
- Easy, Medium, and Hard puzzles with exact clue counts.
- Read-only original clues and hinted cells.
- Real-time row, column, and 3×3 conflict feedback; Check Solution marks incorrect entered values.
- Automatic completion detection, congratulations, and a timestamp-based timer.
- One-cell hints, with the answer kept server-side except for the returned hint.
- Top 10 leaderboard stored in browser `localStorage`.
- Light/dark themes, keyboard-accessible controls, and responsive layouts.

## 5. Technology Stack

- Python 3.8+ (verified minimum), Flask, Pytest, and pytest-cov.
- HTML, CSS, and vanilla JavaScript; Node.js built-in test runner.
- `uv` for Python virtual environment and dependency management.
- Browser `localStorage` for leaderboard and theme preferences.

The Python dependencies are listed in [`starter/requirements.txt`](starter/requirements.txt). The repository has no `pyproject.toml`, `uv.lock`, or `package.json`; install Python packages from `requirements.txt`, and no npm installation is required.

### Python compatibility and evaluator feedback

The Udacity evaluator reported `TypeError: 'type' object is not subscriptable`
at `Board = list[list[int]]` in `starter/sudoku/board.py`. Built-in collection
generics for annotations were introduced in Python 3.9 (PEP 585), and this
type-alias assignment is evaluated when the module loads, so Python 3.8 raises
that error. The board alias now uses `typing.List[List[int]]`; other built-in
generic annotations and Python 3.10 union expressions use compatible
`typing` forms such as `Dict`, `Tuple`, `Optional`, and `Set`. `TypeGuard` and
`TypedDict` are imported from `typing_extensions` for cross-version support.

The application and its Python regression suite were verified on Python 3.8.20
and Python 3.11.5.

## 6. Project Architecture

- [`starter/app.py`](starter/app.py) creates the Flask app, configures its signing key, and registers the game routes.
- [`starter/routes/game.py`](starter/routes/game.py) implements `/`, `/new`, `/validate`, `/hint`, and `/check`. It validates API inputs and returns only the puzzle or a single hint, never the full solution.
- [`starter/services/game_state.py`](starter/services/game_state.py) stores each active game by an opaque browser-session identifier.
- [`starter/sudoku/board.py`](starter/sudoku/board.py), [`starter/sudoku/generator.py`](starter/sudoku/generator.py), [`starter/sudoku/solver.py`](starter/sudoku/solver.py), and [`starter/sudoku/validator.py`](starter/sudoku/validator.py) separate board helpers, generation, solution counting, and validation.
- [`starter/sudoku_logic.py`](starter/sudoku_logic.py) is a compatibility facade for the Sudoku API.
- [`starter/static/main.js`](starter/static/main.js) coordinates the board and game requests. The timer, leaderboard, theme controller, and styles live in separate files under [`starter/static/`](starter/static/).
- [`starter/templates/index.html`](starter/templates/index.html) defines the accessible page structure.
- [`starter/tests/`](starter/tests/) contains the Pytest route/logic suites and JavaScript unit tests.

### Game-state isolation

Flask’s signed session cookie holds a random opaque identifier; the puzzle, solution, difficulty, and hint state remain in server memory. A `GameStateStore` keeps sessions separate and expires inactive entries after 24 hours. `FLASK_SECRET_KEY` can provide a stable signing key; otherwise, a random key is generated at startup.

## 7. Repository Directory Structure

```text
.
├── .github/
│   └── copilot-instructions.md
├── instructions.md
├── Screenshots/
├── starter/
│   ├── app.py
│   ├── requirements.txt
│   ├── routes/
│   │   └── game.py
│   ├── services/
│   │   └── game_state.py
│   ├── static/
│   │   ├── leaderboard.js
│   │   ├── main.js
│   │   ├── styles.css
│   │   ├── theme.js
│   │   └── timer.js
│   ├── sudoku/
│   │   ├── board.py
│   │   ├── generator.py
│   │   ├── solver.py
│   │   └── validator.py
│   ├── templates/
│   │   └── index.html
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_app.py
│   │   ├── test_sudoku_logic.py
│   │   ├── test_leaderboard.js
│   │   ├── test_theme.js
│   │   └── test_timer.js
│   └── sudoku_logic.py
├── CODEOWNERS
├── LICENSE.txt
└── README.md
```

## 8. Installation and Environment Setup

In Windows PowerShell, install `uv` if needed (for example, with `winget install --id astral-sh.uv -e`), then run these commands from the repository root:

```powershell
Set-Location C:\path\to\github-copilot-python
uv venv --python 3.8.20 .venv38
uv pip install --python .venv38\Scripts\python.exe -r starter\requirements.txt
```

Activation is not required. To use a persistent Flask session-signing key, set it in the current PowerShell session before starting the app:

```powershell
$env:FLASK_SECRET_KEY = "<your-private-random-value>"
```

## 9. Running the Application

From the repository root:

```powershell
.\.venv38\Scripts\python.exe starter\app.py
```

Open <http://127.0.0.1:5000>. This runs Flask’s built-in development server.

## 10. Running Python Unit Tests

Run from the repository root:

```powershell
.\.venv38\Scripts\python.exe -m pytest -v starter\tests
```

The requirements constrain Flask, Pytest, and pytest-cov to releases
installable on Python 3.8.

The tests cover board validation, generation and uniqueness, difficulty counts, hints, route behavior, and session isolation.

## 11. Running JavaScript Unit Tests

Run from `starter` with Node.js installed:

```powershell
node --test tests\test_timer.js
node --test tests\test_leaderboard.js
node --test tests\test_theme.js
```

These use Node’s built-in test runner; there are no JavaScript package dependencies.

## 12. Code Coverage

Generate the terminal coverage report from the repository root:

```powershell
.\.venv38\Scripts\python.exe -m pytest -v --cov=starter --cov-report=term-missing starter\tests
```

## 13. Sudoku Generation and Unique Solution Algorithm

The generator first fills a 9×9 board with randomized backtracking and saves a copy as the solution. It shuffles the cell positions and removes clues one at a time. After each removal, `count_solutions` searches for completions using backtracking and a minimum-remaining-values cell choice. The counter stops at its limit of two: retain a removal only when the count is exactly one; otherwise restore the clue. The solver works on a copy, so counting does not mutate the caller’s board.

Generation is bounded to five attempts. If the requested clue count cannot be reached while preserving uniqueness, generation raises an error and the route reports failure rather than returning an invalid or silently downgraded puzzle.

## 14. Difficulty Levels

The centralized difficulty configuration specifies the number of prefilled cells:

| Difficulty | Prefilled cells |
|---|---:|
| Easy | 45 |
| Medium | 35 |
| Hard | 28 |

These are clue-count settings, not a separately certified human-solving difficulty rating.

## 15. Hint and Check Solution Functionality

`POST /hint` validates the submitted board and its original clues, then returns one empty editable cell and its correct value. The server records hinted cells and the hint count; hinted values cannot subsequently be changed. The complete solution is not sent to the browser.

`POST /check` returns coordinates for incorrect, filled editable cells. Empty cells are not classified as incorrect. The separate `/validate` endpoint reports row/column/subgrid conflicts and only reports completion when the full submitted board is the stored solution. The frontend disables original clues and hints and gives accessible conflict feedback.

## 16. Timer and Completion Tracking

The timer starts after a puzzle loads, resets after a successful new-game or difficulty request, and stops on a correct completion (including completion by hint). It calculates elapsed time from timestamps rather than accumulating interval ticks. The final completion time is stored as integer seconds and recorded once.

## 17. Top 10 localStorage Leaderboard

Leaderboard records use the `sudoku_leaderboard` localStorage key and include player name, elapsed seconds, difficulty, hints used, and completion timestamp. Records sort by time, then fewer hints, and are limited to ten. Names are trimmed, required, limited to 30 characters, and rendered as text rather than HTML. Storage errors and malformed data are handled without breaking the game.

The leaderboard is local to the browser profile; it is not shared between users or devices.

## 18. Dark Mode and Responsive Design

The header toggle switches themes immediately. The selected theme is stored under `sudoku_theme`; if no valid preference exists, the operating-system color preference is used. Theme initialization runs before the stylesheet to minimize flashing.

CSS custom properties control light and dark colors, including alternating 3×3 subgrid backgrounds. The board remains square, and the layout adapts to mobile, tablet, and desktop widths without horizontal page overflow.

## 19. GitHub Copilot Development Workflow

Git history records incremental work: establishing the baseline tests, modularizing the legacy Flask app, adding unique-solution generation and difficulty levels, then hints, timer, leaderboard, responsive UI, themes, and a final integration audit. The genuine development captures are in [`Screenshots/`](Screenshots/), including [`copilot_refactoring.png`](Screenshots/copilot_refactoring.png), [`copilot_testing_framework_prompt.png`](Screenshots/copilot_testing_framework_prompt.png), and [`unique_solution_tests.png`](Screenshots/unique_solution_tests.png).

## 20. GitHub Copilot Usage and Evidence

### Project instructions

The project-specific guidance is maintained in both [`instructions.md`](instructions.md) and [`.github/copilot-instructions.md`](.github/copilot-instructions.md). They contain the same project requirements and responsible-use expectations.

### Screenshot evidence

Links below point to the screenshots as they currently exist in the repository. The original development captures document earlier feature work; the retrospective captures document later reviews and documentation work. Retrospective captures are not represented as screenshots from the original development sessions.

| Screenshot | Description and context |
|---|---|
| [initial_tests.png](Screenshots/initial_tests.png) | Historical terminal capture of the initial test run (26 passed, 1 xfailed, and 97% coverage as shown). This is baseline evidence, not the latest test result. |
| [copilot_testing_framework_prompt.png](Screenshots/copilot_testing_framework_prompt.png) | Original development capture of the baseline Pytest framework planning and its outcome. |
| [copilot_uniqueness_prompt.png](Screenshots/copilot_uniqueness_prompt.png) | Original development Copilot capture. Although the filename suggests a uniqueness prompt, the visible exchange appears to describe the Top 10 `localStorage` leaderboard; verify the filename/content association before submission. |
| [copilot_top10_localstorage_prompt.png](Screenshots/copilot_top10_localstorage_prompt.png) | Original development Copilot capture. The visible response appears to discuss alternating 3×3 subgrid styling, despite the leaderboard-oriented filename; verify the filename/content association before submission. |
| [copilot_grid_styling_prompt.png](Screenshots/copilot_grid_styling_prompt.png) | Retrospective Copilot review capture about Sudoku generation and uniqueness. It is not presented as original feature-development evidence, despite the filename. |
| [copilot_rejected_suggestion.png](Screenshots/copilot_rejected_suggestion.png) | Retrospective implementation-review capture. The visible exchange presents review suggestions; it does not by itself show a specific suggestion being rejected or adjusted. |
| [copilot_instructions_usage.png](Screenshots/copilot_instructions_usage.png) | Retrospective capture of the Copilot-instructions documentation update; it was not captured during the original application development. |

### Responsible Copilot usage

- Inspect the relevant implementation and project requirements before considering a suggestion.
- Independently evaluate suggestions against Sudoku invariants, existing behavior, maintainability, and the Udacity rubric; do not accept generated code without review.
- Preserve the baseline and add focused regression tests for changed behavior. Run the relevant Pytest/pytest-cov and Node.js built-in test suites, and report only results that were actually verified.
- Preserve Python 3.8 compatibility as well as Python 3.11 compatibility. Use compatible `typing` annotations; avoid Python 3.9-only runtime generic aliases and Python 3.10-only union syntax.
- Reject or adjust suggestions that weaken requirements, tests, validation, compatibility, or maintainability, and document the reason. Do not fabricate prompts, responses, test results, or evidence; preserve the distinction between historical development captures and retrospective reviews.

## 21. Critical Evaluation of Copilot Suggestions

The test `test_validate_route_does_not_accept_incorrect_completed_board` selects a cell that is empty in the **original puzzle** before corrupting the completed solution. This avoids accidentally changing a randomized prefilled clue and testing clue protection instead of incorrect-completion handling. The correction is recorded in the test history for the hint/check milestone (`763b519`).

The screenshot table identifies retrospective review captures separately. It does not claim that they document the original conversation behind the earlier test change.

## 22. Testing Results

Latest verified compatibility results:

- Python 3.8.20 with Flask 3.0.3, Pytest 8.3.5, and pytest-cov 5.0.0: all application modules imported and **84 Pytest tests passed**.
- Python 3.11.5: all application modules imported and **84 Pytest tests passed**.
- Running `python app.py` on Python 3.8.20 returned HTTP 200 for `/`; `/new`, `/validate`, `/check`, and `/hint` returned their expected responses.
- Python 3.7 grammar validation passed for all 14 tracked Python modules and tests, but a Python 3.7 runtime was unavailable for execution; Python 3.7 compatibility is not claimed.
- Python statement coverage: **97% overall**.
- Node.js 22.18.0: **24 JavaScript tests passed** across timer, leaderboard, and theme suites.
- JavaScript syntax checks passed for all four frontend modules.
- A separate randomized generation check verified 10 puzzles per difficulty (30 total) with exact clue counts and one solution each.

Existing evidence captures include [`initial_tests.png`](Screenshots/initial_tests.png), [`difficulty_tests.png`](Screenshots/difficulty_tests.png), [`hint_check_tests.png`](Screenshots/hint_check_tests.png), [`timer_tests.png`](Screenshots/timer_tests.png), [`leaderboard_tests.png`](Screenshots/leaderboard_tests.png), [`dark_mode_tests.png`](Screenshots/dark_mode_tests.png), and [`ui_regression_tests.png`](Screenshots/ui_regression_tests.png). These screenshots are historical captures; the current automated results above are from the latest test run.

## 23. Udacity Rubric Compliance

The current implementation and automated tests cover modular Flask structure, valid uniquely solvable puzzles, three difficulty clue counts, clue and hint locking, real-time validation, hints, checking, completion, timer, localStorage leaderboard, themes, responsive layout, and accessibility labels.

The repository includes baseline, refactoring, uniqueness, difficulty, hint/check, timer, leaderboard, subgrid, and theme evidence. The retrospective review capture listed above shows review suggestions, but does not show a specific user decision to accept, reject, or adjust one; do not treat it as proof of that decision.

## 24. Known Limitations

- Game state is in-process memory: it expires after 24 hours, is lost on restart, and is not shared across multiple worker processes. Multi-worker deployment requires a shared server-side store.
- Without `FLASK_SECRET_KEY`, the signing key changes at process startup, invalidating prior session cookies.
- Leaderboard and theme preferences are browser-local and can be cleared by the user or browser.
- JavaScript unit tests cover the timer, leaderboard, and theme modules. Main game-flow integration is verified through the Flask suite and browser checks, not a dedicated automated DOM test suite.
- Difficulty is defined by clue count; no human difficulty-rating solver is implemented.

## 25. Submission Structure

Submit the entire repository root, not only the `starter/` application folder. The submission must include [`instructions.md`](instructions.md), [`.github/`](.github/), [`Screenshots/`](Screenshots/), and [`starter/`](starter/), along with the root [`README.md`](README.md) and other repository files. These root-level instructions and evidence are part of the project documentation and should remain alongside the application.
