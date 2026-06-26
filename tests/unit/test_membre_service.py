from __future__ import annotations

import pytest

from app.models import Tache
from app.services.membre_service import MembreInUseError


def test_creer_membre(services, state):
    m = services["membre"].creer("Alice", role="Cheffe")
    assert state.membres[m.id].nom == "Alice"
    assert state.membres[m.id].role == "Cheffe"


def test_creer_membre_sans_nom_leve_erreur(services):
    with pytest.raises(ValueError):
        services["membre"].creer("   ")


def test_modifier_membre(services):
    m = services["membre"].creer("Alice")
    services["membre"].modifier(m.id, nom="Alice B.", role="Cheffe")
    assert m.nom == "Alice B."
    assert m.role == "Cheffe"


def test_supprimer_refuse_si_tache_assignee(services, state):
    m = services["membre"].creer("Alice")
    state.taches["t1"] = Tache(projet_id="p1", user_story_id="us1", titre="x", assignee_id=m.id)
    with pytest.raises(MembreInUseError):
        services["membre"].supprimer(m.id)


def test_definir_actif(services, state):
    m = services["membre"].creer("Alice")
    services["membre"].definir_actif(m.id)
    assert state.membre_actif_id == m.id
