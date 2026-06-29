# Jobseeker — Career OS (V1: Job Application Tracker)

A full-stack job application tracker built to evolve into a broader **Career OS** (resume vault, cover letters, interview prep, networking, AI assistant, and more).

## Stack

| Layer | Technology |
|-------|------------|
| Frontend | Angular, Tailwind CSS, DaisyUI, Angular CDK |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL (Docker) |
| Auth | JWT (access in memory, refresh in httpOnly cookie) |

## Project structure

```
Jobseeker/
├── backend/          # FastAPI API
├── frontend/         # Angular SPA
├── docker-compose.yml
└── .env.example
```

## Quick start (M0)

### 1. Start PostgreSQL

```bash
docker compose up -d
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

Health check: http://localhost:8000/api/v1/health

Auth endpoints (M1):

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Returns access token; sets refresh httpOnly cookie |
| POST | `/api/v1/auth/refresh` | New access token (uses refresh cookie) |
| GET | `/api/v1/auth/me` | Current user (Bearer access token) |

### 3. Frontend

```bash
cd frontend
npm install
npm start
```

App: http://localhost:4200

## Development milestones

| Milestone | Scope |
|-----------|--------|
| M0 | Scaffolding |
| M1 | Auth backend (current) |
| M2 | Auth frontend + app shell |
| M3+ | See project architecture docs in chat / future ADRs |

## Career OS roadmap (post-V1)

V1 focuses on job applications. The architecture supports future modules without rewrites:

- Resume Vault (in progress in V1)
- Cover Letters
- Interview Prep
- Recruiter Contacts
- Networking
- Documents
- AI Assistant (`backend/app/ai/`)
