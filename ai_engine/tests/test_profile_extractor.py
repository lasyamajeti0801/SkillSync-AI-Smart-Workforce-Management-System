"""Tests for educational qualification and work experience extraction."""

from ai_engine.resume_parser.profile_extractor import extract_qualifications_and_experience


def test_extracts_degrees_experience_years_and_roles():
    resume = (
        "M.Sc. Computer Science, Stanford University\n"
        "B.Tech Information Technology\n"
        "Experience (6.5 years of experience)\n"
        "Senior ML Engineer at Horizon AI (2022 - Present)\n"
        "Data Scientist @ CloudWave Labs | 2019 - 2022\n"
    )
    res = extract_qualifications_and_experience(resume, reference_year=2026)
    assert "Master's Degree" in res.highest_qualification
    assert len(res.qualifications) == 2
    assert res.estimated_years_experience == 6.5
    assert len(res.experience_entries) == 2
    assert res.experience_entries[0]["role_title"] == "Senior ML Engineer"


def test_estimates_experience_from_date_ranges_when_explicit_missing():
    resume = "Backend Engineer at Alpha Corp (2020 - 2024)\nB.S. Software Engineering"
    res = extract_qualifications_and_experience(resume, reference_year=2026)
    assert res.estimated_years_experience == 4.0
    assert "Bachelor's Degree" in res.highest_qualification
