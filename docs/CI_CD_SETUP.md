# CI/CD Setup Guide

The GitHub Actions continuous integration pipeline is defined in `infrastructure/ci/ci.yml`.

## Jobs Included

1. **backend-ci**: Installs `backend/requirements.txt`, runs `ruff check backend ai_engine`, runs `python manage.py check`, and runs `pytest --cov=apps --cov=config --cov-report=term-missing`.
2. **frontend-ci**: Installs Node dependencies via `npm ci`, runs `npm run typecheck`, `npm run lint`, `npm test`, and `npm run build`.
3. **compose-validate**: Validates `docker-compose.yml` via `docker compose config -q`.

## Activating on GitHub

GitHub requires an OAuth token with the `workflow` scope (or a fine-grained PAT with `Workflows: Read and write`) to push files under `.github/workflows/`.

```bash
gh auth refresh -s workflow
mkdir -p .github/workflows
cp infrastructure/ci/ci.yml .github/workflows/ci.yml
git add .github/workflows/ci.yml && git commit -m "ci: activate GitHub Actions workflow" && git push
```
