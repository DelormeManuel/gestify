from __future__ import annotations

from datetime import date


def _setup(services):
    p = services["projet"].creer("X", "d", date(2030, 1, 1))
    us = services["user_story"].creer(p.id, "Connexion", "user", "me connecter", "accéder")
    return p, us


def test_marquer_lue(services, state):
    _, us = _setup(services)
    m = services["membre"].creer("Alice")
    services["tache"].creer(us.id, "Tache", assignee_id=m.id, date_limite=date(2030, 2, 1))

    notif = state.notifications[0]
    assert notif.lue is False
    services["notif"].marquer_lue(notif.id)
    assert notif.lue is True


def test_marquer_toutes_lues(services, state):
    _, us = _setup(services)
    m = services["membre"].creer("Alice")
    services["tache"].creer(us.id, "T1", assignee_id=m.id, date_limite=date(2030, 2, 1))
    services["tache"].creer(us.id, "T2", assignee_id=m.id, date_limite=date(2030, 2, 5))

    assert services["notif"].compter_non_lues(m.id) == 2
    services["notif"].marquer_toutes_lues(m.id)
    assert services["notif"].compter_non_lues(m.id) == 0
