"""Explainable employee-to-project matching using cosine similarity and availability."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from ai_engine.skill_analysis.embeddings import SkillEmbeddingEngine


@dataclass(slots=True)
class EmployeeSkillItem:
    name: str
    proficiency: int = 3
    verified: bool = False


@dataclass(slots=True)
class EmployeeCandidate:
    employee_id: str
    full_name: str
    employee_code: str = ""
    department: str = ""
    years_of_experience: float = 0.0
    availability_percentage: int = 100
    skills: list[EmployeeSkillItem] = field(default_factory=list)


@dataclass(slots=True)
class RequiredSkillSpec:
    name: str
    minimum_proficiency: int = 3
    is_mandatory: bool = True


@dataclass(slots=True)
class MatchResult:
    employee_id: str
    full_name: str
    employee_code: str
    department: str
    overall_score: float
    cosine_similarity: float
    proficiency_score: float
    availability_score: float
    experience_score: float
    availability_percentage: int
    matched_skills: list[dict[str, Any]]
    missing_mandatory_skills: list[str]
    explanation: str
    embedding_backend: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EmployeeMatcher:
    """Ranks candidate employees for a project with transparent multi-factor scoring."""

    ADVISORY_DISCLAIMER = (
        "Advisory ranking only: human manager approval is required before allocation."
    )

    def __init__(
        self,
        embedding_engine: SkillEmbeddingEngine | None = None,
        weights: dict[str, float] | None = None,
    ):
        self.engine = embedding_engine or SkillEmbeddingEngine()
        default_weights = {
            "cosine_similarity": 0.45,
            "proficiency": 0.25,
            "availability": 0.20,
            "experience": 0.10,
        }
        self.weights = weights or default_weights

    def match_candidate(
        self,
        candidate: EmployeeCandidate,
        requirements: Sequence[RequiredSkillSpec],
        min_experience_years: float = 0.0,
        required_allocation_pct: int = 50,
    ) -> MatchResult:
        """Compute bounded explainable match score for a single employee."""
        avail_ratio = max(0.0, min(1.0, candidate.availability_percentage / max(required_allocation_pct, 1)))
        if candidate.availability_percentage <= 0:
            avail_ratio = 0.0

        exp_target = max(min_experience_years, 2.0)
        exp_ratio = max(0.0, min(1.0, candidate.years_of_experience / exp_target))

        if not requirements:
            emp_skill_names = [s.name for s in candidate.skills]
            cos_sim = 1.0 if emp_skill_names else 0.5
            prof_ratio = (
                sum(s.proficiency for s in candidate.skills) / (5.0 * len(candidate.skills))
                if candidate.skills
                else 0.5
            )
            overall = self._weighted_score(cos_sim, prof_ratio, avail_ratio, exp_ratio)
            return MatchResult(
                employee_id=candidate.employee_id,
                full_name=candidate.full_name,
                employee_code=candidate.employee_code,
                department=candidate.department,
                overall_score=overall,
                cosine_similarity=round(cos_sim, 4),
                proficiency_score=round(prof_ratio, 4),
                availability_score=round(avail_ratio, 4),
                experience_score=round(exp_ratio, 4),
                availability_percentage=candidate.availability_percentage,
                matched_skills=[],
                missing_mandatory_skills=[],
                explanation=(
                    f"No explicit skill prerequisites configured; scored primarily on availability "
                    f"({candidate.availability_percentage}%) and experience ({candidate.years_of_experience} yrs). "
                    f"{self.ADVISORY_DISCLAIMER}"
                ),
                embedding_backend=self.engine.backend_name,
            )

        req_names = [req.name for req in requirements]
        emp_names = [skill.name for skill in candidate.skills]

        if not emp_names:
            missing_mandatory = [r.name for r in requirements if r.is_mandatory]
            overall = self._weighted_score(0.0, 0.0, avail_ratio, exp_ratio)
            return MatchResult(
                employee_id=candidate.employee_id,
                full_name=candidate.full_name,
                employee_code=candidate.employee_code,
                department=candidate.department,
                overall_score=overall,
                cosine_similarity=0.0,
                proficiency_score=0.0,
                availability_score=round(avail_ratio, 4),
                experience_score=round(exp_ratio, 4),
                availability_percentage=candidate.availability_percentage,
                matched_skills=[],
                missing_mandatory_skills=missing_mandatory,
                explanation=(
                    f"Employee has no recorded skills matching {len(requirements)} project requirements. "
                    f"{self.ADVISORY_DISCLAIMER}"
                ),
                embedding_backend=self.engine.backend_name,
            )

        req_vecs = self.engine.encode(req_names)
        emp_vecs = self.engine.encode(emp_names)
        sim_matrix = np.matmul(req_vecs, emp_vecs.T)

        matched_details: list[dict[str, Any]] = []
        missing_mandatory: list[str] = []
        sim_scores: list[float] = []
        prof_scores: list[float] = []

        for idx, req in enumerate(requirements):
            row = sim_matrix[idx]
            best_col = int(np.argmax(row))
            best_sim = float(max(0.0, min(1.0, row[best_col])))
            matched_skill = candidate.skills[best_col]

            exact_match = req.name.strip().lower() == matched_skill.name.strip().lower()
            effective_sim = 1.0 if exact_match else best_sim
            sim_scores.append(effective_sim)

            semantic_hit = effective_sim >= 0.45
            prof_ratio_item = (
                min(1.0, matched_skill.proficiency / max(req.minimum_proficiency, 1))
                if semantic_hit
                else 0.0
            )
            prof_scores.append(prof_ratio_item * effective_sim)

            met = semantic_hit and matched_skill.proficiency >= req.minimum_proficiency
            if req.is_mandatory and not semantic_hit:
                missing_mandatory.append(req.name)

            matched_details.append(
                {
                    "required_skill": req.name,
                    "matched_employee_skill": matched_skill.name if semantic_hit else None,
                    "cosine_similarity": round(effective_sim, 4),
                    "employee_proficiency": matched_skill.proficiency if semantic_hit else 0,
                    "minimum_proficiency": req.minimum_proficiency,
                    "is_mandatory": req.is_mandatory,
                    "met": met,
                }
            )

        cos_avg = float(sum(sim_scores) / len(sim_scores))
        prof_avg = float(sum(prof_scores) / len(prof_scores))

        # Apply mild penalty if mandatory skills are semantically uncovered
        mandatory_penalty = 0.0
        if missing_mandatory:
            mandatory_count = max(1, sum(1 for r in requirements if r.is_mandatory))
            mandatory_penalty = 12.0 * (len(missing_mandatory) / mandatory_count)

        raw_overall = self._weighted_score(cos_avg, prof_avg, avail_ratio, exp_ratio)
        overall = round(max(0.0, min(100.0, raw_overall - mandatory_penalty)), 2)

        met_count = sum(1 for item in matched_details if item["met"])
        explanation = (
            f"Matched {met_count}/{len(requirements)} requirements meeting proficiency thresholds "
            f"(cosine={cos_avg:.2f}, availability={candidate.availability_percentage}%). "
        )
        if missing_mandatory:
            explanation += f"Missing mandatory coverage: {', '.join(missing_mandatory)}. "
        explanation += self.ADVISORY_DISCLAIMER

        return MatchResult(
            employee_id=candidate.employee_id,
            full_name=candidate.full_name,
            employee_code=candidate.employee_code,
            department=candidate.department,
            overall_score=overall,
            cosine_similarity=round(cos_avg, 4),
            proficiency_score=round(prof_avg, 4),
            availability_score=round(avail_ratio, 4),
            experience_score=round(exp_ratio, 4),
            availability_percentage=candidate.availability_percentage,
            matched_skills=matched_details,
            missing_mandatory_skills=missing_mandatory,
            explanation=explanation,
            embedding_backend=self.engine.backend_name,
        )

    def rank_candidates(
        self,
        candidates: Sequence[EmployeeCandidate],
        requirements: Sequence[RequiredSkillSpec],
        min_experience_years: float = 0.0,
        required_allocation_pct: int = 50,
        limit: int | None = None,
    ) -> list[MatchResult]:
        """Rank all candidate employees descending by overall match score."""
        results = [
            self.match_candidate(
                candidate=c,
                requirements=requirements,
                min_experience_years=min_experience_years,
                required_allocation_pct=required_allocation_pct,
            )
            for c in candidates
        ]
        results.sort(key=lambda r: (r.overall_score, r.cosine_similarity), reverse=True)
        return results[:limit] if limit is not None else results

    def _weighted_score(
        self, cos_sim: float, proficiency: float, availability: float, experience: float
    ) -> float:
        total = (
            self.weights["cosine_similarity"] * cos_sim
            + self.weights["proficiency"] * proficiency
            + self.weights["availability"] * availability
            + self.weights["experience"] * experience
        )
        return round(max(0.0, min(100.0, total * 100.0)), 2)
