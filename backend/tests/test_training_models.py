"""Tests for training course, learning path, enrollment, and feedback models."""

import pytest
from apps.employees.models import Employee
from apps.organizations.models import Organization
from apps.skills.models import Skill
from apps.training.models import (
    CourseFormat,
    CourseLevel,
    EnrollmentStatus,
    LearningPath,
    TrainingCourse,
    TrainingEnrollment,
    TrainingFeedback,
)


@pytest.mark.django_db
def test_training_models_and_constraints():
    org = Organization.objects.create(name="LearnOrg", slug="learnorg")
    py = Skill.objects.create(organization=org, name="Python", normalized_name="python")
    emp = Employee.objects.create(
        organization=org,
        first_name="Nora",
        last_name="Lee",
        email="nora@learn.org",
        employee_code="EMP-401",
    )
    course = TrainingCourse.objects.create(
        organization=org,
        title="Applied Python Architecture",
        code="CRS-PY-101",
        course_format=CourseFormat.BLENDED,
        level=CourseLevel.INTERMEDIATE,
        duration_hours=12.5,
        target_proficiency=4,
    )
    course.target_skills.add(py)

    path = LearningPath.objects.create(
        organization=org,
        employee=emp,
        title="Backend Architect Path",
        target_role="Senior Backend Engineer",
        ordered_course_ids=[str(course.id)],
        priority_score=92.0,
    )
    path.courses.add(course)

    enroll = TrainingEnrollment.objects.create(
        organization=org,
        course=course,
        employee=emp,
        status=EnrollmentStatus.COMPLETED,
        progress_percentage=100,
    )
    fb = TrainingFeedback.objects.create(
        organization=org,
        enrollment=enroll,
        rating=5,
        effectiveness_score=5,
        comments="Directly helped close Django skill gap.",
    )
    assert course.target_skills.count() == 1
    assert path.courses.count() == 1
    assert fb.enrollment == enroll
