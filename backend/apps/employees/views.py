"""API views for employee management, self-profile, and employment history."""

from django.db.models import Avg, Count
from django.http import HttpResponse
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import UserRole
from apps.accounts.permissions import IsHRManager, require_roles
from apps.organizations.tenant import TenantScopedViewSetMixin

from .hierarchy import build_department_tree, build_reporting_tree
from .importer import (
    generate_employee_template_xlsx,
    import_employees_for_org,
    parse_tabular_employees,
)
from .models import (
    Department,
    Employee,
    EmployeeProfile,
    EmploymentHistory,
    ResumeDocument,
    ResumeVerificationStatus,
    Team,
)
from .resume_security import validate_resume_file
from .serializers import (
    DepartmentSerializer,
    EmployeeProfileSerializer,
    EmployeeSerializer,
    EmploymentHistorySerializer,
    TeamSerializer,
)


class DepartmentViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD, manager assignment, and analytics for organization departments."""

    queryset = Department.objects.select_related("manager", "parent")
    serializer_class = DepartmentSerializer
    permission_classes = [
        require_roles(UserRole.ORG_ADMIN, UserRole.HR_MANAGER, read_only_authenticated=True)
    ]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "code"]

    @action(detail=False, methods=["get"])
    def analytics(self, request):
        """Aggregate headcount, average experience, and average availability per department."""
        qs = (
            self.get_queryset()
            .annotate(
                headcount=Count("employees"),
                avg_experience=Avg("employees__years_of_experience"),
                avg_availability=Avg("employees__availability_percentage"),
            )
            .order_by("-headcount", "name")
        )
        data = [
            {
                "id": str(d.id),
                "name": d.name,
                "code": d.code,
                "manager_name": d.manager.full_name if d.manager else None,
                "headcount": d.headcount,
                "avg_experience": round(float(d.avg_experience or 0), 2),
                "avg_availability": round(float(d.avg_availability or 0), 1),
            }
            for d in qs
        ]
        return Response({"departments": data})


class TeamViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """CRUD and member assignment operations for organization teams."""

    queryset = Team.objects.select_related("department", "lead").prefetch_related("members")
    serializer_class = TeamSerializer
    permission_classes = [
        require_roles(
            UserRole.ORG_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.PROJECT_MANAGER,
            read_only_authenticated=True,
        )
    ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["department"]
    search_fields = ["name", "description"]

    @action(detail=True, methods=["post"], url_path="assign-member")
    def assign_member(self, request, pk=None):
        """Assign a tenant employee to this team."""
        team = self.get_object()
        employee_id = request.data.get("employee_id")
        employee = Employee.objects.filter(
            id=employee_id, organization_id=team.organization_id
        ).first()
        if not employee:
            return Response(
                {"detail": "Employee not found in this organization."},
                status=status.HTTP_404_NOT_FOUND,
            )
        employee.team = team
        if not employee.department_id:
            employee.department = team.department
        employee.save(update_fields=["team", "department"])
        team = self.get_object()
        return Response(TeamSerializer(team).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="remove-member")
    def remove_member(self, request, pk=None):
        """Remove a tenant employee from this team."""
        team = self.get_object()
        employee_id = request.data.get("employee_id")
        updated = Employee.objects.filter(
            id=employee_id, organization_id=team.organization_id, team=team
        ).update(team=None)
        if not updated:
            return Response(
                {"detail": "Employee is not a member of this team."},
                status=status.HTTP_404_NOT_FOUND,
            )
        team = self.get_object()
        return Response(TeamSerializer(team).data, status=status.HTTP_200_OK)


class OrgChartView(APIView):
    """Return nested department and manager reporting hierarchies for the active tenant."""

    @extend_schema(tags=["Employees"], summary="Get Organizational Hierarchy Chart")
    def get(self, request):
        if not request.user.organization_id:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        org_id = request.user.organization_id
        return Response(
            {
                "department_tree": build_department_tree(org_id),
                "reporting_tree": build_reporting_tree(org_id),
            },
            status=status.HTTP_200_OK,
        )


class EmployeeImportTemplateView(APIView):
    """Download an Excel (.xlsx) template for bulk employee imports."""

    permission_classes = [IsHRManager]

    @extend_schema(tags=["Employees"], summary="Download Employee Import Template (.xlsx)")
    def get(self, request):
        content = generate_employee_template_xlsx()
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="employees_import_template.xlsx"'
        return response


class EmployeeImportView(APIView):
    """Bulk import employee records from CSV or Excel (.xlsx) files."""

    permission_classes = [IsHRManager]
    parser_classes = [MultiPartParser]

    @extend_schema(tags=["Employees"], summary="Bulk Import Employees (CSV/XLSX)")
    def post(self, request):
        if not request.user.organization_id:
            return Response(
                {"detail": "No organization assigned."}, status=status.HTTP_400_BAD_REQUEST
            )
        upload = request.FILES.get("file")
        if not upload:
            return Response(
                {"detail": "Upload a CSV or XLSX file under 'file'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if upload.size > 5 * 1024 * 1024:
            return Response(
                {"detail": "File size exceeds 5 MB limit."}, status=status.HTTP_400_BAD_REQUEST
            )
        try:
            parsed = parse_tabular_employees(upload.name, upload.read())
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        summary = import_employees_for_org(request.user.organization, parsed)
        return Response(summary, status=status.HTTP_200_OK)


class EmployeeViewSet(TenantScopedViewSetMixin, viewsets.ModelViewSet):
    """Tenant-isolated CRUD, search, filtering, and profile endpoints for employees."""

    queryset = Employee.objects.select_related(
        "department", "team", "branch", "manager", "profile"
    ).prefetch_related("employment_history")
    serializer_class = EmployeeSerializer
    permission_classes = [
        require_roles(UserRole.ORG_ADMIN, UserRole.HR_MANAGER, read_only_authenticated=True)
    ]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["department", "team", "branch", "employment_status"]
    search_fields = ["first_name", "last_name", "email", "employee_code", "job_title"]
    ordering_fields = ["last_name", "years_of_experience", "availability_percentage", "created_at"]

    @action(
        detail=False, methods=["get", "patch"], permission_classes=[permissions.IsAuthenticated]
    )
    def me(self, request):
        """Get or update the authenticated employee's own record & profile."""
        org = self.get_tenant_organization()
        employee = Employee.objects.filter(organization=org, user=request.user).first()
        if not employee:
            employee = Employee.objects.filter(organization=org, email=request.user.email).first()
        if not employee:
            return Response(
                {"detail": "No employee record is linked to your account."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.method == "GET":
            return Response(EmployeeSerializer(employee, context={"request": request}).data)

        profile, _ = EmployeeProfile.objects.get_or_create(
            employee=employee, defaults={"organization": org}
        )
        profile_payload = request.data.get("profile", request.data)
        serializer = EmployeeProfileSerializer(profile, data=profile_payload, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(EmployeeSerializer(employee, context={"request": request}).data)

    @action(
        detail=True,
        methods=["get", "post"],
        permission_classes=[
            require_roles(
                UserRole.ORG_ADMIN,
                UserRole.HR_MANAGER,
                UserRole.EMPLOYEE,
                read_only_authenticated=True,
            )
        ],
    )
    def history(self, request, pk=None):
        """List or add employment history entries for an employee."""
        employee = self.get_object()
        if request.method == "GET":
            entries = employee.employment_history.all()
            return Response(EmploymentHistorySerializer(entries, many=True).data)

        if (
            request.user.role == UserRole.EMPLOYEE
            and employee.user_id != request.user.id
            and employee.email != request.user.email
        ):
            return Response(
                {"detail": "Employees may only modify their own employment history."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = EmploymentHistorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry = EmploymentHistory.objects.create(
            organization=employee.organization,
            employee=employee,
            **serializer.validated_data,
        )
        return Response(EmploymentHistorySerializer(entry).data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["post"],
        url_path="upload-resume",
        parser_classes=[MultiPartParser],
        permission_classes=[
            require_roles(
                UserRole.ORG_ADMIN,
                UserRole.HR_MANAGER,
                UserRole.EMPLOYEE,
            )
        ],
    )
    def upload_resume(self, request, pk=None):
        """Securely validate and store a PDF or DOCX resume for an employee."""
        employee = self.get_object()
        if (
            request.user.role == UserRole.EMPLOYEE
            and employee.user_id != request.user.id
            and employee.email != request.user.email
        ):
            return Response(
                {"detail": "Employees may only upload their own resume."},
                status=status.HTTP_403_FORBIDDEN,
            )
        upload = request.FILES.get("file")
        try:
            safe_name, file_type, raw_bytes, sha256_hex = validate_resume_file(upload)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        doc = ResumeDocument.objects.create(
            organization=employee.organization,
            employee=employee,
            file=upload,
            original_filename=safe_name,
            file_type=file_type,
            file_size_bytes=len(raw_bytes),
            sha256_hash=sha256_hex,
            verification_status=ResumeVerificationStatus.PENDING,
        )
        return Response(
            {
                "id": str(doc.id),
                "original_filename": doc.original_filename,
                "file_type": doc.file_type,
                "file_size_bytes": doc.file_size_bytes,
                "sha256_hash": doc.sha256_hash,
                "verification_status": doc.verification_status,
            },
            status=status.HTTP_201_CREATED,
        )
