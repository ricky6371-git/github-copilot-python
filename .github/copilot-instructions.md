# GitHub Copilot Instructions

## Project Objective

Refactor the existing legacy Flask Sudoku application into a modern, modular, responsive and feature-rich application while satisfying the Udacity project rubric.

## Technology Stack

- Python 3.11+
- Flask
- HTML, CSS and vanilla JavaScript
- Pytest
- Browser localStorage
- uv package management

## Coding Standards

- Follow PEP 8 conventions.
- Use meaningful function and variable names.
- Use type hints and docstrings.
- Follow separation of concerns and single responsibility principles.
- Write modular, reusable and maintainable code.
- Avoid unnecessary dependencies and code duplication.
- Implement consistent error handling and input validation.

## Development Workflow

- Inspect existing code before making changes.
- Establish baseline tests before refactoring.
- Preserve existing functionality.
- Implement one feature at a time.
- Explain proposed changes and their rationale.
- Run tests after every modification.
- Do not modify unrelated files.
- Do not remove failing tests to hide implementation problems.

## Functional Requirements

- Generate valid 9x9 Sudoku puzzles with exactly one unique solution.
- Implement Easy, Medium and Hard difficulty levels.
- Lock prefilled cells.
- Provide immediate feedback for incorrect entries.
- Implement Hint and Check buttons.
- Lock cells populated by hints.
- Track elapsed time and hints used.
- Display a congratulatory message upon successful completion.
- Store the top 10 fastest completion times in localStorage.
- Record player name, time, difficulty and hints used.

## UI Requirements

- Support light and dark modes.
- Alternate background colors between adjacent 3x3 Sudoku squares.
- Provide responsive desktop and mobile layouts.
- Maintain accessible text contrast and keyboard navigation.
- Avoid layout shifts during interactions.

## Testing Requirements

- Use Pytest for automated testing.
- Establish passing baseline tests before refactoring.
- Test Sudoku generation, solution uniqueness and validation.
- Test difficulty levels, hints and Flask routes.
- Document test execution commands in README.md.

## Documentation

- Maintain an accurate README.md.
- Document installation, execution and testing instructions.
- Preserve genuine Copilot conversation screenshots in the Screenshots directory.
- Evaluate Copilot suggestions before accepting them.
