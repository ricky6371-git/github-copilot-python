"""Basic 9x9 Sudoku board types and operations."""

import copy
from typing import List

SIZE = 9
EMPTY = 0

Board = List[List[int]]


def deep_copy(board: Board) -> Board:
    """Return an independent copy of a Sudoku board."""
    return copy.deepcopy(board)


def create_empty_board() -> Board:
    """Create a 9x9 board populated with empty cells."""
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]
