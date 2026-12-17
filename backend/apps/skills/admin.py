"""Admin registration for skill taxonomy models."""

from django.contrib import admin

from .models import EmployeeSkill, Skill, SkillCategory

admin.site.register(SkillCategory)
admin.site.register(Skill)
admin.site.register(EmployeeSkill)
