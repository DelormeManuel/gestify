from __future__ import annotations

from datetime import date

import pytest

from app.models import Priorite, Statut


def _setup_us(services):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    us = services["user_story"].creer(p.id, "Connexion", "user", "me connecter", "accéder")
    return p, us


def test_creer_tache_assigne_position_incrementale(services):
    p, us = _setup_us(services)
    t1 = services["tache"].creer(us.id, "Tache 1")
    t2 = services["tache"].creer(us.id, "Tache 2")
    t3 = services["tache"].creer(us.id, "Tache 3")
    assert [t1.position, t2.position, t3.position] == [0, 1, 2]
    assert t1.projet_id == p.id  # derived from user story


def test_creer_tache_user_story_inconnue(services):
    with pytest.raises(KeyError):
        services["tache"].creer("inconnue", "Tache")


def test_modifier_tache(services):
    _, us = _setup_us(services)
    t = services["tache"].creer(us.id, "Tache")
    services["tache"].modifier(
        t.id, titre="Titre 2", priorite=Priorite.URGENTE, statut=Statut.EN_COURS
    )
    assert t.titre == "Titre 2"
    assert t.priorite == Priorite.URGENTE
    assert t.statut == Statut.EN_COURS


def test_deplacer_maintient_positions_uniques(services):
    _, us = _setup_us(services)
    t1 = services["tache"].creer(us.id, "1")
    t2 = services["tache"].creer(us.id, "2")
    t3 = services["tache"].creer(us.id, "3")

    services["tache"].deplacer(t3.id, -2)
    ordered = services["tache"].lister_par_user_story(us.id)
    assert [t.titre for t in ordered] == ["3", "1", "2"]
    assert [t.position for t in ordered] == [0, 1, 2]


def test_supprimer_recompacte_positions(services):
    _, us = _setup_us(services)
    services["tache"].creer(us.id, "1")
    t2 = services["tache"].creer(us.id, "2")
    services["tache"].creer(us.id, "3")
    services["tache"].supprimer(t2.id)
    ordered = services["tache"].lister_par_user_story(us.id)
    assert [t.titre for t in ordered] == ["1", "3"]
    assert [t.position for t in ordered] == [0, 1]


def test_creer_tache_avec_assignation_emet_notification(services, state):
    _, us = _setup_us(services)
    m = services["membre"].creer("Alice")

    t = services["tache"].creer(
        us.id, "Tache", assignee_id=m.id, date_limite=date(2030, 2, 1)
    )

    assert t.assignee_id == m.id
    assert t.date_limite == date(2030, 2, 1)
    assert len(state.notifications) == 1
    assert state.notifications[0].destinataire_id == m.id


def test_modifier_reassignation_emet_notification(services, state):
    _, us = _setup_us(services)
    a = services["membre"].creer("Alice")
    b = services["membre"].creer("Bob")
    t = services["tache"].creer(us.id, "T", assignee_id=a.id, date_limite=date(2030, 2, 1))

    services["tache"].modifier(t.id, assignee_id=b.id, date_limite=date(2030, 2, 5))

    assert len(state.notifications) == 2
    assert state.notifications[-1].destinataire_id == b.id


def test_assigner_sans_date_limite_erreur(services):
    _, us = _setup_us(services)
    m = services["membre"].creer("Alice")
    with pytest.raises(ValueError):
        services["tache"].creer(us.id, "Tache", assignee_id=m.id, date_limite=None)


def test_desassigner_nettoie_date_limite(services):
    _, us = _setup_us(services)
    m = services["membre"].creer("Alice")
    t = services["tache"].creer(us.id, "T", assignee_id=m.id, date_limite=date(2030, 2, 1))

    services["tache"].desassigner(t.id)

    assert t.assignee_id is None
    assert t.date_limite is None
