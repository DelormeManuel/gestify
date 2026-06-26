from __future__ import annotations

from datetime import date

import pytest


def test_creer_user_story(services):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    us = services["user_story"].creer(p.id, "Connexion", "utilisateur", "me connecter", "accéder à mon espace")
    assert us.projet_id == p.id
    assert "En tant que utilisateur" in us.format_canonique()


def test_creer_user_story_champs_vides_erreur(services):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    with pytest.raises(ValueError):
        services["user_story"].creer(p.id, "", "qui", "besoin", "résultat")


def test_grouper_par_fonctionnalite(services):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    services["user_story"].creer(p.id, "F1", "a", "b", "c")
    services["user_story"].creer(p.id, "F1", "a", "d", "e")
    services["user_story"].creer(p.id, "F2", "a", "b", "c")
    groupes = services["user_story"].grouper_par_fonctionnalite(p.id)
    assert set(groupes.keys()) == {"F1", "F2"}
    assert len(groupes["F1"]) == 2
    assert len(groupes["F2"]) == 1
