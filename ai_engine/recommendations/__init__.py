"""Training and learning recommendation engines."""

from ai_engine.recommendations.course_recommender import (
    ContentBasedCourseRecommender,
    CourseProfile,
    CourseRecommendationItem,
    GapPriorityItem,
)

__all__ = [
    "ContentBasedCourseRecommender",
    "CourseProfile",
    "CourseRecommendationItem",
    "GapPriorityItem",
]
