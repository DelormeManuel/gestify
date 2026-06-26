"""Tableau de bord interactif (Kanban drag-drop)."""
from __future__ import annotations

from datetime import date, timedelta

from nicegui import ui

from app.models import Priorite, Statut
from app.web import services_holder
from app.web.layout import page_layout
from app.web.theme import STATUT_COLOR, STATUT_HEX


COLUMNS: list[tuple[Statut, str]] = [
    (Statut.A_FAIRE, "À faire"),
    (Statut.EN_COURS, "En cours"),
    (Statut.EN_REVUE, "En revue"),
    (Statut.TERMINEE, "Terminées"),
]


def register() -> None:
    @ui.page("/dashboard")
    def dashboard_page():
        with page_layout("/dashboard", "Tableau de bord"):
            services = services_holder.get()
            projets = services.projet.lister()

            if not projets:
                ui.label("Aucun projet. Créez-en un dans l'onglet Projets.").classes(
                    "text-grey-7 q-pa-lg"
                )
                return

            selected = {"id": projets[0].id}
            options = {p.id: p.nom for p in projets}

            with ui.row().classes("items-center q-mb-md"):
                ui.label("Projet :").classes("text-bold")
                ui.select(
                    options,
                    value=selected["id"],
                    on_change=lambda e: (selected.__setitem__("id", e.value), board.refresh()),
                ).classes("min-w-[280px]").props("outlined dense")

            kpi_row = ui.row().classes("w-full q-mb-md gap-3")

            @ui.refreshable
            def board() -> None:
                kpi_row.clear()
                projet_id = selected["id"]
                taches = services.tache.lister(projet_id)
                total = len(taches)
                terminees = sum(1 for t in taches if t.statut == Statut.TERMINEE)
                urgentes = [
                    t for t in taches
                    if t.priorite == Priorite.URGENTE and t.statut != Statut.TERMINEE
                ]
                pct = (terminees / total * 100) if total else 0.0
                seuil = date.today() + timedelta(days=7)
                echeances = [
                    t for t in taches
                    if t.date_limite is not None and t.date_limite <= seuil and t.statut != Statut.TERMINEE
                ]

                # KPI cards
                with kpi_row:
                    _kpi("Tâches", str(total), "list_alt")
                    _kpi("% terminé", f"{pct:.0f} %", "task_alt")
                    _kpi("Urgentes", str(len(urgentes)), "priority_high")
                    _kpi("Échéances ≤ 7 j", str(len(echeances)), "schedule")

                # Bandeau urgences
                if urgentes:
                    with ui.card().classes("w-full bg-red-7 text-white q-mb-md"):
                        with ui.card_section():
                            with ui.row().classes("items-center"):
                                ui.icon("warning", size="24px")
                                ui.label(f"Actions urgentes ({len(urgentes)})").classes("text-h6 q-ml-sm")
                            for t in urgentes:
                                ui.label(f"• {t.titre}  ({t.statut.value})").classes("q-ml-md")

                # Kanban : 4 colonnes drag-drop
                with ui.row().classes("w-full no-wrap gap-3"):
                    for statut, label in COLUMNS:
                        col_taches = [t for t in taches if t.statut == statut]
                        _render_column(services, statut, label, col_taches)

            board()

    @ui.page("/")
    def root_redirect():
        ui.navigate.to("/projets")


def _kpi(label: str, value: str, icon: str) -> None:
    with ui.card().classes("flex-1 min-w-[180px]"):
        with ui.card_section().classes("q-pa-md"):
            with ui.row().classes("items-center justify-between"):
                ui.label(label).classes("text-caption text-grey-7")
                ui.icon(icon, size="20px").classes("text-grey-6")
            ui.label(value).classes("text-h4 text-bold")


def _render_column(services, statut: Statut, label: str, taches: list) -> None:
    color = STATUT_HEX[statut]
    col = ui.column().classes(
        "flex-1 min-w-[230px] bg-grey-2 dark:bg-grey-9 rounded-borders q-pa-sm"
    ).style("min-height: 400px;")
    with col:
        with ui.row().classes("items-center justify-between w-full q-px-xs q-pt-xs"):
            ui.label(label).classes("text-bold").style(f"color: {color};")
            ui.badge(str(len(taches)), color="grey-6").classes("q-ml-sm")
        ui.separator().classes("q-mb-sm")

        if not taches:
            ui.label("—").classes("text-grey-6 text-center q-pa-md")
        else:
            for t in taches:
                _render_task_card(services, t)

    # La colonne entière accepte le drop
    col.on("dragover.prevent", lambda e: None)
    col.on(
        "drop",
        lambda e, s=statut: _handle_drop(services, s),
    )


def _render_task_card(services, tache) -> None:
    color = STATUT_HEX[tache.statut]
    card = ui.card().classes("w-full q-mb-sm cursor-move hover:shadow-md transition-all").props(
        "draggable=true"
    ).style(f"border-left: 4px solid {color};")
    with card:
        with ui.card_section().classes("q-pa-sm"):
            ui.label(tache.titre).classes("text-bold")
            with ui.row().classes("items-center gap-1 q-mt-xs"):
                from app.web.theme import PRIORITE_COLOR  # local import to avoid cycle
                ui.badge(tache.priorite.value, color=PRIORITE_COLOR[tache.priorite])
                ui.badge(tache.statut.value, color=STATUT_COLOR[tache.statut])
            if tache.assignee_id:
                membre = services.state.membres.get(tache.assignee_id)
                if membre is not None:
                    ui.label(f"● {membre.nom}").classes("text-caption text-grey-7 q-mt-xs")
            if tache.date_limite is not None:
                ui.label(f"Échéance : {tache.date_limite.isoformat()}").classes(
                    "text-caption text-grey-7"
                )

    card.on("dragstart", lambda e, tid=tache.id: services_holder.set_dragged(tid))
    card.on("dragend", lambda e: services_holder.set_dragged(None))


def _handle_drop(services, nouveau_statut: Statut) -> None:
    tache_id = services_holder.take_dragged()
    if tache_id is None:
        return
    tache = services.state.taches.get(tache_id)
    if tache is None or tache.statut == nouveau_statut:
        return
    services.tache.modifier(tache_id, statut=nouveau_statut)
    ui.notify(
        f"« {tache.titre} » déplacée vers « {nouveau_statut.value} »",
        color="positive",
        position="bottom-right",
    )
    # Rafraîchir le board (cherche la closure board en remontant)
    # Le plus simple : navigate-replace sur la même page.
    # Mais ici on est dans la même closure, on rafraîchit via l'instance globale du dashboard.
    # On émet un signal de changement d'état (déjà fait par services.tache.modifier),
    # mais NiceGUI n'écoute pas automatiquement. On force le refresh côté client :
    ui.navigate.reload()
