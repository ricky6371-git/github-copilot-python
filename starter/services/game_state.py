"""Storage abstraction for the active in-memory Sudoku game."""

from typing import Optional

from sudoku.board import Board

GameState = dict[str, Optional[Board]]


def reset_game(state: GameState) -> None:
    """Clear puzzle and solution state."""
    state["puzzle"] = None
    state["solution"] = None


def set_game(
    state: GameState,
    puzzle: Board,
    solution: Board,
) -> None:
    """Store the active puzzle and solution."""
    state["puzzle"] = puzzle
    state["solution"] = solution
