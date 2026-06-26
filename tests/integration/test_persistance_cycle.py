from __future__ import annotations

from datetime import date
from pathlib import Path

from app.services import (
    MembreService,
    NotificationService,
    ProjetService,
    TacheService,
    UserStoryService,
)
from app.storage import BinaryStore


def _build_services(state, store):
    notif = NotificationService(state, store)
    return {
        "projet": ProjetService(state, store),
        "membre": MembreService(state, store),
        "tache": TacheService(state, store, notif),
        "user_story": UserStoryService(state, store),
        "notif": notif,
    }


def test_full_persistance_cycle(tmp_path: Path):
    store_path = tmp_path / "gestify.bin"

    store1 = BinaryStore(store_path)
    state1 = store1.load()
    s = _build_services(state1, store1)

    alice = s["membre"].creer("Alice", role="Cheffe")
    bob = s["membre"].creer("Bob", role="Dev")
    p = s["projet"].creer("Refonte site X", "Refonte complète", date(2030, 6, 1))
    us_login = s["user_story"].creer(p.id, "Connexion", "utilisateur", "me connecter", "accéder")
    us_design = s["user_story"].creer(p.id, "Design", "designer", "produire des maquettes", "valider")

    s["tache"].creer(us_design.id, "Maquettes", assignee_id=alice.id, date_limite=date(2030, 5, 1))
    s["tache"].creer(us_login.id, "Intégration HTML", assignee_id=bob.id, date_limite=date(2030, 5, 15))

    store2 = BinaryStore(store_path)
    state2 = store2.load()

    assert len(state2.projets) == 1
    assert len(state2.membres) == 2
    assert len(state2.user_stories) == 2
    assert len(state2.taches) == 2
    assert len(state2.notifications) == 2

    titres = sorted(t.titre for t in state2.taches.values())
    assert titres == ["Intégration HTML", "Maquettes"]

    # Chaque tâche connaît son user_story et son projet.
    for t in state2.taches.values():
        assert t.user_story_id in state2.user_stories
        assert t.projet_id == p.id
