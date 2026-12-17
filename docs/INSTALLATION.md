# SkillSync AI – Installation & Setup Guide

## 1. Prerequisites
- Python 3.13+
- Node.js 22+ & npm
- Docker & Docker Compose v2 (for containerized PostgreSQL + Redis + Celery + Nginx)
- Git 2.40+

## 2. Environment Configuration
1. Clone the repository:
   ```bash
   git clone https://github.com/lasyamajeti0801/SkillSync-AI-Smart-Workforce-Management-System.git
   cd SkillSync-AI-Smart-Workforce-Management-System
   ```
2. Copy `.env.example` to `.env` and adjust secrets (`DJANGO_SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`, `CELERY_BROKER_URL`).

## 3. Local Development Setup

### Backend & AI Engine
```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
cd backend
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Docker Compose (Full Stack)
```bash
docker compose up --build
```
- Frontend UI: `http://localhost:5173` (or `http://localhost:80` in Compose)
- OpenAPI Swagger UI: `http://localhost:8000/api/docs/`
- Health Check: `http://localhost:8000/api/v1/health/`
