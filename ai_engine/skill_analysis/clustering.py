"""K-Means employee capability clustering using scikit-learn."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


@dataclass(slots=True)
class EmployeeSkillVectorInput:
    employee_id: str
    employee_code: str
    full_name: str
    years_of_experience: float
    skill_proficiencies: dict[str, int]


@dataclass(slots=True)
class SkillClusteringResult:
    n_clusters: int
    silhouette_score: float | None
    insufficient_data: bool
    clusters: list[dict[str, Any]]
    assignments: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EmployeeSkillClusterer:
    """Groups employees into interpretable skill clusters via standardized K-Means."""

    def __init__(self, random_state: int = 42):
        self.random_state = random_state

    def cluster(
        self, employees: Sequence[EmployeeSkillVectorInput], n_clusters: int = 3
    ) -> SkillClusteringResult:
        if len(employees) < 2:
            return SkillClusteringResult(
                n_clusters=len(employees),
                silhouette_score=None,
                insufficient_data=True,
                clusters=[],
                assignments=[
                    {
                        "employee_id": e.employee_id,
                        "employee_code": e.employee_code,
                        "full_name": e.full_name,
                        "cluster_id": 0,
                        "cluster_label": "Single Cohort",
                        "top_skills": sorted(
                            e.skill_proficiencies, key=e.skill_proficiencies.get, reverse=True
                        )[:3],
                    }
                    for e in employees
                ],
            )

        vocab = sorted({s for e in employees for s in e.skill_proficiencies})
        rows: list[list[float]] = []
        for e in employees:
            vec = [float(e.skill_proficiencies.get(skill, 0)) for skill in vocab]
            avg_prof = (
                sum(e.skill_proficiencies.values()) / len(e.skill_proficiencies)
                if e.skill_proficiencies
                else 0.0
            )
            vec.extend([float(e.years_of_experience), avg_prof, float(len(e.skill_proficiencies))])
            rows.append(vec)

        matrix = np.asarray(rows, dtype=np.float64)
        scaled = StandardScaler().fit_transform(matrix)

        eff_k = max(2, min(n_clusters, len(employees)))
        km = KMeans(n_clusters=eff_k, random_state=self.random_state, n_init=10)
        labels = km.fit_predict(scaled)

        sil: float | None = None
        if 1 < len(set(labels)) < len(employees):
            sil = round(float(silhouette_score(scaled, labels)), 4)

        cluster_buckets: dict[int, list[int]] = {c: [] for c in range(eff_k)}
        for idx, cid in enumerate(labels):
            cluster_buckets[int(cid)].append(idx)

        clusters: list[dict[str, Any]] = []
        cluster_names: dict[int, str] = {}
        for cid, member_indices in sorted(cluster_buckets.items()):
            skill_totals: dict[str, float] = {}
            prof_avgs: list[float] = []
            for m_idx in member_indices:
                emp = employees[m_idx]
                if emp.skill_proficiencies:
                    prof_avgs.append(
                        sum(emp.skill_proficiencies.values()) / len(emp.skill_proficiencies)
                    )
                for sk, lvl in emp.skill_proficiencies.items():
                    skill_totals[sk] = skill_totals.get(sk, 0.0) + float(lvl)

            top_skills = sorted(skill_totals, key=skill_totals.get, reverse=True)[:4]
            mean_prof = round(sum(prof_avgs) / len(prof_avgs), 2) if prof_avgs else 0.0
            label = (
                f"Cluster {cid + 1}: {', '.join(top_skills[:2])}"
                if top_skills
                else f"Cluster {cid + 1}: Foundation"
            )
            cluster_names[cid] = label
            clusters.append(
                {
                    "cluster_id": cid,
                    "label": label,
                    "size": len(member_indices),
                    "avg_proficiency": mean_prof,
                    "dominant_skills": top_skills,
                }
            )

        assignments = []
        for idx, emp in enumerate(employees):
            cid = int(labels[idx])
            assignments.append(
                {
                    "employee_id": emp.employee_id,
                    "employee_code": emp.employee_code,
                    "full_name": emp.full_name,
                    "cluster_id": cid,
                    "cluster_label": cluster_names[cid],
                    "top_skills": sorted(
                        emp.skill_proficiencies, key=emp.skill_proficiencies.get, reverse=True
                    )[:3],
                }
            )

        return SkillClusteringResult(
            n_clusters=eff_k,
            silhouette_score=sil,
            insufficient_data=False,
            clusters=clusters,
            assignments=assignments,
        )
