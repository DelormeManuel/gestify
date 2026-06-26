from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


def _new_id() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now()


@dataclass
class UserStory:
    projet_id: str
    fonctionnalite: str
    concerne: str
    besoin: str
    resultat_attendu: str
    id: str = field(default_factory=_new_id)
    cree_le: datetime = field(default_factory=_now)
    modifie_le: datetime = field(default_factory=_now)

    def touch(self) -> None:
        self.modifie_le = _now()

    def format_canonique(self) -> str:
        return (
            f"En tant que {self.concerne}, je veux {self.besoin} "
            f"afin de {self.resultat_attendu} — pour la fonctionnalité {self.fonctionnalite}."
        )
