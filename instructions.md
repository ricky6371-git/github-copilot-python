# GitHub Copilot Instructions

## Project Objective

Maintain and improve the existing Flask Sudoku application as a modern, modular, responsive, feature-rich application that satisfies the Udacity project rubric. Preserve previously accepted functionality and make focused, justified changes.

## Technology Stack

- Python 3.8+ with Flask.
- HTML, CSS and vanilla JavaScript.
- Pytest, pytest-cov and the Node.js built-in test runner.
- Browser `localStorage`.
- `uv` for Python environment and dependency management.

## Architecture

- `starter/app.py`: Flask application initialization.
- `starter/routes/`: HTTP endpoints and request validation.
- `starter/services/`: game state and business logic.
- `starter/sudoku/board.py`: board representation and utilities.
- `starter/sudoku/generator.py`: puzzle generation.
- `starter/sudoku/solver.py`: backtracking and solution counting.
- `starter/sudoku/validator.py`: Sudoku validation.
- `starter/static/`: frontend JavaScript and CSS.
- `starter/templates/`: HTML templates.
- `starter/tests/`: automated regression tests.

Keep route handlers thin and delegate business logic to the appropriate modules. Avoid shared global mutable game state.

## Coding Conventions

- Follow PEP 8.
- Use `snake_case` for Python functions and variables and `PascalCase` for Python classes.
- Use `camelCase` for JavaScript functions and variables.
- Use Python 3.8-compatible type hints from the `typing` module.
- Use meaningful names and docstrings where they clarify public behavior.
- Follow separation of concerns and single-responsibility principles.
- Keep code modular, reusable and maintainable; avoid unnecessary dependencies and duplication.
- Return consistent JSON error responses with appropriate HTTP status codes.
- Validate all client-supplied inputs and handle errors explicitly.

## Sudoku Rules and Functional Requirements

- Represent boards as 9x9 lists of integers and use `0` for an empty cell.
- Validate rows, columns and 3x3 subgrids.
- Generate valid puzzles with exactly one solution using backtracking and solution counting.
- Stop solution counting once two solutions are discovered when checking uniqueness.
- Preserve original puzzle clues; prevent modification of prefilled and hint-locked cells.
- Preserve Easy, Medium and Hard difficulty levels and all existing interactive features.
- Provide immediate feedback for incorrect entries, Hint and Check actions, elapsed-time and hint tracking, and a congratulatory message on successful completion.
- Maintain a persistent Top 10 leaderboard using browser `localStorage`, recording player name, time, difficulty and hints used.

## UI Requirements

- Support light and dark modes.
- Alternate background colors between adjacent 3x3 Sudoku squares.
- Provide responsive desktop and mobile layouts.
- Maintain accessible text contrast and keyboard navigation.
- Avoid layout shifts during interactions.

## Development and Testing Workflow

- Inspect the existing implementation and repository structure before proposing or making changes.
- Establish and preserve the baseline tests; do not remove or weaken failing tests.
- Implement one focused feature or fix at a time and preserve existing behavior.
- Explain the rationale and potential risks of suggestions before implementation.
- Evaluate Copilot suggestions before accepting them; add regression tests where necessary.
- Run the relevant tests after changes. Use Pytest and pytest-cov for Python and Node.js's built-in test runner for JavaScript.
- Verify compatibility under Python 3.8 and Python 3.11.
- Document installation, execution and test commands in `README.md`.
- Do not modify unrelated files or previously accepted functionality.

## Prohibited Practices

- Do not introduce shared global mutable game state.
- Do not use Python 3.9-only runtime generic aliases or Python 3.10-only union syntax.
- Do not introduce jQuery or unnecessary frontend frameworks.
- Do not bypass puzzle uniqueness validation.
- Do not weaken or remove failing tests.
- Do not fabricate test results or Copilot evidence.
- Do not modify unrelated files or previously accepted functionality.

## Copilot Usage and Evidence

- Preserve genuine screenshots showing both Copilot prompts and responses in the `Screenshots/` directory.
- Clearly document suggestions that were rejected or adjusted, including the reason.
- Do not alter, stage as genuine, or fabricate screenshots or other usage evidence.
- Evaluate Copilot suggestions against project requirements, existing behavior and test results before accepting them.

## Documentation

- Maintain an accurate `README.md`.
- Keep architecture, setup, execution, testing and evidence descriptions aligned with the actual repository and verified results.
