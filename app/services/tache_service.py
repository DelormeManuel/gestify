from __future__ import annotations

from datetime import date
from typing import Optional

from app.app_state import AppState
from app.models import Priorite, Statut, Tache
from app.storage import BinaryStore
from app.services.notification_service import NotificationService


class TacheService:
    def __init__(
        self,
        state: AppState,
        store: BinaryStore,
        notification_service: NotificationService,
    ):
        self.state = state
        self.store = store
        self.notifications = notification_service

    def _persist(self) -> None:
        self.store.save(self.state)
        self.state.notify_change()

    def lister(self, projet_id: str) -> list[Tache]:
        return self.state.taches_du_projet(projet_id)

    def lister_par_user_story(self, user_story_id: str) -> list[Tache]:
        return self.state.taches_de_user_story(user_story_id)

    def obtenir(self, tache_id: str) -> Tache | None:
        return self.state.taches.get(tache_id)

    def creer(
        self,
        user_story_id: str,
        titre: str,
        description: str = "",
        priorite: Priorite = Priorite.MOYENNE,
        statut: Statut = Statut.A_FAIRE,
        assignee_id: Optional[str] = None,
        date_limite: Optional[date] = None,
    ) -> Tache:
        titre = titre.strip()
        if not titre:
            raise ValueError("Le titre de la tâche est obligatoire.")
        user_story = self.state.user_stories.get(user_story_id)
        if user_story is None:
            raise KeyError(f"User story inconnue : {user_story_id}")
        if assignee_id is not None:
            if assignee_id not in self.state.membres:
                raise KeyError(f"Membre inconnu : {assignee_id}")
            if date_limite is None:
                raise ValueError("Une date limite est obligatoire lorsqu'une tâche est assignée.")

        projet_id = user_story.projet_id
        existants = self.state.taches_de_user_story(user_story_id)
        position = existants[-1].position + 1 if existants else 0

        tache = Tache(
            projet_id=projet_id,
            user_story_id=user_story_id,
            titre=titre,
            description=description.strip(),
            priorite=priorite,
            statut=statut,
            assignee_id=assignee_id,
            date_limite=date_limite,
            position=position,
        )
        self.state.taches[tache.id] = tache
        if assignee_id is not None:
            self.notifications.notifier_assignation(assignee_id, tache)
        self._persist()
        return tache

    def modifier(
        self,
        tache_id: str,
        titre: str | None = None,
        description: str | None = None,
        priorite: Priorite | None = None,
        statut: Statut | None = None,
        assignee_id: Optional[str] | object = ...,
        date_limite: Optional[date] | object = ...,
    ) -> Tache:
        """Modifie une tâche.

        `assignee_id` et `date_limite` utilisent une sentinelle (`...`) pour
        distinguer « non passé » de « passé à None » (désassignation explicite).
        """
        tache = self.state.taches[tache_id]
        if titre is not None:
            titre = titre.strip()
            if not titre:
                raise ValueError("Le titre de la tâche est obligatoire.")
            tache.titre = titre
        if description is not None:
            tache.description = description.strip()
        if priorite is not None:
            tache.priorite = priorite
        if statut is not None:
            tache.statut = statut

        # Gestion de l'assignation (avec sentinelle pour permettre None explicite).
        ancien_assignee = tache.assignee_id
        if assignee_id is not ...:
            if assignee_id is not None and assignee_id not in self.state.membres:
                raise KeyError(f"Membre inconnu : {assignee_id}")
            tache.assignee_id = assignee_id
        if date_limite is not ...:
            tache.date_limite = date_limite

        if tache.assignee_id is not None and tache.date_limite is None:
            raise ValueError("Une date limite est obligatoire lorsqu'une tâche est assignée.")
        if tache.assignee_id is None:
            tache.date_limite = None

        tache.touch()

        # Notifier le nouveau membre si l'assignation a effectivement changé.
        if tache.assignee_id is not None and tache.assignee_id != ancien_assignee:
            self.notifications.notifier_assignation(tache.assignee_id, tache)

        self._persist()
        return tache

    def supprimer(self, tache_id: str) -> None:
        tache = self.state.taches.pop(tache_id, None)
        if tache is None:
            return
        self._recompacter_positions(tache.user_story_id)
        self.state.notifications = [
            n for n in self.state.notifications if n.tache_id != tache_id
        ]
        self._persist()

    def _recompacter_positions(self, user_story_id: str) -> None:
        for index, tache in enumerate(self.state.taches_de_user_story(user_story_id)):
            tache.position = index

    def deplacer(self, tache_id: str, delta: int) -> None:
        if delta == 0:
            return
        tache = self.state.taches[tache_id]
        ordered = self.state.taches_de_user_story(tache.user_story_id)
        idx = ordered.index(tache)
        new_idx = max(0, min(len(ordered) - 1, idx + delta))
        if new_idx == idx:
            return
        ordered.pop(idx)
        ordered.insert(new_idx, tache)
        for i, t in enumerate(ordered):
            t.position = i
        self._persist()

    # ------------------------------------------------------------------
    # Helpers historiques pour compatibilité tests
    # ------------------------------------------------------------------
    def assigner(self, tache_id: str, membre_id: str, date_limite: date) -> Tache:
        if date_limite is None:
            raise ValueError("Une date limite est obligatoire lors de l'assignation.")
        return self.modifier(tache_id, assignee_id=membre_id, date_limite=date_limite)

    def desassigner(self, tache_id: str) -> Tache:
        return self.modifier(tache_id, assignee_id=None, date_limite=None)
