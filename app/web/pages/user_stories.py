"""Page User Stories & Tâches : hiérarchie Projet → User Story → Tâches.

C'est la vue principale de gestion : chaque user story d'un projet expose son
backlog de tâches, et la création/modification d'une tâche y inclut directement
son assigné et sa date limite (US3 intégrée).
"""
from __future__ import annotations

from datetime import date, timedelta

from nicegui import ui

from app.models import Priorite, Statut
from app.web import services_holder
from app.web.layout import page_layout
from app.web.theme import PRIORITE_COLOR, STATUT_COLOR


PRIORITE_OPTIONS = {p.name: p.value for p in Priorite}
STATUT_OPTIONS = {s.name: s.value for s in Statut}


def register() -> None:
    @ui.page("/user-stories")
    def user_stories_page():
        with page_layout("/user-stories", "User stories & tâches"):
            services = services_holder.get()
            projets = services.projet.lister()

            if not projets:
                ui.label("Créez d'abord un projet dans l'onglet Projets.").classes(
                    "text-grey-7 q-pa-lg"
                )
                return

            state = {"projet_id": projets[0].id}
            options = {p.id: p.nom for p in projets}

            with ui.row().classes("items-center justify-between w-full q-mb-md"):
                ui.label("User stories & tâches").classes("text-h4")
                ui.button(
                    "+ Nouvelle user story",
                    icon="add",
                    on_click=lambda: _dialog_user_story(
                        services, state["projet_id"], None, tree.refresh
                    ),
                ).props("color=primary")

            with ui.row().classes("items-center q-mb-md"):
                ui.label("Projet :").classes("text-bold")
                ui.select(
                    options,
                    value=state["projet_id"],
                    on_change=lambda e: (
                        state.__setitem__("projet_id", e.value),
                        tree.refresh(),
                    ),
                ).classes("min-w-[280px]").props("outlined dense")

            @ui.refreshable
            def tree() -> None:
                pid = state["projet_id"]
                stories = services.user_story.lister(pid)

                if not stories:
                    with ui.card().classes("w-full q-pa-xl"):
                        ui.label("Aucune user story pour ce projet.").classes("text-grey-7")
                        ui.label(
                            "Cliquez sur « + Nouvelle user story » pour structurer le projet."
                        ).classes("text-grey-6 text-caption")
                    return

                for story in stories:
                    _render_user_story_block(services, story, tree.refresh)

            tree()


def _render_user_story_block(services, story, on_changed) -> None:
    with ui.card().classes("w-full q-mb-md"):
        with ui.card_section().classes("bg-grey-2 dark:bg-grey-10"):
            with ui.row().classes("items-start justify-between w-full no-wrap"):
                with ui.column().classes("flex-1"):
                    ui.label(f"Fonctionnalité : {story.fonctionnalite}").classes(
                        "text-overline text-primary"
                    )
                    ui.label(story.format_canonique()).classes("text-body1")
                with ui.row().classes("items-center gap-1"):
                    ui.button(
                        icon="add_task",
                        on_click=lambda s=story: _dialog_tache(services, s, None, on_changed),
                    ).props("color=primary dense").tooltip("+ Ajouter une tâche")
                    ui.button(
                        icon="edit",
                        on_click=lambda s=story: _dialog_user_story(services, s.projet_id, s, on_changed),
                    ).props("flat color=primary dense round").tooltip("Modifier la user story")
                    ui.button(
                        icon="delete",
                        on_click=lambda s=story: _confirm_delete_story(services, s, on_changed),
                    ).props("flat color=negative dense round").tooltip("Supprimer la user story")

        taches = services.tache.lister_par_user_story(story.id)
        if not taches:
            ui.card_section().style("padding: 8px 16px;")
            with ui.card_section().classes("text-grey-6 text-caption"):
                ui.label("Aucune tâche. Utilisez l'icône « + » de la user story pour en ajouter.")
        else:
            with ui.card_section().classes("q-pa-md"):
                for tache in taches:
                    _render_task_row(services, tache, on_changed)


def _render_task_row(services, tache, on_changed) -> None:
    with ui.row().classes(
        "items-center w-full no-wrap q-pa-sm q-mb-xs bg-grey-1 dark:bg-grey-9 rounded-borders"
    ):
        with ui.column().classes("flex-1 gap-0"):
            ui.label(tache.titre).classes("text-bold")
            if tache.description:
                ui.label(tache.description).classes("text-caption text-grey-7")
            with ui.row().classes("items-center gap-1 q-mt-xs"):
                ui.badge(tache.priorite.value, color=PRIORITE_COLOR[tache.priorite])
                ui.badge(tache.statut.value, color=STATUT_COLOR[tache.statut])
                if tache.assignee_id:
                    membre = services.state.membres.get(tache.assignee_id)
                    if membre is not None:
                        ui.label(f"● {membre.nom}").classes("text-caption text-grey-7")
                if tache.date_limite is not None:
                    ui.label(f"Échéance : {tache.date_limite.isoformat()}").classes(
                        "text-caption text-grey-7"
                    )

        with ui.row().classes("items-center no-wrap gap-1"):
            ui.button(
                icon="arrow_upward",
                on_click=lambda t=tache: (services.tache.deplacer(t.id, -1), on_changed()),
            ).props("flat dense round").tooltip("Monter")
            ui.button(
                icon="arrow_downward",
                on_click=lambda t=tache: (services.tache.deplacer(t.id, +1), on_changed()),
            ).props("flat dense round").tooltip("Descendre")
            ui.button(
                icon="edit",
                on_click=lambda t=tache: _dialog_tache(services, None, t, on_changed),
            ).props("flat dense round color=primary").tooltip("Modifier")
            ui.button(
                icon="delete",
                on_click=lambda t=tache: _confirm_delete_task(services, t, on_changed),
            ).props("flat dense round color=negative").tooltip("Supprimer")


# ----------------------------------------------------------------------
# Dialogue user story (création + modification)
# ----------------------------------------------------------------------

def _dialog_user_story(services, projet_id: str, story, on_done) -> None:
    with ui.dialog() as dialog, ui.card().classes("w-[520px]"):
        ui.label("Modifier la user story" if story else "Nouvelle user story").classes("text-h6")
        fonctionnalite = ui.input(
            "Fonctionnalité", value=story.fonctionnalite if story else ""
        ).classes("w-full")
        concerne = ui.input(
            "En tant que… (qui ?)", value=story.concerne if story else ""
        ).classes("w-full")
        besoin = ui.input(
            "Je veux… (besoin)", value=story.besoin if story else ""
        ).classes("w-full")
        resultat = ui.input(
            "Afin de… (résultat attendu)", value=story.resultat_attendu if story else ""
        ).classes("w-full")

        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                try:
                    if story is None:
                        services.user_story.creer(
                            projet_id,
                            fonctionnalite.value,
                            concerne.value,
                            besoin.value,
                            resultat.value,
                        )
                    else:
                        services.user_story.modifier(
                            story.id,
                            fonctionnalite=fonctionnalite.value,
                            concerne=concerne.value,
                            besoin=besoin.value,
                            resultat_attendu=resultat.value,
                        )
                except (ValueError, KeyError) as exc:
                    ui.notify(str(exc), color="negative")
                    return
                dialog.close()
                on_done()
                ui.notify("Enregistré", color="positive")

            ui.button("Enregistrer", on_click=submit).props("color=primary")
    dialog.open()


def _confirm_delete_story(services, story, on_done) -> None:
    with ui.dialog() as dialog, ui.card():
        ui.label("Supprimer cette user story ?").classes("text-h6")
        ui.label("Toutes les tâches qui lui appartiennent seront aussi supprimées.").classes("text-grey-7")
        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                # Supprime aussi les tâches rattachées.
                for t in list(services.tache.lister_par_user_story(story.id)):
                    services.tache.supprimer(t.id)
                services.user_story.supprimer(story.id)
                dialog.close()
                on_done()
                ui.notify("User story supprimée", color="warning")

            ui.button("Supprimer", on_click=submit).props("color=negative")
    dialog.open()


# ----------------------------------------------------------------------
# Dialogue tâche (création + modification, avec assignation intégrée)
# ----------------------------------------------------------------------

def _dialog_tache(services, story, tache, on_done) -> None:
    """Crée (`tache=None`) ou modifie une tâche dans la user story `story`.

    En modification, `story` n'a pas besoin d'être fourni — on le retrouve via
    `tache.user_story_id`.
    """
    if story is None and tache is not None:
        story = services.user_story.obtenir(tache.user_story_id)

    membres = services.membre.lister()
    membre_options = {"": "— Non assignée"} | {m.id: m.nom for m in membres}

    initial = {
        "titre": tache.titre if tache else "",
        "description": tache.description if tache else "",
        "priorite": (tache.priorite if tache else Priorite.MOYENNE).name,
        "statut": (tache.statut if tache else Statut.A_FAIRE).name,
        "assignee": tache.assignee_id if (tache and tache.assignee_id) else "",
        "date_limite": (
            tache.date_limite.isoformat() if (tache and tache.date_limite)
            else (date.today() + timedelta(days=7)).isoformat()
        ),
    }

    with ui.dialog() as dialog, ui.card().classes("w-[520px]"):
        ui.label("Modifier la tâche" if tache else "Nouvelle tâche").classes("text-h6")
        if story is not None:
            ui.label(f"User story : {story.fonctionnalite}").classes("text-caption text-grey-7")

        titre = ui.input("Titre", value=initial["titre"]).classes("w-full")
        description = ui.textarea("Description", value=initial["description"]).classes("w-full")

        with ui.row().classes("w-full gap-2"):
            priorite = ui.select(
                PRIORITE_OPTIONS, value=initial["priorite"], label="Priorité"
            ).classes("flex-1")
            statut = ui.select(
                STATUT_OPTIONS, value=initial["statut"], label="Statut"
            ).classes("flex-1")

        ui.separator()
        ui.label("Assignation (optionnelle — déclenche une notification)").classes(
            "text-caption text-grey-7"
        )
        assignee = ui.select(
            membre_options, value=initial["assignee"], label="Assigné à"
        ).classes("w-full")
        date_limite = ui.input(
            "Date limite", value=initial["date_limite"]
        ).classes("w-full").props("type=date")

        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                assignee_id = assignee.value or None
                date_obj = None
                if assignee_id is not None:
                    try:
                        date_obj = date.fromisoformat(date_limite.value)
                    except (TypeError, ValueError):
                        ui.notify("Date limite invalide.", color="negative")
                        return

                try:
                    if tache is None:
                        services.tache.creer(
                            story.id,
                            titre.value,
                            description.value or "",
                            Priorite[priorite.value],
                            Statut[statut.value],
                            assignee_id=assignee_id,
                            date_limite=date_obj,
                        )
                    else:
                        services.tache.modifier(
                            tache.id,
                            titre=titre.value,
                            description=description.value or "",
                            priorite=Priorite[priorite.value],
                            statut=Statut[statut.value],
                            assignee_id=assignee_id,
                            date_limite=date_obj,
                        )
                except (ValueError, KeyError) as exc:
                    ui.notify(str(exc), color="negative")
                    return
                dialog.close()
                on_done()
                ui.notify("Tâche enregistrée", color="positive")

            ui.button("Enregistrer", on_click=submit).props("color=primary")
    dialog.open()


def _confirm_delete_task(services, tache, on_done) -> None:
    with ui.dialog() as dialog, ui.card():
        ui.label(f"Supprimer « {tache.titre} » ?").classes("text-h6")
        with ui.row().classes("justify-end w-full"):
            ui.button("Annuler", on_click=dialog.close).props("flat")

            def submit():
                services.tache.supprimer(tache.id)
                dialog.close()
                on_done()
                ui.notify("Tâche supprimée", color="warning")

            ui.button("Supprimer", on_click=submit).props("color=negative")
    dialog.open()
