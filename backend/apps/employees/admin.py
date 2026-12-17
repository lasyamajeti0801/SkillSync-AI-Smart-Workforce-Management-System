"""Admin registration for employee models."""

from django.contrib import admin

from .models import Department, Employee, EmployeeProfile, EmploymentHistory, Team

admin.site.register(Department)
admin.site.register(Team)
admin.site.register(Employee)
admin.site.register(EmployeeProfile)
admin.site.register(EmploymentHistory)
