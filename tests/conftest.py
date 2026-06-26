from __future__ import annotations

from pathlib import Path

import pytest

from app.app_state import AppState
from app.services import (
    MembreService,
    NotificationService,
    ProjetService,
    TacheService,
    UserStoryService,
)
from app.storage import BinaryStore


@pytest.fixture
def store(tmp_path: Path) -> BinaryStore:
    return BinaryStore(tmp_path / "test.bin")


@pytest.fixture
def state() -> AppState:
    return AppState()


@pytest.fixture
def services(state, store):
    membre = MembreService(state, store)
    projet = ProjetService(state, store)
    notif = NotificationService(state, store)
    tache = TacheService(state, store, notif)
    us = UserStoryService(state, store)
    return {
        "membre": membre,
        "projet": projet,
        "notif": notif,
        "tache": tache,
        "user_story": us,
    }
