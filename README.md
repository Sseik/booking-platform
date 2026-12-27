# Booking Platform

A multi-tenant appointment booking system. Businesses such as salons, clinics and tutors publish their services and staff schedules; clients book a free time slot online.

> **Status:** in development. The roadmap below shows what is finished.

## What makes it interesting

- **No double bookings.** Overlaps are rejected by a PostgreSQL exclusion constraint, so the guarantee holds under concurrent requests.
- **Tenant isolation.** Every query is scoped to a business, and tests check that one business cannot reach another's data.
- **Correct time zones.** Schedules are defined in the business's local time, and bookings are stored in UTC.

## Planned stack

| Area | Technology | Used for |
|---|---|---|
| Backend | Python, Django, Django REST Framework | Domain logic, admin, REST API |
| Database | PostgreSQL | Bookings, constraints, transactions |
| Cache and broker | Redis | Slot availability cache, Celery broker |
| Background work | Celery, Celery Beat | Confirmations, reminders, expiring holds |
| API contract | drf-spectacular (OpenAPI) | API docs, generated TypeScript client |
| Frontend | Next.js, TypeScript, Tailwind CSS, TanStack Query | Booking page, business dashboard |
| Tests | pytest, factory_boy, Playwright | Unit, API, concurrency and end-to-end tests |
| Quality | Ruff, mypy, pre-commit | Linting, formatting, type checks |
| Delivery | Docker Compose, GitHub Actions, Nginx | Local environment, CI, deployment |
| Monitoring | Sentry, structured logs | Errors and diagnostics |

## Architecture

```mermaid
flowchart LR
    Client[Browser] --> Next[Next.js]
    Client --> API[Django + DRF]
    Next --> API
    API --> PG[(PostgreSQL)]
    API --> Redis[(Redis)]
    Redis --> Worker[Celery worker]
    Beat[Celery Beat] --> Redis
    Worker --> PG
    Worker --> Mail[Email]
```

## Domain model

| Model | Purpose |
|---|---|
| `User` | Custom user model that logs in by email |
| `Business` | The tenant; has a time zone |
| `Membership` | Links a user to a business as owner or staff |
| `Service` | What can be booked: duration and price |
| `WorkingHours` | Weekly availability of a staff member |
| `Booking` | A client's time slot with a staff member, and its status |

## Roadmap

### 1. Core
- [x] Django project in `backend/`, managed with uv
- [x] Docker Compose with PostgreSQL
- [ ] Custom user model, created before the first migration
- [ ] Domain models, migrations and admin
- [ ] pytest, Ruff, mypy and pre-commit

### 2. API
- [ ] Authentication and role permissions
- [ ] CRUD for businesses, services, staff and working hours
- [ ] Filtering, pagination and throttling
- [ ] Tenant isolation tests
- [ ] OpenAPI schema and docs page
- [ ] CI running linters and tests

### 3. Booking engine
- [ ] Free slot calculation, including daylight saving changes
- [ ] Exclusion constraint against overlapping bookings
- [ ] Booking, cancelling and rescheduling
- [ ] Test that sends concurrent requests for the same slot

### 4. Background work
- [ ] Confirmation emails and reminders with Celery
- [ ] Temporary holds that expire
- [ ] Availability cache with invalidation

### 5. Frontend
- [ ] Next.js app in `frontend/`
- [ ] TypeScript client generated from the OpenAPI schema
- [ ] Server-rendered public booking page
- [ ] Login and business dashboard with a calendar
- [ ] Playwright test of the full booking flow

### 6. Release
- [ ] Production Docker images
- [ ] Deployed demo with seeded data
- [ ] Sentry and structured logs
- [ ] Screenshots, demo link and setup instructions in this README

## Design decisions

Significant choices are recorded in `docs/decisions/`: the context, the decision and its trade-offs.
