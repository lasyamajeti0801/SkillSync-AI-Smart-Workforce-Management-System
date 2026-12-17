"""Intelligent employee matching service combining semantic cosine similarity and constraints."""

from ai_engine.employee_matching.matcher import (
    EmployeeCandidate,
    EmployeeMatcher,
    MatchResult,
    RequiredSkillSpec,
)

__all__ = [
    "EmployeeCandidate",
    "EmployeeMatcher",
    "MatchResult",
    "RequiredSkillSpec",
]
