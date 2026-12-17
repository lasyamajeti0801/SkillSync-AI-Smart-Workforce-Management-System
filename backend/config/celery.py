"""Celery application configuration for SkillSync AI."""

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("skillsync")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
