# Gestify — Gestion de projets Pixel & Co.

[![CI](https://github.com/DelormeManuel/gestify/actions/workflows/ci.yml/badge.svg)](https://github.com/DelormeManuel/gestify/actions/workflows/ci.yml)

Application **web** de gestion de projets pour le commanditaire **Pixel & Co.**, accessible localement à l'adresse <http://localhost:8080>. Hiérarchie de travail : **Projet → User Story → Tâches**. Interface moderne basée sur [NiceGUI](https://nicegui.io), persistance dans un fichier binaire unique (FR-017/018/019), tableau de bord Kanban interactif avec **drag-and-drop**.

## Fonctionnalités

- **Projets** (FR-001/002/003) — création, vue d'ensemble, modification, suppression.
- **User stories & tâches** (FR-004 à FR-011) — chaque tâche appartient à une user story d'un projet :
  - vue arborescente : projet → user stories → tâches
  - création / modification d'une tâche depuis la user story parente
  - assignation membre + date limite **intégrées au dialogue de création/édition de tâche** (FR-012/013/014)
  - notification in-app dès qu'une tâche est confiée
  - réordonnancement des tâches à l'intérieur d'une user story (↑/↓)
- **Notifications** (FR-014) — centre du membre actif + pastille de compteur sur la navigation.
- **Tableau de bord interactif** (FR-015/016) :
  - bandeau « Actions urgentes » (priorité URGENTE non terminées)
  - 4 colonnes Kanban : **À faire**, **En cours**, **En revue**, **Terminées**
  - **drag-and-drop** d'une tâche d'une colonne à l'autre → changement de statut instantané + persistance
  - KPIs : nombre total, % terminé, urgentes, échéances ≤ 7 jours
- **Persistance** (FR-017/018/019) — un **unique fichier binaire** `data/gestify_data.bin` (pickle), lu au démarrage, réécrit atomiquement après chaque mutation. Aucun service externe.

## Stack

- Python ≥ 3.11
- [NiceGUI](https://nicegui.io) — framework web Python pur (UI Quasar/Vue), drag-and-drop natif HTML5, sert sur localhost.
- `pytest` — tests unitaires & d'intégration.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement

```bash
python -m app.main
```

→ Ouvre automatiquement <http://localhost:8080> dans le navigateur par défaut.

Au premier démarrage :

1. Cliquer sur **« Membres »** (haut à droite) → ajouter au moins un membre.
2. Sélecteur **« Membre actif »** → choisir qui reçoit les notifications.
3. Aller dans **Projets** → **+ Nouveau projet**.
4. Aller dans **User stories & tâches** → créer des user stories puis ajouter leurs tâches.

## Parcours de démonstration

1. **Membres** : ajouter *Alice* (Cheffe), *Bob* (Dev).
2. **Projets** : créer « Refonte site X » avec date de livraison.
3. **User stories** : ajouter *Connexion* et *Design*, chacune avec ses tâches.
   - Lors de l'ajout d'une tâche : choisir titre, priorité, statut, **assignee**, **date limite** → notification envoyée automatiquement.
4. **Tableau de bord** : voir les 4 colonnes peuplées, drag-and-drop une carte vers une autre colonne → le statut change et persiste.
5. Fermer le navigateur, arrêter le serveur (Ctrl+C). Relancer : tout est restitué depuis `data/gestify_data.bin`.

## Structure

```text
app/
├── main.py                  # Entry point : lance le serveur NiceGUI sur localhost:8080
├── app_state.py             # AppState + helpers (taches_de_user_story, etc.)
├── models/                  # dataclasses (Projet, Tache, Membre, UserStory, Notification)
├── storage/binary_store.py  # pickle + écriture atomique → fichier binaire unique
├── services/                # ProjetService, TacheService, MembreService, UserStoryService, NotificationService
└── web/
    ├── services_holder.py   # singleton de services + état drag-drop
    ├── theme.py             # couleurs / badges
    ├── layout.py            # header + sidebar + sélecteur membre
    └── pages/
        ├── projets.py       # /projets
        ├── user_stories.py  # /user-stories — hub principal (US → tâches)
        ├── notifications.py # /notifications
        └── dashboard.py     # /dashboard — Kanban drag-drop

tests/
├── unit/                    # storage + 5 services
└── integration/             # cycle persistance, catégorisation dashboard, perf 1000 tâches
```

## Tests

```bash
pytest
```

30 tests verts : persistance binaire, services (CRUD + assignations émettant des notifications + suppression cascade), réordonnancement, et catégorisation du tableau de bord.

## Spécifications

`specs/001-gestion-projets-pixel/` :

- `spec.md` — spécification fonctionnelle (FR-001 → FR-019, section *Pixel & Co. Commandite*).
- `plan.md` — plan d'implémentation (stack web NiceGUI, persistance pickle).
- `research.md` — décisions techniques (NiceGUI, pickle, drag-drop, …).
- `data-model.md` — entités et relations (Projet → User Story → Tâche).
- `contracts/ui-contracts.md` — pages, actions, événements.
- `quickstart.md` — parcours manuel de validation.
- `tasks.md` — tâches d'implémentation.
- `requis.md` — extraction brute des requis de la mise en situation.

## Commanditaire

**Pixel & Co.** — petite agence digitale (conception web et marketing numérique). Application interne uniquement, mono-utilisateur sur la machine cible.
