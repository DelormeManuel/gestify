from __future__ import annotations

from datetime import date
from pathlib import Path

from app.app_state import AppState
from app.models import Membre, Notification, Projet, Tache, UserStory
from app.storage import BinaryStore


def test_load_returns_empty_state_when_file_absent(tmp_path: Path):
    state = BinaryStore(tmp_path / "absent.bin").load()
    assert isinstance(state, AppState)
    assert state.projets == {}
    assert state.membres == {}


def test_save_then_load_roundtrip(tmp_path: Path):
    store = BinaryStore(tmp_path / "data.bin")
    state = AppState()
    membre = Membre(nom="Alice")
    state.membres[membre.id] = membre
    projet = Projet(nom="Site X", description="Refonte", date_livraison=date(2030, 1, 1))
    state.projets[projet.id] = projet
    us = UserStory(
        projet_id=projet.id, fonctionnalite="F", concerne="A", besoin="B", resultat_attendu="C"
    )
    state.user_stories[us.id] = us
    tache = Tache(projet_id=projet.id, user_story_id=us.id, titre="Maquette")
    state.taches[tache.id] = tache
    state.notifications.append(
        Notification(destinataire_id=membre.id, tache_id=tache.id, message="hello")
    )

    store.save(state)
    reloaded = store.load()

    assert isinstance(reloaded, AppState)
    assert membre.id in reloaded.membres
    assert reloaded.membres[membre.id].nom == "Alice"
    assert projet.id in reloaded.projets
    assert us.id in reloaded.user_stories
    assert tache.id in reloaded.taches
    assert reloaded.taches[tache.id].user_story_id == us.id
    assert len(reloaded.notifications) == 1


def test_atomic_save_no_tmp_file_left(tmp_path: Path):
    target = tmp_path / "data.bin"
    BinaryStore(target).save(AppState())
    assert target.exists()
    assert not target.with_suffix(target.suffix + ".tmp").exists()


def test_load_resets_to_empty_when_file_is_corrupt(tmp_path: Path):
    target = tmp_path / "corrupt.bin"
    target.write_bytes(b"not a real pickle")
    state = BinaryStore(target).load()
    assert isinstance(state, AppState)
    assert state.projets == {}
