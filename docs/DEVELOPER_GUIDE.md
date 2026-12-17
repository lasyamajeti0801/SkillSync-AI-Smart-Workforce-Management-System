# SkillSync AI – Developer Guide

## Codebase Conventions
- **Backend**: Django 6.1 + DRF + Channels + Celery under `backend/apps/*`. Format and lint with `ruff check backend ai_engine scripts`.
- **AI Engine**: Independent domain modules under `ai_engine/` (`resume_parser`, `skill_analysis`, `employee_matching`, `recommendations`, `forecasting`, `optimization`, `explainability`).
- **Frontend**: React 19 + TypeScript strict mode (`tsc --noEmit` / `tsc -b`), ESLint v9, Tailwind CSS, Redux Toolkit, Recharts, Vitest, and Playwright.

## Running Automated Checks

```bash
# Python lint & tests
.venv/Scripts/python -m ruff check backend ai_engine scripts
cd backend && ../.venv/Scripts/python -m pytest -q
cd .. && .venv/Scripts/python -m pytest ai_engine/tests -q

# Frontend checks
cd frontend
npm run typecheck
npm run lint
npm test
npx playwright test --list
npm run build
```

## DRF & Frontend Architectural Notes
- Always register specific ViewSet router prefixes and explicit `path(...)` routes BEFORE `router.register("", ...)` so UUID detail routes do not shadow sub-routes.
- Avoid synchronous `setState` inside `useEffect`; initialize `loading` state as `true` and update asynchronously inside promise callbacks with an `active` cancellation flag.
