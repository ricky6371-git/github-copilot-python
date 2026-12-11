"""Session-scoped in-memory storage for Sudoku games."""

from threading import Lock
from time import monotonic
from typing import Dict, Optional, Tuple

from typing_extensions import TypedDict

from sudoku.board import Board

GAME_STATE_TTL_SECONDS = 24 * 60 * 60


class GameState(TypedDict):
    """State for one browser session's active puzzle and metadata."""

    puzzle: Optional[Board]
    solution: Optional[Board]
    difficulty: Optional[str]
    hinted_cells: Dict[Tuple[int, int], int]
    hints_used: int


def create_game_state() -> GameState:
    """Create an empty state for a browser session."""
    return {
        "puzzle": None,
        "solution": None,
        "difficulty": None,
        "hinted_cells": {},
        "hints_used": 0,
    }


class GameStateStore:
    """Keep active games separate by opaque browser-session identifier."""

    def __init__(self, ttl_seconds: int = GAME_STATE_TTL_SECONDS) -> None:
        self._ttl_seconds = ttl_seconds
        self._states: Dict[str, GameState] = {}
        self._last_access: Dict[str, float] = {}
        self._lock = Lock()

    def get(self, session_id: str) -> GameState:
        """Return or create a session state and expire inactive sessions."""
        if not isinstance(session_id, str) or not session_id:
            raise ValueError("session_id must be a non-empty string")

        now = monotonic()
        with self._lock:
            expired_sessions = [
                stored_session_id
                for stored_session_id, last_access in self._last_access.items()
                if now - last_access > self._ttl_seconds
            ]
            for stored_session_id in expired_sessions:
                del self._states[stored_session_id]
                del self._last_access[stored_session_id]

            if session_id not in self._states:
                self._states[session_id] = create_game_state()
            self._last_access[session_id] = now
            return self._states[session_id]

    def clear(self) -> None:
        """Remove all session state; intended for test isolation."""
        with self._lock:
            self._states.clear()
            self._last_access.clear()


def reset_game(state: GameState) -> None:
    """Clear puzzle and solution state."""
    state["puzzle"] = None
    state["solution"] = None
    state["difficulty"] = None
    state["hinted_cells"] = {}
    state["hints_used"] = 0


def set_game(
    state: GameState,
    puzzle: Board,
    solution: Board,
    difficulty: Optional[str] = None,
) -> None:
    """Store the active puzzle, solution, and optional difficulty."""
    state["puzzle"] = puzzle
    state["solution"] = solution
    state["difficulty"] = difficulty
    state["hinted_cells"] = {}
    state["hints_used"] = 0
