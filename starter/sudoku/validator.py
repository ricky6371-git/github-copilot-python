"""Validation operations for Sudoku boards and candidate placements."""

from sudoku.board import Board, EMPTY, SIZE


def is_safe(board: Board, row: int, column: int, number: int) -> bool:
    """Return whether a number can occupy a board position without conflict."""
    for index in range(SIZE):
        if board[row][index] == number or board[index][column] == number:
            return False

    box_row = row - row % 3
    box_column = column - column % 3
    for row_offset in range(3):
        for column_offset in range(3):
            if (
                board[box_row + row_offset][box_column + column_offset]
                == number
            ):
                return False
    return True


def is_complete_solution(board: Board) -> bool:
    """Return whether a board is a complete, valid Sudoku solution."""
    if len(board) != SIZE or any(len(row) != SIZE for row in board):
        return False

    expected = set(range(1, SIZE + 1))
    if any(set(row) != expected for row in board):
        return False
    if any(
        {board[row][column] for row in range(SIZE)} != expected
        for column in range(SIZE)
    ):
        return False

    for box_row in range(0, SIZE, 3):
        for box_column in range(0, SIZE, 3):
            box = {
                board[row][column]
                for row in range(box_row, box_row + 3)
                for column in range(box_column, box_column + 3)
            }
            if box != expected:
                return False
    return True


def find_incorrect_positions(
    board: Board,
    solution: Board,
) -> list[list[int]]:
    """Return row and column coordinates that differ from the solution."""
    incorrect: list[list[int]] = []
    for row in range(SIZE):
        for column in range(SIZE):
            if board[row][column] != solution[row][column]:
                incorrect.append([row, column])
    return incorrect
