"""Tests for semantic skill embeddings and cosine similarity coverage."""

import numpy as np

from ai_engine.skill_analysis.embeddings import SkillEmbeddingEngine


def test_embedding_l2_normalization_and_semantic_ordering():
    engine = SkillEmbeddingEngine()
    vecs = engine.encode(["PyTorch", "TensorFlow", "Payroll Accounting"])
    assert vecs.shape[0] == 3
    norms = np.linalg.norm(vecs, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)

    assert engine.cosine_similarity("PyTorch", "PyTorch") == 1.0
    ml_sim = engine.cosine_similarity("PyTorch", "TensorFlow")
    unrelated_sim = engine.cosine_similarity("PyTorch", "Payroll Accounting")
    assert ml_sim > unrelated_sim


def test_skill_set_coverage_similarity():
    engine = SkillEmbeddingEngine()
    high_match = engine.skill_set_similarity(
        ["Python", "Django", "PostgreSQL", "Docker"],
        ["Python", "Django", "PostgreSQL"],
    )
    low_match = engine.skill_set_similarity(
        ["Graphic Design", "Figma"],
        ["Kubernetes", "Terraform", "PostgreSQL"],
    )
    assert high_match == 1.0
    assert high_match > low_match
