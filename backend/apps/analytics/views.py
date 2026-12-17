"""API views for workforce intelligence, clustering, forecasting, and analytics."""

from django.db.models import Avg, Count
from django.http import HttpResponse
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.explainability.shap_explainer import ShapExplanationService
from ai_engine.forecasting.demand_forecaster import WorkforceDemandForecaster
from ai_engine.model_evaluation import run_full_ai_evaluation
from ai_engine.recommendations.training_predictor import TrainingRequirementPredictor
from ai_engine.skill_analysis.clustering import EmployeeSkillClusterer, EmployeeSkillVectorInput
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.certifications.models import Certification, VerificationStatus
from apps.employees.models import Department, Employee, EmploymentStatus
from apps.organizations.tenant import TenantScopedViewSetMixin
from apps.projects.models import Project, ProjectSkillRequirement, ProjectStatus
from apps.skills.models import EmployeeSkill
from apps.training.models import EnrollmentStatus, TrainingEnrollment

from .assistant import PermissionAwareWorkforceAssistant
from .models import (
    AIModelVersion,
    AssistantMessage,
    OrganizationPolicyDocument,
    WorkforceForecast,
)
from .reports import build_workforce_excel_report, build_workforce_pdf_report

ANALYTICS_VIEWER_ROLES = (
    UserRole.SUPER_ADMIN,
    UserRole.ORG_ADMIN,
    UserRole.HR_MANAGER,
    UserRole.PROJECT_MANAGER,
    UserRole.TRAINING_COORDINATOR,
)


class SkillClustersView(APIView):
    """Run K-Means clustering across active employees in the current tenant."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"n_clusters": 0, "clusters": [], "assignments": []})

        k = max(2, min(8, int(request.query_params.get("k", 3))))
        employees = (
            Employee.objects.filter(
                organization=org, employment_status=EmploymentStatus.ACTIVE
            )
            .prefetch_related("employee_skills__skill")
            .order_by("employee_code")
        )
        inputs = [
            EmployeeSkillVectorInput(
                employee_id=str(emp.id),
                employee_code=emp.employee_code,
                full_name=emp.full_name,
                years_of_experience=float(emp.years_of_experience or 0),
                skill_proficiencies={
                    es.skill.name: es.proficiency_level for es in emp.employee_skills.all()
                },
            )
            for emp in employees
        ]
        result = EmployeeSkillClusterer().cluster(inputs, n_clusters=k)
        return Response(result.to_dict())


def extract_employee_prediction_features(org) -> list[dict]:
    """Assemble clean ML feature dictionaries for active employees inside one tenant."""
    org_reqs = list(
        ProjectSkillRequirement.objects.filter(organization=org).select_related("skill")
    )
    employees = (
        Employee.objects.filter(organization=org, employment_status=EmploymentStatus.ACTIVE)
        .prefetch_related("employee_skills__skill", "training_enrollments", "certifications")
        .order_by("employee_code")
    )
    rows: list[dict] = []
    for emp in employees:
        emp_skills = list(emp.employee_skills.all())
        skill_map = {es.skill_id: es.proficiency_level for es in emp_skills}
        skill_count = len(emp_skills)
        avg_prof = sum(es.proficiency_level for es in emp_skills) / skill_count if skill_count else 0.0
        verified_cnt = sum(1 for es in emp_skills if es.verified_by_assessment)
        verified_ratio = (verified_cnt / skill_count) if skill_count else 0.0

        mand_gaps = 0
        gap_severities: list[float] = []
        for req in org_reqs:
            cur = skill_map.get(req.skill_id, 0)
            if cur < req.minimum_proficiency:
                gap_severities.append(float(req.minimum_proficiency - cur))
                if req.is_mandatory:
                    mand_gaps += 1

        completed_trainings = emp.training_enrollments.filter(
            status=EnrollmentStatus.COMPLETED
        ).count()
        cert_count = emp.certifications.filter(
            verification_status=VerificationStatus.VERIFIED
        ).count()

        rows.append(
            {
                "employee_id": str(emp.id),
                "employee_code": emp.employee_code,
                "employee_name": emp.full_name,
                "years_of_experience": float(emp.years_of_experience or 0),
                "availability_percentage": int(emp.availability_percentage),
                "skill_count": skill_count,
                "avg_proficiency": round(avg_prof, 2),
                "verified_ratio": round(verified_ratio, 2),
                "mandatory_gap_count": mand_gaps,
                "avg_gap_severity": (
                    round(sum(gap_severities) / len(gap_severities), 2) if gap_severities else 0.0
                ),
                "completed_trainings": completed_trainings,
                "cert_count": cert_count,
            }
        )
    return rows


class TrainingPredictionsView(APIView):
    """Predict training urgency using Random Forest with held-out calibration metrics."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"predictions": []})
        records = extract_employee_prediction_features(org)
        predictor = TrainingRequirementPredictor()
        return Response(predictor.predict_employees(records))


class WorkforceForecastView(APIView):
    """Generate and persist XGBoost department staffing demand forecasts."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"forecasts": []})
        horizon = max(1, min(12, int(request.query_params.get("horizon_months", 3))))
        return Response(self._compute_and_persist(org, horizon))

    def post(self, request):
        org = request.user.organization
        if not org:
            return Response({"forecasts": []})
        horizon = max(1, min(12, int(request.data.get("horizon_months", 3))))
        return Response(self._compute_and_persist(org, horizon))

    def _compute_and_persist(self, org, horizon: int) -> dict:
        dept_counts = {
            row["name"]: row["emp_count"]
            for row in Department.objects.filter(organization=org).annotate(
                emp_count=Count("employees")
            ).values("name", "emp_count")
        }
        forecaster = WorkforceDemandForecaster()
        eval_metrics = forecaster.fit_and_evaluate()
        output = forecaster.forecast_departments(
            current_headcounts=dept_counts, horizon_months=horizon
        )
        for item in output["forecasts"]:
            WorkforceForecast.objects.create(
                organization=org,
                department_name=item["department_name"],
                horizon_months=horizon,
                predicted_headcount=item["predicted_headcount"],
                current_headcount=item["current_headcount"],
                projected_shortage=item["projected_shortage"],
                confidence_lower=item["confidence_lower"],
                confidence_upper=item["confidence_upper"],
                mae=eval_metrics.mae,
                rmse=eval_metrics.rmse,
                is_synthetic_baseline=eval_metrics.is_synthetic_baseline,
                limitations=output["limitations"],
            )
        return output


class ModelExplainabilityView(APIView):
    """Return SHAP feature-attribution explanations for Random Forest or XGBoost models."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        target = request.query_params.get("target", "training").lower()
        explainer = ShapExplanationService()

        if target == "forecast":
            forecaster = WorkforceDemandForecaster()
            forecaster.fit_and_evaluate()
            return Response(explainer.explain_demand_forecaster(forecaster))

        records = extract_employee_prediction_features(org) if org else []
        predictor = TrainingRequirementPredictor()
        predictor.fit_and_evaluate()
        return Response(explainer.explain_training_predictor(predictor, records))


class AIModelVersionView(APIView):
    """List persisted AI model evaluations and trigger live benchmark versioning."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        qs = AIModelVersion.objects.filter(organization=org) if org else AIModelVersion.objects.none()
        return Response(
            {
                "versions": [
                    {
                        "id": str(v.id),
                        "model_name": v.model_name,
                        "version_tag": v.version_tag,
                        "algorithm": v.algorithm,
                        "metrics": v.metrics,
                        "is_synthetic_baseline": v.is_synthetic_baseline,
                        "dataset_summary": v.dataset_summary,
                        "created_at": v.created_at.isoformat(),
                    }
                    for v in qs[:40]
                ]
            }
        )

    def post(self, request):
        org = request.user.organization
        version_tag = str(request.data.get("version_tag") or "v1.0.0").strip()[:60]
        snapshots = run_full_ai_evaluation(version_tag=version_tag)
        created = []
        for snap in snapshots:
            rec = AIModelVersion.objects.create(
                organization=org,
                model_name=snap["model_name"],
                version_tag=snap["version_tag"],
                algorithm=snap["algorithm"],
                metrics=snap["metrics"],
                is_synthetic_baseline=snap["is_synthetic_baseline"],
                dataset_summary=snap["dataset_summary"],
            )
            created.append(
                {
                    "id": str(rec.id),
                    "model_name": rec.model_name,
                    "version_tag": rec.version_tag,
                    "algorithm": rec.algorithm,
                    "metrics": rec.metrics,
                    "is_synthetic_baseline": rec.is_synthetic_baseline,
                }
            )
        return Response({"versions": created}, status=status.HTTP_201_CREATED)


class PolicyDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationPolicyDocument
        fields = ["id", "title", "category", "content", "allowed_roles", "created_at"]
        read_only_fields = ["id", "created_at"]


class OrganizationPolicyViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Manage tenant organization policies retrieved by the AI assistant."""

    queryset = OrganizationPolicyDocument.objects.all()
    serializer_class = PolicyDocumentSerializer
    permission_classes = [
        require_roles(
            UserRole.SUPER_ADMIN,
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            read_only_authenticated=True,
        )
    ]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        permitted_ids = [d.id for d in qs if not d.allowed_roles or user.role in d.allowed_roles]
        return qs.filter(id__in=permitted_ids)


class WorkforceAssistantView(APIView):
    """Permission-aware AI workforce assistant with source citations and history."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"history": []})
        msgs = AssistantMessage.objects.filter(organization=org, user=request.user)[:20]
        return Response(
            {
                "history": [
                    {
                        "id": str(m.id),
                        "query": m.query,
                        "response": m.response,
                        "sources": m.sources,
                        "created_at": m.created_at.isoformat(),
                    }
                    for m in msgs
                ]
            }
        )

    def post(self, request):
        org = request.user.organization
        if not org:
            return Response(
                {"detail": "Organization membership required."}, status=status.HTTP_400_BAD_REQUEST
            )
        query = str(request.data.get("query", "")).strip()
        if not query:
            return Response(
                {"detail": "query text is required."}, status=status.HTTP_400_BAD_REQUEST
            )

        result = PermissionAwareWorkforceAssistant().answer_query(request.user, query)
        msg = AssistantMessage.objects.create(
            organization=org,
            user=request.user,
            query=query,
            response=result["answer"],
            sources=result["sources"],
        )
        return Response(
            {
                "id": str(msg.id),
                "query": msg.query,
                "answer": msg.response,
                "sources": msg.sources,
                "restricted": result["restricted"],
            },
            status=status.HTTP_201_CREATED,
        )


def build_workforce_overview(org) -> dict:
    """Aggregate real tenant KPIs, department comparisons, utilization, and certification metrics."""
    employees_qs = Employee.objects.filter(
        organization=org, employment_status=EmploymentStatus.ACTIVE
    )
    total_employees = employees_qs.count()
    avg_availability = float(
        employees_qs.aggregate(avg=Avg("availability_percentage"))["avg"] or 100.0
    )
    avg_utilization = round(max(0.0, 100.0 - avg_availability), 1)

    departments = Department.objects.filter(organization=org).prefetch_related("employees")
    dept_comparison = []
    for dept in departments:
        dept_emps = dept.employees.filter(employment_status=EmploymentStatus.ACTIVE)
        emp_count = dept_emps.count()
        dept_avail = float(dept_emps.aggregate(avg=Avg("availability_percentage"))["avg"] or 100.0)
        avg_prof = float(
            EmployeeSkill.objects.filter(
                organization=org, employee__in=dept_emps
            ).aggregate(avg=Avg("proficiency_level"))["avg"]
            or 0.0
        )
        active_projects = Project.objects.filter(
            organization=org,
            department=dept,
            status__in=[ProjectStatus.PLANNING, ProjectStatus.ACTIVE],
        ).count()
        dept_comparison.append(
            {
                "department_id": str(dept.id),
                "department_name": dept.name,
                "headcount": emp_count,
                "utilization_pct": round(max(0.0, 100.0 - dept_avail), 1),
                "avg_proficiency": round(avg_prof, 2),
                "active_projects": active_projects,
            }
        )

    unassigned_count = employees_qs.filter(department__isnull=True).count()
    if unassigned_count:
        dept_comparison.append(
            {
                "department_id": None,
                "department_name": "Unassigned",
                "headcount": unassigned_count,
                "utilization_pct": avg_utilization,
                "avg_proficiency": 0.0,
                "active_projects": 0,
            }
        )

    enrollments = TrainingEnrollment.objects.filter(organization=org)
    total_enrollments = enrollments.count()
    completed_enrollments = enrollments.filter(status=EnrollmentStatus.COMPLETED).count()
    training_completion_rate = (
        round((completed_enrollments / total_enrollments) * 100.0, 1)
        if total_enrollments
        else 0.0
    )

    certs = Certification.objects.filter(organization=org)
    cert_summary = {
        "total": certs.count(),
        "verified": certs.filter(verification_status=VerificationStatus.VERIFIED).count(),
        "pending": certs.filter(verification_status=VerificationStatus.PENDING).count(),
        "expired": certs.filter(verification_status=VerificationStatus.EXPIRED).count(),
    }

    return {
        "organization_name": org.name,
        "total_employees": total_employees,
        "department_count": departments.count(),
        "average_utilization_pct": avg_utilization,
        "active_projects": Project.objects.filter(
            organization=org, status=ProjectStatus.ACTIVE
        ).count(),
        "training_completion_rate": training_completion_rate,
        "total_enrollments": total_enrollments,
        "certification_summary": cert_summary,
        "department_comparison": dept_comparison,
    }


class WorkforceAnalyticsOverviewView(APIView):
    """Real-time workforce distribution, utilization, and department comparison analytics."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response({"total_employees": 0, "department_comparison": []})
        return Response(build_workforce_overview(org))


class WorkforcePdfReportView(APIView):
    """Download tenant workforce executive summary and department tables as PDF."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response(
                {"detail": "Organization required."}, status=status.HTTP_400_BAD_REQUEST
            )
        overview = build_workforce_overview(org)
        pdf_bytes = build_workforce_pdf_report(overview)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="skillsync_workforce_report.pdf"'
        return response


class WorkforceExcelReportView(APIView):
    """Download multi-sheet Excel workforce analytics report via OpenPyXL."""

    permission_classes = [require_roles(*ANALYTICS_VIEWER_ROLES)]

    def get(self, request):
        org = request.user.organization
        if not org:
            return Response(
                {"detail": "Organization required."}, status=status.HTTP_400_BAD_REQUEST
            )
        overview = build_workforce_overview(org)
        employees = (
            Employee.objects.filter(organization=org, employment_status=EmploymentStatus.ACTIVE)
            .select_related("department")
            .order_by("employee_code")
        )
        emp_rows = [
            {
                "employee_code": emp.employee_code,
                "full_name": emp.full_name,
                "department_name": emp.department.name if emp.department else "Unassigned",
                "job_title": emp.job_title,
                "years_of_experience": float(emp.years_of_experience or 0),
                "availability_percentage": int(emp.availability_percentage),
            }
            for emp in employees
        ]
        xlsx_bytes = build_workforce_excel_report(overview, emp_rows)
        response = HttpResponse(
            xlsx_bytes,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="skillsync_workforce_report.xlsx"'
        return response
