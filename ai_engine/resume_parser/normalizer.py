"""Skill normalization and unified end-to-end resume parsing pipeline."""

from __future__ import annotations

import difflib
from collections.abc import Iterable
from typing import Any

from .docx_extractor import extract_resume_text
from .nlp_skills import DEFAULT_SKILL_CATALOG, extract_skills_from_text
from .profile_extractor import extract_qualifications_and_experience

ALIAS_TO_CANONICAL: dict[str, str] = {}
for _canonical, (_, _aliases) in DEFAULT_SKILL_CATALOG.items():
    ALIAS_TO_CANONICAL[_canonical.lower()] = _canonical
    for _alias in _aliases:
        ALIAS_TO_CANONICAL[_alias.lower()] = _canonical


def normalize_skill_name(
    raw_name: str,
    tenant_aliases: dict[str, str] | None = None,
    fuzzy_cutoff: float = 0.86,
) -> str:
    """Normalize a raw extracted skill string into a canonical skill label."""
    cleaned = " ".join(raw_name.strip().split())
    if not cleaned:
        return ""

    lower = cleaned.lower()
    lookup = dict(ALIAS_TO_CANONICAL)
    if tenant_aliases:
        for k, v in tenant_aliases.items():
            lookup[k.strip().lower()] = v

    if lower in lookup:
        return lookup[lower]

    matches = difflib.get_close_matches(lower, list(lookup.keys()), n=1, cutoff=fuzzy_cutoff)
    if matches:
        return lookup[matches[0]]

    return cleaned


def parse_resume_pipeline(
    filename: str,
    raw_bytes: bytes,
    custom_skills: Iterable[tuple[str, str, list[str]]] | None = None,
) -> dict[str, Any]:
    """Run text extraction, NLP skill extraction, normalization, and profile extraction."""
    raw_text = extract_resume_text(filename, raw_bytes)
    custom_list = list(custom_skills or [])
    tenant_aliases: dict[str, str] = {}
    for canonical, _, aliases in custom_list:
        tenant_aliases[canonical.lower()] = canonical
        for a in aliases:
            tenant_aliases[a.lower()] = canonical

    extracted_skills = extract_skills_from_text(raw_text, custom_skills=custom_list)
    normalized_skills = [
        {
            "name": normalize_skill_name(item.canonical_name, tenant_aliases=tenant_aliases),
            "matched_text": item.matched_text,
            "skill_type": item.skill_type,
            "confidence": item.confidence,
            "extractor_backend": item.extractor_backend,
        }
        for item in extracted_skills
    ]
    profile_data = extract_qualifications_and_experience(raw_text)

    return {
        "extracted_text_length": len(raw_text),
        "skills": normalized_skills,
        "qualifications": profile_data.qualifications,
        "highest_qualification": profile_data.highest_qualification,
        "estimated_years_experience": profile_data.estimated_years_experience,
        "experience_entries": profile_data.experience_entries,
    }
