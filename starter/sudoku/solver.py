"""Backtracking Sudoku solving operations."""

import random

from sudoku.board import Board, EMPTY, SIZE, deep_copy
from sudoku.validator import is_safe


def count_solutions(board: Board, limit: int = 2) -> int:
    """Count valid completions, stopping once ``limit`` is reached.

    The input is copied before search, so counting never changes the caller's
    board. A malformed board raises ``ValueError``; contradictory clues have
    no valid completions and return zero.
    """
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        raise ValueError("board must be a 9x9 grid")
    if any(
        not isinstance(value, int) or value < EMPTY or value > SIZE
        for row in board
        for value in row
    ):
        raise ValueError("board values must be integers from 0 to 9")

    working_board = deep_copy(board)
    if not _has_consistent_clues(working_board):
        return 0

    def search() -> int:
        best_position: tuple[int, int] | None = None
        best_candidates: list[int] | None = None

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


def _has_consistent_clues(board: Board) -> bool:
    """Return whether the given clues have no row, column, or box conflicts."""
    rows = [set() for _ in range(SIZE)]
    columns = [set() for _ in range(SIZE)]
    boxes = [set() for _ in range(SIZE)]

    for row in range(SIZE):
        for column in range(SIZE):
            value = board[row][column]
            if value == EMPTY:
                continue

            box_index = (row // 3) * 3 + column // 3
            if (
                value in rows[row]
                or value in columns[column]
                or value in boxes[box_index]
            ):
                return False
            rows[row].add(value)
            columns[column].add(value)
            boxes[box_index].add(value)
    return True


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
