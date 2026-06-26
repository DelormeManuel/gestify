from __future__ import annotations

from app.app_state import AppState
from app.models import Membre
from app.storage import BinaryStore


class MembreInUseError(Exception):
    """Le membre est référencé par au moins une tâche assignée."""


class MembreService:
    def __init__(self, state: AppState, store: BinaryStore):
        self.state = state
        self.store = store

    def _persist(self) -> None:
        self.store.save(self.state)
        self.state.notify_change()

    def lister(self) -> list[Membre]:
        return sorted(self.state.membres.values(), key=lambda m: m.nom.lower())

    def obtenir(self, membre_id: str) -> Membre | None:
        return self.state.membres.get(membre_id)

    def creer(self, nom: str, role: str = "", couleur: str = "#3b6cf6") -> Membre:
        membre = Membre(nom=nom.strip(), role=role.strip(), couleur=couleur)
        if not membre.nom:
            raise ValueError("Le nom du membre est obligatoire.")
        self.state.membres[membre.id] = membre
        self._persist()
        return membre

    def modifier(
        self,
        membre_id: str,
        nom: str | None = None,
        role: str | None = None,
        couleur: str | None = None,
    ) -> Membre:
        membre = self.state.membres[membre_id]
        if nom is not None:
            nom = nom.strip()
            if not nom:
                raise ValueError("Le nom du membre est obligatoire.")
            membre.nom = nom
        if role is not None:
            membre.role = role.strip()
        if couleur is not None:
            membre.couleur = couleur
        self._persist()
        return membre

    def supprimer(self, membre_id: str) -> None:
        if any(t.assignee_id == membre_id for t in self.state.taches.values()):
            raise MembreInUseError(
                "Impossible de supprimer ce membre : des tâches lui sont assignées."
            )
        self.state.membres.pop(membre_id, None)
        if self.state.membre_actif_id == membre_id:
            self.state.membre_actif_id = None
        # Purge des notifications du membre
        self.state.notifications = [
            n for n in self.state.notifications if n.destinataire_id != membre_id
        ]
        self._persist()

    def definir_actif(self, membre_id: str | None) -> None:
        if membre_id is not None and membre_id not in self.state.membres:
            raise KeyError(membre_id)
        self.state.membre_actif_id = membre_id
        self._persist()
