from . import dashboard, notifications, projets, user_stories


def register_all() -> None:
    projets.register()
    user_stories.register()
    notifications.register()
    dashboard.register()
