from django.apps import AppConfig


class AllauthTablerConfig(AppConfig):
    name = "allauth_tabler"
    verbose_name = "allauth in Tabler"

    def ready(self) -> None:
        from . import checks  # noqa: F401
