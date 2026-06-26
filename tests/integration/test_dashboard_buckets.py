from __future__ import annotations

from datetime import date, timedelta

from app.models import Priorite, Statut


def test_dashboard_categorise_correctement(services):
    p = services["projet"].creer("X", "d", date.today() + timedelta(days=60))
    us = services["user_story"].creer(p.id, "F", "A", "B", "C")
    m = services["membre"].creer("Alice")

    services["tache"].creer(us.id, "EC", priorite=Priorite.MOYENNE, statut=Statut.EN_COURS)
    services["tache"].creer(us.id, "AF", priorite=Priorite.BASSE, statut=Statut.A_FAIRE)
    services["tache"].creer(us.id, "T", priorite=Priorite.MOYENNE, statut=Statut.TERMINEE)
    urgente = services["tache"].creer(us.id, "U", priorite=Priorite.URGENTE, statut=Statut.A_FAIRE)
    proche = services["tache"].creer(
        us.id, "P", priorite=Priorite.MOYENNE, statut=Statut.EN_COURS,
        assignee_id=m.id, date_limite=date.today() + timedelta(days=2),
    )

    taches = services["tache"].lister(p.id)

    by_statut = {}
    for t in taches:
        by_statut.setdefault(t.statut, []).append(t)
    assert {s: len(v) for s, v in by_statut.items()} == {
        Statut.A_FAIRE: 2,
        Statut.EN_COURS: 2,
        Statut.TERMINEE: 1,
    }

    urgentes_actives = [
        t for t in taches if t.priorite == Priorite.URGENTE and t.statut != Statut.TERMINEE
    ]
    assert len(urgentes_actives) == 1 and urgentes_actives[0].id == urgente.id

    seuil = date.today() + timedelta(days=7)
    echeances = [
        t for t in taches
        if t.date_limite is not None and t.date_limite <= seuil and t.statut != Statut.TERMINEE
    ]
    assert len(echeances) == 1 and echeances[0].id == proche.id
