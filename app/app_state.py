from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

from app.models import Membre, Notification, Projet, Tache, UserStory


@dataclass
class AppState:
    projets: dict[str, Projet] = field(default_factory=dict)
    taches: dict[str, Tache] = field(default_factory=dict)
    user_stories: dict[str, UserStory] = field(default_factory=dict)
    membres: dict[str, Membre] = field(default_factory=dict)
    notifications: list[Notification] = field(default_factory=list)
    membre_actif_id: Optional[str] = None

    # Listeners sont reconstruits à chaque démarrage (non sérialisés)
    def __post_init__(self) -> None:
        self._listeners: list[Callable[[], None]] = []

    def __getstate__(self) -> dict:
        state = self.__dict__.copy()
        state.pop("_listeners", None)
        return state

    def __setstate__(self, state: dict) -> None:
        self.__dict__.update(state)
        self._listeners = []

    def subscribe(self, callback: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(callback)

        def unsubscribe() -> None:
            if callback in self._listeners:
                self._listeners.remove(callback)

        return unsubscribe

    def notify_change(self) -> None:
        for cb in list(self._listeners):
            try:
                cb()
            except Exception:
                # Un listener cassé ne doit pas empêcher les autres de tourner.
                pass

    # ------------------------------------------------------------------
    # Helpers de requêtage
    # ------------------------------------------------------------------
    def taches_du_projet(self, projet_id: str) -> list[Tache]:
        return sorted(
            (t for t in self.taches.values() if t.projet_id == projet_id),
            key=lambda t: t.position,
        )

    def taches_de_user_story(self, user_story_id: str) -> list[Tache]:
        return sorted(
            (t for t in self.taches.values() if t.user_story_id == user_story_id),
            key=lambda t: t.position,
        )

    def user_stories_du_projet(self, projet_id: str) -> list[UserStory]:
        return [us for us in self.user_stories.values() if us.projet_id == projet_id]

    def notifications_pour(self, membre_id: str) -> list[Notification]:
        return sorted(
            (n for n in self.notifications if n.destinataire_id == membre_id),
            key=lambda n: n.cree_le,
            reverse=True,
        )

    def notifications_non_lues(self, membre_id: str) -> int:
        return sum(
            1
            for n in self.notifications
            if n.destinataire_id == membre_id and not n.lue
        )
