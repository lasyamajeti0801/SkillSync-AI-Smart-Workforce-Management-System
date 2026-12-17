# Production Deployment Guide

## Prerequisites
- Docker Engine 24+ and Docker Compose v2
- TLS termination (Cloud Load Balancer, Traefik, or Certbot mounted in front of Nginx port 80/443)
- Managed PostgreSQL 16 (or container volume) and Redis 7

## 1. Environment Hardening

Copy `.env.example` to `.env` and configure production secrets:

- Set `DJANGO_DEBUG=false`
- Generate a strong `DJANGO_SECRET_KEY` (64+ random bytes)
- Set `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` to your production domain(s)
- Configure `POSTGRES_PASSWORD`, `EMAIL_HOST`, and `CELERY_BROKER_URL`

With `DJANGO_DEBUG=false`, Django automatically enables `SECURE_HSTS_SECONDS=31536000`, `SESSION_COOKIE_SECURE=True`, and `CSRF_COOKIE_SECURE=True`.

## 2. Launching the Production Stack

```bash
docker compose -f infrastructure/docker-compose.prod.yml up -d --build
```

Services started:
1. `postgres` (with persistent `pgdata_prod` volume and `pg_isready` healthcheck)
2. `redis` (Channels pub/sub & Celery broker)
3. `backend` (auto-applies migrations, runs 4 ASGI Uvicorn workers on port 8000 for HTTP + WebSockets)
4. `celery_worker` & `celery_beat` (async email notifications & certification expiry reminders)
5. `frontend` (Nginx serving compiled Vite bundle and proxying `/api/` + `/ws/`)

## 3. Enabling GitHub Actions CD
Because the active development GitHub token excludes the `workflow` OAuth scope, CI/CD templates are stored in `infrastructure/ci/ci.yml` and `infrastructure/ci/deploy.yml`. To activate automated runs on GitHub:

```bash
mkdir -p .github/workflows
cp infrastructure/ci/*.yml .github/workflows/
git add .github/workflows && git commit -m "ci: activate GitHub Actions workflows" && git push
```

## 4. Rollback & Verification
- Verify `/api/v1/health/` and `/api/v1/organizations/system-health/` return `200 OK`.
- To roll back a release, restore pre-deploy snapshot via `scripts/restore_db.py` and redeploy the prior tagged image.
