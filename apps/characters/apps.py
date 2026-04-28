from django.apps import AppConfig


class CharactersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.characters'
    label = 'characters'

    def ready(self):
        import apps.characters.models  # noqa: F401 — registers signals
