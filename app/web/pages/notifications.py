"""Page Notifications : centre du membre actif."""
from __future__ import annotations

from nicegui import ui

from app.web import services_holder
from app.web.layout import page_layout


def register() -> None:
    @ui.page("/notifications")
    def notifications_page():
        with page_layout("/notifications", "Notifications"):
            services = services_holder.get()
            membre_id = services.state.membre_actif_id

            with ui.row().classes("items-center justify-between w-full q-mb-md"):
                ui.label("Notifications").classes("text-h4")

                def mark_all():
                    if membre_id:
                        services.notification.marquer_toutes_lues(membre_id)
                        liste.refresh()

                if membre_id:
                    ui.button(
                        "Tout marquer comme lu", icon="done_all", on_click=mark_all
                    ).props("flat color=primary")

            if not membre_id:
                ui.label("Sélectionnez un membre actif (en haut à droite) pour voir ses notifications.").classes("text-grey-7 q-pa-lg")
                return

            membre = services.state.membres.get(membre_id)
            if membre is None:
                ui.label("Membre inconnu.").classes("text-grey-7 q-pa-lg")
                return

            non_lues = services.notification.compter_non_lues(membre_id)
            ui.label(f"Centre de notifications de {membre.nom} — {non_lues} non lue(s).").classes("text-body1 q-mb-md")

            @ui.refreshable
            def liste() -> None:
                notifs = services.notification.lister(membre_id)
                if not notifs:
                    ui.label("Aucune notification.").classes("text-grey-7 q-pa-lg")
                    return

                for n in notifs:
                    color = "bg-blue-1 dark:bg-blue-10" if not n.lue else "bg-grey-2 dark:bg-grey-9"
                    with ui.card().classes(f"w-full q-mb-sm {color}"):
                        with ui.card_section():
                            ui.label(n.message).classes("text-body1")
                            with ui.row().classes("items-center justify-between w-full q-mt-xs"):
                                ui.label(n.cree_le.strftime("%Y-%m-%d %H:%M")).classes("text-caption text-grey-7")
                                if not n.lue:
                                    ui.button(
                                        "Marquer comme lue", icon="check",
                                        on_click=lambda nid=n.id: (services.notification.marquer_lue(nid), liste.refresh()),
                                    ).props("flat color=primary dense")

            liste()
