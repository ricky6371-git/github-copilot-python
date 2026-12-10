# Refactor a Sudoku Game written in Python Flask

Use this simple Sudoku game as a starting point to practice your skills with GitHub Copilot. The goal is to refactor the code to use modern technologies, while also adding new features and improving the overall user experience.

## Getting Started

Follow these instructions to get a copy of the project up and running on your local machine.

### Dependencies

```
- Modern web browser (Chrome, Firefox, Edge, etc.)
- Python 3
```

### Installation

1. Fork this repository to your GitHub account. (You can use the "Fork" button on the top right corner of the repository page.)

2. Clone your forked repository to your local machine.

3. Open a terminal window and navigate to the "github-copilot-python/starter" directory.

4. Create a Python virtual environment and activate it (optional but highly recommended).

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install required Python packages.

```bash
pip install -r requirements.txt
```

6. Run the Flask app.

```bash
python app.py
```

7. Open http://127.0.0.1:5000 in your browser.

## Testing

Run the baseline Pytest suite from the `starter` directory:

```powershell
.venv\Scripts\pytest.exe -v --cov=. --cov-report=term-missing
node --test tests\test_timer.js
node --test tests\test_leaderboard.js
node --test tests\test_theme.js
node --test tests\test_theme.js
```

The test suite covers the existing Sudoku board functions and Flask routes. It does not modify or refactor the application.

### Manual leaderboard smoke test

1. Run the Flask app, solve a puzzle (or use Hint until complete), enter a name, and save the score. Confirm the new row shows time, difficulty and hints.
2. Refresh the page and start a New Game or change difficulty. Confirm the leaderboard remains unchanged.
3. Try a whitespace-only name and a 31-character name; neither should be accepted. Try a name such as `<img src=x onerror=alert(1)>`; it should appear as text without creating an image.
4. In browser developer tools, set `localStorage.sudoku_leaderboard` to malformed JSON and reload. The game should remain usable and show a leaderboard warning instead of crashing.

### Manual theme and responsive layout checks

1. Switch Light/Dark mode while a game is in progress. Confirm the board, clue/hint/error states, controls and leaderboard update without changing entries, timer, hints, difficulty or completion state.
2. Refresh after selecting a theme and confirm it is restored. Clear `localStorage.sudoku_theme` and reload with each OS color preference; the application should follow the system setting.
3. Check layout widths of 320, 375, 768, 1024 and 1440 pixels. Confirm the board remains square, the page has no horizontal scrolling, buttons remain usable and the leaderboard can scroll within its own table region when necessary.
4. Use only the keyboard to reach the theme toggle and board cells. Confirm the toggle announces its action/pressed state and focus remains visible.

## Project Instructions

Use GitHub Copilot to refactor the code for this game to add more advanced features. The goal is to create a more modern and maintainable codebase and add additional functionality to the final product. You can use any combination of code completion and chat features, like Ask, Edit, or Agent modes.

- Errors should be handled gracefully with appropriate messages to the user.
- Implement a Sudoku board generator that creates a valid Sudoku puzzle with a unique solution.
- Add a timer to track how long it takes to solve the puzzle.
- Implement a solution checker that verifies if the user's solution is correct using event delegation.
- Choose Easy, Medium, or Hard puzzles with 45, 35, or 28 prefilled cells.
- Add a hint feature that provides clues for the user that are noted with unique colors.
- Add a check puzzle button that checks the current state of the board against the solution.
- User should get immediate feedback on their input, such as highlighting invalid entries.
- Top 10 scores should be saved in local storage and displayed on the page with the user's name, time taken, hints used, and difficulty level.
- The game should be responsive and work well on both desktop and mobile devices.
- UI colors should be visually appealing and accessible.
- Completed and correct puzzles should display a congratulatory message with the time taken and hints used and ask for the user's name for Top 10 times.
