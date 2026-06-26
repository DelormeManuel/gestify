# Feature Specification: Gestion de projets — Pixel & Co.

**Feature Branch**: `001-gestion-projets-pixel`

**Created**: 2026-05-22

**Status**: Draft

**Input**: User description: "Application web de gestion de projets pour l'agence digitale Pixel & Co. Source unique : requis.md."

## Pixel & Co. Commandite *(mandatory)*

- **Commanditaire** : Pixel & Co., petite agence digitale spécialisée en conception web et marketing numérique.
- **Problème métier** : la gestion interne des projets repose sur des outils disparates (tableurs, e-mails, réunions informelles), ce qui entraîne perte d'efficacité, oublis de tâches et difficulté à établir des priorités.
- **Objectif demandé par le commanditaire** : centraliser l'organisation des tâches et optimiser la collaboration entre les membres de l'équipe via une application unique.
- **Bénéficiaires directs** : les chefs de projets, les développeurs et les autres membres de l'équipe Pixel & Co.
- **Périmètre du commanditaire** : l'application est destinée à un usage interne à Pixel & Co. Aucun autre commanditaire ni public externe n'est visé.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Création et suivi d'ensemble des projets (Priority: P1)

Le chef de projet ouvre l'application, crée un nouveau projet en saisissant son nom, sa description et sa date de livraison, puis consulte une vue d'ensemble listant tous les projets en cours et modifie les informations d'un projet existant lorsque c'est nécessaire.

**Why this priority** : la mise en situation décrit cette capacité comme « le socle de l'application ». Sans elle, aucune autre fonctionnalité n'a de support.

**Independent Test** : créer trois projets distincts, vérifier qu'ils apparaissent tous dans la vue d'ensemble, modifier l'un des projets et constater que la modification est persistée et reflétée dans la vue d'ensemble.

**Acceptance Scenarios**:

1. **Given** aucun projet n'existe, **When** le chef de projet crée un projet avec un nom, une description et une date de livraison, **Then** le projet est ajouté à la vue d'ensemble avec ces trois informations.
2. **Given** un projet existant, **When** le chef de projet modifie son nom, sa description ou sa date de livraison, **Then** la vue d'ensemble affiche les nouvelles valeurs.
3. **Given** plusieurs projets existent, **When** le chef de projet ouvre la vue d'ensemble, **Then** tous les projets en cours sont listés.

---

### User Story 2 - Gestion du backlog de tâches (Priority: P1)

Un développeur ouvre un projet, navigue dans ses user stories, ajoute des tâches **attachées à une user story** existante, attribue à chaque tâche une priorité et un statut, modifie les tâches existantes et organise les étapes d'implémentation au sein de leur user story, depuis un seul endroit.

**Why this priority** : sans backlog opérationnel, l'application ne remplace pas les tableurs et outils disparates qu'elle est censée éliminer. C'est la deuxième brique indispensable au MVP.

**Independent Test** : ouvrir un projet, ajouter cinq tâches avec différentes priorités et différents statuts, modifier deux d'entre elles, réorganiser leur ordre, et vérifier que l'état du backlog est cohérent et persisté.

**Acceptance Scenarios**:

1. **Given** un projet existant, **When** un développeur ajoute une tâche en précisant sa priorité et son statut, **Then** la tâche apparaît dans le backlog du projet avec ces attributs.
2. **Given** une tâche existante dans le backlog, **When** un développeur modifie sa priorité, son statut ou son contenu, **Then** les modifications sont sauvegardées et visibles dans le backlog.
3. **Given** plusieurs tâches dans le backlog, **When** un développeur organise les étapes d'implémentation, **Then** l'ordre choisi est conservé.

---

### User Story 3 - Attribution des responsabilités avec notifications (Priority: P2)

Un chef de projet assigne une tâche à un membre de l'équipe en définissant une date limite, **directement dans le dialogue de création ou de modification de la tâche** (champs « Assigné à » et « Date limite »). Le membre concerné reçoit une notification dès que la tâche lui est confiée.

**Why this priority** : nécessaire pour que chaque membre sache ce qu'il doit accomplir et puisse gérer ses priorités, mais inutile tant que les tâches elles-mêmes n'existent pas (P1).

**Independent Test** : assigner une tâche à un membre, observer qu'une notification est émise à son intention et que la tâche apparaît avec son assigné et sa date limite.

**Acceptance Scenarios**:

1. **Given** une tâche non assignée, **When** le chef de projet l'assigne à un membre et fixe une date limite, **Then** la tâche affiche l'assigné et la date limite, et une notification est envoyée au membre concerné.
2. **Given** une tâche déjà assignée, **When** elle est réassignée à un autre membre, **Then** le nouvel assigné reçoit une notification.

---

### User Story 4 - Rédaction des user stories par fonctionnalité (Priority: P2)

Un membre de l'équipe rédige, pour une fonctionnalité donnée, une user story qui précise qui est concerné, quel est le besoin et quel résultat est attendu. La user story reste attachée à la fonctionnalité afin que les développeurs gardent la finalité de chaque tâche à l'esprit.

**Why this priority** : enrichit la compréhension métier mais n'est pas indispensable au fonctionnement du backlog (P1).

**Independent Test** : rédiger une user story sur une fonctionnalité existante, la sauvegarder, fermer puis rouvrir la fonctionnalité, et constater que la user story est restituée intégralement (qui / besoin / résultat).

**Acceptance Scenarios**:

1. **Given** une fonctionnalité existante, **When** un membre rédige une user story en renseignant le qui, le besoin et le résultat attendu, **Then** la user story est associée à la fonctionnalité et restituée à l'ouverture suivante.
2. **Given** une user story existante, **When** un membre la modifie, **Then** les changements sont conservés.

---

### User Story 5 - Tableau de bord interactif de suivi (Priority: P3)

Tout membre de l'équipe ouvre le tableau de bord du projet et voit, sous forme visuelle claire, quatre colonnes Kanban (À faire / En cours / En revue / Terminées) plus un bandeau des actions urgentes. **Il peut déplacer une tâche d'une colonne à l'autre par drag-and-drop** pour mettre à jour son statut, sans ouvrir de formulaire.

**Why this priority** : amplifie la valeur des fonctionnalités précédentes mais reste inutile tant que projets, tâches et statuts ne sont pas en place.

**Independent Test** : créer plusieurs tâches avec différents statuts (dont au moins une urgente) dans un projet, ouvrir le tableau de bord et vérifier que chaque tâche apparaît dans la colonne correspondant à son statut ; faire glisser une tâche d'une colonne à l'autre et vérifier que son statut est mis à jour et persisté.

**Acceptance Scenarios**:

1. **Given** un projet contenant des tâches dans plusieurs statuts, **When** un membre ouvre le tableau de bord, **Then** les tâches sont distribuées dans les quatre colonnes (À faire, En cours, En revue, Terminées) et les urgentes apparaissent dans le bandeau dédié.
2. **Given** une tâche affichée dans une colonne du tableau de bord, **When** un membre la fait glisser et la dépose dans une autre colonne, **Then** son statut est immédiatement mis à jour, persisté dans le fichier binaire, et la tâche apparaît dans la nouvelle colonne.

---

### Edge Cases

- Que se passe-t-il si un chef de projet saisit une date de livraison antérieure à la date du jour ?
- Que se passe-t-il si un développeur tente de supprimer ou modifier une tâche déjà assignée à un membre ?
- Que se passe-t-il si un membre est retiré de l'équipe alors qu'il a des tâches assignées ?
- Que se passe-t-il si deux membres modifient simultanément la même tâche ou la même user story ?
- Que se passe-t-il si un projet ne contient aucune tâche au moment de l'ouverture du tableau de bord ?
- Que se passe-t-il si la date limite d'une tâche est dépassée sans changement de statut ?

## Requirements *(mandatory)*

### Functional Requirements

**Gestion des projets**

- **FR-001** : Le système DOIT permettre à un chef de projet de créer un projet en saisissant un nom, une description et une date de livraison.
- **FR-002** : Le système DOIT fournir au chef de projet une vue d'ensemble listant tous les projets en cours.
- **FR-003** : Le système DOIT permettre la modification du nom, de la description et de la date de livraison d'un projet existant.

**Backlog des tâches**

- **FR-004** : Le système DOIT associer à chaque projet un backlog détaillé regroupant ses tâches. La structure de référence est **Projet → User Story → Tâches** : chaque tâche appartient à une user story d'un projet (FR-004a).
- **FR-005** : Le système DOIT permettre de classer chaque tâche selon sa priorité et son statut.
- **FR-006** : Le système DOIT permettre aux développeurs d'ajouter de nouvelles tâches au backlog d'un projet, attachées à une user story existante.
- **FR-007** : Le système DOIT permettre aux développeurs de modifier les tâches existantes (incluant leur priorité et leur statut).
- **FR-008** : Le système DOIT permettre aux développeurs d'organiser l'ordre des étapes d'implémentation des tâches au sein de leur user story.
- **FR-009** : Le système DOIT centraliser l'ensemble des informations relatives aux projets et aux tâches dans un seul endroit accessible à l'équipe.

**User stories**

- **FR-010** : Le système DOIT permettre aux membres de l'équipe d'attacher à chaque fonctionnalité une user story.
- **FR-011** : Une user story DOIT préciser qui est concerné, quel est le besoin et quel résultat est attendu.

**Attribution et notifications**

- **FR-012** : Le système DOIT permettre d'assigner une tâche à un membre de l'équipe. L'assignation se fait dans le **dialogue de création/modification d'une tâche** (pas dans une page dédiée).
- **FR-013** : Le système DOIT permettre de définir une date limite sur chaque tâche assignée.
- **FR-014** : Le système DOIT notifier un membre dès qu'une tâche lui est confiée.

**Tableau de bord**

- **FR-015** : Le système DOIT proposer un tableau de bord interactif permettant de suivre l'évolution d'un projet en temps réel. Le tableau de bord DOIT être **interactif** : un utilisateur peut **déplacer une tâche par drag-and-drop** d'une colonne de statut à une autre, ce qui met immédiatement à jour son statut.
- **FR-016** : Le tableau de bord DOIT distinguer visuellement les tâches selon leur statut via **quatre colonnes** — *À faire*, *En cours*, *En revue*, *Terminées* — auxquelles s'ajoute un bandeau spécifique pour les actions urgentes.

**Persistance des données**

- **FR-017** : Le système DOIT persister l'ensemble de ses données (projets, user stories, tâches, membres, assignations, notifications) dans un **fichier binaire unique** servant de base de données locale.
- **FR-018** : Le système DOIT charger l'état complet depuis ce fichier binaire au démarrage et y enregistrer les modifications afin que toutes les données soient restituées intégralement à la session suivante.
- **FR-019** : Le fichier binaire DOIT être l'unique mécanisme de stockage persistant ; aucun service externe (base de données serveur, service cloud) n'est utilisé.

**Nature de l'application**

- **FR-020** : Le système DOIT être une **application web** servie en local, accessible via le navigateur à l'adresse <http://localhost:8080>.

### Key Entities *(include if feature involves data)*

- **Projet** : initiative gérée par Pixel & Co. ; attributs principaux : nom, description, date de livraison. Contient des user stories rattachées à ses fonctionnalités ; chaque user story porte ses tâches.
- **Tâche** : élément de travail **appartenant à une user story** d'un projet ; attributs principaux : titre, description, priorité, statut, membre assigné (optionnel), date limite (lorsque assignée), position dans la séquence d'implémentation au sein de sa user story.
- **Membre de l'équipe** : utilisateur de l'application appartenant à Pixel & Co. ; peut être chef de projet, développeur ou autre membre. Reçoit des notifications lorsqu'une tâche lui est confiée.
- **User story** : récit attaché à une fonctionnalité ; précise qui est concerné, quel est le besoin et quel résultat est attendu.
- **Notification** : message émis vers un membre lorsqu'une tâche lui est assignée.
- **Fichier binaire de persistance** : unique support de stockage de l'application, contenant l'ensemble des entités ci-dessus ; lu au démarrage et mis à jour à chaque modification.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001** : Un chef de projet peut créer un nouveau projet (nom, description, date de livraison) en moins d'une minute, sans consulter d'aide externe.
- **SC-002** : 100 % des tâches créées apparaissent sous leur user story parente dans la vue du projet et dans la colonne du tableau de bord correspondant à leur statut.
- **SC-003** : Lorsqu'une tâche est assignée à un membre, ce membre reçoit la notification correspondante avant de poursuivre son travail courant (notification émise immédiatement après l'assignation).
- **SC-004** : Après une démonstration de cinq minutes, un nouvel utilisateur de l'équipe peut, sans assistance, retrouver une tâche urgente sur le tableau de bord, identifier son assigné et sa date limite, et déplacer une tâche d'une colonne à l'autre par drag-and-drop.
- **SC-005** : Les informations de projets, de tâches et de user stories restent disponibles et inchangées après fermeture puis réouverture de l'application, l'état étant rechargé depuis le fichier binaire de persistance.
- **SC-006** : L'équipe peut suivre l'état d'avancement d'un projet sans recourir à des tableurs externes ni à des réunions ad hoc supplémentaires dédiées au statut des tâches.

## Assumptions

- L'application est destinée à un usage interne de Pixel & Co. ; les utilisateurs sont des membres identifiés de l'équipe (chefs de projet, développeurs, autres membres).
- La mise en situation décrit explicitement une « application web » ; cette nature est confirmée par le commanditaire : l'application est servie en local et accessible via <http://localhost:8080> (mono-instance, mono-utilisateur sur la machine cible).
- Les notifications sont diffusées à l'intérieur de l'application aux membres concernés ; aucun canal externe (e-mail, SMS) n'est exigé par la mise en situation.
- Les rôles fonctionnels mentionnés (chef de projet, développeur, membre de l'équipe) servent à décrire qui fait quoi ; le détail d'un système formel de permissions n'est pas couvert par la mise en situation et est traité comme hors périmètre de cette spécification.
- Le périmètre couvre les fonctionnalités explicitement décrites dans la mise en situation : gestion de projets, backlog, user stories, attribution avec notifications, tableau de bord. Toute autre fonctionnalité (facturation, gestion RH, communication client, etc.) est hors périmètre.
- **Choix de persistance imposé** : la base de données prend la forme d'un fichier binaire unique stocké localement. Ce choix est une contrainte explicite du projet, retenue pour simplifier l'intégration ; il remplace toute autre forme de stockage (SGBD relationnel, base distante, etc.).
