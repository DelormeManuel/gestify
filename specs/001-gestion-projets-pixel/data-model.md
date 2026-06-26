# Data Model — Gestion de projets Pixel & Co.

**Feature** : 001-gestion-projets-pixel
**Persistance** : pickle → fichier binaire unique `data/gestify_data.bin` (FR-017/018/019)

## Vue d'ensemble

L'état complet de l'application est représenté par un objet racine `AppState` sérialisé tel quel. Hiérarchie de travail : **Projet → User Story → Tâche**.

```text
AppState
├── projets        : dict[str, Projet]
├── user_stories   : dict[str, UserStory]   (user_story.projet_id → Projet)
├── taches         : dict[str, Tache]        (tache.user_story_id → UserStory ;
│                                              tache.projet_id matérialisé pour filtrage)
├── membres        : dict[str, Membre]
├── notifications  : list[Notification]
└── membre_actif_id: str | None
```

## Enums

```python
class Priorite(Enum):
    BASSE = "Basse"
    MOYENNE = "Moyenne"
    HAUTE = "Haute"
    URGENTE = "Urgente"

class Statut(Enum):
    A_FAIRE = "À faire"
    EN_COURS = "En cours"
    EN_REVUE = "En revue"
    TERMINEE = "Terminée"
```

Le tableau de bord matérialise les 4 valeurs de `Statut` en 4 colonnes Kanban (FR-016) ; un drag-drop d'une colonne à l'autre met à jour `Tache.statut`. `Priorite.URGENTE` alimente le bandeau d'actions urgentes.

## Entités

### Projet (FR-001/002/003)

| Champ | Type | Contraintes |
|-------|------|-------------|
| `id` | `str` (UUID4) | obligatoire, unique |
| `nom` | `str` | obligatoire, non vide |
| `description` | `str` | obligatoire (peut être vide) |
| `date_livraison` | `date` | obligatoire |
| `cree_le` | `datetime` | automatique |
| `modifie_le` | `datetime` | automatique |

**Règles** : suppression d'un projet → cascade : suppression de ses user stories et de leurs tâches, puis purge des notifications liées.

### UserStory (FR-010/011)

| Champ | Type | Contraintes |
|-------|------|-------------|
| `id` | `str` (UUID4) | obligatoire, unique |
| `projet_id` | `str` | obligatoire, FK vers `Projet.id` |
| `fonctionnalite` | `str` | obligatoire, non vide |
| `concerne` | `str` | obligatoire — « En tant que … » |
| `besoin` | `str` | obligatoire — « je veux … » |
| `resultat_attendu` | `str` | obligatoire — « afin de … » |
| `cree_le` | `datetime` | automatique |
| `modifie_le` | `datetime` | automatique |

**Format de rendu canonique** :
> *En tant que* **`concerne`**, *je veux* **`besoin`** *afin de* **`resultat_attendu`** *— pour la fonctionnalité* **`fonctionnalite`**.

### Tache (FR-004 à FR-008, FR-012/013)

| Champ | Type | Contraintes |
|-------|------|-------------|
| `id` | `str` (UUID4) | obligatoire, unique |
| `user_story_id` | `str` | **obligatoire**, FK vers `UserStory.id` |
| `projet_id` | `str` | matérialisé, dérivé de `user_story.projet_id` |
| `titre` | `str` | obligatoire, non vide |
| `description` | `str` | optionnel |
| `priorite` | `Priorite` | obligatoire, défaut `MOYENNE` |
| `statut` | `Statut` | obligatoire, défaut `A_FAIRE` |
| `assignee_id` | `str \| None` | FK vers `Membre.id` |
| `date_limite` | `date \| None` | **requis si** `assignee_id` non nul, sinon doit rester `None` |
| `position` | `int` | unique au sein d'une **user story**, détermine l'ordre |
| `cree_le` | `datetime` | automatique |
| `modifie_le` | `datetime` | automatique |

**Règles** :
- Une tâche est toujours rattachée à une user story (`user_story_id` obligatoire) ; cette user story appartient à un projet.
- Création/modification : si `assignee_id` est défini, `date_limite` doit l'être aussi.
- Lors d'une assignation (création ou changement d'assignee), `NotificationService` crée une `Notification` destinée au nouveau membre.
- Le drag-and-drop du tableau de bord modifie uniquement `statut` ; les boutons ↑/↓ modifient `position` au sein de la user story parente.

### Membre

| Champ | Type | Contraintes |
|-------|------|-------------|
| `id` | `str` (UUID4) | obligatoire, unique |
| `nom` | `str` | obligatoire, non vide |
| `role` | `str` | libre |
| `couleur` | `str` | code hex pour pastille UI |

**Règles** : suppression interdite tant qu'au moins une tâche lui est assignée.

### Notification (FR-014)

| Champ | Type | Contraintes |
|-------|------|-------------|
| `id` | `str` (UUID4) | obligatoire, unique |
| `destinataire_id` | `str` | obligatoire, FK vers `Membre.id` |
| `tache_id` | `str` | obligatoire, FK vers `Tache.id` |
| `message` | `str` | obligatoire (gabarit : « Une nouvelle tâche vous a été assignée : *titre*. Échéance : *date*. ») |
| `cree_le` | `datetime` | automatique |
| `lue` | `bool` | défaut `False` |

## Relations résumées

```
Projet (1) ──< (n) UserStory (1) ──< (n) Tache
Membre (1) ──< (n) Tache            (assignation, optionnelle)
Membre (1) ──< (n) Notification
Tache  (1) ──< (n) Notification
```

## Contraintes globales

- **Intégrité référentielle** : maintenue côté services Python (`creer`, `modifier`, `supprimer`).
- **Atomicité de sauvegarde** : `BinaryStore.save()` écrit dans `data/gestify_data.bin.tmp` puis `os.replace` → fichier toujours cohérent.
- **Initialisation** : si `gestify_data.bin` est absent ou corrompu au démarrage, un `AppState` vide est créé.
