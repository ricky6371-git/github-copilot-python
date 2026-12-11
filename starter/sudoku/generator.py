"""Sudoku puzzle generation operations."""

import random
from typing import Tuple

from sudoku.board import Board, EMPTY, SIZE, create_empty_board, deep_copy
from sudoku.solver import count_solutions, fill_board

MINIMUM_UNIQUE_CLUES = 17
MAX_GENERATION_ATTEMPTS = 5
DIFFICULTY_CLUES = {
    "easy": 45,
    "medium": 35,
    "hard": 28,
}


def remove_cells(board: Board, clues: int) -> None:
    """Remove clues while preserving exactly one solution.

    Raises ``ValueError`` for an impossible target and ``RuntimeError`` if a
    single randomized removal pass cannot reach the requested clue count.
    """
    if (
        not isinstance(clues, int)
        or not MINIMUM_UNIQUE_CLUES <= clues <= SIZE * SIZE
    ):
        raise ValueError(
            f"clues must be between {MINIMUM_UNIQUE_CLUES} and {SIZE * SIZE}"
        )

    working_board = deep_copy(board)
    current_clues = sum(
        value != EMPTY for row in working_board for value in row
    )
    if clues > current_clues:
        raise ValueError("cannot increase the number of clues")
    if count_solutions(working_board, limit=2) != 1:
        raise ValueError("board must have exactly one valid solution")

    positions = [
        (row, column)
        for row in range(SIZE)
        for column in range(SIZE)
        if working_board[row][column] != EMPTY
    ]
    random.shuffle(positions)

    for row, column in positions:
        if current_clues == clues:
            break

        removed_clue = working_board[row][column]
        working_board[row][column] = EMPTY
        if count_solutions(working_board, limit=2) == 1:
            current_clues -= 1
        else:
            working_board[row][column] = removed_clue

    if current_clues != clues:
        raise RuntimeError(
            f"could not remove clues to reach the requested count of {clues}"
        )

    for row in range(SIZE):
        board[row][:] = working_board[row]


def generate_puzzle(clues: int = 35) -> Tuple[Board, Board]:
    """Generate a uniquely solvable puzzle and its completed solution."""
    if (
        not isinstance(clues, int)
        or not MINIMUM_UNIQUE_CLUES <= clues <= SIZE * SIZE
    ):
        raise ValueError(
            f"clues must be between {MINIMUM_UNIQUE_CLUES} and {SIZE * SIZE}"
        )

    for _ in range(MAX_GENERATION_ATTEMPTS):
        board = create_empty_board()
        if not fill_board(board):
            continue

        solution = deep_copy(board)
        try:
            remove_cells(board, clues)
        except RuntimeError:
            continue

        if count_solutions(board, limit=2) != 1:
            raise RuntimeError("generated puzzle is not uniquely solvable")
        return deep_copy(board), solution

    raise RuntimeError(
        f"could not generate a uniquely solvable puzzle with {clues} clues "
        f"after {MAX_GENERATION_ATTEMPTS} attempts"
    )


def generate_puzzle_for_difficulty(
    difficulty: str,
) -> Tuple[Board, Board]:
    """Generate a uniquely solvable puzzle for a named difficulty."""
    if not isinstance(difficulty, str):
        raise ValueError("difficulty must be a string")
    normalized_difficulty = difficulty.strip().lower()
    try:
        clues = DIFFICULTY_CLUES[normalized_difficulty]
    except KeyError:
        choices = ", ".join(DIFFICULTY_CLUES)
        raise ValueError(
            f"unknown difficulty {difficulty!r}; choose from {choices}"
        ) from None

    return generate_puzzle(clues)
