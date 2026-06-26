"""Conteneur unique pour les services et l'état partagés entre les pages."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.app_state import AppState
from app.services import (
    MembreService,
    NotificationService,
    ProjetService,
    TacheService,
    UserStoryService,
)
from app.storage import BinaryStore


@dataclass
class Services:
    state: AppState
    store: BinaryStore
    projet: ProjetService
    tache: TacheService
    membre: MembreService
    notification: NotificationService
    user_story: UserStoryService


_instance: Optional[Services] = None


def init(data_path: Path | None = None) -> Services:
    global _instance
    path = data_path or Path("data/gestify_data.bin")
    store = BinaryStore(path)
    state = store.load()
    notification = NotificationService(state, store)
    services = Services(
        state=state,
        store=store,
        projet=ProjetService(state, store),
        tache=TacheService(state, store, notification),
        membre=MembreService(state, store),
        notification=notification,
        user_story=UserStoryService(state, store),
    )
    _instance = services
    return services


def get() -> Services:
    if _instance is None:
        return init()
    return _instance


# State dragged-task pour drag & drop transversal entre colonnes du dashboard.
_dragged_tache_id: Optional[str] = None


def set_dragged(tache_id: str | None) -> None:
    global _dragged_tache_id
    _dragged_tache_id = tache_id


def take_dragged() -> Optional[str]:
    global _dragged_tache_id
    val = _dragged_tache_id
    _dragged_tache_id = None
    return val
