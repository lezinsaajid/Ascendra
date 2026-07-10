# Ascendra — Career OS

Ascendra is a full-stack Career OS that helps users organize every stage of their job search—from managing resumes and tracking applications to future AI-powered career assistance.

> **Current Version:** v0.1.0 (MVP)

---

# Tech Stack

| Layer | Technology |
|--------|------------|
| Frontend | Angular, Tailwind CSS, DaisyUI, Angular CDK |
| Backend | FastAPI, Python, SQLAlchemy, Alembic |
| Database | PostgreSQL (Neon / Local Docker) |
| Authentication | JWT Access Token + HTTPOnly Refresh Cookie |
| Storage | Local Uploads (Resume Vault) |
| Deployment | Railway (Backend), Vercel (Frontend) |

---

# Features

### Authentication

- User Registration
- User Login
- JWT Access Tokens
- HTTPOnly Refresh Token Authentication
- Automatic Token Refresh
- Logout
- Protected API Routes

### Resume Vault

- Upload resumes
- Rename resumes
- Delete resumes
- Download resumes
- Resume parsing endpoint

### Job Applications

- Create applications
- Edit applications
- Delete applications
- Track application status
- Activity timeline

### Dashboard

- Career statistics endpoint
- Application insights

---

# Project Structure

```text
Jobseeker/
├── backend/
│   ├── alembic/
│   ├── app/
│   └── uploads/
│
├── frontend/
│
├── docker-compose.yml
└── .env.example
```

---

# Local Development

## 1. Start PostgreSQL

```bash
docker compose up -d
```

---

## 2. Backend

```bash
cd backend

python -m venv .venv

source .venv/bin/activate     # macOS/Linux

pip install -e ".[dev]"

cp ../.env.example .env

alembic upgrade head

uvicorn app.main:app --reload
```

API

```
http://localhost:8000/docs
```

Health Check

```
GET /api/v1/health
```

---

## 3. Frontend

```bash
cd frontend

npm install

npm start
```

Application

```
http://localhost:4200
```

---

# Production Deployment

## Backend

Hosted on Railway.

Run database migrations before starting the application.

```bash
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## Frontend

Hosted on Vercel.

Configure the production environment:

```ts
apiUrl = "https://your-backend/api/v1"
```

---

# API Modules

## Authentication

| Method | Endpoint |
|----------|--------------------------|
| POST | `/api/v1/auth/register` |
| POST | `/api/v1/auth/login` |
| POST | `/api/v1/auth/refresh` |
| GET | `/api/v1/auth/me` |
| POST | `/api/v1/auth/logout` |

---

## Resume Vault

| Method | Endpoint |
|----------|----------------------------------------------|
| POST | `/api/v1/resumes/upload` |
| GET | `/api/v1/resumes` |
| GET | `/api/v1/resumes/{id}/download` |
| GET | `/api/v1/resumes/{id}/parse` |
| PATCH | `/api/v1/resumes/{id}` |
| DELETE | `/api/v1/resumes/{id}` |

---

## Applications

| Method | Endpoint |
|----------|----------------------------------------------|
| GET | `/api/v1/applications` |
| POST | `/api/v1/applications` |
| GET | `/api/v1/applications/{id}` |
| PATCH | `/api/v1/applications/{id}` |
| DELETE | `/api/v1/applications/{id}` |
| GET | `/api/v1/applications/{id}/activity` |

---

## Insights

| Method | Endpoint |
|----------|----------------------------|
| GET | `/api/v1/insights/stats` |

---

# Roadmap

- [x] Authentication
- [x] Resume Vault
- [x] Job Application Tracking
- [x] Dashboard Statistics
- [ ] Resume Parsing with AI
- [ ] Cover Letter Generator
- [ ] Interview Preparation
- [ ] Recruiter CRM
- [ ] Job Matching
- [ ] Networking Hub
- [ ] AI Career Coach
- [ ] Chrome Extension
- [ ] Mobile Application

---

# License

MIT License
