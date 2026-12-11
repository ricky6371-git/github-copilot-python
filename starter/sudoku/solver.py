"""Backtracking Sudoku solving operations."""

import random
from typing import List, Optional, Tuple

from sudoku.board import Board, EMPTY, SIZE, deep_copy
from sudoku.validator import is_safe, is_valid_board, is_valid_partial_board


def count_solutions(board: Board, limit: int = 2) -> int:
    """Count valid completions, stopping once ``limit`` is reached.

    The input is copied before search, so counting never changes the caller's
    board. A malformed board raises ``ValueError``; contradictory clues have
    no valid completions and return zero.
    """
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if not is_valid_board(board):
        raise ValueError("board must be a 9x9 grid containing values from 0 to 9")

    working_board = deep_copy(board)
    if not is_valid_partial_board(working_board):
        return 0

    def search() -> int:
        best_position: Optional[Tuple[int, int]] = None
        best_candidates: Optional[List[int]] = None

        for row in range(SIZE):
            for column in range(SIZE):
                if working_board[row][column] != EMPTY:
                    continue

                candidates = [
                    candidate
                    for candidate in range(1, SIZE + 1)
                    if is_safe(working_board, row, column, candidate)
                ]
                if not candidates:
                    return 0
                if best_candidates is None or len(candidates) < len(
                    best_candidates
                ):
                    best_position = (row, column)
                    best_candidates = candidates
                    if len(candidates) == 1:
                        break
            if best_candidates is not None and len(best_candidates) == 1:
                break

        if best_position is None or best_candidates is None:
            return 1

        row, column = best_position
        solution_count = 0
        for candidate in best_candidates:
            working_board[row][column] = candidate
            solution_count += search()
            working_board[row][column] = EMPTY
            if solution_count >= limit:
                break
        return solution_count

    return search()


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
