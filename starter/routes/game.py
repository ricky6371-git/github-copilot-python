"""Routes for the legacy Flask Sudoku game."""

from flask import Flask, jsonify, render_template, request

from services.game_state import GameState, set_game
from sudoku.generator import (
    DIFFICULTY_CLUES,
    generate_puzzle,
    generate_puzzle_for_difficulty,
)
from sudoku.validator import find_incorrect_positions


def register_game_routes(app: Flask, state: GameState) -> None:
    """Register Sudoku routes on a Flask application."""

    @app.route("/")
    def index():
        """Render the Sudoku game page."""
        return render_template("index.html")

    @app.route("/new")
    def new_game():
        """Generate a puzzle and return only the puzzle board."""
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
            if requested_difficulty is None:
                raise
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
        data = request.json
        board = data.get("board")
        solution = state.get("solution")
        if solution is None:
            return jsonify({"error": "No game in progress"}), 400
        incorrect = find_incorrect_positions(board, solution)
        return jsonify({"incorrect": incorrect})
