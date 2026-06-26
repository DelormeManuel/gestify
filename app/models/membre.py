from __future__ import annotations

import uuid
from dataclasses import dataclass, field


def _new_id() -> str:
    return str(uuid.uuid4())


@dataclass
class Membre:
    nom: str
    role: str = ""
    couleur: str = "#3b6cf6"
    id: str = field(default_factory=_new_id)
