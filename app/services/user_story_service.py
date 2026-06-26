from __future__ import annotations

from app.app_state import AppState
from app.models import UserStory
from app.storage import BinaryStore


class UserStoryService:
    def __init__(self, state: AppState, store: BinaryStore):
        self.state = state
        self.store = store

    def _persist(self) -> None:
        self.store.save(self.state)
        self.state.notify_change()

    def lister(self, projet_id: str) -> list[UserStory]:
        return sorted(
            self.state.user_stories_du_projet(projet_id),
            key=lambda us: (us.fonctionnalite.lower(), us.cree_le),
        )

    def grouper_par_fonctionnalite(self, projet_id: str) -> dict[str, list[UserStory]]:
        groupes: dict[str, list[UserStory]] = {}
        for us in self.lister(projet_id):
            groupes.setdefault(us.fonctionnalite, []).append(us)
        return groupes

    def obtenir(self, story_id: str) -> UserStory | None:
        return self.state.user_stories.get(story_id)

    def creer(
        self,
        projet_id: str,
        fonctionnalite: str,
        concerne: str,
        besoin: str,
        resultat_attendu: str,
    ) -> UserStory:
        if projet_id not in self.state.projets:
            raise KeyError(f"Projet inconnu : {projet_id}")
        fonctionnalite = fonctionnalite.strip()
        concerne = concerne.strip()
        besoin = besoin.strip()
        resultat_attendu = resultat_attendu.strip()
        if not (fonctionnalite and concerne and besoin and resultat_attendu):
            raise ValueError("Tous les champs de la user story sont obligatoires.")
        us = UserStory(
            projet_id=projet_id,
            fonctionnalite=fonctionnalite,
            concerne=concerne,
            besoin=besoin,
            resultat_attendu=resultat_attendu,
        )
        self.state.user_stories[us.id] = us
        self._persist()
        return us

    def modifier(
        self,
        story_id: str,
        fonctionnalite: str | None = None,
        concerne: str | None = None,
        besoin: str | None = None,
        resultat_attendu: str | None = None,
    ) -> UserStory:
        us = self.state.user_stories[story_id]
        if fonctionnalite is not None:
            fonctionnalite = fonctionnalite.strip()
            if not fonctionnalite:
                raise ValueError("La fonctionnalité est obligatoire.")
            us.fonctionnalite = fonctionnalite
        if concerne is not None:
            concerne = concerne.strip()
            if not concerne:
                raise ValueError("Le champ « concerne » est obligatoire.")
            us.concerne = concerne
        if besoin is not None:
            besoin = besoin.strip()
            if not besoin:
                raise ValueError("Le besoin est obligatoire.")
            us.besoin = besoin
        if resultat_attendu is not None:
            resultat_attendu = resultat_attendu.strip()
            if not resultat_attendu:
                raise ValueError("Le résultat attendu est obligatoire.")
            us.resultat_attendu = resultat_attendu
        us.touch()
        self._persist()
        return us

    def supprimer(self, story_id: str) -> None:
        self.state.user_stories.pop(story_id, None)
        self._persist()
