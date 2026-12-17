"""Semantic skill representation using Sentence Transformers or deterministic char/token TF-IDF vectors."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover - optional heavy model runtime
    SentenceTransformer = None

SEMANTIC_SYNONYMS: dict[str, str] = {
    "pytorch": "pytorch deep learning neural networks machine learning python",
    "tensorflow": "tensorflow deep learning neural networks machine learning python",
    "scikit-learn": "scikit learn machine learning regression classification python",
    "xgboost": "xgboost gradient boosting forecasting machine learning tabular",
    "spacy": "spacy nlp natural language processing text extraction python",
    "django": "django python backend rest api web framework",
    "react": "react typescript javascript frontend ui components",
    "typescript": "typescript javascript frontend react static typing",
    "postgresql": "postgresql sql relational database indexing",
    "kubernetes": "kubernetes k8s containers orchestration devops cloud",
    "docker": "docker containers devops packaging deployment",
    "shap": "shap explainable ai machine learning feature importance",
    "google or-tools": "or-tools constraint optimization linear programming scheduling",
}


class SkillEmbeddingEngine:
    """Produces L2-normalized semantic embeddings for skills and skill profiles."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", dim: int = 256):
        self.model_name = model_name
        self.dim = dim
        self._st_model = None
        if SentenceTransformer is not None:  # pragma: no cover
            try:
                self._st_model = SentenceTransformer(model_name)
            except Exception:
                self._st_model = None
        self._vectorizer = HashingVectorizer(
            n_features=dim,
            analyzer="char_wb",
            ngram_range=(2, 4),
            alternate_sign=False,
            norm="l2",
        )

    @property
    def backend_name(self) -> str:
        return "sentence_transformers" if self._st_model is not None else "char_ngram_hashing_l2"

    def _expand_skill_text(self, text: str) -> str:
        lower = text.strip().lower()
        expansions = [lower]
        for key, context in SEMANTIC_SYNONYMS.items():
            if key in lower:
                expansions.append(context)
        return " ".join(expansions)

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        """Encode a sequence of skill phrases into an (N, D) L2-normalized numpy float32 array."""
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)

        expanded = [self._expand_skill_text(t) for t in texts]
        if self._st_model is not None:  # pragma: no cover
            vecs = self._st_model.encode(expanded, normalize_embeddings=True)
            return np.asarray(vecs, dtype=np.float32)

        matrix = self._vectorizer.transform(expanded).toarray().astype(np.float32)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        return matrix / norms

    def cosine_similarity(self, text_a: str, text_b: str) -> float:
        """Compute bounded cosine similarity in [0.0, 1.0] between two skill descriptions."""
        if not text_a.strip() or not text_b.strip():
            return 0.0
        vecs = self.encode([text_a, text_b])
        sim = float(np.dot(vecs[0], vecs[1]))
        return max(0.0, min(1.0, round(sim, 4)))

    def skill_set_similarity(
        self, employee_skills: Sequence[str], required_skills: Sequence[str]
    ) -> float:
        """Compute best-match average semantic coverage of required skills by employee skills."""
        if not required_skills:
            return 1.0
        if not employee_skills:
            return 0.0

        emp_vecs = self.encode(list(employee_skills))
        req_vecs = self.encode(list(required_skills))
        sim_matrix = np.matmul(req_vecs, emp_vecs.T)
        best_per_req = np.max(sim_matrix, axis=1)
        score = float(np.mean(np.clip(best_per_req, 0.0, 1.0)))
        if math.isnan(score):
            return 0.0
        return round(score, 4)
