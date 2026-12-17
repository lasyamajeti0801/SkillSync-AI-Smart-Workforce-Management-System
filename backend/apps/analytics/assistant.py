"""Permission-aware semantic retrieval assistant for skills, training, and org policies."""

from __future__ import annotations

from typing import Any

from ai_engine.skill_analysis.embeddings import SkillEmbeddingEngine
from apps.accounts.models import UserRole
from apps.employees.models import Employee
from apps.training.models import TrainingCourse

from .models import OrganizationPolicyDocument


class PermissionAwareWorkforceAssistant:
    """Answers workforce, skill, training, and policy queries enforcing RBAC & tenant boundaries."""

    RESTRICTED_TERMS = ("salary", "compensation", "payroll", "terminate", "termination", "ssn")

    def __init__(self, embedding_engine: SkillEmbeddingEngine | None = None):
        self.engine = embedding_engine or SkillEmbeddingEngine()

    def answer_query(self, user, query: str) -> dict[str, Any]:
        org = user.organization
        clean_q = query.strip()
        lower_q = clean_q.lower()

        if any(term in lower_q for term in self.RESTRICTED_TERMS):
            return {
                "answer": (
                    "Access Notice: SkillSync AI never retrieves compensation, payroll, or "
                    "termination decisions. Contact HR directly for confidential personnel inquiries."
                ),
                "sources": [],
                "restricted": True,
            }

        sources: list[dict[str, Any]] = []
        answer_parts: list[str] = []

        # 1. Permission-aware policy retrieval
        docs = OrganizationPolicyDocument.objects.filter(organization=org)
        permitted_docs = [
            doc for doc in docs if not doc.allowed_roles or user.role in doc.allowed_roles
        ]
        if permitted_docs:
            scored_docs = [
                (
                    self.engine.cosine_similarity(clean_q, f"{d.title} {d.category} {d.content}"),
                    d,
                )
                for d in permitted_docs
            ]
            scored_docs.sort(key=lambda pair: pair[0], reverse=True)
            top_score, top_doc = scored_docs[0]
            if top_score >= 0.15 or "policy" in lower_q or "leave" in lower_q or "remote" in lower_q:
                snippet = top_doc.content[:280].strip()
                answer_parts.append(f"Policy ({top_doc.title}): {snippet}")
                sources.append(
                    {
                        "source_type": "policy",
                        "id": str(top_doc.id),
                        "title": top_doc.title,
                        "relevance": round(top_score, 3),
                    }
                )

        # 2. Employee skill & training retrieval (scoped to caller or org leadership)
        emp = (
            Employee.objects.filter(organization=org, user=user)
            .prefetch_related("employee_skills__skill")
            .first()
        )
        if emp and ("skill" in lower_q or "my " in lower_q or "gap" in lower_q):
            skill_list = [
                f"{es.skill.name} (L{es.proficiency_level})"
                for es in emp.employee_skills.all()
            ]
            answer_parts.append(
                f"Your recorded skills ({emp.employee_code}): "
                + (", ".join(skill_list) if skill_list else "None recorded yet.")
            )
            sources.append(
                {
                    "source_type": "employee_profile",
                    "id": str(emp.id),
                    "title": f"{emp.full_name} Skill Inventory",
                    "relevance": 1.0,
                }
            )

        if "train" in lower_q or "course" in lower_q or "learn" in lower_q:
            courses = list(TrainingCourse.objects.filter(organization=org, is_active=True)[:5])
            if courses:
                titles = ", ".join(f"{c.code} ({c.title})" for c in courses)
                answer_parts.append(f"Available active courses: {titles}.")
                for c in courses[:3]:
                    sources.append(
                        {
                            "source_type": "training_course",
                            "id": str(c.id),
                            "title": f"{c.code}: {c.title}",
                            "relevance": 0.9,
                        }
                    )

        # 3. Organization summary only for authorized leadership roles
        if (
            user.role
            in (
                UserRole.SUPER_ADMIN,
                UserRole.ORG_ADMIN,
                UserRole.HR_MANAGER,
                UserRole.PROJECT_MANAGER,
                UserRole.TRAINING_COORDINATOR,
            )
            and ("workforce" in lower_q or "headcount" in lower_q or "summary" in lower_q)
        ):
            total_emp = Employee.objects.filter(organization=org).count()
            answer_parts.append(f"Organization active headcount snapshot: {total_emp} employee(s).")
            sources.append(
                {
                    "source_type": "workforce_directory",
                    "id": str(org.id),
                    "title": f"{org.name} Directory Metrics",
                    "relevance": 0.95,
                }
            )

        if not answer_parts:
            answer_parts.append(
                "I can assist with your skill inventory, recommended courses, career paths, and "
                "organization policies you are authorized to view. Try asking about 'training courses' "
                "or a specific policy topic."
            )

        return {
            "answer": " ".join(answer_parts),
            "sources": sources,
            "restricted": False,
        }
