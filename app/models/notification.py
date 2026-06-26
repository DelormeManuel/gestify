from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


def _new_id() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now()


@dataclass
class Notification:
    destinataire_id: str
    tache_id: str
    message: str
    id: str = field(default_factory=_new_id)
    cree_le: datetime = field(default_factory=_now)
    lue: bool = False
