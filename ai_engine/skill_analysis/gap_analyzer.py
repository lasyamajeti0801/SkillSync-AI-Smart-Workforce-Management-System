"""AI skill gap calculator comparing current vs required competencies with improvement strategies."""

from __future__ import annotations

from collections import Counter
from typing import Any

from .embeddings import SkillEmbeddingEngine


def analyze_employee_skill_gap(
    employee_skills: dict[str, int],
    required_skills: dict[str, int],
    embedding_engine: SkillEmbeddingEngine | None = None,
) -> dict[str, Any]:
    """Calculate gap score (0.0 = no gap, 1.0 = complete gap), missing skills, and strategies."""
    if not required_skills:
        return {
            "gap_score": 0.0,
            "readiness_score": 1.0,
            "semantic_coverage": 1.0,
            "missing_skills": [],
            "partial_gaps": [],
            "matched_skills": [],
            "recommendations": ["All target requirements are satisfied."],
        }

    normalized_emp = {k.strip().lower(): (k, v) for k, v in employee_skills.items()}
    missing: list[dict[str, Any]] = []
    partial: list[dict[str, Any]] = []
    matched: list[dict[str, Any]] = []

    total_required_levels = 0
    total_deficit = 0

    for req_name, req_level in required_skills.items():
        req_level_clamped = max(1, min(5, int(req_level)))
        total_required_levels += req_level_clamped
        emp_entry = normalized_emp.get(req_name.strip().lower())

        if emp_entry is None:
            total_deficit += req_level_clamped
            missing.append(
                {
                    "skill": req_name,
                    "current_level": 0,
                    "required_level": req_level_clamped,
                    "deficit": req_level_clamped,
                }
            )
        else:
            _, cur_level = emp_entry
            if cur_level < req_level_clamped:
                deficit = req_level_clamped - cur_level
                total_deficit += deficit
                partial.append(
                    {
                        "skill": req_name,
                        "current_level": cur_level,
                        "required_level": req_level_clamped,
                        "deficit": deficit,
                    }
                )
            else:
                matched.append(
                    {
                        "skill": req_name,
                        "current_level": cur_level,
                        "required_level": req_level_clamped,
                    }
                )

    gap_score = round(total_deficit / max(1, total_required_levels), 4)
    readiness_score = round(1.0 - gap_score, 4)

    engine = embedding_engine or SkillEmbeddingEngine()
    semantic_cov = engine.skill_set_similarity(
        list(employee_skills.keys()), list(required_skills.keys())
    )

    strategies: list[str] = []
    if missing:
        top_missing = ", ".join(
            item["skill"] for item in sorted(missing, key=lambda x: -x["deficit"])[:3]
        )
        strategies.append(
            f"Prioritize foundational training and guided onboarding in: {top_missing}."
        )
    if partial:
        top_partial = ", ".join(
            item["skill"] for item in sorted(partial, key=lambda x: -x["deficit"])[:3]
        )
        strategies.append(
            f"Assign targeted upskilling assessments and mentorship for: {top_partial}."
        )
    if not strategies:
        strategies.append("Employee meets or exceeds all target competency benchmarks.")

    return {
        "gap_score": gap_score,
        "readiness_score": readiness_score,
        "semantic_coverage": semantic_cov,
        "missing_skills": missing,
        "partial_gaps": partial,
        "matched_skills": matched,
        "recommendations": strategies,
    }


def aggregate_department_skill_gaps(
    department_employees: list[dict[str, Any]],
    benchmark_skills: dict[str, int],
) -> dict[str, Any]:
    """Aggregate skill gap scores and top competency deficits across a department."""
    if not department_employees:
        return {
            "employee_count": 0,
            "average_gap_score": 0.0,
            "average_readiness_score": 1.0,
            "top_missing_competencies": [],
            "employee_gaps": [],
        }

    engine = SkillEmbeddingEngine()
    missing_counter: Counter[str] = Counter()
    employee_gaps: list[dict[str, Any]] = []
    gap_sum = 0.0

    for emp in department_employees:
        analysis = analyze_employee_skill_gap(
            emp.get("skills", {}), benchmark_skills, embedding_engine=engine
        )
        gap_sum += analysis["gap_score"]
        for m in analysis["missing_skills"]:
            missing_counter[m["skill"]] += 1
        for p in analysis["partial_gaps"]:
            missing_counter[p["skill"]] += 1
        employee_gaps.append(
            {
                "employee_id": emp["employee_id"],
                "employee_name": emp["employee_name"],
                "gap_score": analysis["gap_score"],
                "readiness_score": analysis["readiness_score"],
                "missing_count": len(analysis["missing_skills"]),
            }
        )

    avg_gap = round(gap_sum / len(department_employees), 4)
    return {
        "employee_count": len(department_employees),
        "average_gap_score": avg_gap,
        "average_readiness_score": round(1.0 - avg_gap, 4),
        "top_missing_competencies": [
            {"skill": skill, "affected_employees": count}
            for skill, count in missing_counter.most_common(10)
        ],
        "employee_gaps": sorted(employee_gaps, key=lambda x: -x["gap_score"]),
    }
