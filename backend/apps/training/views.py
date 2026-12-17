"""API views for training courses, coordinator analytics, and training calendar."""

from django.db.models import Avg
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.recommendations.course_recommender import (
    ContentBasedCourseRecommender,
    CourseProfile,
    GapPriorityItem,
)
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Employee
from apps.organizations.tenant import TenantScopedViewSetMixin
from apps.projects.models import ProjectSkillRequirement
from apps.skills.models import EmployeeSkill

from .models import (
    CourseLevel,
    EnrollmentStatus,
    LearningPath,
    TrainingCourse,
    TrainingEnrollment,
    TrainingFeedback,
)
from .serializers import (
    LearningPathSerializer,
    TrainingCourseSerializer,
    TrainingEnrollmentSerializer,
    TrainingFeedbackSerializer,
)

TRAINING_MANAGER_ROLES = (
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.TRAINING_COORDINATOR,
)


class TrainingCourseViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD, filtering, and coordinator summary stats for training courses."""

    queryset = TrainingCourse.objects.prefetch_related("target_skills", "enrollments")
    serializer_class = TrainingCourseSerializer
    permission_classes = [require_roles(*TRAINING_MANAGER_ROLES, read_only_authenticated=True)]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category", "course_format", "level", "is_active"]
    search_fields = ["title", "code", "description", "instructor_name"]
    ordering_fields = ["title", "duration_hours", "session_date", "created_at"]

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        target_skills = serializer.validated_data.pop("target_skills", [])
        course = serializer.save(organization=org, coordinator=self.request.user)
        if target_skills:
            tenant_skills = [s for s in target_skills if s.organization_id == org.id]
            course.target_skills.set(tenant_skills)

    def perform_update(self, serializer):
        org = self.get_tenant_organization()
        target_skills = serializer.validated_data.pop("target_skills", None)
        course = serializer.save()
        if target_skills is not None:
            tenant_skills = [s for s in target_skills if s.organization_id == org.id]
            course.target_skills.set(tenant_skills)

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """Aggregate training enrollment, completion, and effectiveness statistics."""
        org = self.get_tenant_organization()
        courses = list(
            TrainingCourse.objects.filter(organization=org).prefetch_related("enrollments")
        )
        enrollments = TrainingEnrollment.objects.filter(organization=org)
        total_enrollments = enrollments.count()
        completed_enrollments = enrollments.filter(status=EnrollmentStatus.COMPLETED).count()
        completion_rate = (
            round((completed_enrollments / total_enrollments) * 100, 1)
            if total_enrollments
            else 0.0
        )
        feedback_agg = TrainingFeedback.objects.filter(organization=org).aggregate(
            avg_rating=Avg("rating"), avg_effectiveness=Avg("effectiveness_score")
        )
        upcoming = (
            TrainingCourse.objects.filter(
                organization=org,
                is_active=True,
                session_date__isnull=False,
                session_date__gte=timezone.now(),
            )
            .order_by("session_date")
            .values("id", "code", "title", "instructor_name", "session_date", "course_format")[:10]
        )

        by_course = [
            {
                "course_id": str(c.id),
                "code": c.code,
                "title": c.title,
                "enrollments": c.enrollments.count(),
                "completed": c.enrollments.filter(status=EnrollmentStatus.COMPLETED).count(),
            }
            for c in courses[:12]
        ]

        return Response(
            {
                "total_courses": len(courses),
                "active_courses": sum(1 for c in courses if c.is_active),
                "total_enrollments": total_enrollments,
                "completed_enrollments": completed_enrollments,
                "completion_rate": completion_rate,
                "average_rating": round(float(feedback_agg["avg_rating"] or 0.0), 2),
                "average_effectiveness": round(
                    float(feedback_agg["avg_effectiveness"] or 0.0), 2
                ),
                "upcoming_sessions": list(upcoming),
                "course_breakdown": by_course,
            }
        )


class TrainingCalendarView(APIView):
    """List upcoming and scheduled training sessions for the active tenant."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"sessions": []})
        qs = (
            TrainingCourse.objects.filter(
                organization=org, is_active=True, session_date__isnull=False
            )
            .order_by("session_date")
            .prefetch_related("target_skills")
        )
        return Response({"sessions": TrainingCourseSerializer(qs, many=True).data})


class TrainingEnrollmentViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Self-service and coordinator-managed course enrollments."""

    queryset = TrainingEnrollment.objects.select_related("course", "employee")
    serializer_class = TrainingEnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["course", "employee", "status"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in TRAINING_MANAGER_ROLES or user.role == UserRole.SUPER_ADMIN:
            return qs
        return qs.filter(employee__user=user)

    def perform_create(self, serializer):
        org = self.get_tenant_organization()
        course = serializer.validated_data["course"]
        if course.organization_id != org.id:
            raise serializers.ValidationError({"course": "Course not found in organization."})

        employee = serializer.validated_data.get("employee")
        if employee is None:
            employee = Employee.objects.filter(organization=org, user=self.request.user).first()
        if employee is None or employee.organization_id != org.id:
            raise serializers.ValidationError({"employee": "Valid employee profile required."})

        if (
            self.request.user.role not in TRAINING_MANAGER_ROLES
            and self.request.user.role != UserRole.SUPER_ADMIN
            and employee.user_id != self.request.user.id
        ):
            raise serializers.ValidationError({"employee": "Employees may only enroll themselves."})

        if TrainingEnrollment.objects.filter(
            organization=org, course=course, employee=employee
        ).exists():
            raise serializers.ValidationError(
                {"detail": "Employee is already enrolled in this course."}
            )
        serializer.save(organization=org, employee=employee)

    @action(detail=True, methods=["post"])
    def progress(self, request, pk=None):
        """Update learner progress percentage and sync completed skill gains."""
        enrollment = self.get_object()
        pct = max(0, min(100, int(request.data.get("progress_percentage", 0))))
        enrollment.progress_percentage = pct
        if pct >= 100:
            enrollment.status = EnrollmentStatus.COMPLETED
            enrollment.completed_at = enrollment.completed_at or timezone.now()
            for skill in enrollment.course.target_skills.all():
                emp_skill, created = EmployeeSkill.objects.get_or_create(
                    organization=enrollment.organization,
                    employee=enrollment.employee,
                    skill=skill,
                    defaults={"proficiency_level": enrollment.course.target_proficiency},
                )
                if not created and emp_skill.proficiency_level < enrollment.course.target_proficiency:
                    emp_skill.proficiency_level = enrollment.course.target_proficiency
                    emp_skill.save(update_fields=["proficiency_level"])
        elif pct > 0:
            enrollment.status = EnrollmentStatus.IN_PROGRESS
            enrollment.completed_at = None
        else:
            enrollment.status = EnrollmentStatus.ENROLLED
            enrollment.completed_at = None

        enrollment.save(update_fields=["progress_percentage", "status", "completed_at"])
        return Response(TrainingEnrollmentSerializer(enrollment).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def feedback(self, request, pk=None):
        """Submit or update post-training rating and effectiveness feedback."""
        enrollment = self.get_object()
        rating = max(1, min(5, int(request.data.get("rating", 5))))
        effectiveness = max(1, min(5, int(request.data.get("effectiveness_score", rating))))
        comments = str(request.data.get("comments", "")).strip()

        fb, _ = TrainingFeedback.objects.update_or_create(
            organization=enrollment.organization,
            enrollment=enrollment,
            defaults={
                "rating": rating,
                "effectiveness_score": effectiveness,
                "comments": comments,
            },
        )
        return Response(TrainingFeedbackSerializer(fb).data, status=status.HTTP_201_CREATED)


class TrainingRecommendationView(APIView):
    """Recommend courses matched to an employee's skill gaps via content-based filtering."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"recommendations": []})

        employee_id = request.query_params.get("employee_id")
        if employee_id and request.user.role in (*TRAINING_MANAGER_ROLES, UserRole.SUPER_ADMIN):
            employee = Employee.objects.filter(id=employee_id, organization=org).first()
        else:
            employee = Employee.objects.filter(organization=org, user=request.user).first()

        if not employee:
            return Response({"recommendations": []})

        current_levels = {
            es.skill.normalized_name: (es.skill.name, es.proficiency_level)
            for es in employee.employee_skills.select_related("skill").all()
        }

        # Derive gap priorities from project skill requirements across the organization
        gaps_map: dict[str, GapPriorityItem] = {}
        for req in ProjectSkillRequirement.objects.filter(organization=org).select_related("skill"):
            norm = req.skill.normalized_name
            cur = current_levels.get(norm, (req.skill.name, 0))[1]
            if req.minimum_proficiency > cur:
                existing = gaps_map.get(norm)
                if existing:
                    existing.target_proficiency = max(
                        existing.target_proficiency, req.minimum_proficiency
                    )
                    existing.demand_weight += 0.5
                else:
                    gaps_map[norm] = GapPriorityItem(
                        skill_name=req.skill.name,
                        current_proficiency=cur,
                        target_proficiency=req.minimum_proficiency,
                        demand_weight=1.5 if req.is_mandatory else 1.0,
                    )

        # Fallback: include employee's own skills below proficiency 4
        if not gaps_map:
            for norm, (name, cur) in current_levels.items():
                if cur < 4:
                    gaps_map[norm] = GapPriorityItem(
                        skill_name=name,
                        current_proficiency=cur,
                        target_proficiency=4,
                        demand_weight=1.0,
                    )

        enrolled_ids = {
            str(cid)
            for cid in TrainingEnrollment.objects.filter(
                organization=org, employee=employee
            ).values_list("course_id", flat=True)
        }
        courses = [
            CourseProfile(
                course_id=str(c.id),
                code=c.code,
                title=c.title,
                description=c.description,
                category=c.category,
                level=c.level,
                duration_hours=float(c.duration_hours),
                target_skills=[s.name for s in c.target_skills.all()],
                target_proficiency=c.target_proficiency,
            )
            for c in TrainingCourse.objects.filter(
                organization=org, is_active=True
            ).prefetch_related("target_skills")
        ]

        recommender = ContentBasedCourseRecommender()
        items = recommender.recommend(
            gaps=list(gaps_map.values()),
            courses=courses,
            excluded_course_ids=enrolled_ids,
        )
        return Response(
            {
                "employee_id": str(employee.id),
                "employee_name": employee.full_name,
                "recommendations": [item.to_dict() for item in items],
            }
        )


class LearningPathViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage and AI-generate sequenced personalized learning paths."""

    queryset = LearningPath.objects.select_related("employee").prefetch_related("courses")
    serializer_class = LearningPathSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["employee", "is_active"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in (*TRAINING_MANAGER_ROLES, UserRole.SUPER_ADMIN):
            return qs
        return qs.filter(employee__user=user)

    @action(detail=False, methods=["post"], url_path="generate")
    def generate(self, request):
        """Generate a progressive beginner->advanced learning path from employee skill gaps."""
        org = self.get_tenant_organization()
        employee_id = request.data.get("employee_id")
        if employee_id and request.user.role in (*TRAINING_MANAGER_ROLES, UserRole.SUPER_ADMIN):
            employee = Employee.objects.filter(id=employee_id, organization=org).first()
        else:
            employee = Employee.objects.filter(organization=org, user=request.user).first()

        if not employee:
            return Response(
                {"detail": "Employee profile required to generate learning path."},
                status=status.HTTP_404_NOT_FOUND,
            )

        target_role = (request.data.get("target_role") or "Senior Specialist").strip()[:120]
        title = (request.data.get("title") or f"{target_role} Upskilling Roadmap").strip()[:200]

        current_levels = {
            es.skill.normalized_name: (es.skill.name, es.proficiency_level)
            for es in employee.employee_skills.select_related("skill").all()
        }
        gaps = [
            GapPriorityItem(
                skill_name=name,
                current_proficiency=cur,
                target_proficiency=4,
                demand_weight=1.2,
            )
            for name, cur in ((v[0], v[1]) for v in current_levels.values())
            if cur < 4
        ]
        for req in ProjectSkillRequirement.objects.filter(organization=org).select_related("skill"):
            cur = current_levels.get(req.skill.normalized_name, (req.skill.name, 0))[1]
            if req.minimum_proficiency > cur:
                gaps.append(
                    GapPriorityItem(
                        skill_name=req.skill.name,
                        current_proficiency=cur,
                        target_proficiency=req.minimum_proficiency,
                        demand_weight=1.5 if req.is_mandatory else 1.0,
                    )
                )

        courses_qs = list(
            TrainingCourse.objects.filter(organization=org, is_active=True).prefetch_related(
                "target_skills"
            )
        )
        profiles = [
            CourseProfile(
                course_id=str(c.id),
                code=c.code,
                title=c.title,
                description=c.description,
                category=c.category,
                level=c.level,
                duration_hours=float(c.duration_hours),
                target_skills=[s.name for s in c.target_skills.all()],
                target_proficiency=c.target_proficiency,
            )
            for c in courses_qs
        ]
        recs = ContentBasedCourseRecommender().recommend(gaps=gaps, courses=profiles, limit=6)

        level_order = {
            CourseLevel.BEGINNER: 0,
            CourseLevel.INTERMEDIATE: 1,
            CourseLevel.ADVANCED: 2,
        }
        recs.sort(key=lambda r: (level_order.get(r.level, 1), -r.relevance_score))
        ordered_ids = [r.course_id for r in recs]
        avg_priority = round(sum(r.relevance_score for r in recs) / len(recs), 2) if recs else 0.0

        path = LearningPath.objects.create(
            organization=org,
            employee=employee,
            title=title,
            target_role=target_role,
            description=(
                f"Sequenced {len(recs)}-course roadmap aligned to target role '{target_role}'."
            ),
            ordered_course_ids=ordered_ids,
            priority_score=avg_priority,
        )
        selected_courses = [c for c in courses_qs if str(c.id) in set(ordered_ids)]
        path.courses.set(selected_courses)
        return Response(LearningPathSerializer(path).data, status=status.HTTP_201_CREATED)
