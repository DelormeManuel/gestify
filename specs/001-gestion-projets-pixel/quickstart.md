# Quickstart — Gestify (Pixel & Co.)

**Feature** : 001-gestion-projets-pixel
**Type** : application **web** servie en local sur <http://localhost:8080> (FR-020).

## Prérequis

- Python 3.11 ou plus récent.
- `pip` disponible.
- Un navigateur récent.

## Installation

Depuis la racine du dossier `Gestify/` :

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Contenu attendu de `requirements.txt` :

```text
nicegui>=2.0
pytest>=8.0      # dev only
```

## Lancement

```bash
python -m app.main
```

NiceGUI démarre un serveur local sur <http://localhost:8080> et **ouvre automatiquement le navigateur**.

Au premier démarrage :

1. Le dossier `data/` est créé automatiquement.
2. Le fichier `data/gestify_data.bin` est créé dès la première action persistante.

## Premier parcours de validation manuelle

Couvre les cinq user stories et FR-020 (application web localhost).

1. **Membres** : cliquer sur le bouton **Membres** (header, haut à droite) → ajouter *Alice* (Cheffe de projet) et *Bob* (Développeur).
2. **Membre actif** : sélecteur du header → choisir *Alice*.
3. **US1 — Projet** : page *Projets* → **+ Nouveau projet** → nom : « Refonte site client X », description, date de livraison. Le projet apparaît dans la grille. Modifier sa description puis enregistrer.
4. **US4 — User stories** : page *User stories & tâches* → **+ Nouvelle user story** → fonctionnalité « Connexion », *En tant que* utilisateur, *je veux* me connecter, *afin de* accéder à mon espace. Créer une seconde user story « Design » de la même façon.
5. **US2 — Tâches** : sur la carte de la user story « Design », cliquer sur l'icône **+** → renseigner titre « Maquettes », priorité, statut. **Dans le même dialogue**, choisir l'assigné *Alice* et une date limite → enregistrer. La tâche apparaît sous sa user story, et une notification est émise vers Alice (FR-012/013/014).
6. **US3 — Notifications** : page *Notifications* (Alice étant membre actif) → la notification de la tâche « Maquettes » apparaît, non lue. Cliquer « Marquer comme lue ».
7. **US5 — Tableau de bord** : page *Tableau de bord* → sélectionner le projet. Les KPIs, le bandeau urgences et les 4 colonnes Kanban s'affichent. **Glisser-déposer** une carte de « À faire » vers « En cours » → le statut est mis à jour et persisté (un toast confirme).
8. **Persistance (FR-017/018/019)** : arrêter le serveur (Ctrl+C dans le terminal). Vérifier la présence de `data/gestify_data.bin`. Relancer `python -m app.main` ; toutes les données (projets, user stories, tâches, membres, notifications, statut après drag-drop) sont restituées intégralement.

## Tests automatisés

```bash
pytest
```

Couvrent :

- `models/` : valeurs par défaut.
- `storage/binary_store.py` : cycle save → load, écriture atomique, fichier absent ou corrompu.
- `services/` : règles métier (création projet, user story, tâche ; assignation à la création émet une notification ; réassignation déclenche une nouvelle notification ; réordonnancement maintient des positions uniques ; suppression projet en cascade).
- Test d'intégration `test_persistance_cycle` : créer un état complet (projets + US + tâches assignées + notifications), sauver, recharger dans un nouveau store, comparer.
- Test d'intégration `test_dashboard_buckets` : catégorisation par statut, urgentes, échéances proches.
- Test de performance : 1 000 tâches chargées en < 2 s.

## Dépannage

- **`nicegui` introuvable** : vérifier que le venv est activé avant `pip install`.
- **Port 8080 déjà utilisé** : modifier le port dans `app/main.py` (`ui.run(port=...)`).
- **Fichier `data/gestify_data.bin` corrompu** : supprimer le fichier ; l'application repartira avec un état vide au prochain démarrage.
- **Drag-and-drop ne s'active pas** : utiliser un navigateur récent (Chromium-based ou Firefox) et vérifier que les blocs « ne pas suivre » / extensions JS ne désactivent pas les événements `drop`.
