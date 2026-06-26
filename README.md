# Timesheet API

A production-style FastAPI backend for managing employee attendance, work records, subsidiaries, sectors, and administrator workflows.

This project was built as a modular backend service for a timesheet platform. It focuses on clean API design, async database access, session-based authentication, role-based admin features, and a maintainable architecture that separates routing, business logic, data access, schemas, and persistence.

## Highlights

- Employee check-in and check-out workflow with active attendance state tracking
- Admin dashboard endpoint for operational timesheet statistics
- Employee management with create, update, delete, deactivate, search, sort, and pagination support
- Subsidiary and sector management for organizing employees across company structure
- Attendance record filtering by employee, date range, sort order, and pagination
- Cookie-based session authentication backed by Redis
- Forgot-password and reset-password flow
- SQLAlchemy async models with Alembic migrations
- Docker Compose setup for PostgreSQL, Redis, and Mailpit
- Layered backend structure with repositories, services, schemas, and API routers
- Static file support for uploaded employee signatures
- Centralized exception handling and CORS configuration

## Tech Stack

- Python 3.14+
- FastAPI
- SQLAlchemy async
- PostgreSQL
- Redis
- Alembic
- Pydantic
- APScheduler
- FastAPI Mail / Mailpit
- Docker Compose
- pytest
- uv

## Architecture

```text
app/
  api/              FastAPI routers and dependency wiring
  api/admin/        Admin-only resources for employees, sectors, records, dashboard
  config/           App settings and security helpers
  db/               Database session, Redis client, seed script
  exceptions/       Custom exception definitions
  models/           SQLAlchemy ORM models
  repositories/     Data access layer
  schemas/          Pydantic request and response models
  services/         Business logic
  static/           Static downloadable files

alembic/            Database migration environment and versions
uploads/            Uploaded employee signature files
tests/              Test structure for auth, unit, service, and integration coverage
```

The project follows a service/repository pattern:

- Routers handle HTTP concerns, validation dependencies, and response models.
- Services contain business rules such as authentication, attendance flow, and admin operations.
- Repositories isolate database queries.
- Schemas define API contracts with Pydantic.
- Models represent database tables with SQLAlchemy.

## Core API Areas

### Authentication

```http
POST /auth/login
POST /auth/logout
GET  /auth/me
POST /auth/forgot-password
POST /auth/reset-password
```

### Attendance

```http
POST /attendance/check-in
POST /attendance/check-out
GET  /attendance/state
GET  /attendance/states
```

### Admin Dashboard

```http
GET /dashboard/
```

### Employees

```http
GET    /employees/read
POST   /employees/add
PUT    /employees/edit/{id}
DELETE /employees/delete/{id}
PUT    /employees/deactivate/{id}
```

### Subsidiaries

```http
GET    /subsidiaries/read
POST   /subsidiaries/add
PUT    /subsidiaries/edit/{id}
DELETE /subsidiaries/delete/{id}
```

### Sectors

```http
GET    /sectors/read
POST   /sectors/add
PUT    /sectors/edit/{id}
DELETE /sectors/delete/{id}
GET    /sectors/{id}/users
```

### Attendance Records

```http
GET /record/employee/{id}
```

### Downloads and Health

```http
GET /downloads/rules
GET /health
```

## Getting Started

### Prerequisites

- Python 3.14+
- Docker Desktop
- uv

### 1. Clone the Repository

```bash
git clone <repository-url>
cd timesheet-python
```

### 2. Create the Virtual Environment

```bash
uv venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
uv sync
```

### 4. Configure Environment Variables

Create a `.env` file in the project root. Use `.env.example` as the reference for required values.

Typical configuration includes:

- Database connection settings
- Redis connection settings
- Session cookie settings
- Mail settings
- Frontend CORS origin

### 5. Start Infrastructure Services

```bash
docker compose up -d db redis mailpit
```

### 6. Run Migrations

```bash
uv run alembic upgrade head
```

### 7. Seed the Database

```bash
uv run -m app.db.seed
```

### 8. Run the API

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

Interactive API docs:

```text
http://localhost:8000/docs
```

## Running Tests

```bash
uv run pytest
```

## Code Quality

Run Ruff checks:

```bash
uv run ruff check .
```

## Docker

The project includes Docker support for local development infrastructure.

Start services:

```bash
docker compose up -d
```

Stop services:

```bash
docker compose down
```

## Database Migrations

Create a new migration:

```bash
uv run alembic revision --autogenerate -m "describe change"
```

Apply migrations:

```bash
uv run alembic upgrade head
```

Rollback one migration:

```bash
uv run alembic downgrade -1
```

## What I Focused On

- Designing a clean backend structure that is easy to extend
- Building async API endpoints with clear request and response contracts
- Separating HTTP, business, and persistence responsibilities
- Implementing authentication and admin-only access flows
- Supporting practical admin workflows such as search, sorting, pagination, and filtering
- Using migrations to manage database schema evolution
- Making the project runnable with Docker-backed development services

## Portfolio Summary

Timesheet API is a backend system for employee attendance management. It demonstrates practical backend engineering skills with FastAPI, PostgreSQL, Redis sessions, SQLAlchemy async, Alembic migrations, Docker-based services, layered architecture, and API design for real administrative workflows.

