# API Change Impact & Failure Detection Platform

Portfolio project for a fresher developer job search. It monitors API endpoints, detects failures and JSON schema changes, and tells the user which module of their app a change can break.

Full structure and weekly plan: `docs/API-Impact-Platform-Structure.pdf`.

## How to work with me

- Talk to me in simple Hinglish. Keep all code, comments, commit messages and UI text in English.
- Build one step at a time. Finish the current week and pass its check before starting the next.
- Before each step, say in 2-3 lines what you will build and why. After it, tell me how to test it.
- I must be able to explain this code in interviews. Prefer simple, readable code, and explain the important parts.
- At the end of each week, give me 5 interview questions about what we built.
- Ask me before adding a library or changing the tech stack.

## Stack

- Backend: Python 3.12, Django 5.2, Django REST Framework, JWT (simplejwt)
- Database: MySQL 8.4 locally, TiDB Cloud Starter on the live site
- Background jobs: Celery + Celery Beat + Redis
- Frontend: React (Vite), JavaScript, Bootstrap, Axios, React Router, Recharts
- Tests: Pytest
- Everything must run on free plans

## Commands

- Start: `docker compose up -d --build`
- Migrate: `docker compose exec backend python manage.py migrate`
- Test: `docker compose exec backend pytest`
- Logs: `docker compose logs -f backend`
- Frontend: `cd frontend`, `npm install`, `npm run dev`
- Health check: http://localhost:8000/api/health/

## Already done

- Docker Compose with MySQL, Redis and Django
- Django project and all app folders, registered in settings
- Custom `User` model that logs in with email, with its migration
- `/api/health/` endpoint and setup tests
- React app created with Vite and dependencies listed

Files that contain only a docstring starting with "Week N" are placeholders. The default Vite page is also still in place.

## Data models

- `accounts.User`: email, password
- `endpoints.Endpoint`: user, name, url, method, headers (encrypted), interval, is_active, next_check_at
- `endpoints.ImpactMapping`: endpoint, module_name, field_path
- `monitoring.CheckResult`: endpoint, status_code, response_time_ms, is_success, error, checked_at. Index on (endpoint, checked_at)
- `monitoring.Incident`: endpoint, started_at, resolved_at, reason
- `schemas.SchemaVersion`: endpoint, version, schema, schema_hash, created_at
- `schemas.SchemaChange`: endpoint, old_version, new_version, field_path, change_type, severity
- `alerts.AlertLog`: user, endpoint, alert_type, status, sent_at

## REST API

- POST `/api/auth/register/`, `/api/auth/login/`, `/api/auth/refresh/`
- GET, POST `/api/endpoints/`
- GET, PATCH, DELETE `/api/endpoints/{id}/`
- POST `/api/endpoints/{id}/check-now/`
- GET `/api/endpoints/{id}/results/`, `/api/endpoints/{id}/changes/`
- GET, POST `/api/endpoints/{id}/impacts/`
- GET `/api/incidents/`, `/api/analytics/summary/`

## Schema change rules

| Change | Result |
|---|---|
| Field removed | Breaking |
| Type changed | Breaking |
| Value was not null, now null | Warning |
| Integer became decimal | Warning |
| New field added | Safe |
| Only the value changed | No change |

Compare only successful (2xx) JSON responses. Do not save a new version when `schema_hash` is the same.

## Security rules

- Every query must return only the logged-in user's data.
- Block localhost, private and internal IPs when a URL is saved and again before each call. Do not follow redirects. The dummy API is the only exception, and only in development.
- Use a 10 second timeout for monitored calls.
- Never commit `.env`, passwords or API keys.

## Weekly plan

1. **Login and endpoint CRUD.** Register, login, refresh, Endpoint model and API. Also run migrations once against TiDB Cloud. Check: user A cannot see user B's endpoints.
2. **Monitoring.** Celery config, `worker` and `beat` services in Compose, CheckResult, Incident, URL validator, and a `run_due_checks` command that works without Celery. Open an incident after 2 failures in a row. Check: results appear automatically.
3. **Schema comparison.** Dummy API with an editable response, extractor, comparator, SchemaVersion, SchemaChange, tests for every rule. Check: removing `price` is saved as breaking.
4. **Impact and alerts.** ImpactMapping API, affected modules, email for down, recovered and breaking change. Mailpit locally, Brevo HTTP API live through django-anymail. Check: one email that names the affected module.
5. **React dashboard.** Login, Dashboard, Endpoints, Endpoint detail, Changes, Incidents. Include loading, empty and error states, and a mobile layout. Check: the full flow works in the browser.
6. **Free deployment.** React on Render Static Site. Django, Celery worker and Beat together in one Render Free Web Service through `backend/start.sh`, worker concurrency 1. Redis on Render Key Value, TiDB Cloud Starter over SSL, and GitHub Actions running `run_due_checks` every 30-60 minutes while the site sleeps. Check free plan limits again first. Then README, screenshots and a demo video.
