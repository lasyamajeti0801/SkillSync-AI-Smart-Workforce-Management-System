"""Downloadable enterprise PDF and Excel workforce report generation."""

from __future__ import annotations

import io
from collections.abc import Sequence
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_workforce_pdf_report(overview: dict[str, Any]) -> bytes:
    """Render a multi-section tenant workforce intelligence PDF report."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="SkillSync AI Workforce Report")
    styles = getSampleStyleSheet()
    elements = [
        Paragraph(
            f"SkillSync AI – Workforce Intelligence Report ({overview.get('organization_name', 'Organization')})",
            styles["Title"],
        ),
        Spacer(1, 12),
        Paragraph("Executive KPIs", styles["Heading2"]),
    ]

    cert = overview.get("certification_summary", {})
    kpi_rows = [
        ["Metric", "Value"],
        ["Total Active Employees", str(overview.get("total_employees", 0))],
        ["Departments", str(overview.get("department_count", 0))],
        ["Average Resource Utilization", f"{overview.get('average_utilization_pct', 0)}%"],
        ["Active Projects", str(overview.get("active_projects", 0))],
        ["Training Completion Rate", f"{overview.get('training_completion_rate', 0)}%"],
        ["Verified Certifications", str(cert.get("verified", 0))],
        ["Expired Certifications", str(cert.get("expired", 0))],
    ]
    kpi_table = Table(kpi_rows, colWidths=[260, 180])
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.extend([kpi_table, Spacer(1, 16), Paragraph("Department Comparison", styles["Heading2"])])

    dept_rows = [["Department", "Headcount", "Utilization %", "Avg Proficiency", "Active Projects"]]
    for dept in overview.get("department_comparison", []):
        dept_rows.append(
            [
                str(dept.get("department_name", "")),
                str(dept.get("headcount", 0)),
                f"{dept.get('utilization_pct', 0)}%",
                str(dept.get("avg_proficiency", 0)),
                str(dept.get("active_projects", 0)),
            ]
        )
    if len(dept_rows) == 1:
        dept_rows.append(["No department records yet", "0", "0%", "0", "0"])

    dept_table = Table(dept_rows, colWidths=[140, 75, 85, 95, 90])
    dept_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(dept_table)
    doc.build(elements)
    return buffer.getvalue()


def build_workforce_excel_report(
    overview: dict[str, Any], employee_rows: Sequence[dict[str, Any]] | None = None
) -> bytes:
    """Render a multi-sheet OpenPyXL workbook covering KPIs, departments, and utilization."""
    wb = Workbook()
    ws_kpi = wb.active
    ws_kpi.title = "Executive Overview"
    ws_kpi.append(["Metric", "Value"])
    for cell in ws_kpi[1]:
        cell.font = Font(bold=True)

    cert = overview.get("certification_summary", {})
    ws_kpi.append(["Organization", overview.get("organization_name", "")])
    ws_kpi.append(["Total Active Employees", overview.get("total_employees", 0)])
    ws_kpi.append(["Department Count", overview.get("department_count", 0)])
    ws_kpi.append(["Average Utilization (%)", overview.get("average_utilization_pct", 0)])
    ws_kpi.append(["Active Projects", overview.get("active_projects", 0)])
    ws_kpi.append(["Training Completion Rate (%)", overview.get("training_completion_rate", 0)])
    ws_kpi.append(["Verified Certifications", cert.get("verified", 0)])
    ws_kpi.append(["Expired Certifications", cert.get("expired", 0)])

    ws_dept = wb.create_sheet("Department Comparison")
    ws_dept.append(
        ["Department", "Headcount", "Utilization %", "Avg Proficiency", "Active Projects"]
    )
    for cell in ws_dept[1]:
        cell.font = Font(bold=True)
    for dept in overview.get("department_comparison", []):
        ws_dept.append(
            [
                dept.get("department_name", ""),
                dept.get("headcount", 0),
                dept.get("utilization_pct", 0),
                dept.get("avg_proficiency", 0),
                dept.get("active_projects", 0),
            ]
        )

    ws_emp = wb.create_sheet("Employees & Utilization")
    ws_emp.append(
        ["Employee Code", "Full Name", "Department", "Job Title", "Experience (Yrs)", "Availability %"]
    )
    for cell in ws_emp[1]:
        cell.font = Font(bold=True)
    for row in employee_rows or []:
        ws_emp.append(
            [
                row.get("employee_code", ""),
                row.get("full_name", ""),
                row.get("department_name", ""),
                row.get("job_title", ""),
                row.get("years_of_experience", 0),
                row.get("availability_percentage", 100),
            ]
        )

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
