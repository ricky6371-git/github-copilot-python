import pytest

import routes.game as game_routes
import sudoku_logic
from sudoku.solver import count_solutions
from conftest import get_game_state


def test_index_route_renders_game_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")
    assert b"Sudoku Game" in response.data
    assert b'id="difficulty"' in response.data
    assert b'value="medium" selected' in response.data
    assert b'id="hint"' in response.data
    assert b'id="hints-used"' in response.data


def test_new_route_uses_default_clues_and_stores_game(client):
    response = client.get("/new")

    assert response.status_code == 200
    assert response.is_json
    puzzle = response.get_json()["puzzle"]
    assert len(puzzle) == 9
    assert sum(
        value != 0
        for row in puzzle
        for value in row
    ) == 35
    assert get_game_state(client)["puzzle"] == puzzle
    assert get_game_state(client)["solution"] is not None


@pytest.mark.parametrize("clues", ["81", "35"])
def test_new_route_accepts_existing_clue_values(client, clues):
    response = client.get("/new", query_string={"clues": clues})

    assert response.status_code == 200
    puzzle = response.get_json()["puzzle"]
    assert sum(
        value != 0
        for row in puzzle
        for value in row
    ) == int(clues)


@pytest.mark.parametrize(
    ("difficulty", "clues"),
    [("easy", 45), ("medium", 35), ("hard", 28)],
)
def test_new_route_generates_selected_difficulty(client, difficulty, clues):
    response = client.get("/new", query_string={"difficulty": difficulty})

    assert response.status_code == 200
    puzzle = response.get_json()["puzzle"]
    assert sum(value != 0 for row in puzzle for value in row) == clues
    assert count_solutions(puzzle) == 1
    assert get_game_state(client)["difficulty"] == difficulty


def test_new_route_rejects_unknown_difficulty(client):
    response = client.get("/new", query_string={"difficulty": "expert"})

    assert response.status_code == 400
    assert response.get_json()["error"]


def test_new_route_rejects_conflicting_difficulty_and_clues(client):
    response = client.get(
        "/new",
        query_string={"difficulty": "easy", "clues": "35"},
    )

    assert response.status_code == 400


def test_new_route_rejects_impossible_clue_count(client):
    response = client.get("/new", query_string={"clues": "0"})

    assert response.status_code == 400
    assert response.get_json()["error"]


def test_new_route_rejects_non_integer_clues(client):
    response = client.get("/new", query_string={"clues": "invalid"})

    assert response.status_code == 400
    assert response.get_json()["error"]


def test_new_route_rejects_non_integer_clues_as_json_error(client):
    response = client.get("/new", query_string={"clues": "not-a-number"})

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json()["error"]


def test_new_route_reports_generation_failure_without_fallback(
    client,
    monkeypatch,
):
    requested = []

    def fail_generation(difficulty):
        requested.append(difficulty)
        raise RuntimeError("bounded generation attempts exhausted")

    monkeypatch.setattr(
        game_routes,
        "generate_puzzle_for_difficulty",
        fail_generation,
    )

    response = client.get("/new", query_string={"difficulty": "hard"})

    assert response.status_code == 503
    assert requested == ["hard"]
    assert get_game_state(client)["puzzle"] is None


def test_game_state_is_isolated_between_browser_sessions(client, flask_app):
    client.get("/new")
    first_state = get_game_state(client)
    first_puzzle = sudoku_logic.deep_copy(first_state["puzzle"])

    other_client = flask_app.test_client()
    response = other_client.post("/check", json={"board": first_puzzle})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}

    other_client.get("/new")
    second_state = get_game_state(other_client)
    assert second_state is not first_state
    assert first_state["puzzle"] == first_puzzle

    first_hint = client.post(
        "/hint",
        json={"board": first_puzzle},
    ).get_json()
    assert first_hint["hints_used"] == 1
    assert second_state["hints_used"] == 0


def test_check_route_requires_active_game(client):
    response = client.post(
        "/check",
        json={"board": [[0] * 9 for _ in range(9)]},
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_check_route_accepts_matching_solution(client):
    client.get("/new")
    solution = get_game_state(client)["solution"]

    response = client.post("/check", json={"board": solution})

    assert response.status_code == 200
    assert response.get_json() == {"incorrect": []}


def test_check_route_rejects_modified_puzzle_clues(client):
    client.get("/new")
    original_puzzle = get_game_state(client)["puzzle"]
    board = sudoku_logic.deep_copy(get_game_state(client)["solution"])

    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if original_puzzle[row][column] != 0
    )

    board[row][column] = board[row][column] % 9 + 1

    response = client.post("/check", json={"board": board})

    assert response.status_code == 400
    assert response.get_json()["error"] == "Prefilled cells cannot be changed"


def test_check_route_rejects_modified_clues_on_incomplete_board(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] != 0
    )
    puzzle[row][column] = 0

    response = client.post("/check", json={"board": puzzle})

    assert response.status_code == 400
    assert response.get_json()["error"] == "Prefilled cells cannot be changed"


def test_check_route_rejects_modified_hinted_cells(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    hint_response = client.post("/hint", json={"board": puzzle})
    hint = hint_response.get_json()
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["solution"])
    puzzle[hint["row"]][hint["column"]] = hint["value"] % 9 + 1

    response = client.post("/check", json={"board": puzzle})

    assert response.status_code == 400
    assert response.get_json()["error"] == "Hinted cells cannot be changed"


def test_validate_route_reports_valid_move_and_incomplete_board(client):
    client.get("/new")
    puzzle = get_game_state(client)["puzzle"]
    solution = get_game_state(client)["solution"]
    board = sudoku_logic.deep_copy(puzzle)
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if board[row][column] == 0
    )
    board[row][column] = solution[row][column]

    response = client.post("/validate", json={"board": board})

    assert response.status_code == 200
    assert response.get_json() == {
        "conflicts": [],
        "valid": True,
        "complete": False,
    }


def test_validate_route_reports_conflicting_coordinates(client):
    client.get("/new")
    puzzle = get_game_state(client)["puzzle"]
    board = sudoku_logic.deep_copy(puzzle)
    row, filled_column, empty_column = next(
        (row, filled_column, empty_column)
        for row in range(9)
        for filled_column in range(9)
        for empty_column in range(9)
        if (
            board[row][filled_column] != 0
            and board[row][empty_column] == 0
            and filled_column != empty_column
        )
    )
    board[row][empty_column] = board[row][filled_column]

    response = client.post("/validate", json={"board": board})

    assert response.status_code == 200
    result = response.get_json()
    assert result["valid"] is False
    assert [row, filled_column] in result["conflicts"]
    assert [row, empty_column] in result["conflicts"]
    assert result["complete"] is False


@pytest.mark.parametrize(
    "board",
    [
        [[0] * 8 for _ in range(9)],
        [[0] * 9 for _ in range(8)],
        [[10] + [0] * 8] + [[0] * 9 for _ in range(8)],
        [[-1] + [0] * 8] + [[0] * 9 for _ in range(8)],
    ],
)
def test_validate_route_rejects_invalid_dimensions_or_values(client, board):
    client.get("/new")

    response = client.post("/validate", json={"board": board})

    assert response.status_code == 400
    assert response.get_json()["error"]


def test_validate_route_rejects_attempted_prefilled_cell_modification(client):
    client.get("/new")
    puzzle = get_game_state(client)["puzzle"]
    board = sudoku_logic.deep_copy(puzzle)
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] != 0
    )
    board[row][column] = board[row][column] % 9 + 1

    response = client.post("/validate", json={"board": board})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Prefilled cells cannot be changed"}


def test_validate_route_detects_completed_board(client):
    client.get("/new")
    solution = get_game_state(client)["solution"]

    response = client.post("/validate", json={"board": solution})

    assert response.status_code == 200
    assert response.get_json() == {
        "conflicts": [],
        "valid": True,
        "complete": True,
    }


def test_validate_route_does_not_accept_incorrect_completed_board(client):
    client.get("/new")
    puzzle = get_game_state(client)["puzzle"]
    solution = get_game_state(client)["solution"]
    board = sudoku_logic.deep_copy(solution)
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] == 0
    )
    board[row][column] = board[row][column] % 9 + 1

    response = client.post("/validate", json={"board": board})

    assert response.status_code == 200
    result = response.get_json()
    assert result["valid"] is False
    assert result["complete"] is False


def test_validate_route_requires_active_game(client):
    response = client.post("/validate", json={"board": [[0] * 9 for _ in range(9)]})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_hint_returns_exactly_one_correct_empty_cell(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    solution = get_game_state(client)["solution"]

    response = client.post("/hint", json={"board": puzzle})

    assert response.status_code == 200
    result = response.get_json()
    assert set(result) == {"row", "column", "value", "hints_used"}
    row, column = result["row"], result["column"]
    assert puzzle[row][column] == 0
    assert result["value"] == solution[row][column]
    assert result["hints_used"] == 1
    assert get_game_state(client)["hinted_cells"] == {
        (row, column): solution[row][column]
    }


def test_hint_skips_user_entered_cells(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    solution = get_game_state(client)["solution"]
    user_cell = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] == 0
    )
    puzzle[user_cell[0]][user_cell[1]] = solution[user_cell[0]][user_cell[1]]

    response = client.post("/hint", json={"board": puzzle})

    assert response.status_code == 200
    hinted = response.get_json()
    assert (hinted["row"], hinted["column"]) != user_cell


def test_repeated_hints_select_distinct_cells_and_increment_count(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    first = client.post("/hint", json={"board": puzzle}).get_json()
    puzzle[first["row"]][first["column"]] = first["value"]

    second_response = client.post("/hint", json={"board": puzzle})
    second = second_response.get_json()

    assert second_response.status_code == 200
    assert (second["row"], second["column"]) != (
        first["row"],
        first["column"],
    )
    assert second["hints_used"] == 2
    assert get_game_state(client)["hints_used"] == 2


def test_hint_rejects_changes_to_original_clues(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] != 0
    )
    puzzle[row][column] = puzzle[row][column] % 9 + 1

    response = client.post("/hint", json={"board": puzzle})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Prefilled cells cannot be changed"}


def test_hint_rejects_invalid_board_dimensions_and_values(client):
    client.get("/new")
    invalid_boards = [
        [[0] * 8 for _ in range(9)],
        [[0] * 9 for _ in range(8)],
        [[10] + [0] * 8] + [[0] * 9 for _ in range(8)],
    ]

    for board in invalid_boards:
        response = client.post("/hint", json={"board": board})
        assert response.status_code == 400


def test_hint_rejects_a_modified_previously_hinted_cell(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    result = client.post("/hint", json={"board": puzzle}).get_json()
    puzzle[result["row"]][result["column"]] = result["value"] % 9 + 1

    response = client.post("/hint", json={"board": puzzle})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Hinted cells cannot be changed"}


def test_hint_on_completed_board_returns_conflict(client):
    client.get("/new")
    solution = get_game_state(client)["solution"]

    response = client.post("/hint", json={"board": solution})

    assert response.status_code == 409
    assert response.get_json() == {"error": "Puzzle is already completed"}


def test_hint_with_no_empty_cells_returns_conflict(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    solution = get_game_state(client)["solution"]
    for row in range(9):
        for column in range(9):
            if puzzle[row][column] == 0:
                puzzle[row][column] = solution[row][column] % 9 + 1

    response = client.post("/hint", json={"board": puzzle})

    assert response.status_code == 409
    assert response.get_json() == {"error": "No empty cells remain to hint"}


def test_hint_requires_active_game(client):
    response = client.post("/hint", json={"board": [[0] * 9 for _ in range(9)]})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_hint_state_resets_when_new_puzzle_is_generated(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    response = client.post("/hint", json={"board": puzzle})
    hinted = response.get_json()
    puzzle[hinted["row"]][hinted["column"]] = hinted["value"]

    client.get("/new?difficulty=easy")

    assert get_game_state(client)["hints_used"] == 0
    assert get_game_state(client)["hinted_cells"] == {}


def test_check_route_does_not_report_empty_cells_as_incorrect(client):
    client.get("/new")
    board = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    assert response.get_json()["incorrect"] == []


def test_check_route_rejects_board_that_removes_all_original_clues(client):
    client.get("/new")
    board = [[0] * 9 for _ in range(9)]

    response = client.post("/check", json={"board": board})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Prefilled cells cannot be changed"}


def test_check_route_reports_incorrect_filled_entries(client):
    client.get("/new")
    puzzle = sudoku_logic.deep_copy(get_game_state(client)["puzzle"])
    solution = get_game_state(client)["solution"]
    row, column = next(
        (row, column)
        for row in range(9)
        for column in range(9)
        if puzzle[row][column] == 0
    )
    puzzle[row][column] = solution[row][column] % 9 + 1

    response = client.post("/check", json={"board": puzzle})

    assert response.status_code == 200
    assert response.get_json()["incorrect"] == [[row, column]]


def test_incomplete_check_board_does_not_match_completion(client):
    client.get("/new")
    puzzle = get_game_state(client)["puzzle"]

    response = client.post("/validate", json={"board": puzzle})

    assert response.status_code == 200
    assert response.get_json()["complete"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"board": None},
        {"board": [[0] * 8 for _ in range(8)]},
    ],
)
def test_check_route_rejects_malformed_board_payloads(client, payload):
    client.get("/new")

    response = client.post("/check", json=payload)

    assert response.status_code == 400
    assert response.get_json()["error"]


def test_check_route_rejects_missing_json_content_type(client):
    client.get("/new")

    response = client.post("/check", data="not json")

    assert response.status_code == 415


def test_check_route_only_accepts_post(client):
    response = client.get("/check")

    assert response.status_code == 405
