# SkillSync AI – Smart Workforce Management System

Enterprise multi-tenant SaaS platform combining workforce management, skill intelligence, NLP resume extraction, semantic employee-project matching, constraint-based resource optimization, training recommendations, and explainable ML workforce forecasting.

## Architecture Overview

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS, Shadcn UI patterns, Redux Toolkit, React Router, Axios, Recharts
- **Backend**: Python 3.13, Django, Django REST Framework, Django Channels (WebSockets), Celery, Redis, drf-spectacular (OpenAPI 3)
- **Database**: PostgreSQL with normalized multi-tenant schema, migrations, and composite indexing
- **AI / ML Engine**:
  - `spaCy` / NLP pipeline for resume parsing and entity extraction
  - `Sentence Transformers` / semantic embeddings for skill representation
  - `Cosine Similarity` for employee-project matching
  - `K-Means` for employee skill clustering
  - `Content-Based Filtering` & `Random Forest` for training recommendations & prediction
  - `XGBoost` for workforce demand forecasting
  - `SHAP` for model prediction explainability
  - `Google OR-Tools` for constraint-based resource allocation
- **Security & Governance**: JWT authentication + refresh rotation, RBAC across 6 roles, tenant isolation middleware, API rate limiting, audit logging
- **DevOps & Quality**: Docker, Docker Compose, GitHub Actions CI, Pytest, Vitest, Playwright

## Repository Structure

```text
SkillSync-AI-Smart-Workforce-Management-System/
├── frontend/          # React + TypeScript + Vite SaaS application
├── backend/           # Django + DRF + Channels + Celery API server
├── ai_engine/         # Modular AI/ML services, pipelines, and evaluation
├── datasets/          # Synthetic demo datasets and CSV/Excel templates
├── docs/              # Architecture, manuals, ER diagrams, PR tracker
├── scripts/           # Operational, seed, backup, and validation scripts
├── infrastructure/    # Deployment, DB init, and reverse proxy configs
└── .github/           # CI/CD workflows, PR/issue templates
```

## Roles Supported

1. **Super Administrator** – Platform-wide tenant, subscription, security, and health governance
2. **Organization Administrator** – Organization profile, branches, departments, settings, and user administration
3. **HR Manager** – Employee lifecycle, skill gap analytics, certifications, and workforce planning
4. **Project Manager** – Projects, milestones, AI employee matching, and resource allocation approvals
5. **Employee** – Personal profile, resume verification, skill assessments, learning paths, and career portal
6. **Training Coordinator** – Courses, enrollments, completion analytics, and effectiveness tracking

## Quick Start

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and `.env.example` (added in Phase 1 setup PRs) for full local and Docker setup instructions.
