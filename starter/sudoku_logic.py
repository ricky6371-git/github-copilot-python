"""Compatibility module for the legacy Sudoku public API."""

from sudoku.board import (
    EMPTY,
    SIZE,
    Board,
    create_empty_board,
    deep_copy,
)
from sudoku.generator import (
    generate_puzzle,
    generate_puzzle_for_difficulty,
    remove_cells,
)
from sudoku.solver import count_solutions, fill_board
from sudoku.validator import is_safe

__all__ = [
    "Board",
    "EMPTY",
    "SIZE",
    "count_solutions",
    "create_empty_board",
    "deep_copy",
    "fill_board",
    "generate_puzzle",
    "generate_puzzle_for_difficulty",
    "is_safe",
    "remove_cells",
]
