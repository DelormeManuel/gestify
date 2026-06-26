from __future__ import annotations

from app.app_state import AppState
from app.models import Notification, Tache
from app.storage import BinaryStore


class NotificationService:
    def __init__(self, state: AppState, store: BinaryStore):
        self.state = state
        self.store = store

    def _persist(self) -> None:
        self.store.save(self.state)
        self.state.notify_change()

    def lister(self, membre_id: str) -> list[Notification]:
        return self.state.notifications_pour(membre_id)

    def compter_non_lues(self, membre_id: str) -> int:
        return self.state.notifications_non_lues(membre_id)

    def notifier_assignation(self, destinataire_id: str, tache: Tache) -> Notification:
        message = f"Une nouvelle tâche vous a été assignée : « {tache.titre} »."
        if tache.date_limite is not None:
            message += f" Échéance : {tache.date_limite.isoformat()}."
        notif = Notification(
            destinataire_id=destinataire_id,
            tache_id=tache.id,
            message=message,
        )
        self.state.notifications.append(notif)
        self._persist()
        return notif

    def marquer_lue(self, notification_id: str) -> None:
        for n in self.state.notifications:
            if n.id == notification_id:
                n.lue = True
                break
        self._persist()

    def marquer_toutes_lues(self, membre_id: str) -> None:
        for n in self.state.notifications:
            if n.destinataire_id == membre_id:
                n.lue = True
        self._persist()
