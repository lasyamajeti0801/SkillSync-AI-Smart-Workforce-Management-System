"""Excel (.xlsx) and CSV bulk employee import, validation, and template generation."""

from __future__ import annotations

import csv
import io
from decimal import Decimal, InvalidOperation
from typing import Any

from openpyxl import Workbook, load_workbook

from .models import Department, Employee, EmployeeProfile, EmploymentStatus

TEMPLATE_COLUMNS = [
    "first_name",
    "last_name",
    "email",
    "job_title",
    "department_code",
    "employment_status",
    "years_of_experience",
    "availability_percentage",
]


def generate_employee_template_xlsx() -> bytes:
    """Build an Excel (.xlsx) import template with header row and example synthetic row."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"
    ws.append(TEMPLATE_COLUMNS)
    ws.append(
        [
            "Demo",
            "Engineer",
            "demo.engineer@example.org",
            "Software Engineer",
            "ENG",
            "active",
            3.5,
            100,
        ]
    )
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def parse_tabular_employees(filename: str, content: bytes) -> list[tuple[int, dict[str, Any]]]:
    """Parse CSV or XLSX bytes into 1-based row-indexed dictionaries."""
    lower = filename.lower()
    rows: list[tuple[int, dict[str, Any]]] = []

    if lower.endswith(".csv"):
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        for idx, row in enumerate(reader, start=2):
            cleaned = {
                str(k).strip().lower(): (v.strip() if isinstance(v, str) else v)
                for k, v in row.items()
                if k
            }
            rows.append((idx, cleaned))
        return rows

    if lower.endswith(".xlsx"):
        wb = load_workbook(filename=io.BytesIO(content), read_only=True, data_only=True)
        ws = wb.active
        iterator = ws.iter_rows(values_only=True)
        headers_raw = next(iterator, None)
        if not headers_raw:
            return []
        headers = [str(h).strip().lower() if h is not None else "" for h in headers_raw]
        for idx, vals in enumerate(iterator, start=2):
            if all(v is None or str(v).strip() == "" for v in vals):
                continue
            row_dict = {
                headers[i]: (vals[i].strip() if isinstance(vals[i], str) else vals[i])
                for i in range(min(len(headers), len(vals)))
                if headers[i]
            }
            rows.append((idx, row_dict))
        return rows

    raise ValueError("Unsupported file format. Upload a .csv or .xlsx file.")


def import_employees_for_org(
    organization, parsed_rows: list[tuple[int, dict[str, Any]]]
) -> dict[str, Any]:
    """Validate, detect duplicates, and create Employee records for a tenant organization."""
    existing_emails = set(
        Employee.objects.filter(organization=organization).values_list("email", flat=True)
    )
    dept_by_code = {d.code.upper(): d for d in Department.objects.filter(organization=organization)}

    created_count = 0
    skipped_count = 0
    errors: list[dict[str, Any]] = []
    seen_in_file: set[str] = set()

    for row_num, row in parsed_rows:
        first_name = str(row.get("first_name") or "").strip()
        last_name = str(row.get("last_name") or "").strip()
        email = str(row.get("email") or "").strip().lower()
        job_title = str(row.get("job_title") or "").strip()

        if not first_name or not last_name or not email or not job_title:
            skipped_count += 1
            errors.append(
                {
                    "row": row_num,
                    "email": email,
                    "error": "Missing required field (first_name, last_name, email, or job_title).",
                }
            )
            continue

        if email in existing_emails or email in seen_in_file:
            skipped_count += 1
            errors.append({"row": row_num, "email": email, "error": "Duplicate employee email."})
            continue

        dept_code = str(row.get("department_code") or "").strip().upper()
        department = dept_by_code.get(dept_code) if dept_code else None

        status_val = str(row.get("employment_status") or EmploymentStatus.ACTIVE).strip().lower()
        if status_val not in EmploymentStatus.values:
            status_val = EmploymentStatus.ACTIVE

        try:
            exp_val = Decimal(str(row.get("years_of_experience") or "0.0"))
        except (InvalidOperation, ValueError):
            exp_val = Decimal("0.0")

        try:
            avail_val = max(0, min(100, int(row.get("availability_percentage") or 100)))
        except (TypeError, ValueError):
            avail_val = 100

        emp = Employee.objects.create(
            organization=organization,
            first_name=first_name,
            last_name=last_name,
            email=email,
            job_title=job_title,
            department=department,
            employment_status=status_val,
            years_of_experience=exp_val,
            availability_percentage=avail_val,
        )
        EmployeeProfile.objects.create(organization=organization, employee=emp)
        seen_in_file.add(email)
        existing_emails.add(email)
        created_count += 1

    return {
        "created_count": created_count,
        "skipped_count": skipped_count,
        "errors": errors,
    }
