# API Overview & OpenAPI Documentation

SkillSync AI exposes a versioned REST API under `/api/v1/` documented using OpenAPI 3.0 via `drf-spectacular`.

## Interactive Documentation Endpoints

- **OpenAPI 3 Schema (YAML/JSON)**: `GET /api/schema/`
- **Swagger UI**: `GET /api/docs/`
- **ReDoc**: `GET /api/redoc/`

## API Conventions

- **Authentication**: JWT Bearer tokens (`Authorization: Bearer <token>`) configured in Phase 2.
- **Multi-Tenancy**: All tenant-scoped resources enforce strict isolation by the authenticated user's `organization_id`.
- **Pagination**: Standard page-number pagination (`page`, `page_size`, default 20 items per page).
- **Filtering & Ordering**: Uniform `django-filter`, `search`, and `ordering` query parameters across list endpoints.
