# API Change Impact & Failure Detection Platform

Monitors APIs, detects failures and breaking schema changes, and shows which app modules are affected.

## Setup

1. Install Docker Desktop and start it.
2. Copy `.env.example` to `.env` if `.env` does not exist.
3. Run `docker compose up -d --build`
4. Run `docker compose exec backend python manage.py migrate`
5. Open http://localhost:8000/api/health/

Checks run on their own every minute. Watch them with `docker compose logs -f worker beat`.
Alert emails arrive in Mailpit at http://localhost:8025, not in a real inbox.

### Frontend

1. Install Node.js 22 or newer.
2. Run `cd frontend`, then `npm install` and `npm run dev`
3. Open http://localhost:5173
