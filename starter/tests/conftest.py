import sys
from pathlib import Path

import pytest


STARTER_DIR = Path(__file__).resolve().parents[1]
if str(STARTER_DIR) not in sys.path:
    sys.path.insert(0, str(STARTER_DIR))

import app as app_module


@pytest.fixture
def flask_app():
    app_module.app.config.update(TESTING=True)
    app_module.CURRENT["puzzle"] = None
    app_module.CURRENT["solution"] = None
    app_module.CURRENT["difficulty"] = None
    app_module.CURRENT["hinted_cells"] = {}
    app_module.CURRENT["hints_used"] = 0
    yield app_module.app
    app_module.CURRENT["puzzle"] = None
    app_module.CURRENT["solution"] = None
    app_module.CURRENT["difficulty"] = None
    app_module.CURRENT["hinted_cells"] = {}
    app_module.CURRENT["hints_used"] = 0


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()
