"""Standardized 5-tier skill proficiency rubric and summary helpers."""

from __future__ import annotations

from typing import Any

PROFICIENCY_RUBRIC: list[dict[str, Any]] = [
    {
        "level": 1,
        "label": "Novice",
        "description": "Foundational awareness; requires supervision on standard tasks.",
        "min_assessment_score": 0,
    },
    {
        "level": 2,
        "label": "Developing",
        "description": "Applies core concepts independently on routine assignments.",
        "min_assessment_score": 55,
    },
    {
        "level": 3,
        "label": "Competent",
        "description": "Delivers production work reliably and resolves common edge cases.",
        "min_assessment_score": 70,
    },
    {
        "level": 4,
        "label": "Proficient",
        "description": "Designs complex solutions, reviews peers, and optimizes performance.",
        "min_assessment_score": 82,
    },
    {
        "level": 5,
        "label": "Expert",
        "description": "Recognized architectural authority mentoring teams across the org.",
        "min_assessment_score": 92,
    },
]

LEVEL_TO_LABEL = {item["level"]: item["label"] for item in PROFICIENCY_RUBRIC}


def get_proficiency_label(level: int) -> str:
    """Return human-readable label for a 1..5 proficiency level."""
    return LEVEL_TO_LABEL.get(level, "Unknown")


def level_from_assessment_score(score_percentage: float) -> int:
    """Map an assessment percentage score (0..100) to an earned proficiency level."""
    earned = 1
    for tier in PROFICIENCY_RUBRIC:
        if score_percentage >= tier["min_assessment_score"]:
            earned = tier["level"]
    return earned
