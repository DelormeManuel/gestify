from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from .enums import Priorite, Statut


def _new_id() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now()


@dataclass
class Tache:
    projet_id: str
    user_story_id: str
    titre: str
    description: str = ""
    priorite: Priorite = Priorite.MOYENNE
    statut: Statut = Statut.A_FAIRE
    assignee_id: Optional[str] = None
    date_limite: Optional[date] = None
    position: int = 0
    id: str = field(default_factory=_new_id)
    cree_le: datetime = field(default_factory=_now)
    modifie_le: datetime = field(default_factory=_now)

    def touch(self) -> None:
        self.modifie_le = _now()
