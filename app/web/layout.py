"""Layout partagé : en-tête, sidebar de navigation, sélecteur de membre actif."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from nicegui import ui

from app.web import services_holder
from app.web.theme import setup_colors


NAV_ITEMS = [
    ("/", "Projets", "folder"),
    ("/user-stories", "User stories & tâches", "menu_book"),
    ("/notifications", "Notifications", "notifications"),
    ("/dashboard", "Tableau de bord", "dashboard"),
]


@contextmanager
def page_layout(current_path: str, title: str) -> Iterator[None]:
    """Englobe le contenu d'une page avec le header + drawer commun."""
    setup_colors()
    services = services_holder.get()

    with ui.header().classes("items-center justify-between bg-secondary text-white q-px-md"):
        with ui.row().classes("items-center gap-3"):
            ui.icon("workspaces", size="28px").classes("text-primary")
            ui.label("Gestify").classes("text-h6 text-bold")
            ui.label("·").classes("opacity-50")
            ui.label(title).classes("opacity-80")

        with ui.row().classes("items-center gap-3"):
            ui.label("Membre actif :").classes("text-caption opacity-70")

            @ui.refreshable
            def membre_select_section() -> None:
                _render_membre_select(services)

            membre_select_section()

            ui.button(
                "Membres",
                icon="group",
                on_click=lambda: _open_membres_dialog(services, membre_select_section.refresh),
            ).props("flat color=white")

    with ui.left_drawer(value=True, bordered=True, top_corner=False).classes("bg-grey-2 dark:bg-grey-10 q-pa-sm"):
        ui.label("NAVIGATION").classes("text-caption text-grey-7 q-px-sm q-pt-sm")
        for path, label, icon in NAV_ITEMS:
            active = path == current_path or (path == "/" and current_path in {"/", "/projets"})
            btn = ui.button(label, icon=icon, on_click=lambda p=path: ui.navigate.to(p))
            base_props = "align=left no-caps"
            btn.props(base_props + (" unelevated color=primary" if active else " flat"))
            btn.classes("w-full q-mb-xs")
            if path == "/notifications":
                non_lues = (
                    services.notification.compter_non_lues(services.state.membre_actif_id)
                    if services.state.membre_actif_id else 0
                )
                if non_lues > 0:
                    with btn:
                        ui.badge(str(non_lues), color="red").classes("q-ml-sm")

        ui.space()
        ui.separator()
        with ui.column().classes("q-px-sm q-pt-md"):
            ui.label("Pixel & Co.").classes("text-bold")
            ui.label("Commanditaire").classes("text-caption text-grey-7")

    yield


def _render_membre_select(services) -> None:
    options: dict[str, str] = {"": "— Aucun —"}
    for m in services.membre.lister():
        options[m.id] = m.nom

    value = services.state.membre_actif_id or ""

    def on_change(e):
        new_id = e.value or None
        try:
            services.membre.definir_actif(new_id)
        except KeyError:
            ui.notify("Membre introuvable", color="negative")

    ui.select(options, value=value, on_change=on_change).classes("min-w-[200px]").props("dense outlined dark options-dense")


def _open_membres_dialog(services, on_change=None) -> None:
    """Dialogue de gestion des membres.

    `on_change` est appelé après chaque création/suppression pour rafraîchir le
    sélecteur de membre actif du header (sinon il reste figé avec son ancienne
    liste).
    """
    with ui.dialog() as dialog, ui.card().classes("w-[520px]"):
        ui.label("Membres de l'équipe").classes("text-h6")
        nom = ui.input("Nom").classes("w-full")
        role = ui.input("Rôle (ex. Cheffe de projet)").classes("w-full")

        def add():
            try:
                services.membre.creer(nom.value, role.value)
            except ValueError as exc:
                ui.notify(str(exc), color="negative")
                return
            nom.value = ""
            role.value = ""
            refresh_list.refresh()
            if on_change is not None:
                on_change()

        ui.button("+ Ajouter", on_click=add, icon="add").props("color=primary")

        ui.separator()
        ui.label("Membres existants").classes("text-subtitle1")

        @ui.refreshable
        def refresh_list():
            for m in services.membre.lister():
                with ui.card_section().classes("row items-center justify-between q-py-xs"):
                    ui.label(f"{m.nom}  ·  {m.role or 'Sans rôle'}")

                    def delete(mid=m.id):
                        try:
                            services.membre.supprimer(mid)
                        except Exception as exc:
                            ui.notify(str(exc), color="negative")
                            return
                        refresh_list.refresh()
                        if on_change is not None:
                            on_change()

                    ui.button("Supprimer", icon="delete", on_click=delete).props("flat color=negative dense")

        refresh_list()
        ui.button("Fermer", on_click=dialog.close).props("flat").classes("self-end")

    dialog.open()
