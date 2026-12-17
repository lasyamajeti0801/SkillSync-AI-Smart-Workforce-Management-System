"""Evaluation metrics (precision, recall, F1-score) for resume skill extraction."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .nlp_skills import extract_skills_from_text
from .normalizer import normalize_skill_name


@dataclass(frozen=True)
class EvaluationSummary:
    """Micro-averaged precision, recall, and F1 metrics on a labeled benchmark set."""

    sample_count: int
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    f1_score: float


SYNTHETIC_RESUME_BENCHMARK: list[tuple[str, set[str]]] = [
    (
        "ML Engineer with 4 years in Python, PyTorch, Scikit-learn, Pandas, and Docker.",
        {"Python", "PyTorch", "Scikit-learn", "Pandas", "Docker"},
    ),
    (
        "Full Stack Developer experienced in React.js, ts, Django REST Framework, and postgres.",
        {"React", "TypeScript", "Django", "PostgreSQL"},
    ),
    (
        "Platform SRE managing k8s clusters, CI/CD GitHub Actions, Redis, and AWS.",
        {"Kubernetes", "Git", "Redis", "AWS"},
    ),
    (
        "Frontend Specialist building accessible JavaScript and Tailwind CSS applications.",
        {"JavaScript", "Tailwind CSS"},
    ),
]


def evaluate_skill_extraction(
    cases: Sequence[tuple[str, set[str]]] | None = None,
) -> EvaluationSummary:
    """Compute micro-averaged precision, recall, and F1 across labeled resume texts."""
    benchmark = list(cases or SYNTHETIC_RESUME_BENCHMARK)
    tp = fp = fn = 0

    for text, expected in benchmark:
        extracted = extract_skills_from_text(text)
        predicted = {normalize_skill_name(item.canonical_name) for item in extracted}
        expected_norm = {normalize_skill_name(name) for name in expected}

        tp += len(predicted & expected_norm)
        fp += len(predicted - expected_norm)
        fn += len(expected_norm - predicted)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

    return EvaluationSummary(
        sample_count=len(benchmark),
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1_score=round(f1, 4),
    )
