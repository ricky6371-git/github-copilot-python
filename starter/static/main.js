// Client-side rendering and interaction for the Flask-backed Sudoku
const SIZE = 9;
let puzzle = [];
let activeDifficulty = 'medium';
let actionInProgress = false;
let puzzleSolved = false;
let validationRequestId = 0;
let hintedCells = new Set();
let hintsUsed = 0;
let completionTimeSeconds = null;
let completedAt = null;
let leaderboardSubmittedForGame = false;
let activeGameId = null;

const gameTimer = window.SudokuTimer.createTimer({
  onTick: updateTimerDisplay
});
const leaderboard = window.SudokuLeaderboard.createLeaderboard();

function updateTimerDisplay(elapsedSeconds) {
  const timerDisplay = document.getElementById('game-timer');
  const formattedTime = window.SudokuTimer.formatElapsedTime(elapsedSeconds);
  timerDisplay.textContent = formattedTime;
  timerDisplay.setAttribute('aria-label', `Elapsed time ${formattedTime}`);
  timerDisplay.dataset.elapsedSeconds = String(elapsedSeconds);
}

function startTimerForNewPuzzle() {
  completionTimeSeconds = null;
  document.getElementById('game-timer').removeAttribute(
    'data-completion-seconds'
  );
  gameTimer.reset();
  gameTimer.start();
}

function getBoardInputs() {
  return document.getElementById('sudoku-board').getElementsByTagName('input');
}

function readCurrentBoard() {
  const board = [];
  const inputs = getBoardInputs();
  for (let row = 0; row < SIZE; row++) {
    board[row] = [];
    for (let column = 0; column < SIZE; column++) {
      const value = inputs[row * SIZE + column].value;
      board[row][column] = value ? Number(value) : 0;
    }
  }
  return board;
}

function addDuplicatePositions(board, positions, conflicts) {
  const positionsByValue = new Map();
  for (const [row, column] of positions) {
    const value = board[row][column];
    if (value === 0) continue;
    if (!positionsByValue.has(value)) positionsByValue.set(value, []);
    positionsByValue.get(value).push(row * SIZE + column);
  }
  for (const duplicates of positionsByValue.values()) {
    if (duplicates.length > 1) {
      duplicates.forEach((index) => conflicts.add(index));
    }
  }
}

function findConflictIndexes(board) {
  const conflicts = new Set();
  for (let row = 0; row < SIZE; row++) {
    addDuplicatePositions(
      board,
      Array.from({length: SIZE}, (_, column) => [row, column]),
      conflicts
    );
  }
  for (let column = 0; column < SIZE; column++) {
    addDuplicatePositions(
      board,
      Array.from({length: SIZE}, (_, row) => [row, column]),
      conflicts
    );
  }
  for (let boxRow = 0; boxRow < SIZE; boxRow += 3) {
    for (let boxColumn = 0; boxColumn < SIZE; boxColumn += 3) {
      const positions = [];
      for (let rowOffset = 0; rowOffset < 3; rowOffset++) {
        for (let columnOffset = 0; columnOffset < 3; columnOffset++) {
          positions.push([boxRow + rowOffset, boxColumn + columnOffset]);
        }
      }
      addDuplicatePositions(board, positions, conflicts);
    }
  }
  return conflicts;
}

function updateConflictHighlights(conflicts) {
  const inputs = getBoardInputs();
  Array.from(inputs).forEach((input, index) => {
    const hasConflict = conflicts.has(index);
    input.classList.toggle('conflict', hasConflict);
    if (hasConflict) {
      input.setAttribute('aria-invalid', 'true');
    } else {
      input.removeAttribute('aria-invalid');
    }
  });
}

function updateHintCount() {
  document.getElementById('hints-used').innerText = String(hintsUsed);
}

function updateThemeToggle() {
  const isDark = window.SudokuThemeController.getTheme() === 'dark';
  const toggle = document.getElementById('theme-toggle');
  toggle.textContent = isDark ? 'Light mode' : 'Dark mode';
  toggle.setAttribute('aria-pressed', String(isDark));
  toggle.setAttribute(
    'aria-label',
    `Switch to ${isDark ? 'light' : 'dark'} mode`
  );
}

function handleThemeToggle() {
  const result = window.SudokuThemeController.toggleTheme();
  updateThemeToggle();
  document.getElementById('theme-status').textContent = result.error || '';
}

function setGameMessage(text, state = '') {
  const message = document.getElementById('message');
  message.textContent = text;
  if (state) {
    message.dataset.state = state;
  } else {
    delete message.dataset.state;
  }
}

function clearLeaderboardForm() {
  const form = document.getElementById('leaderboard-form');
  form.hidden = true;
  form.reset();
  document.getElementById('leaderboard-status').innerText = '';
  document.getElementById('save-score').disabled = false;
  document.getElementById('player-name').disabled = false;
}

function formatDifficulty(difficulty) {
  return difficulty.charAt(0).toUpperCase() + difficulty.slice(1);
}

function renderLeaderboard(records, highlightedRecordId = null) {
  const tableBody = document.getElementById('leaderboard-records');
  const storageStatus = document.getElementById('leaderboard-storage-status');
  tableBody.textContent = '';

  if (records.length === 0) {
    const row = document.createElement('tr');
    const emptyCell = document.createElement('td');
    emptyCell.colSpan = 5;
    emptyCell.className = 'leaderboard-empty';
    emptyCell.textContent =
      'No completed games yet. Solve a puzzle to set your first time.';
    row.appendChild(emptyCell);
    tableBody.appendChild(row);
  } else {
    records.forEach((record, index) => {
      const row = document.createElement('tr');
      const isRecent = record.id === highlightedRecordId;
      if (isRecent) row.classList.add('recent-result');

      const rankCell = document.createElement('td');
      rankCell.textContent = String(index + 1);
      row.appendChild(rankCell);

      const playerCell = document.createElement('td');
      const playerName = document.createElement('span');
      playerName.textContent = record.name;
      playerCell.appendChild(playerName);
      if (isRecent) {
        const recentLabel = document.createElement('span');
        recentLabel.className = 'recent-result-label';
        recentLabel.textContent = ' (Most recent)';
        playerCell.appendChild(recentLabel);
      }
      row.appendChild(playerCell);

      const timeCell = document.createElement('td');
      timeCell.textContent =
        window.SudokuTimer.formatElapsedTime(record.timeSeconds);
      row.appendChild(timeCell);

      const difficultyCell = document.createElement('td');
      difficultyCell.textContent = formatDifficulty(record.difficulty);
      row.appendChild(difficultyCell);

      const hintsCell = document.createElement('td');
      hintsCell.textContent = String(record.hintsUsed);
      row.appendChild(hintsCell);

      tableBody.appendChild(row);
    });
  }

  storageStatus.textContent = '';
}

function refreshLeaderboard() {
  const result = leaderboard.loadRecords();
  renderLeaderboard(result.records);
  const storageStatus =
    document.getElementById('leaderboard-storage-status');
  storageStatus.textContent = result.error || result.warning || '';
}

function submitLeaderboardResult(event) {
  event.preventDefault();
  const status = document.getElementById('leaderboard-status');

  if (!puzzleSolved || completedAt === null) {
    status.textContent =
      'Only a correctly completed puzzle can be submitted.';
    return;
  }
  if (leaderboardSubmittedForGame) {
    status.textContent = 'This game has already been submitted.';
    return;
  }

  const result = leaderboard.saveRecord({
    completed: puzzleSolved,
    gameId: activeGameId,
    name: document.getElementById('player-name').value,
    timeSeconds: completionTimeSeconds,
    difficulty: activeDifficulty,
    hintsUsed,
    completedAt
  });
  if (!result.ok) {
    status.textContent = result.error;
    return;
  }

  leaderboardSubmittedForGame = true;
  document.getElementById('save-score').disabled = true;
  document.getElementById('player-name').disabled = true;
  status.textContent = result.duplicate
    ? 'This game has already been submitted.'
    : result.qualified
      ? 'Your result was added to the Top 10 leaderboard.'
      : 'Your result did not make the Top 10.';
  renderLeaderboard(
    result.records,
    result.qualified ? result.record.id : null
  );
  if (result.warning) {
    document.getElementById('leaderboard-storage-status').textContent =
      result.warning;
  }
}

function updateValidationMessage(conflicts, invalidInput = false) {
  const message = document.getElementById('validation-message');
  if (invalidInput) {
    message.innerText = 'Enter a number from 1 to 9, or clear the cell.';
  } else if (conflicts.size > 0) {
    message.innerText =
      `Conflicting entries found in ${conflicts.size} cell(s).`;
  } else {
    message.innerText = '';
  }
}

function handleCellKeydown(event) {
  if (event.ctrlKey || event.metaKey || event.altKey || event.key.length !== 1) {
    return;
  }
  if (!/^[1-9]$/.test(event.key)) {
    event.preventDefault();
  }
}

function handleCellInput(event) {
  const input = event.currentTarget;
  if (input.disabled || puzzleSolved) return;

  const invalidInput =
    input.value !== '' && !/^[1-9]$/.test(input.value);
  if (invalidInput) input.value = '';
  Array.from(getBoardInputs()).forEach(cell => {
    cell.classList.remove('incorrect');
  });
  setGameMessage('');

  const conflicts = findConflictIndexes(readCurrentBoard());
  updateConflictHighlights(conflicts);
  updateValidationMessage(conflicts, invalidInput);
  validateCurrentBoard(invalidInput);
}

async function validateCurrentBoard(invalidInput) {
  const requestId = ++validationRequestId;
  try {
    const response = await fetch('/validate', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({board: readCurrentBoard()})
    });
    const data = await response.json();
    if (requestId !== validationRequestId) return;
    if (!response.ok) {
      throw new Error(data.error || 'Could not validate the current board.');
    }

    const conflicts = new Set(
      data.conflicts.map(([row, column]) => row * SIZE + column)
    );
    updateConflictHighlights(conflicts);
    updateValidationMessage(conflicts, invalidInput);
    if (data.complete) markPuzzleSolved();
  } catch (error) {
    if (requestId !== validationRequestId) return;
    document.getElementById('validation-message').innerText =
      error instanceof Error
        ? error.message
        : 'Could not validate the current board.';
  }
}

function setBoardInteractionEnabled(enabled) {
  Array.from(getBoardInputs()).forEach((input, index) => {
    const row = Math.floor(index / SIZE);
    const column = index % SIZE;
    input.disabled =
      !enabled
      || puzzleSolved
      || puzzle[row][column] !== 0
      || hintedCells.has(index);
  });
}

function markPuzzleSolved() {
  if (puzzleSolved) return;
  puzzleSolved = true;
  completionTimeSeconds = gameTimer.stop();
  completedAt = new Date().toISOString();
  document.getElementById('game-timer').dataset.completionSeconds =
    String(completionTimeSeconds);
  document.getElementById('hint').disabled = true;
  setGameMessage(`Congratulations! You solved the puzzle in ${
    window.SudokuTimer.formatElapsedTime(completionTimeSeconds)
  } with ${hintsUsed} hint(s). Add your name to the Top 10.`, 'success');
  document.getElementById('leaderboard-form').hidden = false;
  setBoardInteractionEnabled(false);
  document.getElementById('player-name').focus();
}

function createBoardElement() {
  const boardDiv = document.getElementById('sudoku-board');
  boardDiv.innerHTML = '';
  for (let i = 0; i < SIZE; i++) {
    const rowDiv = document.createElement('div');
    rowDiv.className = 'sudoku-row';
    for (let j = 0; j < SIZE; j++) {
      const input = document.createElement('input');
      input.type = 'text';
      input.maxLength = 1;
      input.className = 'sudoku-cell';
      input.disabled = false;
      input.inputMode = 'numeric';
      input.dataset.row = i;
      input.dataset.col = j;
      input.dataset.boxTone = String(
        (Math.floor(i / 3) + Math.floor(j / 3)) % 2
      );
      input.setAttribute('aria-label', `Row ${i + 1}, column ${j + 1}`);
      input.setAttribute('aria-describedby', 'validation-message');
      input.addEventListener('keydown', handleCellKeydown);
      input.addEventListener('input', handleCellInput);
      rowDiv.appendChild(input);
    }
    boardDiv.appendChild(rowDiv);
  }
}

function renderPuzzle(puz) {
  puzzle = puz;
  puzzleSolved = false;
  completedAt = null;
  leaderboardSubmittedForGame = false;
  activeGameId =
    `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
  hintedCells = new Set();
  hintsUsed = 0;
  validationRequestId += 1;
  createBoardElement();
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  for (let i = 0; i < SIZE; i++) {
    for (let j = 0; j < SIZE; j++) {
      const idx = i * SIZE + j;
      const val = puzzle[i][j];
      const inp = inputs[idx];
      if (val !== 0) {
        inp.value = val;
        inp.disabled = true;
        inp.className = 'sudoku-cell prefilled';
      } else {
        inp.value = '';
        inp.disabled = false;
        inp.className = 'sudoku-cell';
      }
    }
  }
  setGameMessage('');
  document.getElementById('validation-message').innerText = '';
  clearLeaderboardForm();
  updateHintCount();
  document.getElementById('hint').disabled = false;
}

async function newGame() {
  if (actionInProgress) return;

  const difficultySelect = document.getElementById('difficulty');
  const newGameButton = document.getElementById('new-game');
  const checkButton = document.getElementById('check-solution');
  const currentDifficulty = document.getElementById('current-difficulty');
  const requestedDifficulty = difficultySelect.value;
  const requestedLabel =
    difficultySelect.options[difficultySelect.selectedIndex].text;
  actionInProgress = true;
  validationRequestId += 1;
  difficultySelect.disabled = true;
  newGameButton.disabled = true;
  checkButton.disabled = true;
  document.getElementById('hint').disabled = true;
  setBoardInteractionEnabled(false);
  currentDifficulty.innerText = requestedLabel;
  setGameMessage(`Generating ${requestedDifficulty} puzzle...`, 'pending');

  try {
    const res = await fetch(
      `/new?difficulty=${encodeURIComponent(requestedDifficulty)}`
    );
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || 'Could not generate a new puzzle.');
    }

    renderPuzzle(data.puzzle);
    startTimerForNewPuzzle();
    activeDifficulty = requestedDifficulty;
    setGameMessage('');
  } catch (error) {
    difficultySelect.value = activeDifficulty;
    currentDifficulty.innerText =
      difficultySelect.options[difficultySelect.selectedIndex].text;
    setGameMessage(error instanceof Error
      ? error.message
      : 'Could not generate a new puzzle.', 'error');
  } finally {
    actionInProgress = false;
    difficultySelect.disabled = false;
    newGameButton.disabled = false;
    checkButton.disabled = false;
    document.getElementById('hint').disabled = puzzleSolved;
    setBoardInteractionEnabled(true);
  }
}

async function checkSolution() {
  if (actionInProgress || puzzleSolved) return;

  actionInProgress = true;
  const checkButton = document.getElementById('check-solution');
  checkButton.disabled = true;
  document.getElementById('new-game').disabled = true;
  document.getElementById('hint').disabled = true;
  document.getElementById('difficulty').disabled = true;
  setBoardInteractionEnabled(false);
  const requestId = ++validationRequestId;
  try {
    const board = readCurrentBoard();
    const res = await fetch('/check', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({board})
    });
    const data = await res.json();
    if (requestId !== validationRequestId) return;
    if (!res.ok) {
      throw new Error(data.error || 'Could not check the current board.');
    }

    const incorrect = new Set(data.incorrect.map(([row, column]) => {
      const index = row * SIZE + column;
      return board[row][column] !== 0 && puzzle[row][column] === 0
        ? index
        : -1;
    }).filter(index => index >= 0));
    const inputs = getBoardInputs();
    for (let idx = 0; idx < inputs.length; idx++) {
      const input = inputs[idx];
      input.classList.toggle('incorrect', incorrect.has(idx));
    }
    if (board.every(row => row.every(value => value !== 0))
        && incorrect.size === 0) {
      markPuzzleSolved();
    } else {
      setGameMessage(incorrect.size > 0
        ? 'Some filled cells are incorrect.'
        : 'Fill all remaining cells to complete the puzzle.', 'error');
    }
  } catch (error) {
    setGameMessage(error instanceof Error
      ? error.message
      : 'Could not check the current board.', 'error');
  } finally {
    actionInProgress = false;
    checkButton.disabled = false;
    document.getElementById('new-game').disabled = false;
    document.getElementById('hint').disabled = puzzleSolved;
    document.getElementById('difficulty').disabled = false;
    setBoardInteractionEnabled(true);
  }
}

async function requestHint() {
  if (actionInProgress || puzzleSolved) return;

  actionInProgress = true;
  document.getElementById('hint').disabled = true;
  document.getElementById('check-solution').disabled = true;
  document.getElementById('new-game').disabled = true;
  document.getElementById('difficulty').disabled = true;
  setBoardInteractionEnabled(false);
  const requestId = ++validationRequestId;
  try {
    const response = await fetch('/hint', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({board: readCurrentBoard()})
    });
    const data = await response.json();
    if (requestId !== validationRequestId) return;
    if (!response.ok) {
      throw new Error(data.error || 'Could not get a hint.');
    }

    const cellIndex = data.row * SIZE + data.column;
    const input = getBoardInputs()[cellIndex];
    if (
      puzzle[data.row][data.column] !== 0
      || hintedCells.has(cellIndex)
      || input.value !== ''
    ) {
      throw new Error('The hint response did not identify an empty cell.');
    }
    input.value = String(data.value);
    input.disabled = true;
    input.classList.remove('incorrect', 'conflict');
    input.classList.add('hinted');
    input.removeAttribute('aria-invalid');
    input.setAttribute('aria-label',
      `Row ${data.row + 1}, column ${data.column + 1}, hint ${data.value}`);
    hintedCells.add(cellIndex);
    hintsUsed = data.hints_used;
    updateHintCount();
    document.getElementById('validation-message').innerText =
      `Hint added at row ${data.row + 1}, column ${data.column + 1}.`;

    await validateCurrentBoard(false);
  } catch (error) {
    setGameMessage(error instanceof Error
      ? error.message
      : 'Could not get a hint.', 'error');
  } finally {
    actionInProgress = false;
    document.getElementById('hint').disabled = puzzleSolved;
    document.getElementById('check-solution').disabled = false;
    document.getElementById('new-game').disabled = false;
    document.getElementById('difficulty').disabled = false;
    setBoardInteractionEnabled(true);
  }
}

// Wire buttons
window.addEventListener('load', () => {
  updateThemeToggle();
  document.getElementById('theme-toggle').addEventListener(
    'click',
    handleThemeToggle
  );
  document.getElementById('new-game').addEventListener('click', newGame);
  document.getElementById('difficulty').addEventListener('change', newGame);
  document.getElementById('check-solution').addEventListener('click', checkSolution);
  document.getElementById('hint').addEventListener('click', requestHint);
  document.getElementById('leaderboard-form').addEventListener(
    'submit',
    submitLeaderboardResult
  );
  refreshLeaderboard();
  newGame();
});