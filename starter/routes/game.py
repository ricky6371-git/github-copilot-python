"""Routes for the legacy Flask Sudoku game."""

from flask import Flask, jsonify, render_template, request

from services.game_state import GameState, set_game
from sudoku.generator import generate_puzzle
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
        clues = int(request.args.get("clues", 35))
        puzzle, solution = generate_puzzle(clues)
        set_game(state, puzzle, solution)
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
