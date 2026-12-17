"""Tests validating GitHub Actions CI workflow configuration."""

import yaml
from django.conf import settings


def test_ci_workflow_defines_backend_frontend_and_compose_jobs():
    ci_path = settings.PROJECT_ROOT / "infrastructure" / "ci" / "ci.yml"
    workflow = yaml.safe_load(ci_path.read_text(encoding="utf-8"))

    jobs = workflow["jobs"]
    assert {"backend-ci", "frontend-ci", "compose-validate"}.issubset(jobs.keys())
    backend_steps = [step.get("run", "") for step in jobs["backend-ci"]["steps"]]
    assert any("ruff check" in cmd for cmd in backend_steps)
    assert any("pytest" in cmd for cmd in backend_steps)

    frontend_steps = [step.get("run", "") for step in jobs["frontend-ci"]["steps"]]
    assert any("npm run typecheck" in cmd for cmd in frontend_steps)
    assert any("npm run lint" in cmd for cmd in frontend_steps)
    assert any("npm test" in cmd for cmd in frontend_steps)
    assert any("npm run build" in cmd for cmd in frontend_steps)
