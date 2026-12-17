"""Validation tests for docker-compose.yml multi-service orchestration."""

import yaml
from django.conf import settings


def test_docker_compose_defines_all_core_services():
    compose_path = settings.PROJECT_ROOT / "docker-compose.yml"
    data = yaml.safe_load(compose_path.read_text(encoding="utf-8"))

    services = data["services"]
    expected = {
        "postgres",
        "redis",
        "backend",
        "celery_worker",
        "celery_beat",
        "ai_engine",
        "frontend",
    }
    assert expected.issubset(services.keys())

    assert "healthcheck" in services["postgres"]
    assert "healthcheck" in services["redis"]
    assert services["backend"]["depends_on"]["postgres"]["condition"] == "service_healthy"
    assert services["backend"]["depends_on"]["redis"]["condition"] == "service_healthy"
    assert "postgres_data" in data["volumes"]
    assert "redis_data" in data["volumes"]
    assert "skillsync_net" in data["networks"]
