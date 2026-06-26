"""Point d'entrée Gestify — serveur web NiceGUI.

La configuration réseau est lisible via l'environnement afin de pouvoir
déployer l'application en conteneur sans modifier le code :

- ``GESTIFY_HOST`` — interface d'écoute (défaut ``127.0.0.1`` en local ;
  ``0.0.0.0`` en Docker pour être joignable hors du conteneur).
- ``GESTIFY_PORT`` — port HTTP (défaut ``8080``).
- ``GESTIFY_SHOW`` — ouvrir le navigateur au démarrage (défaut activé ;
  désactivé en conteneur où aucun navigateur n'existe).

Sans variable définie, le comportement local d'origine est conservé.
"""
from __future__ import annotations

import os
from pathlib import Path

from nicegui import ui

from app.web import services_holder
from app.web.pages import register_all


def _env_flag(name: str, default: bool) -> bool:
    """Interprète une variable d'environnement comme un booléen."""
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


def main() -> None:
    services_holder.init(Path("data/gestify_data.bin"))
    register_all()
    ui.run(
        title="Gestify — Pixel & Co.",
        host=os.getenv("GESTIFY_HOST", "127.0.0.1"),
        port=int(os.getenv("GESTIFY_PORT", "8080")),
        show=_env_flag("GESTIFY_SHOW", True),
        reload=False,
        dark=None,  # respecte la préférence système
        favicon="🗂",
    )


if __name__ in {"__main__", "__mp_main__"}:
    main()
