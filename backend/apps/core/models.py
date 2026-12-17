"""Shared abstract database models for SkillSync AI."""

import uuid

from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base model providing creation and update timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDTimeStampedModel(TimeStampedModel):
    """Abstract base model using UUIDv4 primary keys and audit timestamps."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True
