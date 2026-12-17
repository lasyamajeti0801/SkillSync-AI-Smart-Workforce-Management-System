"""Structural tests for Dockerfiles and Nginx configuration."""

from django.conf import settings


def test_backend_dockerfile_uses_non_root_and_healthcheck():
    dockerfile = (settings.PROJECT_ROOT / "backend" / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM python:3.13-slim" in dockerfile
    assert "USER skillsync" in dockerfile
    assert "EXPOSE 8000" in dockerfile
    assert "HEALTHCHECK" in dockerfile
    assert "config.asgi:application" in dockerfile


def test_frontend_dockerfile_and_nginx_spa_routing():
    dockerfile = (settings.PROJECT_ROOT / "frontend" / "Dockerfile").read_text(encoding="utf-8")
    nginx_conf = (settings.PROJECT_ROOT / "frontend" / "nginx.conf").read_text(encoding="utf-8")
    assert "FROM node:22-alpine" in dockerfile
    assert "FROM nginx:1.27-alpine" in dockerfile
    assert "try_files $uri $uri/ /index.html;" in nginx_conf
    assert "proxy_pass http://backend:8000/api/;" in nginx_conf
    assert "proxy_pass http://backend:8000/ws/;" in nginx_conf


def test_ai_engine_dockerfile_uses_non_root():
    dockerfile = (settings.PROJECT_ROOT / "ai_engine" / "Dockerfile").read_text(encoding="utf-8")
    assert "USER aiworker" in dockerfile
    assert "COPY ai_engine /app/ai_engine" in dockerfile
