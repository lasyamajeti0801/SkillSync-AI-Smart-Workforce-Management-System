# System Architecture

SkillSync AI follows a modular three-tier SaaS architecture with strict multi-tenant data isolation:

1. **Presentation Layer (`frontend/`)**: React + TypeScript SPA with role-based dashboards, interactive skill matrices, Recharts analytics, and WebSocket notifications.
2. **Application & API Layer (`backend/`)**: Django + DRF REST APIs (`/api/v1/...`), JWT auth, RBAC permissions, Channels WebSocket consumers, and Celery async workers.
3. **AI & Optimization Engine (`ai_engine/`)**: Independent Python modules for resume NLP extraction, semantic skill embeddings, cosine matching, K-Means clustering, Random Forest / XGBoost forecasting, SHAP explainability, and Google OR-Tools resource allocation.
4. **Data Layer**: PostgreSQL relational store with tenant foreign keys (`organization_id`), composite indexes, and Redis cache/broker.
