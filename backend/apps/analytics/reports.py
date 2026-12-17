"""Downloadable enterprise PDF workforce report generation via ReportLab."""

from __future__ import annotations

import io
from typing import Any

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
