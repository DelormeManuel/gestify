# Research — Gestion de projets Pixel & Co.

**Feature** : 001-gestion-projets-pixel
**Date** : 2026-05-22
**Statut** : aucune `NEEDS CLARIFICATION` non résolue.

## R1 — Choix du framework UI

**Decision** : **NiceGUI** (framework web Python pur basé sur Quasar/Vue), servi sur `localhost:8080`.

**Rationale** :
- La mise en situation parle d'« application web » (FR-020) — NiceGUI sert le contenu en local sans configuration de serveur externe.
- 100 % Python : aucun HTML/CSS/JS à écrire.
- Look moderne par défaut (Material/Quasar), dark/light, badges, cards, dialogs.
- Drag-and-drop HTML5 utilisable directement via `element.on('dragstart' | 'dragover.prevent' | 'drop')`.
- Multiplateforme (macOS, Windows, Linux), `pip`-installable.

**Alternatives considered** :
- **CustomTkinter (desktop)** : moderne et rapide à coder, mais ne correspond pas au requis d'application web (FR-020).
- **FastAPI + Jinja + HTMX + SortableJS** : très puissant mais oblige à écrire HTML/CSS/JS pour le drag-drop ; surdimensionné pour le scope.
- **Flask + HTMX** : idem, plus la complexité d'orchestrer SortableJS.
- **Streamlit** : drag-drop manquant et modèle de programmation moins adapté à un dialogue/édition complexe.
- **Flet** : moderne mais paradigme Flutter plus éloigné des besoins, et runtime supplémentaire.

## R2 — Format de persistance binaire

**Decision** : `pickle` (bibliothèque standard) vers un fichier unique `data/gestify_data.bin`.

**Rationale** :
- FR-017/019 imposent un fichier binaire unique servant de base de données locale.
- `pickle` sérialise nativement les `dataclass`, enums, dates, listes, dictionnaires — aucun mapping à écrire.
- Écriture atomique : `tmp + os.replace`, robuste face à un crash en cours d'écriture.

**Alternatives considered** :
- `shelve` : éclate les données en plusieurs fichiers → non conforme.
- `sqlite3` : base relationnelle, pas un *fichier binaire applicatif* au sens du requis.
- `JSON` : texte, pas binaire → non conforme.
- `MessagePack` / `BSON` : binaires mais ajoutent une dépendance et obligent un mapping manuel.

## R3 — Modèle de concurrence

**Decision** : application **mono-instance, mono-utilisateur** sur la machine cible. Le store charge l'état entier en mémoire au démarrage et réécrit le fichier après chaque mutation déclenchée par l'UI.

**Rationale** : spec interne agence ; pas d'exigence multi-utilisateur simultané. Aucun verrou ni transaction.

**Alternatives considered** :
- Verrouillage de fichier : non requis.
- Transactions WAL : hors périmètre.

## R4 — Notifications (FR-014)

**Decision** : centre de notifications **in-app** persisté avec le reste de l'état. Émission automatique lors de chaque assignation (création de tâche avec `assignee_id`, ou modification qui change l'assignee). Pastille de compteur sur l'entrée de navigation tant que des notifications sont non lues.

**Rationale** : la spec exige une notification interne, pas externe.

**Alternatives considered** :
- Notification système OS (`plyer`) : dépendance supplémentaire, non exigée.
- E-mail/SMS : explicitement hors périmètre.

## R5 — Identité de l'utilisateur courant

**Decision** : sélection d'un **membre actif** depuis la barre supérieure ; sans authentification.

**Rationale** : la spec ne prévoit pas d'authentification ; le membre actif détermine simplement à qui s'adressent les notifications affichées.

**Alternatives considered** :
- Login/mot de passe : hors périmètre.

## R6 — Sélection de dates

**Decision** : champ `input` HTML5 type `date` rendu par NiceGUI (`ui.input(...).props("type=date")`).

**Rationale** : sélecteur natif du navigateur, cohérent multi-OS, zéro dépendance.

**Alternatives considered** :
- `tkcalendar` : était utilisé en version desktop, remplacé par l'`input type=date`.

## R7 — Réorganisation des tâches (FR-008)

**Decision** : deux mécanismes complémentaires :
- **Boutons ↑/↓** sur chaque tâche dans la page User stories — réordonne au sein de la user story parente (sauvegarde `position`).
- **Drag-and-drop entre colonnes** du tableau de bord — modifie le `statut` de la tâche.

**Rationale** :
- Le drag-drop multi-colonne sur le dashboard correspond au requis explicite « tableau de bord interactif » avec déplacement entre colonnes (FR-015/016).
- Le réordonnancement linéaire à l'intérieur d'une user story (ordre d'implémentation) est mieux servi par des boutons ↑/↓ — simple, accessible, sans confusion avec le changement de statut.

**Alternatives considered** :
- Drag-drop unifié partout : ambigu (un drag dans le backlog signifie-t-il réordonner ou changer de statut ?). Séparation par contexte plus claire.

## R8 — Hiérarchie de travail Projet → User Story → Tâche

**Decision** : `Tache.user_story_id` est une FK **obligatoire**. La création d'une tâche se fait depuis la user story parente. Le champ `Tache.projet_id` reste matérialisé (pour le filtrage rapide) mais est dérivé de la user story à la création.

**Rationale** :
- Imposé par le commanditaire : chaque tâche concrétise une étape d'une user story.
- Permet au tableau de bord de regrouper et au backlog d'afficher une arborescence claire.
- La cascade de suppression projet → user stories → tâches est conservée.

**Alternatives considered** :
- Tâches orphelines (rattachées directement au projet) : rejeté, contredit la directive du commanditaire.

## R9 — Intégration assignation au dialogue tâche

**Decision** : les champs *Assigné à* et *Date limite* sont placés **dans le dialogue de création/modification d'une tâche**. Pas de page « Assignations » distincte.

**Rationale** :
- Demande explicite : « Les assignations doivent se faire dans la vue du créer tâches ».
- Réduit le nombre de pages (4 au lieu de 6) et la charge cognitive.
- Une seule source de vérité pour les champs d'une tâche.

**Alternatives considered** :
- Page « Assignations » dédiée (présente dans la première version desktop) : retirée pour éviter la duplication.

## Synthèse des dépendances retenues

| Dépendance | Rôle | Source |
|------------|------|--------|
| `nicegui` | Framework UI web Python pur (serveur + Quasar/Vue + drag-drop) | PyPI |
| `pytest` (dev) | Tests unitaires/intégration | PyPI |
| `pickle`, `dataclasses`, `uuid`, `datetime`, `pathlib`, `enum`, `os` | Standard library | Python ≥ 3.11 |

Aucune dépendance externe runtime hors NiceGUI. **Conformité FR-019 garantie**.
