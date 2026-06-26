---

description: "Task list for Gestify — Gestion de projets Pixel & Co."
---

# Tasks: Gestion de projets — Pixel & Co.

**Input**: Design documents from `specs/001-gestion-projets-pixel/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/ui-contracts.md`, `quickstart.md`

**Tests**: tests `pytest` inclus pour les couches `storage/` et `services/` (mentionnés dans `plan.md`). Aucun test UI automatisé.

**Organization**: Les tâches sont regroupées par user story afin que chaque story puisse être implémentée et testée indépendamment.

> **Note d'évolution (post-livraison initiale)** : à la demande du commanditaire, la couche UI a
> été remplacée par une **application web NiceGUI** servie sur <http://localhost:8080>, le tableau
> de bord rendu **interactif (drag-and-drop)** avec une colonne *À faire* séparée, et la
> hiérarchie de travail explicitée en **Projet → User Story → Tâches** (les assignations
> membre/date limite sont désormais saisies dans le dialogue de création/édition d'une tâche, pas
> dans une page séparée). Les tâches ci-dessous sont conservées comme historique du plan
> d'implémentation initial ; la nouvelle organisation est documentée dans `plan.md`,
> `data-model.md` et `contracts/ui-contracts.md`.

## Format: `[ID] [P?] [Story] Description`

- **[P]** : peut être exécutée en parallèle (fichier différent, sans dépendance non terminée)
- **[Story]** : user story rattachée (US1, US2, US3, US4, US5)
- Tous les chemins sont relatifs à la racine `Gestify/`

## Path Conventions

- Code source : `app/` (modules Python)
- Tests : `tests/unit/` et `tests/integration/`
- Données runtime : `data/gestify_data.bin` (créé au lancement)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose** : initialisation du projet Python et structure de dossiers.

- [X] T001 Créer l'arborescence du projet selon `plan.md` (`app/`, `app/models/`, `app/storage/`, `app/services/`, `app/ui/`, `app/ui/views/`, `app/ui/widgets/`, `tests/unit/`, `tests/integration/`, `data/`) à la racine `Gestify/`
- [X] T002 [P] Créer `Gestify/requirements.txt` avec `customtkinter>=5.2`, `tkcalendar>=1.6`, `pytest>=8.0`
- [X] T003 [P] Créer `Gestify/pyproject.toml` minimal (config `pytest`, `testpaths = ["tests"]`)
- [X] T004 [P] Créer `Gestify/.gitignore` pour ignorer `.venv/`, `__pycache__/`, `data/gestify_data.bin`
- [X] T005 [P] Créer `Gestify/app/__init__.py` (vide) et `Gestify/app/ui/__init__.py`, `Gestify/app/models/__init__.py`, `Gestify/app/storage/__init__.py`, `Gestify/app/services/__init__.py`, `Gestify/app/ui/views/__init__.py`, `Gestify/app/ui/widgets/__init__.py`
- [X] T006 [P] Créer `Gestify/app/ui/theme.py` exposant les couleurs (background, surface, accent, danger), polices (titre, corps, mono) et espacements pour CustomTkinter, ainsi qu'un `apply_theme()` qui configure `customtkinter.set_appearance_mode("system")` et `set_default_color_theme("blue")`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose** : modèles, persistance binaire, fenêtre racine et navigation. Pré-requis pour toutes les user stories.

**⚠️ CRITICAL** : aucune user story ne peut démarrer tant que cette phase n'est pas terminée.

- [X] T007 [P] Créer les enums `Priorite` et `Statut` dans `Gestify/app/models/enums.py` (valeurs : Basse/Moyenne/Haute/Urgente ; À faire/En cours/En revue/Terminée)
- [X] T008 [P] Créer la dataclass `Projet` dans `Gestify/app/models/projet.py` (champs : `id`, `nom`, `description`, `date_livraison`, `taches`, `user_stories`, `cree_le`, `modifie_le`) avec valeurs par défaut conformes à `data-model.md`
- [X] T009 [P] Créer la dataclass `Tache` dans `Gestify/app/models/tache.py` (champs : `id`, `projet_id`, `titre`, `description`, `priorite`, `statut`, `assignee_id`, `date_limite`, `position`, `cree_le`, `modifie_le`)
- [X] T010 [P] Créer la dataclass `Membre` dans `Gestify/app/models/membre.py` (champs : `id`, `nom`, `role`, `couleur`)
- [X] T011 [P] Créer la dataclass `UserStory` dans `Gestify/app/models/user_story.py` (champs : `id`, `projet_id`, `fonctionnalite`, `concerne`, `besoin`, `resultat_attendu`, `cree_le`, `modifie_le`) plus méthode `format_canonique()`
- [X] T012 [P] Créer la dataclass `Notification` dans `Gestify/app/models/notification.py` (champs : `id`, `destinataire_id`, `tache_id`, `message`, `cree_le`, `lue`)
- [X] T013 Créer la dataclass `AppState` dans `Gestify/app/app_state.py` agrégeant `projets: dict[str, Projet]`, `membres: dict[str, Membre]`, `notifications: list[Notification]`, `membre_actif_id: str | None` ; expose un signal `state_changed` (callbacks list) et une méthode `notify_change()` (dépend de T008–T012)
- [X] T014 Implémenter `BinaryStore` dans `Gestify/app/storage/binary_store.py` avec : `__init__(path: Path)`, `load() -> AppState` (renvoie un état vide si le fichier est absent), `save(state: AppState) -> None` en écriture atomique via fichier temporaire puis `os.replace` (FR-017/018/019) — dépend de T013
- [X] T015 Implémenter `MembreService` dans `Gestify/app/services/membre_service.py` (méthodes : `lister()`, `creer(nom, role, couleur)`, `modifier(id, ...)`, `supprimer(id)` avec garde contre suppression si des tâches sont assignées) — dépend de T010, T013, T014
- [X] T016 Créer `Gestify/app/ui/app_window.py` : classe `AppWindow(customtkinter.CTk)` avec barre latérale verticale (boutons : Projets / Backlog / User Stories / Assignations / Notifications / Tableau de bord), sélecteur de membre actif en haut à droite, conteneur central de vues, méthode `show_view(name)` ; appliquer le thème via `theme.apply_theme()` — dépend de T006, T013
- [X] T017 Créer `Gestify/app/main.py` : crée `BinaryStore(Path("data/gestify_data.bin"))`, charge l'état, instancie `AppWindow(state, store)`, lance `mainloop()` — dépend de T014, T016
- [X] T018 [P] Écrire les tests unitaires de persistance dans `Gestify/tests/unit/test_binary_store.py` : cycle save/load, fichier absent → état vide, écriture atomique vérifiée par création d'un fichier temporaire (mock `os.replace` ou observation de l'inode)
- [X] T019 [P] Écrire les tests unitaires de `MembreService` dans `Gestify/tests/unit/test_membre_service.py` : création, modification, suppression refusée si tâche assignée

**Checkpoint** : fondation prête — les user stories peuvent commencer.

---

## Phase 3: User Story 1 - Création et suivi d'ensemble des projets (Priority: P1) 🎯 MVP

**Goal** : un chef de projet peut créer un projet, voir la liste de tous les projets en cours, et modifier les informations d'un projet existant.

**Independent Test** : créer trois projets, vérifier qu'ils apparaissent dans la vue d'ensemble, modifier l'un d'eux, redémarrer l'application et constater la persistance via le fichier binaire.

### Implementation for User Story 1

- [X] T020 [US1] Implémenter `ProjetService` dans `Gestify/app/services/projet_service.py` avec : `lister()`, `creer(nom, description, date_livraison)`, `modifier(id, **champs)`, `supprimer(id)` (cascade tâches + user stories), `obtenir(id)` ; chaque mutation appelle `store.save(state)` et `state.notify_change()` — dépend de T013, T014
- [X] T021 [P] [US1] Créer le widget `ProjectCard` dans `Gestify/app/ui/widgets/project_card.py` (`CTkFrame` arrondi affichant nom, description tronquée, date de livraison, bouton « Modifier »)
- [X] T022 [US1] Créer `Gestify/app/ui/views/projets_view.py` : `CTkFrame` avec liste scrollable de `ProjectCard`, panneau de détail à droite (formulaire nom / description / `tkcalendar.DateEntry` pour date de livraison), bouton « + Nouveau projet » ouvrant un dialogue de création, branchements sur `ProjetService` — dépend de T020, T021
- [X] T023 [US1] Câbler `ProjetsView` dans `AppWindow` (`app/ui/app_window.py`) : enregistrement dans `show_view("projets")`, vue par défaut au démarrage — dépend de T016, T022
- [X] T024 [P] [US1] Écrire les tests unitaires de `ProjetService` dans `Gestify/tests/unit/test_projet_service.py` : création, modification, suppression en cascade, persistance via store mocké

**Checkpoint** : un chef de projet peut gérer ses projets ; l'état est restitué après redémarrage. **MVP démontrable.**

---

## Phase 4: User Story 2 - Gestion du backlog de tâches (Priority: P1)

**Goal** : un développeur peut ajouter, modifier, classer (priorité, statut) et réordonner les tâches d'un projet, depuis un seul endroit.

**Independent Test** : ouvrir un projet, ajouter cinq tâches avec priorités/statuts différents, en modifier deux, réordonner avec ↑/↓, redémarrer l'application et constater la persistance.

### Implementation for User Story 2

- [X] T025 [US2] Implémenter `TacheService` dans `Gestify/app/services/tache_service.py` avec : `lister(projet_id)`, `creer(projet_id, titre, description, priorite, statut)`, `modifier(id, **champs)`, `supprimer(id)`, `deplacer(id, delta: int)` recalculant les `position` pour garder l'unicité, `reordonner(projet_id, ordered_ids)` — chaque mutation `store.save()` + `state.notify_change()` — dépend de T013, T014
- [X] T026 [P] [US2] Créer le widget `StatusBadge` dans `Gestify/app/ui/widgets/status_badge.py` (CTkLabel coloré selon `Priorite` ou `Statut`)
- [X] T027 [P] [US2] Créer le widget `TaskCard` dans `Gestify/app/ui/widgets/task_card.py` (CTkFrame affichant titre, badges priorité/statut via `StatusBadge`, assigné, date limite, boutons `↑ ↓ ✎ ✕`) — peut être écrit en parallèle de T026 puisque chacun est dans son fichier
- [X] T028 [US2] Créer `Gestify/app/ui/views/backlog_view.py` : sélecteur de projet en haut, liste scrollable de `TaskCard` triée par `position`, bouton « + Ajouter une tâche » ouvrant un dialogue (titre, description, priorité, statut), filtres (combobox priorité / statut / assigné) — dépend de T025, T026, T027
- [X] T029 [US2] Câbler `BacklogView` dans `AppWindow` (`app/ui/app_window.py`) via `show_view("backlog")` — dépend de T016, T028
- [X] T030 [P] [US2] Écrire les tests unitaires de `TacheService` dans `Gestify/tests/unit/test_tache_service.py` : création/modif/suppression, `deplacer` maintient des positions uniques et contiguës, suppression projet supprime ses tâches

**Checkpoint** : backlog opérationnel ; combiné à US1, l'agence dispose d'un substitut complet aux tableurs.

---

## Phase 5: User Story 3 - Attribution des responsabilités avec notifications (Priority: P2)

**Goal** : un chef de projet assigne une tâche à un membre avec une date limite, et le membre concerné reçoit une notification in-app.

**Independent Test** : assigner une tâche à Alice, basculer le membre actif sur Alice, ouvrir la vue Notifications et voir la notification ; la pastille de compteur doit refléter le nombre de notifications non lues.

### Implementation for User Story 3

- [X] T031 [US3] Implémenter `NotificationService` dans `Gestify/app/services/notification_service.py` avec : `lister(membre_id)`, `creer(destinataire_id, tache_id, message)`, `marquer_lue(id)`, `marquer_toutes_lues(membre_id)`, `compter_non_lues(membre_id)` — dépend de T013, T014
- [X] T032 [US3] Étendre `TacheService` (fichier `Gestify/app/services/tache_service.py`) avec : `assigner(tache_id, membre_id, date_limite)` qui valide les FK, met à jour la tâche, puis appelle `notification_service.creer(membre_id, tache_id, message)` ; `desassigner(tache_id)` — dépend de T025, T031
- [X] T033 [US3] Créer `Gestify/app/ui/views/assignations_view.py` : tableau des tâches d'un projet (colonnes titre, assigné via combobox membres, date limite via `tkcalendar.DateEntry`, priorité, statut) avec édition inline ; appelle `tache_service.assigner` au changement — dépend de T032
- [X] T034 [US3] Créer `Gestify/app/ui/views/notifications_view.py` : liste chronologique filtrée par `state.membre_actif_id`, bouton « Marquer comme lue » par entrée et « Tout marquer comme lu » global ; afficher un état vide propre — dépend de T031
- [X] T035 [US3] Câbler `AssignationsView` et `NotificationsView` dans `AppWindow` (`app/ui/app_window.py`), et mettre à jour la pastille de compteur de la barre latérale au signal `state_changed` — dépend de T016, T033, T034
- [X] T036 [P] [US3] Écrire les tests unitaires dans `Gestify/tests/unit/test_notification_service.py` : `assigner` crée une notification destinée au bon membre, réassigner émet une nouvelle notification, `marquer_lue` met à jour `lue`

**Checkpoint** : chaîne assignation → notification opérationnelle ; chaque membre voit ses propres tâches confiées.

---

## Phase 6: User Story 4 - Rédaction des user stories par fonctionnalité (Priority: P2)

**Goal** : un membre rédige une user story (qui / besoin / résultat attendu) attachée à une fonctionnalité d'un projet, et la retrouve intégralement à la session suivante.

**Independent Test** : rédiger une user story sur la fonctionnalité « Connexion » du projet X, sauvegarder, fermer l'application, relancer, ouvrir la vue User Stories : la story est restituée à l'identique.

### Implementation for User Story 4

- [X] T037 [US4] Implémenter `UserStoryService` dans `Gestify/app/services/user_story_service.py` avec : `lister(projet_id)`, `creer(projet_id, fonctionnalite, concerne, besoin, resultat_attendu)`, `modifier(id, **champs)`, `supprimer(id)` — dépend de T013, T014
- [X] T038 [US4] Créer `Gestify/app/ui/views/user_stories_view.py` : sélecteur de projet, liste groupée par `fonctionnalite`, chaque entrée affiche le rendu canonique (`UserStory.format_canonique()`), formulaire/dialogue de création/édition (4 champs : fonctionnalité, concerne, besoin, résultat attendu) — dépend de T037
- [X] T039 [US4] Câbler `UserStoriesView` dans `AppWindow` (`app/ui/app_window.py`) via `show_view("user_stories")` — dépend de T016, T038
- [X] T040 [P] [US4] Écrire les tests unitaires dans `Gestify/tests/unit/test_user_story_service.py` : création, modification, suppression, regroupement par fonctionnalité

**Checkpoint** : les user stories sont rédigées et restituées, attachées à leur fonctionnalité.

---

## Phase 7: User Story 5 - Tableau de bord interactif de suivi (Priority: P3)

**Goal** : tout membre voit, sous forme visuelle claire, les tâches en cours, terminées et urgentes d'un projet, en temps réel.

**Independent Test** : créer plusieurs tâches dans des statuts variés (dont une `URGENTE`), ouvrir le tableau de bord, vérifier les colonnes et le bandeau urgences, changer un statut depuis le backlog → revenir au tableau de bord et constater le déplacement.

### Implementation for User Story 5

- [X] T041 [US5] Créer `Gestify/app/ui/views/dashboard_view.py` : sélecteur de projet, bandeau supérieur « Actions urgentes » (toutes les tâches `priorite == URGENTE` non terminées), trois colonnes (« En cours », « Terminées », « Échéances proches ≤ 7 jours »), indicateurs synthétiques (total tâches, % terminé, nb urgentes) ; clic sur une carte ouvre le dialogue d'édition de tâche (réutilisé depuis `BacklogView`) — dépend de T025, T027
- [X] T042 [US5] Câbler `DashboardView` dans `AppWindow` (`app/ui/app_window.py`) via `show_view("dashboard")` et s'abonner au signal `state_changed` pour rafraîchir automatiquement les colonnes — dépend de T016, T041
- [X] T043 [P] [US5] Écrire le test d'intégration dans `Gestify/tests/integration/test_dashboard_buckets.py` : créer des tâches dans plusieurs statuts/priorités, vérifier le regroupement attendu (en cours / terminées / urgentes / échéances proches)

**Checkpoint** : toutes les user stories sont indépendamment fonctionnelles. Application complète.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose** : finitions transverses et validation.

- [X] T044 [P] Écrire le test d'intégration de persistance dans `Gestify/tests/integration/test_persistance_cycle.py` : créer un état complet (projets + tâches + user stories + notifications), `store.save(state)`, recharger via un nouveau `BinaryStore`, comparer les structures à l'identique
- [X] T045 [P] Rédiger `Gestify/README.md` (présentation, capture d'écran, installation, lancement, structure, raccourcis du parcours quickstart)
- [X] T046 Exécuter manuellement le parcours de `quickstart.md` (US1 → US5 + redémarrage / persistance) et noter les éventuels ajustements UX
- [X] T047 Mesurer le démarrage avec 1 000 tâches synthétiques (`tests/integration/test_perf_startup.py`) et confirmer le seuil < 2 s annoncé dans `plan.md`
- [X] T048 [P] Passer une revue de cohérence de thème (`app/ui/theme.py`) : harmoniser couleurs des badges priorité/statut, espacements, mode clair/sombre

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)** : aucune dépendance ; démarrage immédiat.
- **Phase 2 (Foundational)** : dépend de Phase 1 ; **bloque toutes les user stories**.
- **Phase 3 (US1) — MVP** : démarre dès la fin de Phase 2.
- **Phase 4 (US2)** : démarre dès la fin de Phase 2 ; indépendante de US1.
- **Phase 5 (US3)** : dépend de Phase 2 + de `TacheService` (T025) pour l'extension `assigner`. Sinon indépendante des autres stories.
- **Phase 6 (US4)** : démarre dès la fin de Phase 2 ; indépendante des autres stories.
- **Phase 7 (US5)** : pleinement utile une fois US2 (et idéalement US3) en place, mais peut être bâtie dès la fin de Phase 2 — affichera simplement des colonnes vides tant qu'aucune tâche n'existe.
- **Phase 8 (Polish)** : dépend de la complétion des user stories visées par la démonstration.

### User Story Dependencies

- **US1 (P1)** : aucune dépendance sur d'autres stories.
- **US2 (P1)** : aucune dépendance sur d'autres stories (mais utile combinée à US1).
- **US3 (P2)** : dépend de `TacheService` (T025 dans US2) pour l'extension `assigner`/`desassigner`. Si US2 est repoussée, T025 peut être livrée en avance comme prérequis.
- **US4 (P2)** : aucune dépendance sur d'autres stories.
- **US5 (P3)** : conceptuellement consomme les tâches (US2) ; techniquement, la vue peut être livrée plus tôt avec des colonnes vides.

### Within Each User Story

- Modèles avant services (faits en Phase 2).
- Services avant vues.
- Vues avant câblage dans `AppWindow`.
- Tests unitaires peuvent être écrits en parallèle de leur cible (marqués [P]).

### Parallel Opportunities

- En Phase 1 : T002, T003, T004, T005, T006 toutes [P].
- En Phase 2 : T007–T012 (six modèles) toutes [P] ; T018, T019 [P] une fois T014/T015 disponibles.
- Entre phases : US1, US2, US4, US5 peuvent être réparties entre plusieurs développeurs ; US3 attend que T025 (US2) soit prête.
- Tests : T024, T030, T036, T040, T043, T044 toutes [P] avec leur cible respective.

---

## Parallel Example: Phase 2 (Foundational)

```bash
# Toutes ces tâches peuvent être réalisées en parallèle :
Task: "Créer enums Priorite/Statut dans app/models/enums.py"           # T007
Task: "Créer dataclass Projet dans app/models/projet.py"               # T008
Task: "Créer dataclass Tache dans app/models/tache.py"                 # T009
Task: "Créer dataclass Membre dans app/models/membre.py"               # T010
Task: "Créer dataclass UserStory dans app/models/user_story.py"        # T011
Task: "Créer dataclass Notification dans app/models/notification.py"   # T012

# Une fois T013 et T014 prêts :
Task: "Tests BinaryStore dans tests/unit/test_binary_store.py"         # T018
Task: "Tests MembreService dans tests/unit/test_membre_service.py"     # T019
```

## Parallel Example: User Story 2

```bash
# Lancer en parallèle les widgets et tests une fois T025 (service) prêt :
Task: "Widget StatusBadge dans app/ui/widgets/status_badge.py"         # T026
Task: "Widget TaskCard dans app/ui/widgets/task_card.py"               # T027
Task: "Tests TacheService dans tests/unit/test_tache_service.py"       # T030
```

---

## Implementation Strategy

### MVP First (US1 uniquement)

1. Compléter Phase 1 (Setup).
2. Compléter Phase 2 (Foundational) — fondation prête.
3. Compléter Phase 3 (US1) — l'agence peut déjà créer, lister et modifier ses projets, avec persistance binaire.
4. **STOP et VALIDER** : ce niveau couvre déjà le « socle » de la mise en situation.

### Livraison incrémentale recommandée pour la démonstration

1. Setup + Foundational.
2. US1 → démonstration immédiate du socle projets.
3. US2 → backlog complet, l'application devient utile au quotidien.
4. US3 → attribution + notifications.
5. US4 → user stories rédigées.
6. US5 → tableau de bord interactif (final).
7. Polish (Phase 8) avant la démo finale (parcours `quickstart.md` exécuté de bout en bout).

### Stratégie parallèle (équipe)

- Dev A : US1 (projets) puis Polish.
- Dev B : US2 (backlog) puis US3 (assignations/notifications) — chaîne naturelle.
- Dev C : US4 (user stories) puis US5 (dashboard).
- Tous les développeurs convergent sur le `quickstart.md` final.

---

## Notes

- `[P]` = tâches sur des fichiers distincts, sans dépendance non terminée.
- `[Story]` permet de tracer chaque ligne de code à la user story qu'elle satisfait.
- Chaque user story doit être indépendamment livrable et démontrable.
- Toute modification d'entité doit transiter par un service, qui appelle `store.save()` + `state.notify_change()`.
- Aucun accès direct au fichier binaire en dehors de `BinaryStore` (FR-019).
- Commiter après chaque tâche ou groupe logique (le hook `after_implement` optionnel propose `/speckit-git-commit`).
