import sys
from pathlib import Path

import pytest


STARTER_DIR = Path(__file__).resolve().parents[1]
if str(STARTER_DIR) not in sys.path:
    sys.path.insert(0, str(STARTER_DIR))

import app as app_module
from routes.game import SESSION_ID_KEY


@pytest.fixture
def flask_app():
    app_module.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
    )
    app_module.GAME_STATES.clear()
    yield app_module.app
    app_module.GAME_STATES.clear()


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()


def get_game_state(client):
    """Get the test client's server-side game state."""
    with client.session_transaction() as browser_session:
        session_id = browser_session.get(SESSION_ID_KEY)
    if session_id is None:
        return None
    return app_module.GAME_STATES.get(session_id)
