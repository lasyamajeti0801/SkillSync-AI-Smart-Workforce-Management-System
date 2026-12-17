# Contributing to SkillSync AI

Thank you for contributing to **SkillSync AI – Smart Workforce Management System**.

## Branching & Pull Request Workflow

1. Sync `main`: `git switch main && git pull --ff-only origin main`
2. Create a descriptive branch (`feature/XXX-short-name`, `fix/XXX-short-name`, `test/XXX-short-name`, `docs/XXX-short-name`).
3. Keep each PR focused on a single independently reviewable feature, fix, test suite, or documentation improvement.
4. Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `ci:`, `chore:`.
5. Run linting, unit/integration tests, and build checks before opening a PR.
6. Fill out `.github/PULL_REQUEST_TEMPLATE.md` completely, including actual test results.

## Code Standards

- **Backend & AI Engine**: PEP 8 via `ruff`, typed interfaces, docstrings on modules/classes/public functions, strict tenant isolation on all tenant-scoped queries.
- **Frontend**: Strict TypeScript (`tsc --noEmit`), ESLint, accessible semantic HTML, responsive design, light/dark theme tokens.
- **Security**: Never commit `.env`, secrets, private resumes, or real PII. Use synthetic demo datasets only.
