"""Google OR-Tools MILP optimizer for multi-project resource allocation."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

from ortools.linear_solver import pywraplp


@dataclass(slots=True)
class AllocationCandidate:
    employee_id: str
    full_name: str
    employee_code: str
    availability_percentage: int


@dataclass(slots=True)
class ProjectDemand:
    project_id: str
    project_code: str
    project_name: str
    required_headcount: int = 1
    priority_weight: float = 1.0
    preferred_allocation_pct: int = 50


@dataclass(slots=True)
class AllocationPlan:
    status: str
    objective_value: float
    solver: str
    advisory_only: bool
    allocations: list[dict[str, Any]]
    employee_utilization: dict[str, int]
    unfilled_project_slots: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ResourceAllocationOptimizer:
    """Solves constrained employee-to-project assignment via OR-Tools SCIP."""

    def optimize(
        self,
        candidates: Sequence[AllocationCandidate],
        projects: Sequence[ProjectDemand],
        match_scores: dict[tuple[str, str], float],
        min_allocation_pct: int = 25,
    ) -> AllocationPlan:
        """
        Compute optimal allocation plan without exceeding each employee's free capacity.

        Args:
            candidates: Employees with remaining availability_percentage in [0, 100].
            projects: Active/planning projects with required_headcount and priority_weight.
            match_scores: Mapping of (employee_id, project_id) -> match score in [0, 100].
            min_allocation_pct: Minimum meaningful percentage when assigned to a project.
        """
        solver = pywraplp.Solver.CreateSolver("SCIP")
        if solver is None:  # pragma: no cover - fallback check
            raise RuntimeError("OR-Tools SCIP solver is unavailable.")

        eligible_candidates = [c for c in candidates if c.availability_percentage >= min_allocation_pct]
        if not eligible_candidates or not projects:
            return AllocationPlan(
                status="EMPTY_INPUT",
                objective_value=0.0,
                solver="SCIP",
                advisory_only=True,
                allocations=[],
                employee_utilization={c.employee_id: 0 for c in candidates},
                unfilled_project_slots={p.project_id: p.required_headcount for p in projects},
            )

        assign_var: dict[tuple[str, str], Any] = {}
        pct_var: dict[tuple[str, str], Any] = {}

        for emp in eligible_candidates:
            for proj in projects:
                key = (emp.employee_id, proj.project_id)
                assign_var[key] = solver.BoolVar(f"x_{emp.employee_id}_{proj.project_id}")
                max_for_pair = min(emp.availability_percentage, 100)
                pct_var[key] = solver.IntVar(
                    0, max_for_pair, f"p_{emp.employee_id}_{proj.project_id}"
                )
                eff_min = min(min_allocation_pct, emp.availability_percentage)
                # Link binary assignment and allocation percentage
                solver.Add(pct_var[key] >= eff_min * assign_var[key])
                solver.Add(pct_var[key] <= emp.availability_percentage * assign_var[key])
                solver.Add(pct_var[key] <= proj.preferred_allocation_pct * assign_var[key])

        # Employee capacity constraint: sum of assigned allocations <= remaining availability
        for emp in eligible_candidates:
            solver.Add(
                sum(pct_var[(emp.employee_id, proj.project_id)] for proj in projects)
                <= emp.availability_percentage
            )

        # Project headcount constraint: do not exceed required headcount
        for proj in projects:
            solver.Add(
                sum(assign_var[(emp.employee_id, proj.project_id)] for emp in eligible_candidates)
                <= max(1, proj.required_headcount)
            )

        # Objective: maximize skill match weighted by allocation percentage & project priority
        objective = solver.Objective()
        for emp in eligible_candidates:
            for proj in projects:
                key = (emp.employee_id, proj.project_id)
                score = max(0.0, float(match_scores.get(key, 0.0)))
                objective.SetCoefficient(pct_var[key], score * proj.priority_weight / 100.0)
                objective.SetCoefficient(assign_var[key], score * proj.priority_weight * 0.2)
        objective.SetMaximization()

        status_code = solver.Solve()
        status_map = {
            pywraplp.Solver.OPTIMAL: "OPTIMAL",
            pywraplp.Solver.FEASIBLE: "FEASIBLE",
            pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
            pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
            pywraplp.Solver.ABNORMAL: "ABNORMAL",
            pywraplp.Solver.NOT_SOLVED: "NOT_SOLVED",
        }
        status_label = status_map.get(status_code, "UNKNOWN")

        allocations: list[dict[str, Any]] = []
        emp_usage: dict[str, int] = {c.employee_id: 0 for c in candidates}
        proj_filled: dict[str, int] = {p.project_id: 0 for p in projects}

        if status_code in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
            for proj in projects:
                for emp in eligible_candidates:
                    key = (emp.employee_id, proj.project_id)
                    if assign_var[key].solution_value() > 0.5:
                        alloc_pct = int(round(pct_var[key].solution_value()))
                        if alloc_pct <= 0:
                            continue
                        emp_usage[emp.employee_id] += alloc_pct
                        proj_filled[proj.project_id] += 1
                        allocations.append(
                            {
                                "employee_id": emp.employee_id,
                                "employee_name": emp.full_name,
                                "employee_code": emp.employee_code,
                                "project_id": proj.project_id,
                                "project_code": proj.project_code,
                                "project_name": proj.project_name,
                                "recommended_allocation_percentage": alloc_pct,
                                "match_score": round(float(match_scores.get(key, 0.0)), 2),
                                "remaining_capacity_after": emp.availability_percentage
                                - emp_usage[emp.employee_id],
                            }
                        )

        unfilled = {
            p.project_id: max(0, p.required_headcount - proj_filled[p.project_id])
            for p in projects
        }
        return AllocationPlan(
            status=status_label,
            objective_value=round(float(solver.Objective().Value()), 4),
            solver="OR-Tools SCIP",
            advisory_only=True,
            allocations=allocations,
            employee_utilization=emp_usage,
            unfilled_project_slots=unfilled,
        )
