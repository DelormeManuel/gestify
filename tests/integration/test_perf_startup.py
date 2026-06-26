from __future__ import annotations

import time
from datetime import date
from pathlib import Path

from app.app_state import AppState
from app.models import Priorite, Projet, Statut, Tache, UserStory
from app.storage import BinaryStore


def test_load_1000_taches_sous_2_secondes(tmp_path: Path):
    store = BinaryStore(tmp_path / "perf.bin")
    state = AppState()
    projet = Projet(nom="Perf", description="", date_livraison=date(2030, 1, 1))
    state.projets[projet.id] = projet
    us = UserStory(
        projet_id=projet.id, fonctionnalite="F", concerne="A", besoin="B", resultat_attendu="C"
    )
    state.user_stories[us.id] = us
    for i in range(1000):
        t = Tache(
            projet_id=projet.id,
            user_story_id=us.id,
            titre=f"Tache {i}",
            priorite=Priorite.MOYENNE,
            statut=Statut.A_FAIRE,
            position=i,
        )
        state.taches[t.id] = t
    store.save(state)

    start = time.perf_counter()
    reloaded = store.load()
    elapsed = time.perf_counter() - start

    assert len(reloaded.taches) == 1000
    assert elapsed < 2.0, f"Chargement trop lent : {elapsed:.3f}s"
