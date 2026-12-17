"""Extract educational qualifications, years of experience, and role history from resume text."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

DEGREE_RANK_PATTERNS: list[tuple[int, str, re.Pattern[str]]] = [
    (4, "Ph.D.", re.compile(r"\b(?:ph\.?d\.?|doctorate|doctor of philosophy)\b", re.IGNORECASE)),
    (
        3,
        "Master's Degree",
        re.compile(
            r"\b(?:m\.?sc\.?|m\.?tech\.?|m\.?s\.?|mba|master(?:'s)?(?:\s+of\s+[a-z\s]+)?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        2,
        "Bachelor's Degree",
        re.compile(
            r"\b(?:b\.?tech\.?|b\.?sc\.?|b\.?e\.?|b\.?s\.?|bachelor(?:'s)?(?:\s+of\s+[a-z\s]+)?)\b",
            re.IGNORECASE,
        ),
    ),
    (
        1,
        "Associate / Diploma",
        re.compile(r"\b(?:associate(?:'s)?\s+degree|diploma)\b", re.IGNORECASE),
    ),
]

YEARS_EXPERIENCE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)(?:\s+of)?\s+(?:experience|exp)",
    re.IGNORECASE,
)

DATE_RANGE_RE = re.compile(
    r"\b((?:19|20)\d{2})\s*(?:-|–|to)\s*((?:19|20)\d{2}|present|current)\b",
    re.IGNORECASE,
)

ROLE_AT_COMPANY_RE = re.compile(
    r"^(?P<role>[A-Za-z0-9/&\-\s]{3,60})\s+(?:at|@|\|)\s+(?P<company>[A-Za-z0-9.,&\-\s]{2,60})",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class QualificationExperienceResult:
    """Structured education and work experience signals extracted from resume text."""

    qualifications: list[str]
    highest_qualification: str
    estimated_years_experience: float
    experience_entries: list[dict[str, str]]


def extract_qualifications_and_experience(
    text: str, reference_year: int | None = None
) -> QualificationExperienceResult:
    """Parse degree mentions, total years of experience, and job history lines."""
    if not text or not text.strip():
        return QualificationExperienceResult(
            qualifications=[],
            highest_qualification="",
            estimated_years_experience=0.0,
            experience_entries=[],
        )

    current_year = reference_year or datetime.now().year
    matched_degrees: list[tuple[int, str]] = []
    for rank, label, pattern in DEGREE_RANK_PATTERNS:
        m = pattern.search(text)
        if m:
            matched_degrees.append((rank, f"{label} ({m.group(0).strip()})"))

    matched_degrees.sort(key=lambda item: -item[0])
    qualifications = [item[1] for item in matched_degrees]
    highest = qualifications[0] if qualifications else ""

    explicit_years = [float(m.group(1)) for m in YEARS_EXPERIENCE_RE.finditer(text)]
    span_years = 0.0
    for m in DATE_RANGE_RE.finditer(text):
        start_y = int(m.group(1))
        end_raw = m.group(2).lower()
        end_y = current_year if end_raw in ("present", "current") else int(end_raw)
        if 1980 <= start_y <= end_y <= current_year + 1:
            span_years += max(0, end_y - start_y)

    estimated_years = max(explicit_years) if explicit_years else round(min(span_years, 45.0), 1)

    experience_entries: list[dict[str, str]] = []
    for line in text.splitlines():
        clean = line.strip()
        role_match = ROLE_AT_COMPANY_RE.match(clean)
        if role_match:
            date_match = DATE_RANGE_RE.search(clean)
            experience_entries.append(
                {
                    "role_title": role_match.group("role").strip(),
                    "company_name": role_match.group("company").strip(),
                    "period": date_match.group(0) if date_match else "",
                }
            )

    return QualificationExperienceResult(
        qualifications=qualifications,
        highest_qualification=highest,
        estimated_years_experience=float(estimated_years),
        experience_entries=experience_entries,
    )
