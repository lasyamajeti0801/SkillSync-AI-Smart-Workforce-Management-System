"""Verification tests ensuring all required SkillSync AI manuals and docs exist."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_required_documentation_artifacts_exist():
    required = [
        ROOT / "README.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "SECURITY.md",
        ROOT / "docs" / "ARCHITECTURE.md",
        ROOT / "docs" / "INSTALLATION.md",
        ROOT / "docs" / "USER_MANUAL.md",
        ROOT / "docs" / "ADMIN_MANUAL.md",
        ROOT / "docs" / "DEVELOPER_GUIDE.md",
        ROOT / "docs" / "API_OVERVIEW.md",
        ROOT / "docs" / "DATABASE_ERD.md",
        ROOT / "docs" / "AI_MODELS.md",
        ROOT / "docs" / "DATASET_GUIDE.md",
        ROOT / "docs" / "SECURITY.md",
        ROOT / "docs" / "BACKUP_RECOVERY.md",
        ROOT / "docs" / "DEPLOYMENT_GUIDE.md",
        ROOT / "docs" / "ROADMAP.md",
        ROOT / "docs" / "PR_TRACKER.md",
    ]
    for path in required:
        assert path.exists(), f"Missing doc: {path}"
        assert len(path.read_text(encoding="utf-8").strip()) > 100
