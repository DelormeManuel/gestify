"""Couleurs et helpers UI partagés."""
from __future__ import annotations

from app.models import Priorite, Statut

PRIORITE_COLOR = {
    Priorite.BASSE: "green",
    Priorite.MOYENNE: "blue",
    Priorite.HAUTE: "orange",
    Priorite.URGENTE: "red",
}

STATUT_COLOR = {
    Statut.A_FAIRE: "grey-7",
    Statut.EN_COURS: "blue",
    Statut.EN_REVUE: "orange",
    Statut.TERMINEE: "green",
}

STATUT_HEX = {
    Statut.A_FAIRE: "#6b7280",
    Statut.EN_COURS: "#3b6cf6",
    Statut.EN_REVUE: "#d68a1c",
    Statut.TERMINEE: "#3c8a4b",
}


def setup_colors() -> None:
    from nicegui import ui

    ui.colors(primary="#3b6cf6", secondary="#23252b", accent="#5d8bff")
