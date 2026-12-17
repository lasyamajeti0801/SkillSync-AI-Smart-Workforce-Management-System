"""Validation tests for production Docker Compose, Nginx proxy, and CD workflow files."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_production_compose_and_nginx_configs_are_valid():
    compose_path = ROOT / "infrastructure" / "docker-compose.prod.yml"
    data = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
    assert "services" in data
    for svc in ("postgres", "redis", "backend", "celery_worker", "celery_beat", "frontend"):
        assert svc in data["services"]
    assert data["services"]["backend"]["environment"]["DJANGO_DEBUG"] == "false"

    nginx_text = (ROOT / "infrastructure" / "nginx" / "prod.conf").read_text(encoding="utf-8")
    assert "location /api/" in nginx_text
    assert "location /ws/" in nginx_text
    assert "X-Frame-Options" in nginx_text

    deploy_yaml = yaml.safe_load(
        (ROOT / "infrastructure" / "ci" / "deploy.yml").read_text(encoding="utf-8")
    )
    assert "jobs" in deploy_yaml
