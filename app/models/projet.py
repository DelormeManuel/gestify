from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime


def _new_id() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now()


@dataclass
class Projet:
    nom: str
    description: str
    date_livraison: date
    id: str = field(default_factory=_new_id)
    cree_le: datetime = field(default_factory=_now)
    modifie_le: datetime = field(default_factory=_now)

    def touch(self) -> None:
        self.modifie_le = _now()
