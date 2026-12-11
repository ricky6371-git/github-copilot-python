"""Routes for the legacy Flask Sudoku game."""

import random
import secrets
from typing import Optional

from flask import Flask, jsonify, render_template, request, session

from sudoku.board import Board, EMPTY
from services.game_state import GameState, GameStateStore, set_game
from sudoku.generator import (
    DIFFICULTY_CLUES,
    generate_puzzle,
    generate_puzzle_for_difficulty,
)
from sudoku.validator import (
    find_conflicting_positions,
    find_incorrect_positions,
    is_complete_solution,
    is_valid_board,
    preserves_clues,
    preserves_hinted_cells,
)


SESSION_ID_KEY = "sudoku_game_session_id"


def register_game_routes(app: Flask, state_store: GameStateStore) -> None:
    """Register Sudoku routes on a Flask application."""

    def get_session_state() -> GameState:
        session_id = session.get(SESSION_ID_KEY)
        if session_id is None:
            session_id = secrets.token_urlsafe(32)
            session[SESSION_ID_KEY] = session_id
        return state_store.get(session_id)

    @app.route("/")
    def index():
        """Render the Sudoku game page."""
        return render_template("index.html")

    @app.route("/new")
    def new_game():
        """Generate a puzzle and return only the puzzle board."""
        state = get_session_state()
        requested_difficulty = request.args.get("difficulty")
        if requested_difficulty is not None and "clues" in request.args:
            return jsonify(
                {"error": "Choose either difficulty or clues, not both"}
            ), 400

        try:
            if requested_difficulty is not None:
                difficulty = requested_difficulty.strip().lower()
                puzzle, solution = generate_puzzle_for_difficulty(difficulty)
            else:
                clues = int(request.args.get("clues", 35))
                puzzle, solution = generate_puzzle(clues)
                difficulty = next(
                    (
                        name
                        for name, clue_count in DIFFICULTY_CLUES.items()
                        if clue_count == clues
                    ),
                    None,
                )
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except RuntimeError as error:
            return jsonify(
                {"error": f"Could not generate the requested puzzle: {error}"}
            ), 503

        set_game(state, puzzle, solution, difficulty)
        return jsonify({"puzzle": puzzle})

    @app.route("/check", methods=["POST"])
    def check_solution():
        """Compare a submitted board with the active solution."""
        state = get_session_state()
        data = request.get_json()
        solution = state.get("solution")
        puzzle = state.get("puzzle")
        if solution is None or puzzle is None:
            return jsonify({"error": "No game in progress"}), 400
        board = _get_validated_board(data)
        if board is None:
            return jsonify(
                {"error": "Board must be a 9x9 grid containing values from 0 to 9"}
            ), 400
        if not preserves_clues(puzzle, board):
            return jsonify({"error": "Prefilled cells cannot be changed"}), 400
        if not preserves_hinted_cells(state["hinted_cells"], board):
            return jsonify({"error": "Hinted cells cannot be changed"}), 400
        incorrect = [
            [row, column]
            for row, column in find_incorrect_positions(board, solution)
            if board[row][column] != EMPTY and puzzle[row][column] == EMPTY
        ]
        return jsonify({"incorrect": incorrect})

    @app.route("/validate", methods=["POST"])
    def validate_board():
        """Return live conflicts and completion status for a submitted board."""
        state = get_session_state()
        data = request.get_json()
        puzzle = state.get("puzzle")
        solution = state.get("solution")
        if puzzle is None or solution is None:
            return jsonify({"error": "No game in progress"}), 400

        board = _get_validated_board(data)
        if board is None:
            return jsonify(
                {"error": "Board must be a 9x9 grid containing values from 0 to 9"}
            ), 400
        if not preserves_clues(puzzle, board):
            return jsonify({"error": "Prefilled cells cannot be changed"}), 400
        if not preserves_hinted_cells(state["hinted_cells"], board):
            return jsonify({"error": "Hinted cells cannot be changed"}), 400

        conflicts = find_conflicting_positions(board)
        complete = (
            not conflicts
            and is_complete_solution(board)
            and board == solution
        )
        return jsonify(
            {
                "conflicts": conflicts,
                "valid": not conflicts,
                "complete": complete,
            }
        )

    @app.route("/hint", methods=["POST"])
    def provide_hint():
        """Fill one empty cell with its value from the active solution."""
        state = get_session_state()
        data = request.get_json()
        puzzle = state.get("puzzle")
        solution = state.get("solution")
        if puzzle is None or solution is None:
            return jsonify({"error": "No game in progress"}), 400

        board = _get_validated_board(data)
        if board is None:
            return jsonify(
                {"error": "Board must be a 9x9 grid containing values from 0 to 9"}
            ), 400
        if not preserves_clues(puzzle, board):
            return jsonify({"error": "Prefilled cells cannot be changed"}), 400
        hinted_cells = state["hinted_cells"]
        if not preserves_hinted_cells(hinted_cells, board):
            return jsonify({"error": "Hinted cells cannot be changed"}), 400

        if board == solution:
            return jsonify({"error": "Puzzle is already completed"}), 409

        empty_cells = [
            (row, column)
            for row in range(len(board))
            for column in range(len(board[row]))
            if (
                board[row][column] == 0
                and (row, column) not in hinted_cells
            )
        ]
        if not empty_cells:
            return jsonify({"error": "No empty cells remain to hint"}), 409

        row, column = random.choice(empty_cells)
        value = solution[row][column]
        hinted_cells[(row, column)] = value
        state["hints_used"] += 1
        return jsonify(
            {
                "row": row,
                "column": column,
                "value": value,
                "hints_used": state["hints_used"],
            }
        )


def _get_validated_board(data: object) -> Optional[Board]:
    """Extract a well-formed board from a JSON object."""
    if not isinstance(data, dict):
        return None
    board = data.get("board")
    if not is_valid_board(board):
        return None
    return board
