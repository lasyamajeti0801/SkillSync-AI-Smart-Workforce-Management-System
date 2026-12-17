"""Server-side assessment grading, timer validation, and skill proficiency updates."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.skills.models import EmployeeSkill, SkillSource
from apps.skills.proficiency import level_from_assessment_score

from .models import AssessmentAttempt, AttemptStatus


@transaction.atomic
def grade_assessment_attempt(
    attempt: AssessmentAttempt, submitted_answers: dict[str, Any]
) -> AssessmentAttempt:
    """Grade MCQ answers, enforce timer deadline, and upgrade verified skill proficiency."""
    now = timezone.now()
    questions = list(attempt.assessment.questions.all())
    total_points = sum(q.points for q in questions)
    earned_points = 0

    for q in questions:
        chosen = submitted_answers.get(str(q.id))
        if chosen is not None and int(chosen) == q.correct_option_index:
            earned_points += q.points

    score_pct = round((earned_points / total_points) * 100.0, 2) if total_points > 0 else 0.0
    grace_deadline = attempt.expires_at + timedelta(seconds=30)
    is_expired = now > grace_deadline
    passed = (not is_expired) and (score_pct >= attempt.assessment.passing_score_percentage)

    attempt.answers = {str(k): int(v) for k, v in submitted_answers.items() if v is not None}
    attempt.score_percentage = score_pct
    attempt.passed = passed
    attempt.submitted_at = now
    attempt.status = AttemptStatus.EXPIRED if is_expired else AttemptStatus.SUBMITTED
    attempt.save()

    if passed:
        earned_level = level_from_assessment_score(score_pct)
        mapping, created = EmployeeSkill.objects.get_or_create(
            organization=attempt.organization,
            employee=attempt.employee,
            skill=attempt.assessment.skill,
            defaults={
                "proficiency_level": earned_level,
                "verified_by_assessment": True,
                "source": SkillSource.ASSESSMENT,
            },
        )
        if not created:
            mapping.proficiency_level = max(mapping.proficiency_level, earned_level)
            mapping.verified_by_assessment = True
            mapping.source = SkillSource.ASSESSMENT
            mapping.save(update_fields=["proficiency_level", "verified_by_assessment", "source"])

    return attempt
