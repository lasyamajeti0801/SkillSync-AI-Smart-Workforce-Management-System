"""Organizational hierarchy builders for departments and manager reporting lines."""

from __future__ import annotations

from typing import Any

from .models import Department, Employee


def build_department_tree(organization_id: Any) -> list[dict[str, Any]]:
    """Build nested department -> sub_departments + teams hierarchy for a tenant."""
    departments = list(
        Department.objects.filter(organization_id=organization_id)
        .select_related("manager")
        .prefetch_related("teams__lead")
        .order_by("name")
    )
    children_map: dict[str | None, list[Department]] = {}
    for dept in departments:
        parent_key = str(dept.parent_id) if dept.parent_id else None
        children_map.setdefault(parent_key, []).append(dept)

    def _serialize_node(dept: Department, visited: set[str]) -> dict[str, Any]:
        dept_id = str(dept.id)
        if dept_id in visited:
            return {"id": dept_id, "name": dept.name, "code": dept.code, "sub_departments": []}
        next_visited = visited | {dept_id}
        return {
            "id": dept_id,
            "name": dept.name,
            "code": dept.code,
            "manager_name": dept.manager.full_name if dept.manager else None,
            "teams": [
                {
                    "id": str(t.id),
                    "name": t.name,
                    "lead_name": t.lead.full_name if t.lead else None,
                }
                for t in dept.teams.all()
            ],
            "sub_departments": [
                _serialize_node(child, next_visited) for child in children_map.get(dept_id, [])
            ],
        }

    return [_serialize_node(root, set()) for root in children_map.get(None, [])]


def build_reporting_tree(organization_id: Any) -> list[dict[str, Any]]:
    """Build manager -> direct_reports reporting hierarchy with cycle protection."""
    employees = list(
        Employee.objects.filter(organization_id=organization_id)
        .select_related("department")
        .order_by("last_name", "first_name")
    )
    emp_ids = {str(e.id) for e in employees}
    reports_map: dict[str | None, list[Employee]] = {}
    for emp in employees:
        mgr_key = str(emp.manager_id) if emp.manager_id and str(emp.manager_id) in emp_ids else None
        reports_map.setdefault(mgr_key, []).append(emp)

    def _serialize_emp(emp: Employee, visited: set[str]) -> dict[str, Any]:
        eid = str(emp.id)
        if eid in visited:
            return {"id": eid, "full_name": emp.full_name, "direct_reports": []}
        next_visited = visited | {eid}
        return {
            "id": eid,
            "employee_code": emp.employee_code,
            "full_name": emp.full_name,
            "job_title": emp.job_title,
            "department_name": emp.department.name if emp.department else None,
            "direct_reports": [
                _serialize_emp(child, next_visited) for child in reports_map.get(eid, [])
            ],
        }

    return [_serialize_emp(root, set()) for root in reports_map.get(None, [])]
