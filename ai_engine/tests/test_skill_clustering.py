"""Unit tests for K-Means employee skill clustering."""

from ai_engine.skill_analysis.clustering import EmployeeSkillClusterer, EmployeeSkillVectorInput


def test_kmeans_skill_clustering_groups_distinct_profiles():
    clusterer = EmployeeSkillClusterer()
    employees = [
        EmployeeSkillVectorInput("e1", "EMP-1", "Alice", 5.0, {"Python": 5, "Django": 5}),
        EmployeeSkillVectorInput("e2", "EMP-2", "Bob", 4.0, {"Python": 4, "Django": 4}),
        EmployeeSkillVectorInput("e3", "EMP-3", "Cara", 4.0, {"React": 5, "TypeScript": 5}),
        EmployeeSkillVectorInput("e4", "EMP-4", "Dan", 3.0, {"React": 4, "TypeScript": 4}),
    ]
    res = clusterer.cluster(employees, n_clusters=2)
    assert res.insufficient_data is False
    assert res.n_clusters == 2
    assert res.silhouette_score is not None and res.silhouette_score > 0.3

    cluster_by_id = {a["employee_id"]: a["cluster_id"] for a in res.assignments}
    assert cluster_by_id["e1"] == cluster_by_id["e2"]
    assert cluster_by_id["e3"] == cluster_by_id["e4"]
    assert cluster_by_id["e1"] != cluster_by_id["e3"]
