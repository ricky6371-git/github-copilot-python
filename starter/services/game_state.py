"""Storage abstraction for the active in-memory Sudoku game."""

from typing import Optional, TypedDict

from sudoku.board import Board


class GameState(TypedDict):
    """State for the currently active puzzle and its metadata."""

    puzzle: Optional[Board]
    solution: Optional[Board]
    difficulty: Optional[str]
    hinted_cells: dict[tuple[int, int], int]
    hints_used: int


def reset_game(state: GameState) -> None:
    """Clear puzzle and solution state."""
    state["puzzle"] = None
    state["solution"] = None
    state["difficulty"] = None
    state["hinted_cells"] = {}
    state["hints_used"] = 0


def set_game(
    state: GameState,
    puzzle: Board,
    solution: Board,
    difficulty: str | None = None,
) -> None:
    """Store the active puzzle, solution, and optional difficulty."""
    state["puzzle"] = puzzle
    state["solution"] = solution
    state["difficulty"] = difficulty
    state["hinted_cells"] = {}
    state["hints_used"] = 0
