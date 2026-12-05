import pytest

import app as app_module


def test_index_route_renders_game_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.content_type.startswith("text/html")
    assert b"Sudoku Game" in response.data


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
    assert app_module.CURRENT["puzzle"] == puzzle
    assert app_module.CURRENT["solution"] is not None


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


def test_new_route_rejects_impossible_clue_count(client):
    with pytest.raises(ValueError):
        client.get("/new", query_string={"clues": "0"})


def test_new_route_rejects_non_integer_clues(client):
    with pytest.raises(ValueError):
        client.get("/new", query_string={"clues": "invalid"})


def test_check_route_requires_active_game(client):
    response = client.post(
        "/check",
        json={"board": [[0] * 9 for _ in range(9)]},
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "No game in progress"}


def test_check_route_accepts_matching_solution(client):
    client.get("/new")
    solution = app_module.CURRENT["solution"]

    response = client.post("/check", json={"board": solution})

    assert response.status_code == 200
    assert response.get_json() == {"incorrect": []}


def test_check_route_returns_all_incorrect_coordinates(client):
    client.get("/new")
    solution = app_module.CURRENT["solution"]
    board = [[0] * 9 for _ in range(9)]

    response = client.post("/check", json={"board": board})

    assert response.status_code == 200
    incorrect = response.get_json()["incorrect"]
    assert len(incorrect) == sum(
        board[row][column] != solution[row][column]
        for row in range(9)
        for column in range(9)
    )
    assert incorrect == [
        [row, column]
        for row in range(9)
        for column in range(9)
        if board[row][column] != solution[row][column]
    ]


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

    with pytest.raises((TypeError, IndexError)):
        client.post("/check", json=payload)


def test_check_route_rejects_missing_json_content_type(client):
    client.get("/new")

    response = client.post("/check", data="not json")

    assert response.status_code == 415


def test_check_route_only_accepts_post(client):
    response = client.get("/check")

    assert response.status_code == 405
