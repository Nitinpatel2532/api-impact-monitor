# API Change Impact & Failure Detection Platform

Monitors API endpoints, detects outages and breaking changes in their JSON responses, and tells you **which module of your app a change can break**.

**Live site:** https://api-impact-monitor.onrender.com

> It runs on free plans. If nobody has visited for a while, the server needs about a minute to wake up, so the first login can be slow.

![Dashboard with uptime, response time, checks per hour and recent breaking changes](docs/screenshots/dashboard.png)

## The problem

An API you depend on can still answer `200 OK` after a field was removed or its type changed. A normal uptime monitor sees nothing wrong, but your checkout page is broken.

This project compares the structure of each successful response with the last known one. If `data.price` changes from a number to text, you get an email that says: *Affected modules: Checkout page*.

## Features

- **Automatic checks** of GET and POST endpoints, at an interval you choose for each one
- **Schema change detection**, with every change rated as breaking, warning or safe
- **Impact mapping** from response fields to the modules of your app
- **Incidents** that open after 2 failures in a row and close on the next success
- **Email alerts** when an API goes down, recovers or has a breaking change
- **Dashboard** with uptime, response times and checks of the last 24 hours
- **Private accounts**: JWT login, and every user sees only their own data

## Screenshots

**Schema changes.** Old and new type, severity and affected modules

![List of schema changes with their severity and affected modules](docs/screenshots/changes.png)

**Endpoint details.** Uptime, charts and impact mapping

![Endpoint page with charts and the impact mapping form](docs/screenshots/endpoint-detail.png)

**Incidents.** When an API was down, for how long and why

![One open and one resolved incident](docs/screenshots/incidents.png)

**Mobile**

<img src="docs/screenshots/mobile.png" alt="Dashboard on a phone" width="280">

The screenshots show sample data.

## How it works

```mermaid
flowchart LR
    User([User]) --> React[React app]
    React -->|REST API and JWT| Django[Django REST Framework]
    Django --> DB[(MySQL / TiDB)]
    Beat[Celery Beat<br>every minute] --> Redis[(Redis queue)]
    Redis --> Worker[Celery worker]
    Worker -->|checks| API[Monitored APIs]
    Worker --> DB
    Worker -->|alerts| Mail[Brevo email]
    Actions[GitHub Actions<br>every 30 minutes] -->|checks| API
    Actions --> DB
    Actions -->|alerts| Mail
```

1. Celery Beat looks for due endpoints every minute and puts them in the queue.
2. The worker calls the API and saves the status code, response time and any error.
3. For a successful JSON response, it extracts the field paths and types and compares them with the last version.
4. Changes are matched with the impact mappings, and an alert is saved and emailed.

The free server sleeps when it is idle, and Celery stops with it. A GitHub Actions workflow then runs the same checks.

### Schema change rules

| Change | Result |
|---|---|
| Field removed | Breaking |
| Type changed | Breaking |
| Value was not null, now null | Warning |
| Integer became decimal | Warning |
| New field added | Safe |
| Only the value changed | No change |

## Design decisions

- **No double checks.** A run claims an endpoint by moving `next_check_at` forward in one database update. If Celery and GitHub Actions overlap, only one of them gets it.
- **Alerts are saved before they are sent.** They are stored together with the incident or change. If the email service is down, sending is tried again, up to 5 times.
- **Protection against SSRF.** Private and internal IPs are blocked when a URL is saved and again before each call. The request goes to the exact IP that was checked, and redirects are not followed.
- **Encrypted headers.** Request headers can hold API keys, so they are encrypted in the database.

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python 3.12, Django 5.2, Django REST Framework, JWT |
| Background jobs | Celery, Celery Beat, Redis |
| Database | MySQL 8.4 locally, TiDB Cloud on the live site |
| Frontend | React, Vite, Bootstrap, Recharts |
| Tests | Pytest, 196 tests |
| Hosting | Render, TiDB Cloud, Brevo, GitHub Actions |

## Run it locally

You need Docker Desktop and Node.js 22 or newer.

```bash
git clone https://github.com/Nitinpatel2532/api-impact-monitor.git
cd api-impact-monitor
cp .env.example .env
docker compose up -d --build
docker compose exec backend python manage.py migrate
```

Then start the frontend:

```bash
cd frontend
npm install
npm run dev
```

| What | Where |
|---|---|
| App | http://localhost:5173 |
| API health check | http://localhost:8000/api/health/ |
| Alert emails (Mailpit) | http://localhost:8025 |

Run the tests with `docker compose exec backend pytest`.

### Try a breaking change

The project includes a small dummy API whose response you can edit.

1. Create an account and add an endpoint with the URL `http://dummy-api.test:9000/products`.
2. Add an impact mapping: module `Checkout page`, field `data.price`.
3. Click **Check now** to save the first version.
4. Change `price` to text and drop the other fields. On Windows, run this in Git Bash:

   ```bash
   curl -X PUT http://localhost:9000/products -d '{"data": {"price": "100"}}'
   ```

5. Click **Check now** again. The change is on the **Changes** page, and the email arrives in Mailpit in about a minute.

`curl -X POST http://localhost:9000/reset` restores the first response.

## Known limits

- While the free server sleeps, checks run about every 30 minutes, even if the interval is shorter.
- An alert marked as sent was accepted by the email service. A later bounce is not tracked yet.
- Email addresses are not verified at registration.
