from django.apps import AppConfig


class TracingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tracing"

    def ready(self):
        import tracing.signals  # noqa: F401
