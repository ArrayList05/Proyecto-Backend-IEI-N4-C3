from django.apps import AppConfig


class IncidenciasConfig(AppConfig):
    name = 'incidencias'

    def ready(self):
        from . import signals
