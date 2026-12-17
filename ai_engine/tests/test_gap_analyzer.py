"""Tests for employee and department AI skill gap calculation."""

from ai_engine.skill_analysis.gap_analyzer import (
    aggregate_department_skill_gaps,
    analyze_employee_skill_gap,
)


def test_analyze_employee_skill_gap_scores_missing_and_partial():
    result = analyze_employee_skill_gap(
        employee_skills={"Python": 4, "Docker": 2},
        required_skills={"Python": 4, "Docker": 4, "Kubernetes": 4},
    )
    # Total req = 12, deficit = 0 + 2 + 4 = 6 -> gap = 0.5
    assert result["gap_score"] == 0.5
    assert result["readiness_score"] == 0.5
    assert [m["skill"] for m in result["missing_skills"]] == ["Kubernetes"]
    assert [p["skill"] for p in result["partial_gaps"]] == ["Docker"]
    assert len(result["recommendations"]) >= 1


def test_aggregate_department_skill_gaps():
    dept_report = aggregate_department_skill_gaps(
        department_employees=[
            {"employee_id": "1", "employee_name": "A", "skills": {"Python": 5}},
            {"employee_id": "2", "employee_name": "B", "skills": {"Python": 2}},
        ],
        benchmark_skills={"Python": 4, "Kubernetes": 3},
    )
    assert dept_report["employee_count"] == 2
    assert dept_report["average_gap_score"] > 0
    assert dept_report["top_missing_competencies"][0]["skill"] == "Kubernetes"
