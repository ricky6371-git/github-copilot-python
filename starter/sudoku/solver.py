"""Backtracking Sudoku solving operations."""

import random

from sudoku.board import Board, EMPTY, SIZE
from sudoku.validator import is_safe


def fill_board(board: Board) -> bool:
    """Fill an empty or partially filled board using randomized backtracking."""
    for row in range(SIZE):
        for column in range(SIZE):
            if board[row][column] == EMPTY:
                candidates = list(range(1, SIZE + 1))
                random.shuffle(candidates)
                for candidate in candidates:
                    if is_safe(board, row, column, candidate):
                        board[row][column] = candidate
                        if fill_board(board):
                            return True
                        board[row][column] = EMPTY
                return False
    return True
