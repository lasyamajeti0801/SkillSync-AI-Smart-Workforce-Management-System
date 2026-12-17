"""Serializers for SkillCategory and Skill catalog management."""

from rest_framework import serializers

from .models import Skill, SkillCategory


class SkillCategorySerializer(serializers.ModelSerializer):
    skill_count = serializers.IntegerField(source="skills.count", read_only=True)

    class Meta:
        model = SkillCategory
        fields = ["id", "name", "slug", "description", "skill_count", "created_at"]
        read_only_fields = ["id", "slug", "created_at"]


class SkillSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)

    class Meta:
        model = Skill
        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "normalized_name",
            "skill_type",
            "description",
            "aliases",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "normalized_name", "created_at"]

    def validate_name(self, value: str) -> str:
        normalized = " ".join(value.strip().lower().split())
        request = self.context.get("request")
        org_id = getattr(getattr(request, "user", None), "organization_id", None)
        if org_id:
            qs = Skill.objects.filter(organization_id=org_id, normalized_name=normalized)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError("This skill already exists in your catalog.")
        return value.strip()
