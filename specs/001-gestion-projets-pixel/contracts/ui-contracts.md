# UI Contracts — Gestion de projets Pixel & Co.

**Feature** : 001-gestion-projets-pixel
**Plateforme** : application web NiceGUI sur `http://localhost:8080`.

L'application expose **quatre pages** plus un layout commun. Chaque page référence les FR qu'elle satisfait. Toutes les mutations transitent par les services métier qui appellent ensuite `binary_store.save()` (FR-017/018/019).

## Layout commun

- **Header** :
  - logo Gestify, titre de la page courante ;
  - sélecteur **Membre actif** (alimente notifications + auteur implicite) ;
  - bouton **Membres** ouvrant le dialogue de gestion des membres.
- **Sidebar gauche** : 4 entrées de navigation (Projets, User stories & tâches, Notifications, Tableau de bord). L'entrée *Notifications* affiche une pastille de compteur de non-lues pour le membre actif. Pied : « Pixel & Co. Commanditaire ».
- **Contenu central** : page courante.

## V1 — Page « Projets » (FR-001/002/003) — `/projets`

**But** : créer, lister, modifier, supprimer les projets.

**Layout** :
- Header avec bouton « + Nouveau projet ».
- Grille de cartes (3 colonnes) : nom, description tronquée, date de livraison, boutons *Modifier* / *Supprimer*.

**Actions** :
- `Créer projet` → dialogue (nom, description, date) → `projet_service.creer(...)`.
- `Modifier projet` → dialogue préchargé → `projet_service.modifier(id, ...)`.
- `Supprimer projet` → confirmation → `projet_service.supprimer(id)` (cascade US + tâches + notifications).

## V2 — Page « User stories & tâches » (FR-004 à FR-014) — `/user-stories`

**But** : page **principale** de gestion. Affiche, pour un projet sélectionné, l'arborescence User Stories → Tâches, et permet toutes les opérations CRUD.

**Layout** :
- Sélecteur de projet en haut.
- Bouton « + Nouvelle user story ».
- Pour chaque user story : carte montrant le rendu canonique + actions :
  - **+ Ajouter une tâche** (icône `add_task`) → ouvre le dialogue tâche.
  - **Modifier** la user story.
  - **Supprimer** la user story (cascade tâches).
- Dans la carte : liste des tâches triées par `position`, chaque ligne montre titre, description, badges priorité/statut, assigné (pastille), date limite, boutons `↑ ↓ Modifier Supprimer`.

**Dialogue Tâche** (création ou modification — *intégration FR-012/013/014*) :
- Champs : titre, description, priorité, statut.
- Section **Assignation (optionnelle)** : sélecteur de membre + date limite (`type=date`).
- Si l'assignee est défini, la date limite est obligatoire ; le service crée une `Notification` pour ce membre.

**Dialogue User Story** :
- Champs : fonctionnalité, *en tant que…*, *je veux…*, *afin de…*.

**Services consommés** :
- `projet_service.lister()` pour le sélecteur.
- `user_story_service.{creer,modifier,supprimer}`.
- `tache_service.{creer,modifier,supprimer,deplacer}` ; `tache_service.creer/modifier` accepte les paramètres `assignee_id` et `date_limite` qui déclenchent l'émission de `Notification`.

## V3 — Page « Notifications » (FR-014) — `/notifications`

**But** : centre de notifications du **membre actif** (sélecteur du header).

**Layout** :
- En-tête avec compteur de non-lues + bouton « Tout marquer comme lu ».
- Liste chronologique inversée : carte par notification, mise en évidence visuelle pour les non-lues, bouton « Marquer comme lue ».

**Actions** :
- `notification_service.marquer_lue(id)`.
- `notification_service.marquer_toutes_lues(membre_id)`.

## V4 — Page « Tableau de bord » (FR-015/016) — `/dashboard`

**But** : Kanban interactif d'un projet avec drag-and-drop.

**Layout** :
- Sélecteur de projet.
- Bande de **KPIs** : Tâches, % terminé, Urgentes, Échéances ≤ 7 jours.
- Bandeau **Actions urgentes** (rouge) listant les tâches `priorite == URGENTE` non terminées.
- **4 colonnes Kanban** : *À faire*, *En cours*, *En revue*, *Terminées*. Chaque colonne affiche un compteur et la liste des tâches du projet ayant ce statut.

**Drag-and-drop** :
- Chaque carte de tâche est `draggable="true"`. Au `dragstart`, l'`id` de la tâche est mémorisé dans `services_holder._dragged_tache_id`.
- Chaque colonne écoute `dragover.prevent` et `drop` ; au drop, elle appelle `tache_service.modifier(tache_id, statut=<statut_colonne>)`. La page est rechargée pour rafraîchir l'ensemble.
- Un toast confirme le déplacement.

## Événements internes

| Événement | Émetteur | Effets |
|-----------|----------|--------|
| `state_changed` | `AppState.notify_change()` | Les vues actives peuvent se rafraîchir |
| `tache.creer / modifier` avec `assignee_id` modifié | `tache_service` | `notification_service.notifier_assignation(...)` |
| `projet.supprimer` | `projet_service` | Cascade : user stories + tâches + notifications du projet supprimées |

## Contrats de persistance

- `BinaryStore.load() -> AppState` : lit le fichier binaire ; renvoie un état vide si fichier absent ou corrompu.
- `BinaryStore.save(state: AppState) -> None` : écriture atomique (`tmp + os.replace`).
- Aucune autre I/O persistante autorisée (FR-019).
