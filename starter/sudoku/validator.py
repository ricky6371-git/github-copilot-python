"""Validation operations for Sudoku boards and candidate placements."""

from typing import Dict, List, Set, Tuple

from typing_extensions import TypeGuard

from sudoku.board import Board, EMPTY, SIZE


def is_valid_board(board: object) -> TypeGuard[Board]:
    """Return whether a board is a 9x9 grid containing only values 0 through 9."""
    return (
        isinstance(board, list)
        and len(board) == SIZE
        and all(isinstance(row, list) and len(row) == SIZE for row in board)
        and all(
            type(value) is int and EMPTY <= value <= SIZE
            for row in board
            for value in row
        )
    )


def is_valid_row(board: Board, row: int) -> bool:
    """Return whether a row contains no duplicate non-empty values."""
    if not is_valid_board(board) or not 0 <= row < SIZE:
        return False
    return _has_no_duplicates(board[row])


def is_valid_column(board: Board, column: int) -> bool:
    """Return whether a column contains no duplicate non-empty values."""
    if not is_valid_board(board) or not 0 <= column < SIZE:
        return False
    return _has_no_duplicates([board[row][column] for row in range(SIZE)])


def is_valid_subgrid(board: Board, row: int, column: int) -> bool:
    """Return whether the 3x3 subgrid containing a cell has no duplicates."""
    if (
        not is_valid_board(board)
        or not 0 <= row < SIZE
        or not 0 <= column < SIZE
    ):
        return False

    start_row = row - row % 3
    start_column = column - column % 3
    return _has_no_duplicates(
        [
            board[start_row + row_offset][start_column + column_offset]
            for row_offset in range(3)
            for column_offset in range(3)
        ]
    )


def find_conflicting_positions(board: Board) -> List[List[int]]:
    """Return every coordinate participating in a row, column, or box conflict."""
    if not is_valid_board(board):
        raise ValueError("board must be a 9x9 grid containing values from 0 to 9")

    conflicts: Set[Tuple[int, int]] = set()
    for row in range(SIZE):
        conflicts.update(
            _duplicate_positions(
                board,
                [(row, column) for column in range(SIZE)],
            )
        )
    for column in range(SIZE):
        conflicts.update(
            _duplicate_positions(
                board,
                [(row, column) for row in range(SIZE)],
            )
        )
    for start_row in range(0, SIZE, 3):
        for start_column in range(0, SIZE, 3):
            conflicts.update(
                _duplicate_positions(
                    board,
                    [
                        (start_row + row_offset, start_column + column_offset)
                        for row_offset in range(3)
                        for column_offset in range(3)
                    ],
                )
            )
    return [[row, column] for row, column in sorted(conflicts)]


def is_valid_partial_board(board: Board) -> bool:
    """Return whether a partial board has valid dimensions, values, and clues."""
    return is_valid_board(board) and not find_conflicting_positions(board)


def preserves_clues(puzzle: Board, board: Board) -> bool:
    """Return whether a board retains every non-empty cell from its puzzle."""
    if not is_valid_board(puzzle) or not is_valid_board(board):
        return False
    return all(
        puzzle[row][column] == EMPTY
        or board[row][column] == puzzle[row][column]
        for row in range(SIZE)
        for column in range(SIZE)
    )


def preserves_hinted_cells(
    hinted_cells: Dict[Tuple[int, int], int],
    board: Board,
) -> bool:
    """Return whether each hinted cell still contains its assigned value."""
    if not is_valid_board(board):
        return False
    return all(
        board[row][column] == value
        for (row, column), value in hinted_cells.items()
    )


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
    if not is_valid_partial_board(board):
        return False

    if any(value == EMPTY for row in board for value in row):
        return False
    return (
        all(is_valid_row(board, row) for row in range(SIZE))
        and all(is_valid_column(board, column) for column in range(SIZE))
        and all(
            is_valid_subgrid(board, row, column)
            for row in range(0, SIZE, 3)
            for column in range(0, SIZE, 3)
        )
    )


def find_incorrect_positions(
    board: Board,
    solution: Board,
) -> List[List[int]]:
    """Return row and column coordinates that differ from the solution."""
    if not is_valid_board(board) or not is_valid_board(solution):
        raise ValueError("board and solution must be valid 9x9 grids")

    incorrect: List[List[int]] = []
    for row in range(SIZE):
        for column in range(SIZE):
            if board[row][column] != solution[row][column]:
                incorrect.append([row, column])
    return incorrect


def _has_no_duplicates(values: List[int]) -> bool:
    non_empty_values = [value for value in values if value != EMPTY]
    return len(non_empty_values) == len(set(non_empty_values))


def _duplicate_positions(
    board: Board,
    positions: List[Tuple[int, int]],
) -> Set[Tuple[int, int]]:
    positions_by_value: Dict[int, List[Tuple[int, int]]] = {}
    for row, column in positions:
        value = board[row][column]
        if value != EMPTY:
            positions_by_value.setdefault(value, []).append((row, column))
    return {
        position
        for duplicates in positions_by_value.values()
        if len(duplicates) > 1
        for position in duplicates
    }
