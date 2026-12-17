"""API views for workforce intelligence, clustering, forecasting, and analytics."""

from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.skill_analysis.clustering import EmployeeSkillClusterer, EmployeeSkillVectorInput
from apps.accounts.models import UserRole
from apps.accounts.permissions import require_roles
from apps.employees.models import Employee, EmploymentStatus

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
