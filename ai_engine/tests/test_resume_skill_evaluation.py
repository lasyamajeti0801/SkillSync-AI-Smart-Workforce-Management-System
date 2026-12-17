"""Quantitative evaluation tests for resume NLP skill extraction and skill gap ranking."""

from ai_engine.resume_parser.evaluator import evaluate_skill_extraction
from ai_engine.skill_analysis.gap_analyzer import analyze_employee_skill_gap


def test_resume_skill_extraction_precision_recall_f1():
    summary = evaluate_skill_extraction()
    assert summary.sample_count == 4
    assert summary.precision >= 0.90
    assert summary.recall >= 0.90
    assert summary.f1_score >= 0.90


def test_skill_gap_monotonic_with_skill_acquisition():
    req = {"Python": 4, "Kubernetes": 4, "PostgreSQL": 3}
    novice_gap = analyze_employee_skill_gap({"Python": 2}, req)
    mid_gap = analyze_employee_skill_gap({"Python": 4, "PostgreSQL": 3}, req)
    ready_gap = analyze_employee_skill_gap({"Python": 4, "Kubernetes": 4, "PostgreSQL": 3}, req)

    assert novice_gap["gap_score"] > mid_gap["gap_score"] > ready_gap["gap_score"]
    assert ready_gap["gap_score"] == 0.0
