from __future__ import annotations

from enum import Enum


class Priorite(Enum):
    BASSE = "Basse"
    MOYENNE = "Moyenne"
    HAUTE = "Haute"
    URGENTE = "Urgente"


class Statut(Enum):
    A_FAIRE = "À faire"
    EN_COURS = "En cours"
    EN_REVUE = "En revue"
    TERMINEE = "Terminée"
