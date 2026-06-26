from __future__ import annotations

import os
import pickle
from pathlib import Path

from app.app_state import AppState


class BinaryStore:
    """Persistance unique sous forme de fichier binaire (pickle).

    Conforme aux FR-017/018/019 : un seul fichier binaire, lu au démarrage,
    réécrit atomiquement après chaque mutation, aucun service externe.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> AppState:
        if not self.path.exists():
            return AppState()
        try:
            with self.path.open("rb") as f:
                state = pickle.load(f)
        except (EOFError, pickle.UnpicklingError):
            # Fichier vide ou corrompu : repartir sur un état neuf.
            return AppState()
        if not isinstance(state, AppState):
            return AppState()
        return state

    def save(self, state: AppState) -> None:
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp_path.open("wb") as f:
            pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, self.path)
