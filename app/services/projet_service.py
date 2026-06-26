from __future__ import annotations

from datetime import date

from app.app_state import AppState
from app.models import Projet
from app.storage import BinaryStore


class ProjetService:
    def __init__(self, state: AppState, store: BinaryStore):
        self.state = state
        self.store = store

    def _persist(self) -> None:
        self.store.save(self.state)
        self.state.notify_change()

    def lister(self) -> list[Projet]:
        return sorted(self.state.projets.values(), key=lambda p: p.date_livraison)

    def obtenir(self, projet_id: str) -> Projet | None:
        return self.state.projets.get(projet_id)

    def creer(self, nom: str, description: str, date_livraison: date) -> Projet:
        nom = nom.strip()
        if not nom:
            raise ValueError("Le nom du projet est obligatoire.")
        if date_livraison is None:
            raise ValueError("La date de livraison est obligatoire.")
        projet = Projet(nom=nom, description=description.strip(), date_livraison=date_livraison)
        self.state.projets[projet.id] = projet
        self._persist()
        return projet

    def modifier(
        self,
        projet_id: str,
        nom: str | None = None,
        description: str | None = None,
        date_livraison: date | None = None,
    ) -> Projet:
        projet = self.state.projets[projet_id]
        if nom is not None:
            nom = nom.strip()
            if not nom:
                raise ValueError("Le nom du projet est obligatoire.")
            projet.nom = nom
        if description is not None:
            projet.description = description.strip()
        if date_livraison is not None:
            projet.date_livraison = date_livraison
        projet.touch()
        self._persist()
        return projet

    def supprimer(self, projet_id: str) -> None:
        # Cascade : supprime les tâches, les user stories, les notifications associées.
        self.state.projets.pop(projet_id, None)
        tache_ids_a_purger = {
            tid for tid, t in self.state.taches.items() if t.projet_id == projet_id
        }
        for tid in tache_ids_a_purger:
            self.state.taches.pop(tid, None)
        self.state.user_stories = {
            uid: us
            for uid, us in self.state.user_stories.items()
            if us.projet_id != projet_id
        }
        self.state.notifications = [
            n for n in self.state.notifications if n.tache_id not in tache_ids_a_purger
        ]
        self._persist()
