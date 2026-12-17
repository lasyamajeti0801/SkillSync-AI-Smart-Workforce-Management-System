"""Unit tests for content-based training course recommender."""

from ai_engine.recommendations.course_recommender import (
    ContentBasedCourseRecommender,
    CourseProfile,
    GapPriorityItem,
)


def test_content_based_recommender_prioritizes_matching_gap_courses():
    recommender = ContentBasedCourseRecommender()
    gaps = [
        GapPriorityItem(skill_name="Docker", current_proficiency=1, target_proficiency=4, demand_weight=2.0),
        GapPriorityItem(skill_name="Kubernetes", current_proficiency=0, target_proficiency=3, demand_weight=1.5),
    ]
    courses = [
        CourseProfile(
            course_id="c1",
            code="CRS-OPS",
            title="Containers with Docker & Kubernetes",
            category="DevOps",
            description="Practical orchestration and containerization bootcamp",
            target_skills=["Docker", "Kubernetes"],
        ),
        CourseProfile(
            course_id="c2",
            code="CRS-FIN",
            title="Corporate Accounting Basics",
            category="Finance",
            description="Ledger and tax compliance fundamentals",
            target_skills=["Accounting"],
        ),
    ]

    recs = recommender.recommend(gaps=gaps, courses=courses)
    assert len(recs) == 2
    assert recs[0].course_id == "c1"
    assert recs[0].relevance_score > recs[1].relevance_score
    assert "Docker" in recs[0].addressed_gaps
