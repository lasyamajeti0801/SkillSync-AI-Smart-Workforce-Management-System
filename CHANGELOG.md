# Changelog

All notable changes to **SkillSync AI – Smart Workforce Management System** are documented in this file.

## [1.0.0] - 2026-12-17

### Added
- **Multi-Tenant Foundation & Auth (PRs 001–020)**: Custom UUID User model, 6 independent RBAC roles, JWT access + refresh token rotation, session revocation, password reset, strict tenant isolation middleware, and Super/Org Admin dashboards.
- **Workforce & Org Structure (PRs 021–030)**: Employees, profiles, employment history, departments, teams, interactive org hierarchy chart, bulk CSV/Excel import + template, and Employee/HR views.
- **Skill Inventory & Timed Assessments (PRs 031–040)**: Centralized skill categories & library, proficiency matrix heatmap, MCQ technical assessments with countdown timers, auto-scoring, and skill upgrades.
- **AI Resume Parser & Skill Gap Engine (PRs 041–050)**: Magic-byte validated PDF/DOCX uploads, NLP skill/qualification/experience extraction, normalization, semantic embeddings, and gap visualization.
- **Projects, Matching & OR-Tools Optimization (PRs 051–060)**: Projects, milestones, tasks, availability workload tracking, cosine similarity matching, Google OR-Tools SCIP allocation optimizer, and mandatory human manager approval workflow.
- **Training LMS & Certifications (PRs 061–070)**: Course catalog, Training Coordinator dashboard, self-enrollment, content-based course recommendations, progressive learning paths, completion sync, feedback, certification verification, and Celery expiry reminders.
- **Performance, Intelligence & Careers (PRs 071–080)**: Performance KPIs/goals/reviews, anonymous feedback & pulse surveys, workforce feature preprocessing, K-Means clustering, Random Forest training predictor, XGBoost demand forecasting, SHAP TreeExplainer explanations, career paths/roadmaps, and `AIModelVersion` evaluation registry.
- **Enterprise Features (PRs 081–090)**: Internal job portal & applications, permission-aware AI Workforce Assistant, Django Channels WebSocket notifications, preference-aware email alerts, HR & Analytics dashboards, ReportLab PDF + OpenPyXL Excel reports, immutable `AuditLog` middleware/signals, and system health + retention endpoints.
- **Quality, Security & Production Readiness (PRs 091–100)**: Responsive drawer containment, persistent light/dark themes, toast/skeleton/error UX states, WCAG keyboard navigation, DRF rate limiting + HTTP hardening headers, O(1) analytics query optimization + composite indexes, Playwright E2E specs, SHA-256 verified backup/restore scripts, production Docker Compose + Nginx configs, complete technical & user manuals, and v1.0.0 verification report.
