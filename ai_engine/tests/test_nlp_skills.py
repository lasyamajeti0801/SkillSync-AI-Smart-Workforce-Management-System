"""Tests for NLP skill extraction, alias matching, and token boundary safety."""

from ai_engine.resume_parser.nlp_skills import extract_skills_from_text


def test_nlp_skill_extraction_boundaries_and_aliases():
    resume_text = (
        "Senior Engineer skilled in Python, DRF, TypeScript, React.js, k8s, C++, and PostgreSQL. "
        "Experienced in mentoring and Agile Scrum teams. Also built JavaScript dashboards."
    )
    extracted = extract_skills_from_text(resume_text)
    names = {item.canonical_name for item in extracted}

    assert {
        "Python",
        "Django",
        "TypeScript",
        "React",
        "Kubernetes",
        "C++",
        "PostgreSQL",
        "JavaScript",
    }.issubset(names)
    # JavaScript must NOT falsely trigger standalone "Java"
    assert "Java" not in names
    assert "Agile Delivery" in names


def test_nlp_skill_extraction_supports_custom_tenant_skills():
    text = "Worked extensively with FastAPI and Snowflake pipelines."
    extracted = extract_skills_from_text(
        text,
        custom_skills=[
            ("FastAPI", "technical", ["fastapi"]),
            ("Snowflake", "technical", ["snowflake"]),
        ],
    )
    names = {item.canonical_name for item in extracted}
    assert {"FastAPI", "Snowflake"}.issubset(names)
