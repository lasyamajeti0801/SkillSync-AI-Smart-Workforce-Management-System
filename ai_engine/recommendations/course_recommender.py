"""Content-based filtering course recommender combining semantic skill similarity and gap priority."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from ai_engine.skill_analysis.embeddings import SkillEmbeddingEngine


@dataclass(slots=True)
class CourseProfile:
    course_id: str
    code: str
    title: str
    description: str = ""
    category: str = "Technical"
    level: str = "intermediate"
    duration_hours: float = 4.0
    target_skills: list[str] = field(default_factory=list)
    target_proficiency: int = 3


@dataclass(slots=True)
class GapPriorityItem:
    skill_name: str
    current_proficiency: int = 0
    target_proficiency: int = 4
    demand_weight: float = 1.0

    @property
    def gap_magnitude(self) -> float:
        return max(0, self.target_proficiency - self.current_proficiency) * max(
            0.5, self.demand_weight
        )


@dataclass(slots=True)
class CourseRecommendationItem:
    course_id: str
    code: str
    title: str
    category: str
    level: str
    duration_hours: float
    relevance_score: float
    priority_label: str
    addressed_gaps: list[str]
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ContentBasedCourseRecommender:
    """Recommends courses matching employee skill gaps via content-based semantic similarity."""

    def __init__(self, embedding_engine: SkillEmbeddingEngine | None = None):
        self.engine = embedding_engine or SkillEmbeddingEngine()

    def recommend(
        self,
        gaps: Sequence[GapPriorityItem],
        courses: Sequence[CourseProfile],
        excluded_course_ids: set[str] | None = None,
        limit: int = 8,
    ) -> list[CourseRecommendationItem]:
        """Rank candidate courses descending by gap coverage and semantic content fit."""
        excluded = excluded_course_ids or set()
        candidates = [c for c in courses if c.course_id not in excluded]
        if not candidates:
            return []

        active_gaps = [g for g in gaps if g.target_proficiency > g.current_proficiency]
        if not active_gaps:
            # No acute skill gaps -> suggest concise upskilling courses transparently
            fallback = [
                CourseRecommendationItem(
                    course_id=c.course_id,
                    code=c.code,
                    title=c.title,
                    category=c.category,
                    level=c.level,
                    duration_hours=c.duration_hours,
                    relevance_score=50.0,
                    priority_label="elective",
                    addressed_gaps=list(c.target_skills),
                    rationale=(
                        f"General skill enrichment in {c.category}; no urgent competency deficits detected."
                    ),
                )
                for c in candidates[:limit]
            ]
            return fallback

        course_texts = [
            f"{c.title} {c.category} {' '.join(c.target_skills)} {c.description}".strip()
            for c in candidates
        ]
        course_vecs = self.engine.encode(course_texts)
        gap_names = [g.skill_name for g in active_gaps]
        gap_vecs = self.engine.encode(gap_names)
        sim_matrix = np.matmul(course_vecs, gap_vecs.T)

        total_gap_weight = sum(g.gap_magnitude for g in active_gaps) or 1.0
        recommendations: list[CourseRecommendationItem] = []

        for idx, course in enumerate(candidates):
            course_skill_lowers = {s.strip().lower() for s in course.target_skills}
            addressed: list[str] = []
            weighted_sim_sum = 0.0

            for g_idx, gap in enumerate(active_gaps):
                sem_sim = float(max(0.0, min(1.0, sim_matrix[idx, g_idx])))
                exact = gap.skill_name.strip().lower() in course_skill_lowers
                eff_sim = max(sem_sim, 0.95) if exact else sem_sim
                if eff_sim >= 0.35 or exact:
                    addressed.append(gap.skill_name)
                weighted_sim_sum += eff_sim * gap.gap_magnitude

            # Combine weighted gap similarity + breadth of covered gaps
            gap_fit = weighted_sim_sum / total_gap_weight
            coverage_bonus = len(addressed) / max(1, len(active_gaps))
            raw_score = (0.75 * gap_fit + 0.25 * coverage_bonus) * 100.0
            score = round(max(0.0, min(100.0, raw_score)), 2)

            if score >= 70.0:
                priority_label = "high"
            elif score >= 45.0:
                priority_label = "medium"
            else:
                priority_label = "low"

            rationale = (
                f"Addresses {len(addressed)} priority skill gap(s): {', '.join(addressed)}."
                if addressed
                else f"Related domain content in {course.category} supporting continuous growth."
            )
            recommendations.append(
                CourseRecommendationItem(
                    course_id=course.course_id,
                    code=course.code,
                    title=course.title,
                    category=course.category,
                    level=course.level,
                    duration_hours=course.duration_hours,
                    relevance_score=score,
                    priority_label=priority_label,
                    addressed_gaps=addressed,
                    rationale=rationale,
                )
            )

        recommendations.sort(key=lambda r: r.relevance_score, reverse=True)
        return recommendations[:limit]
