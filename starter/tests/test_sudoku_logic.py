import pytest

import sudoku.generator as generator
import sudoku_logic
from sudoku.generator import DIFFICULTY_CLUES, generate_puzzle_for_difficulty
from sudoku.validator import (
    find_conflicting_positions,
    is_complete_solution,
    is_valid_board,
    is_valid_column,
    is_valid_partial_board,
    is_valid_row,
    is_valid_subgrid,
    preserves_clues,
)


def assert_valid_solution(board):
    assert len(board) == sudoku_logic.SIZE
    assert all(len(row) == sudoku_logic.SIZE for row in board)

    expected = set(range(1, sudoku_logic.SIZE + 1))
    assert all(set(row) == expected for row in board)
    assert all(
        {board[row][column] for row in range(sudoku_logic.SIZE)} == expected
        for column in range(sudoku_logic.SIZE)
    )

    for box_row in range(0, sudoku_logic.SIZE, 3):
        for box_column in range(0, sudoku_logic.SIZE, 3):
            box = {
                board[row][column]
                for row in range(box_row, box_row + 3)
                for column in range(box_column, box_column + 3)
            }
            assert box == expected


UNIQUE_PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SOLVED_BOARD = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


def test_create_empty_board():
    board = sudoku_logic.create_empty_board()

    assert board == [[0] * 9 for _ in range(9)]
    board[0][0] = 1
    assert sudoku_logic.create_empty_board()[0][0] == 0


def test_deep_copy_is_independent():
    original = [[1, 0], [0, 2]]

    copied = sudoku_logic.deep_copy(original)
    copied[0][0] = 9

    assert original[0][0] == 1


@pytest.mark.parametrize(
    ("row", "column", "number", "expected"),
    [
        (0, 0, 1, False),
        (0, 0, 5, True),
        (2, 2, 9, False),
        (8, 8, 9, False),
    ],
)
def test_is_safe(row, column, number, expected):
    board = sudoku_logic.create_empty_board()
    board[0][0] = 1
    board[2][2] = 9
    board[8][8] = 9

    assert sudoku_logic.is_safe(board, row, column, number) is expected


def test_valid_move_has_no_conflicts():
    board = sudoku_logic.deep_copy(UNIQUE_PUZZLE)
    board[0][2] = 4

    assert is_valid_partial_board(board)
    assert find_conflicting_positions(board) == []


def test_duplicate_in_row_marks_both_cells():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 5
    board[0][1] = 5

    assert not is_valid_row(board, 0)
    assert find_conflicting_positions(board) == [[0, 0], [0, 1]]


def test_duplicate_in_column_marks_both_cells():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 5
    board[1][0] = 5

    assert not is_valid_column(board, 0)
    assert find_conflicting_positions(board) == [[0, 0], [1, 0]]


def test_duplicate_in_subgrid_marks_both_cells():
    board = sudoku_logic.create_empty_board()
    board[0][0] = 5
    board[1][1] = 5

    assert not is_valid_subgrid(board, 0, 0)
    assert find_conflicting_positions(board) == [[0, 0], [1, 1]]


@pytest.mark.parametrize("value", [-1, 10, 1.5, True])
def test_board_rejects_invalid_cell_values(value):
    board = sudoku_logic.create_empty_board()
    board[0][0] = value

    assert not is_valid_board(board)
    assert not is_valid_partial_board(board)


def test_board_validation_rejects_invalid_dimensions():
    board = [[0] * 8 for _ in range(9)]

    assert not is_valid_board(board)
    assert not is_valid_partial_board(board)


def test_clue_validation_detects_modified_prefilled_cell():
    board = sudoku_logic.deep_copy(UNIQUE_PUZZLE)

    assert preserves_clues(UNIQUE_PUZZLE, SOLVED_BOARD)
    board[0][0] = 4
    assert not preserves_clues(UNIQUE_PUZZLE, board)


def test_completion_validation_distinguishes_incomplete_and_invalid_boards():
    incorrect_solution = sudoku_logic.deep_copy(SOLVED_BOARD)
    incorrect_solution[0][0], incorrect_solution[0][1] = (
        incorrect_solution[0][1],
        incorrect_solution[0][0],
    )

    assert not is_complete_solution(UNIQUE_PUZZLE)
    assert is_complete_solution(SOLVED_BOARD)
    assert not is_complete_solution(incorrect_solution)


def test_fill_board_creates_valid_solution():
    board = sudoku_logic.create_empty_board()

    assert sudoku_logic.fill_board(board) is True
    assert_valid_solution(board)


def test_remove_cells_removes_requested_number_of_clues():
    board = sudoku_logic.create_empty_board()
    sudoku_logic.fill_board(board)

    sudoku_logic.remove_cells(board, 35)

    remaining_clues = sum(
        value != sudoku_logic.EMPTY
        for row in board
        for value in row
    )
    assert remaining_clues == 35


@pytest.mark.parametrize("clues", [81, 35])
def test_generate_puzzle_shapes_solution_and_requested_clues(clues):
    puzzle, solution = sudoku_logic.generate_puzzle(clues)

    assert len(puzzle) == 9
    assert all(len(row) == 9 for row in puzzle)
    assert sum(
        value != sudoku_logic.EMPTY
        for row in puzzle
        for value in row
    ) == clues
    assert_valid_solution(solution)
    assert all(
        puzzle[row][column] in (0, solution[row][column])
        for row in range(9)
        for column in range(9)
    )


@pytest.mark.parametrize(
    ("difficulty", "clues"),
    [("easy", 45), ("medium", 35), ("hard", 28)],
)
def test_generate_puzzle_for_difficulty(difficulty, clues):
    puzzle, solution = generate_puzzle_for_difficulty(difficulty)

    assert sum(value != 0 for row in puzzle for value in row) == clues
    assert DIFFICULTY_CLUES[difficulty] == clues
    assert_valid_solution(solution)
    assert sudoku_logic.count_solutions(puzzle) == 1


def test_generate_puzzle_for_difficulty_is_case_insensitive():
    puzzle, _ = generate_puzzle_for_difficulty("HARD")

    assert sum(value != 0 for row in puzzle for value in row) == 28


def test_generate_puzzle_for_difficulty_rejects_unknown_value():
    with pytest.raises(ValueError, match="unknown difficulty"):
        generate_puzzle_for_difficulty("expert")


@pytest.mark.parametrize("clues", [0, 16, 82])
def test_generate_puzzle_rejects_impossible_clue_counts(clues):
    with pytest.raises(ValueError):
        sudoku_logic.generate_puzzle(clues)


def test_count_solutions_returns_one_for_unique_puzzle():
    assert sudoku_logic.count_solutions(UNIQUE_PUZZLE) == 1


def test_count_solutions_stops_at_two_for_multiple_solutions():
    board = sudoku_logic.create_empty_board()

    assert sudoku_logic.count_solutions(board, limit=2) == 2


def test_count_solutions_returns_zero_for_unsolvable_puzzle():
    board = sudoku_logic.deep_copy(UNIQUE_PUZZLE)
    board[0][1] = 5

    assert sudoku_logic.count_solutions(board) == 0


def test_count_solutions_does_not_mutate_original_board():
    board = sudoku_logic.deep_copy(UNIQUE_PUZZLE)
    original = sudoku_logic.deep_copy(board)

    sudoku_logic.count_solutions(board)

    assert board == original


def test_default_generated_puzzle_has_one_solution():
    puzzle, _ = sudoku_logic.generate_puzzle()

    assert sudoku_logic.count_solutions(puzzle) == 1


def test_multiple_generated_puzzles_have_unique_solutions():
    for _ in range(3):
        puzzle, _ = sudoku_logic.generate_puzzle()

        assert sudoku_logic.count_solutions(puzzle) == 1


def test_generate_puzzle_raises_after_bounded_generation_failures(monkeypatch):
    monkeypatch.setattr(generator, "fill_board", lambda board: False)

    with pytest.raises(RuntimeError, match="after 5 attempts"):
        generator.generate_puzzle()
