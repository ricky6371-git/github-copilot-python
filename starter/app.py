"""Flask application setup for the legacy Sudoku game."""

import os
import secrets

from flask import Flask

from routes.game import register_game_routes
from services.game_state import GameStateStore

app = Flask(__name__)
app.config["SECRET_KEY"] = (
    os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
)
GAME_STATES = GameStateStore()
register_game_routes(app, GAME_STATES)


if __name__ == "__main__":
    app.run()