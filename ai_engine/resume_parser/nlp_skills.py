"""NLP skill extraction engine using spaCy PhraseMatcher when available and boundary-aware matching."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

try:
    import spacy
    from spacy.matcher import PhraseMatcher
except ImportError:  # pragma: no cover - optional runtime dependency on Python 3.13
    spacy = None
    PhraseMatcher = None

DEFAULT_SKILL_CATALOG: dict[str, tuple[str, list[str]]] = {
    "Python": ("technical", ["python", "py"]),
    "Django": ("technical", ["django", "django rest framework", "drf"]),
    "React": ("technical", ["react", "react.js", "reactjs"]),
    "TypeScript": ("technical", ["typescript", "ts"]),
    "JavaScript": ("technical", ["javascript", "js", "ecmascript"]),
    "Java": ("technical", ["java"]),
    "C++": ("technical", ["c++", "cpp"]),
    "PostgreSQL": ("technical", ["postgresql", "postgres", "psql"]),
    "Redis": ("technical", ["redis"]),
    "Docker": ("technical", ["docker", "dockerfile"]),
    "Kubernetes": ("technical", ["kubernetes", "k8s"]),
    "PyTorch": ("technical", ["pytorch", "torch"]),
    "Scikit-learn": ("technical", ["scikit-learn", "sklearn"]),
    "XGBoost": ("technical", ["xgboost"]),
    "SHAP": ("technical", ["shap"]),
    "Google OR-Tools": ("technical", ["or-tools", "ortools", "google or-tools"]),
    "spaCy": ("technical", ["spacy"]),
    "Pandas": ("technical", ["pandas"]),
    "NumPy": ("technical", ["numpy"]),
    "SQL": ("technical", ["sql"]),
    "Git": ("technical", ["git", "github actions"]),
    "AWS": ("technical", ["aws", "amazon web services"]),
    "Tailwind CSS": ("technical", ["tailwind", "tailwind css"]),
    "Technical Leadership": ("soft", ["technical leadership", "team lead", "mentoring"]),
    "Agile Delivery": ("soft", ["agile", "scrum"]),
    "Communication": ("soft", ["communication", "stakeholder management"]),
}


@dataclass(frozen=True)
class ExtractedSkill:
    """Skill mention extracted from resume text."""

    canonical_name: str
    matched_text: str
    skill_type: str
    confidence: float
    extractor_backend: str


def _build_boundary_pattern(term: str) -> re.Pattern[str]:
    escaped = re.escape(term.strip().lower())
    return re.compile(rf"(?<![a-z0-9_+#]){escaped}(?![a-z0-9_+#]|\.[a-z0-9_])", re.IGNORECASE)


def extract_skills_from_text(
    text: str,
    custom_skills: Iterable[tuple[str, str, list[str]]] | None = None,
) -> list[ExtractedSkill]:
    """Extract technical and soft skills from resume text using spaCy or regex-NLP fallback."""
    if not text or not text.strip():
        return []

    catalog: dict[str, tuple[str, list[str]]] = dict(DEFAULT_SKILL_CATALOG)
    if custom_skills:
        for name, s_type, aliases in custom_skills:
            merged = list({name.lower(), *(a.lower() for a in aliases)})
            catalog[name] = (s_type, merged)

    found: dict[str, ExtractedSkill] = {}

    if spacy is not None and PhraseMatcher is not None:  # pragma: no cover
        nlp = spacy.blank("en")
        matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        term_to_meta: dict[str, tuple[str, str]] = {}
        for canonical, (s_type, terms) in catalog.items():
            patterns = [nlp.make_doc(t) for t in terms if t.strip()]
            matcher.add(canonical, patterns)
            for t in terms:
                term_to_meta[t.lower()] = (canonical, s_type)

        doc = nlp(text)
        for match_id, start, end in matcher(doc):
            canonical = nlp.vocab.strings[match_id]
            span_text = doc[start:end].text
            s_type = catalog[canonical][0]
            if canonical not in found:
                found[canonical] = ExtractedSkill(
                    canonical_name=canonical,
                    matched_text=span_text,
                    skill_type=s_type,
                    confidence=0.92,
                    extractor_backend="spacy_phrase_matcher",
                )
        return sorted(found.values(), key=lambda x: (-x.confidence, x.canonical_name))

    # Boundary-aware n-gram/regex matcher fallback (deterministic offline baseline)
    for canonical, (s_type, terms) in catalog.items():
        for term in terms:
            if not term.strip():
                continue
            pattern = _build_boundary_pattern(term)
            match = pattern.search(text)
            if match:
                confidence = 0.90 if match.group(0).lower() == canonical.lower() else 0.85
                existing = found.get(canonical)
                if not existing or confidence > existing.confidence:
                    found[canonical] = ExtractedSkill(
                        canonical_name=canonical,
                        matched_text=match.group(0),
                        skill_type=s_type,
                        confidence=confidence,
                        extractor_backend="regex_boundary_nlp_baseline",
                    )

    return sorted(found.values(), key=lambda x: (-x.confidence, x.canonical_name))
