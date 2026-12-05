import pytest

import sudoku_logic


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


def count_solutions(board, limit=2):
    working_board = sudoku_logic.deep_copy(board)

    def solve():
        empty_positions = [
            (row, column)
            for row in range(sudoku_logic.SIZE)
            for column in range(sudoku_logic.SIZE)
            if working_board[row][column] == sudoku_logic.EMPTY
        ]
        if not empty_positions:
            return 1

        row, column = min(
            empty_positions,
            key=lambda position: sum(
                sudoku_logic.is_safe(
                    working_board,
                    position[0],
                    position[1],
                    candidate,
                )
                for candidate in range(1, sudoku_logic.SIZE + 1)
            ),
        )
        candidates = [
            candidate
            for candidate in range(1, sudoku_logic.SIZE + 1)
            if sudoku_logic.is_safe(
                working_board,
                row,
                column,
                candidate,
            )
        ]

        solution_count = 0
        for candidate in candidates:
            working_board[row][column] = candidate
            solution_count += solve()
            working_board[row][column] = sudoku_logic.EMPTY
            if solution_count >= limit:
                break
        return solution_count

    return solve()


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


@pytest.mark.parametrize("clues", [81, 35, 0])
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


@pytest.mark.parametrize("clues", [82])
def test_generate_puzzle_clues_outside_board_range(clues):
    puzzle, solution = sudoku_logic.generate_puzzle(clues)

    assert len(puzzle) == 9
    assert_valid_solution(solution)
    if clues > 81:
        assert puzzle == solution
    else:
        assert sum(
            value != sudoku_logic.EMPTY
            for row in puzzle
            for value in row
        ) == 81


@pytest.mark.xfail(
    reason="Legacy generator does not verify unique-solution preservation",
    strict=False,
)
def test_default_generated_puzzle_has_one_solution():
    puzzle, _ = sudoku_logic.generate_puzzle()

    assert count_solutions(puzzle) == 1
