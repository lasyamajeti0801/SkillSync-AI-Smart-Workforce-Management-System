"""Workload calculation, availability sync, and over-allocation detection."""

from __future__ import annotations

from typing import Any

from apps.projects.models import AssignmentStatus, ProjectAssignment

from .models import Employee


def compute_employee_workload(employee: Employee) -> dict[str, Any]:
    """Compute approved allocation load, remaining capacity, and over-allocation status."""
    active_assignments = ProjectAssignment.objects.filter(
        organization_id=employee.organization_id,
        employee=employee,
        status=AssignmentStatus.APPROVED,
    ).select_related("project")

    allocated_pct = sum(a.allocation_percentage for a in active_assignments)
    available_pct = max(0, 100 - allocated_pct)
    return {
        "employee_id": str(employee.id),
        "employee_code": employee.employee_code,
        "employee_name": employee.full_name,
        "department_name": employee.department.name if employee.department else None,
        "allocated_percentage": allocated_pct,
        "available_percentage": available_pct,
        "is_over_allocated": allocated_pct > 100,
        "active_allocations": [
            {
                "assignment_id": str(a.id),
                "project_id": str(a.project_id),
                "project_code": a.project.code,
                "project_name": a.project.name,
                "allocation_percentage": a.allocation_percentage,
                "start_date": str(a.start_date) if a.start_date else None,
                "end_date": str(a.end_date) if a.end_date else None,
            }
            for a in active_assignments
        ],
    }


def sync_employee_availability(employee: Employee) -> int:
    """Persist computed available capacity onto Employee.availability_percentage."""
    workload = compute_employee_workload(employee)
    employee.availability_percentage = workload["available_percentage"]
    employee.save(update_fields=["availability_percentage"])
    return employee.availability_percentage
