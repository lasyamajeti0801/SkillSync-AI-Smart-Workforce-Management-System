"""Unit tests for semantic cosine similarity employee matching."""

from ai_engine.employee_matching.matcher import (
    EmployeeCandidate,
    EmployeeMatcher,
    EmployeeSkillItem,
    RequiredSkillSpec,
)


def test_exact_and_available_candidate_outranks_unskilled_candidate():
    matcher = EmployeeMatcher()
    reqs = [
        RequiredSkillSpec(name="Python", minimum_proficiency=4, is_mandatory=True),
        RequiredSkillSpec(name="Django", minimum_proficiency=3, is_mandatory=True),
        RequiredSkillSpec(name="Docker", minimum_proficiency=3, is_mandatory=False),
    ]
    strong = EmployeeCandidate(
        employee_id="emp-1",
        full_name="Alice Strong",
        employee_code="EMP-001",
        department="Engineering",
        years_of_experience=5.0,
        availability_percentage=80,
        skills=[
            EmployeeSkillItem(name="Python", proficiency=5, verified=True),
            EmployeeSkillItem(name="Django", proficiency=4, verified=True),
            EmployeeSkillItem(name="Docker", proficiency=3, verified=False),
        ],
    )
    partial = EmployeeCandidate(
        employee_id="emp-2",
        full_name="Bob Partial",
        employee_code="EMP-002",
        department="Operations",
        years_of_experience=1.0,
        availability_percentage=20,
        skills=[EmployeeSkillItem(name="Excel", proficiency=4)],
    )

    ranked = matcher.rank_candidates([partial, strong], reqs, required_allocation_pct=50)
    assert ranked[0].employee_id == "emp-1"
    assert ranked[0].overall_score > ranked[1].overall_score
    assert ranked[0].missing_mandatory_skills == []
    assert "human manager approval" in ranked[0].explanation.lower()
    assert len(ranked[1].missing_mandatory_skills) >= 1


def test_semantic_similarity_recognizes_related_skills():
    matcher = EmployeeMatcher()
    reqs = [RequiredSkillSpec(name="PyTorch", minimum_proficiency=3, is_mandatory=True)]
    candidate = EmployeeCandidate(
        employee_id="emp-3",
        full_name="Cara ML",
        years_of_experience=3.0,
        availability_percentage=100,
        skills=[EmployeeSkillItem(name="TensorFlow deep learning python", proficiency=4)],
    )
    result = matcher.match_candidate(candidate, reqs)
    assert result.cosine_similarity >= 0.45
    assert result.overall_score > 60.0
