"""Serializers for projects, milestones, tasks, requirements, and assignments."""

from rest_framework import serializers

from .models import (
    Project,
    ProjectAssignment,
    ProjectMilestone,
    ProjectSkillRequirement,
    ProjectTask,
)


class ProjectMilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectMilestone
        fields = ["id", "project", "title", "due_date", "is_completed", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProjectTaskSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source="assignee.full_name", read_only=True, default=None)

    class Meta:
        model = ProjectTask
        fields = [
            "id",
            "project",
            "milestone",
            "title",
            "assignee",
            "assignee_name",
            "status",
            "estimated_hours",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ProjectSkillRequirementSerializer(serializers.ModelSerializer):
    skill_name = serializers.CharField(source="skill.name", read_only=True)

    class Meta:
        model = ProjectSkillRequirement
        fields = [
            "id",
            "project",
            "skill",
            "skill_name",
            "minimum_proficiency",
            "required_headcount",
            "is_mandatory",
        ]
        read_only_fields = ["id"]


class ProjectAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_code = serializers.CharField(source="employee.employee_code", read_only=True)
    project_code = serializers.CharField(source="project.code", read_only=True)
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = ProjectAssignment
        fields = [
            "id",
            "project",
            "project_code",
            "project_name",
            "employee",
            "employee_name",
            "employee_code",
            "role_on_project",
            "allocation_percentage",
            "start_date",
            "end_date",
            "status",
            "match_score",
            "explanation",
            "approved_by",
            "created_at",
        ]
        read_only_fields = ["id", "status", "approved_by", "created_at"]


class ProjectSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    manager_name = serializers.CharField(
        source="project_manager.full_name", read_only=True, default=None
    )
    milestones = ProjectMilestoneSerializer(many=True, read_only=True)
    tasks = ProjectTaskSerializer(many=True, read_only=True)
    skill_requirements = ProjectSkillRequirementSerializer(many=True, read_only=True)
    assignments = ProjectAssignmentSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "code",
            "description",
            "department",
            "department_name",
            "project_manager",
            "manager_name",
            "status",
            "priority",
            "start_date",
            "deadline",
            "progress_percentage",
            "milestones",
            "tasks",
            "skill_requirements",
            "assignments",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
