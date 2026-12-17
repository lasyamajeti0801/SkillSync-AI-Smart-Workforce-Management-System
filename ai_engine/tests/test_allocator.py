"""Unit tests for Google OR-Tools constrained resource allocation optimizer."""

from ai_engine.optimization.allocator import (
    AllocationCandidate,
    ProjectDemand,
    ResourceAllocationOptimizer,
)


def test_optimizer_respects_capacity_and_maximizes_match_score():
    optimizer = ResourceAllocationOptimizer()
    candidates = [
        AllocationCandidate(
            employee_id="e1",
            full_name="Alice",
            employee_code="EMP-001",
            availability_percentage=60,
        ),
        AllocationCandidate(
            employee_id="e2",
            full_name="Bob",
            employee_code="EMP-002",
            availability_percentage=100,
        ),
    ]
    projects = [
        ProjectDemand(
            project_id="p1",
            project_code="PRJ-1",
            project_name="ML Core",
            required_headcount=1,
            priority_weight=2.0,
            preferred_allocation_pct=50,
        ),
        ProjectDemand(
            project_id="p2",
            project_code="PRJ-2",
            project_name="API Service",
            required_headcount=1,
            priority_weight=1.0,
            preferred_allocation_pct=50,
        ),
    ]
    scores = {
        ("e1", "p1"): 95.0,
        ("e1", "p2"): 30.0,
        ("e2", "p1"): 50.0,
        ("e2", "p2"): 90.0,
    }

    plan = optimizer.optimize(candidates=candidates, projects=projects, match_scores=scores)
    assert plan.status == "OPTIMAL"
    assert plan.advisory_only is True
    assert plan.employee_utilization["e1"] <= 60
    assert plan.employee_utilization["e2"] <= 100
    pair_map = {(a["employee_id"], a["project_id"]) for a in plan.allocations}
    assert ("e1", "p1") in pair_map
    assert ("e2", "p2") in pair_map
