# Implementation Plan: Gestion de projets — Pixel & Co.

**Branch**: `001-gestion-projets-pixel` | **Date**: 2026-05-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-gestion-projets-pixel/spec.md`

## Summary

**Application web Python** servie en local sur <http://localhost:8080>, couvrant FR-001 à FR-020 :
gestion des projets, hiérarchie **Projet → User Story → Tâches**, attributions/notifications intégrées
au dialogue de création de tâche, tableau de bord Kanban à 4 colonnes avec **drag-and-drop**, et
persistance dans un fichier binaire unique (pickle).

L'UI utilise **NiceGUI** (Python pur, Quasar/Vue sous le capot) : moderne, rapide à installer, supporte
nativement les événements HTML5 drag/drop, et permet de ne pas écrire de HTML/CSS/JS. Les services
métier sont totalement découplés de l'UI et accessibles via un singleton `services_holder`.

## Technical Context

**Language/Version** : Python 3.11+

**Primary Dependencies** :
- `nicegui` — framework web/UI Python pur (drag-and-drop natif via events HTML5).
- Standard library : `pickle`, `dataclasses`, `pathlib`, `uuid`, `datetime`, `enum`, `os`.

**Storage** : fichier binaire unique `data/gestify_data.bin` (format `pickle`). Chargé au démarrage, réécrit atomiquement après chaque mutation (FR-017/018/019).

**Testing** : `pytest` pour les couches `models/`, `services/`, `storage/`. Aucune dépendance sur l'UI.

**Target Platform** : application **web servie en local** (`localhost:8080`). Le serveur NiceGUI ouvre automatiquement le navigateur. Multiplateforme (macOS / Windows / Linux).

**Project Type** : single project — application web mono-instance, mono-utilisateur sur la machine cible.

**Performance Goals** :
- Démarrage du serveur < 2 s avec un fichier de 1 000 tâches.
- Latence d'une action utilisateur (drag-drop, création, modification) < 100 ms côté serveur, perception instantanée côté navigateur.
- Sauvegarde sur disque transparente après chaque mutation.

**Constraints** :
- Persistance UNIQUEMENT via le fichier binaire (FR-019).
- Aucun service externe (DB serveur, cloud).
- Aucun HTML/CSS/JS à écrire : tout est piloté en Python via NiceGUI.

**Scale/Scope** : usage interne Pixel & Co. — quelques utilisateurs, dizaines de projets, centaines à quelques milliers de tâches.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` ne contient que des placeholders → **PASS** par défaut.

## Project Structure

### Documentation (this feature)

```text
specs/001-gestion-projets-pixel/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── ui-contracts.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Gestify/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Lance le serveur NiceGUI (localhost:8080)
│   ├── app_state.py             # AppState + signaux + helpers (taches_de_user_story…)
│   ├── models/
│   │   ├── enums.py             # Priorite, Statut
│   │   ├── projet.py
│   │   ├── tache.py             # contient user_story_id (FK obligatoire)
│   │   ├── membre.py
│   │   ├── user_story.py
│   │   └── notification.py
│   ├── storage/
│   │   └── binary_store.py      # pickle atomique (FR-017/018/019)
│   ├── services/
│   │   ├── projet_service.py
│   │   ├── tache_service.py     # CRUD + assignation intégrée + drag-drop friendly
│   │   ├── membre_service.py
│   │   ├── user_story_service.py
│   │   └── notification_service.py
│   └── web/
│       ├── services_holder.py   # singleton services + état drag-drop transversal
│       ├── theme.py             # couleurs / badges
│       ├── layout.py            # header + sidebar + sélecteur membre
│       └── pages/
│           ├── projets.py       # /projets
│           ├── user_stories.py  # /user-stories — hub principal (US → tâches)
│           ├── notifications.py # /notifications
│           └── dashboard.py     # /dashboard — Kanban 4 colonnes drag-drop
├── tests/
│   ├── unit/                    # storage + 5 services
│   └── integration/             # cycle persistance + dashboard buckets + perf
├── requirements.txt
├── README.md
└── data/                        # créé au runtime
    └── gestify_data.bin
```

**Structure Decision** : projet unique, application web NiceGUI. Trois couches :

1. **`models/`** — dataclasses pures.
2. **`storage/`** + **`services/`** — persistance et logique métier, sans dépendance UI.
3. **`web/`** — pages NiceGUI consommant uniquement les services via `services_holder.get()`.

Les pages sont rebâties à chaque navigation ; les rafraîchissements internes utilisent `@ui.refreshable`.

## Complexity Tracking

Aucune violation à justifier.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|--------------------------------------|
| — | — | — |

## Post-Phase 1 Constitution Re-check

Couches simples, dépendances minimales, fichier binaire unique : **PASS**.
