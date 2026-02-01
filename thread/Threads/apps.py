from django.apps import AppConfig
from . import signals  # Ensure signals are registered


class ThreadsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Threads'
