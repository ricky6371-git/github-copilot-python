"""Flask application setup for the legacy Sudoku game."""

from flask import Flask

from routes.game import register_game_routes
from services.game_state import GameState

app = Flask(__name__)

# Keep a simple in-memory store for current puzzle and solution
CURRENT: GameState = {
    "puzzle": None,
    "solution": None,
    "difficulty": None,
    "hinted_cells": {},
    "hints_used": 0,
}

register_game_routes(app, CURRENT)


if __name__ == "__main__":
    app.run(debug=True)