"""Sudoku puzzle generation operations."""

import random

from sudoku.board import Board, EMPTY, SIZE, create_empty_board, deep_copy
from sudoku.solver import fill_board


def remove_cells(board: Board, clues: int) -> None:
    """Remove random cells until the requested clue count is reached."""
    attempts = SIZE * SIZE - clues
    while attempts > 0:
        row = random.randrange(SIZE)
        column = random.randrange(SIZE)
        if board[row][column] != EMPTY:
            board[row][column] = EMPTY
            attempts -= 1


def generate_puzzle(clues: int = 35) -> tuple[Board, Board]:
    """Generate a puzzle board and its filled solution."""
    board = create_empty_board()
    fill_board(board)
    solution = deep_copy(board)
    remove_cells(board, clues)
    puzzle = deep_copy(board)
    return puzzle, solution
