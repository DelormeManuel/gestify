# syntax=docker/dockerfile:1
###############################################################################
# Gestify — Gestion de projets Pixel & Co.
# Image Docker pour l'application web NiceGUI (Python).
#
# Construction :  docker build -t gestify .
# Exécution    :  docker run --rm -p 8080:8080 -v gestify-data:/app/data gestify
# Puis ouvrir  :  http://localhost:8080
###############################################################################

# Image de base : Python 3.12 « slim » (Debian allégé). Le projet exige Python >= 3.11.
FROM python:3.12-slim

# --- Réglages Python & pip --------------------------------------------------
#  PYTHONUNBUFFERED         : logs envoyés immédiatement (pas de tampon) -> visibles dans `docker logs`
#  PYTHONDONTWRITEBYTECODE  : pas de fichiers .pyc inutiles dans l'image
#  PIP_NO_CACHE_DIR         : n'embarque pas le cache pip (image plus légère)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# --- Configuration réseau lue par app/main.py -------------------------------
#  Dans un conteneur, il faut écouter sur 0.0.0.0 pour être joignable via le
#  port publié (-p). 127.0.0.1 ne serait accessible QUE depuis l'intérieur du
#  conteneur. On désactive aussi l'ouverture du navigateur (inexistant ici).
ENV GESTIFY_HOST=0.0.0.0 \
    GESTIFY_PORT=8080 \
    GESTIFY_SHOW=0

# Répertoire de travail : tout le code vit sous /app.
WORKDIR /app

# --- Dépendances (étape séparée pour profiter du cache de couches) -----------
# On copie d'abord requirements.txt seul : tant qu'il ne change pas, Docker
# réutilise la couche d'installation lors des rebuilds.
COPY requirements.txt ./
RUN pip install -r requirements.txt

# --- Code de l'application ---------------------------------------------------
COPY app ./app

# --- Utilisateur non-root (bonne pratique de sécurité) -----------------------
# Création d'un utilisateur dédié et du dossier de données qui lui appartient.
RUN useradd --create-home --uid 1000 gestify \
    && mkdir -p /app/data \
    && chown -R gestify:gestify /app
USER gestify

# Le fichier binaire de persistance (data/gestify_data.bin) vit ici ; le
# déclarer en volume permet de conserver les données entre les conteneurs.
VOLUME ["/app/data"]

# Port HTTP servi par NiceGUI.
EXPOSE 8080

# Sonde de santé : le serveur répond-il en HTTP ? (utilise Python, déjà présent,
# donc aucune dépendance type curl n'est nécessaire dans l'image slim.)
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080')" || exit 1

# Démarrage du serveur web.
CMD ["python", "-m", "app.main"]
