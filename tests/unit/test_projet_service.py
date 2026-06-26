from __future__ import annotations

from datetime import date

import pytest


def test_creer_projet(services, state):
    p = services["projet"].creer("Site X", "Refonte", date(2030, 1, 1))
    assert p.id in state.projets
    assert p.nom == "Site X"


def test_creer_projet_sans_nom_leve_erreur(services):
    with pytest.raises(ValueError):
        services["projet"].creer("   ", "desc", date(2030, 1, 1))


def test_modifier_projet(services):
    p = services["projet"].creer("Old", "d", date(2030, 1, 1))
    services["projet"].modifier(p.id, nom="New", description="dd", date_livraison=date(2031, 6, 1))
    assert p.nom == "New"
    assert p.description == "dd"
    assert p.date_livraison == date(2031, 6, 1)


def test_supprimer_projet_cascade_user_stories_et_taches(services, state):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    us = services["user_story"].creer(p.id, "F", "A", "B", "C")
    services["tache"].creer(us.id, "t1")
    services["tache"].creer(us.id, "t2")

    services["projet"].supprimer(p.id)

    assert p.id not in state.projets
    assert all(t.projet_id != p.id for t in state.taches.values())
    assert all(s.projet_id != p.id for s in state.user_stories.values())
