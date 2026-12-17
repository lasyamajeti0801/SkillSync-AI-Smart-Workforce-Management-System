"""Serializers for SkillCategory and Skill catalog management."""

from rest_framework import serializers

from .models import EmployeeSkill, Skill, SkillCategory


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


class EmployeeSkillSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    skill_name = serializers.CharField(source="skill.name", read_only=True)
    skill_type = serializers.CharField(source="skill.skill_type", read_only=True)
    category_name = serializers.CharField(
        source="skill.category.name", read_only=True, default=None
    )

    class Meta:
        model = EmployeeSkill
        fields = [
            "id",
            "employee",
            "employee_name",
            "employee_code",
            "skill",
            "skill_name",
            "skill_type",
            "category_name",
            "proficiency_level",
            "years_used",
            "verified_by_assessment",
            "source",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "verified_by_assessment", "created_at", "updated_at"]

    def validate(self, attrs):
        request = self.context.get("request")
        org_id = getattr(getattr(request, "user", None), "organization_id", None)
        employee = attrs.get("employee") or getattr(self.instance, "employee", None)
        skill = attrs.get("skill") or getattr(self.instance, "skill", None)
        if org_id and employee and str(employee.organization_id) != str(org_id):
            raise serializers.ValidationError("Employee does not belong to your organization.")
        if org_id and skill and str(skill.organization_id) != str(org_id):
            raise serializers.ValidationError("Skill does not belong to your organization.")
        return attrs
