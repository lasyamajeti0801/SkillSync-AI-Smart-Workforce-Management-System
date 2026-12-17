# SkillSync AI – Smart Workforce Management System

Enterprise multi-tenant SaaS platform combining workforce management, skill intelligence, NLP resume extraction, semantic employee-project matching, constraint-based resource optimization, training recommendations, and explainable ML workforce forecasting.

## Architecture Overview

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS, Shadcn UI patterns, Redux Toolkit, React Router, Axios, Recharts
- **Backend**: Python 3.13, Django 6.1, Django REST Framework, Django Channels (WebSockets), Celery, Redis, `drf-spectacular` (OpenAPI 3)
- **Database**: PostgreSQL with normalized multi-tenant schema, migrations, and composite indexing
- **AI / ML Engine**:
  - `spaCy` / boundary NLP pipeline for resume parsing and entity extraction
  - `Sentence Transformers` / deterministic semantic embeddings for skill representation
  - `Cosine Similarity` for explainable employee-project matching
  - `K-Means` for employee skill cohort clustering
  - `Content-Based Filtering` & `Random Forest` for personalized training recommendations and urgency prediction
  - `XGBoost` for department workforce demand forecasting
  - `SHAP` (`TreeExplainer`) for model feature-attribution explainability
  - `Google OR-Tools` (`SCIP` MILP) for constraint-based multi-project resource optimization
- **Security & Governance**: JWT access + refresh rotation, RBAC across 6 roles, strict tenant isolation middleware, DRF API rate limiting, HTTP security headers, and immutable audit logging
- **DevOps & Quality**: Docker, Docker Compose (dev + prod), Nginx proxy, Pytest, Vitest, Playwright, verified database backup/restore scripts

## Six Independent User Roles

1. **Super Administrator** – Platform-wide tenant, subscription, system health, security monitoring
2. **Organization Administrator** – Organization profile, branches, departments, retention settings, permissions catalog
3. **HR Manager** – Workforce dashboard, employee directory, skill gap heatmaps, certifications, analytics, PDF/Excel reports
4. **Project Manager** – Projects, milestones/tasks, AI candidate ranking, OR-Tools optimization, human allocation approvals
5. **Employee** – Profile & AI resume verification, skill assessments, course recommendations, learning paths, internal jobs, performance goals, AI assistant
6. **Training Coordinator** – Training catalog, enrollments, completion tracking, effectiveness analytics, scheduled sessions

## Quick Start

See [Installation Guide](docs/INSTALLATION.md) for local and Docker Compose commands.

## Documentation Index

- [System Architecture](docs/ARCHITECTURE.md)
- [Installation Guide](docs/INSTALLATION.md)
- [User Manual](docs/USER_MANUAL.md)
- [Administrator Manual](docs/ADMIN_MANUAL.md)
- [Developer Guide](docs/DEVELOPER_GUIDE.md)
- [API Overview](docs/API_OVERVIEW.md)
- [Database ER Diagram](docs/DATABASE_ERD.md)
- [AI Models & Evaluation](docs/AI_MODELS.md)
- [Dataset & Template Guide](docs/DATASET_GUIDE.md)
- [Security Documentation](docs/SECURITY.md)
- [Backup & Recovery Runbook](docs/BACKUP_RECOVERY.md)
- [Production Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [CI/CD Setup](docs/CI_CD_SETUP.md)
- [100-PR Roadmap](docs/ROADMAP.md) & [Pull Request Tracker](docs/PR_TRACKER.md)
