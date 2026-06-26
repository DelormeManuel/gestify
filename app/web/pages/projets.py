"""Page Projets : liste, création, modification, suppression."""
from __future__ import annotations

from datetime import date, timedelta

from nicegui import ui

from app.web import services_holder
from app.web.layout import page_layout


def register() -> None:
    @ui.page("/projets")
    def projets_page():
        with page_layout("/", "Projets"):
            services = services_holder.get()

            with ui.row().classes("items-center justify-between w-full q-mb-md"):
                ui.label("Projets").classes("text-h4")
                ui.button("+ Nouveau projet", icon="add", on_click=lambda: _dialog_create(services, lambda: liste.refresh())).props("color=primary")

            @ui.refreshable
            def liste() -> None:
                projets = services.projet.lister()
                if not projets:
                    with ui.card().classes("w-full q-pa-xl"):
                        ui.label("Aucun projet pour l'instant.").classes("text-grey-7")
                        ui.label("Cliquez sur « + Nouveau projet » pour commencer.").classes("text-grey-6 text-caption")
                    return

                with ui.grid(columns=3).classes("w-full gap-4"):
                    for projet in projets:
                        _render_projet_card(services, projet, on_changed=liste.refresh)

            liste()


def _render_projet_card(services, projet, on_changed) -> None:
    with ui.card().classes("hover:shadow-lg transition-all"):
        with ui.card_section():
            ui.label(projet.nom).classes("text-h6 text-bold")
            ui.label(projet.description or "Sans description").classes(
                "text-body2 text-grey-7"
            ).style("min-height: 50px;")
            with ui.row().classes("items-center q-mt-sm gap-2"):
                ui.icon("event", size="18px").classes("text-grey-6")
                ui.label(f"Livraison : {projet.date_livraison.isoformat()}").classes("text-caption")

        with ui.card_actions().classes("justify-between"):
            ui.button(
                "Modifier",
                icon="edit",
                on_click=lambda p=projet: _dialog_edit(services, p, on_changed),
            ).props("flat color=primary dense")
            ui.button(
                "Supprimer",
                icon="delete",
                on_click=lambda p=projet: _confirm_delete(services, p, on_changed),
            ).props("flat color=negative dense")


def _dialog_create(services, on_done) -> None:
    with ui.dialog() as dialog, ui.card().classes("w-[460px]"):
        ui.label("Nouveau projet").classes("text-h6")
        nom = ui.input("Nom").classes("w-full")
        description = ui.textarea("Description").classes("w-full")
        date_default = (date.today() + timedelta(days=30)).isoformat()
        date_input = ui.input("Date de livraison", value=date_default).classes("w-full").props("type=date")
        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                try:
                    services.projet.creer(
                        nom.value, description.value or "", date.fromisoformat(date_input.value)
                    )
                except ValueError as exc:
                    ui.notify(str(exc), color="negative")
                    return
                dialog.close()
                on_done()
                ui.notify("Projet créé", color="positive")

            ui.button("Créer", on_click=submit).props("color=primary")
    dialog.open()


def _dialog_edit(services, projet, on_done) -> None:
    with ui.dialog() as dialog, ui.card().classes("w-[460px]"):
        ui.label(f"Modifier : {projet.nom}").classes("text-h6")
        nom = ui.input("Nom", value=projet.nom).classes("w-full")
        description = ui.textarea("Description", value=projet.description).classes("w-full")
        date_input = ui.input("Date de livraison", value=projet.date_livraison.isoformat()).classes("w-full").props("type=date")
        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                try:
                    services.projet.modifier(
                        projet.id,
                        nom=nom.value,
                        description=description.value or "",
                        date_livraison=date.fromisoformat(date_input.value),
                    )
                except ValueError as exc:
                    ui.notify(str(exc), color="negative")
                    return
                dialog.close()
                on_done()
                ui.notify("Projet mis à jour", color="positive")

            ui.button("Enregistrer", on_click=submit).props("color=primary")
    dialog.open()


def _confirm_delete(services, projet, on_done) -> None:
    with ui.dialog() as dialog, ui.card():
        ui.label(f"Supprimer « {projet.nom} » ?").classes("text-h6")
        ui.label("Cette opération supprime aussi ses tâches et user stories.").classes("text-grey-7")
        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                services.projet.supprimer(projet.id)
                dialog.close()
                on_done()
                ui.notify("Projet supprimé", color="warning")

            ui.button("Supprimer", on_click=submit).props("color=negative")
    dialog.open()
