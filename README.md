# School Management System

A school administration app: staff manage students, teachers, classes, levels,
subjects, teacher-subject assignments, attendance and termly results. It is a
Flask REST API with a Preact single-page frontend, backed by PostgreSQL.

It started as a system analysis and design group coursework and has since been
extended into a working application.

## Stack

| Layer    | What we use                                                        |
| -------- | ------------------------------------------------------------------ |
| Backend  | Flask, flask-restx (Swagger), flask-jwt-extended, psycopg2          |
| Database | PostgreSQL 14+ (default), MySQL 8.0 (alternate, see below)          |
| Frontend | Preact + TypeScript, Vite, MUI, axios, react-router-dom             |
| Tests    | pytest (backend), Jest + @testing-library/preact (frontend)         |

## Layout

```
backend/
  app/
    api/v1/        REST resources: auth, users, students, teachers, classes,
                   levels, subjects, teacher_subjects, attendance, exams, results
    models/        Data access objects, one module per table
    schemas/       marshmallow request/response schemas
    services/      Business logic used by the API resources
    authorization/ Role checks and permission policies
    config.py      Environment-driven config, including the database switch
  database.py      Connection pooling and query helpers
  init_db.py       Schema creation and seed data
  tests/           pytest suite (unit + integration)
frontend/
  src/pages/       One component per screen (Students, Teachers, Attendance, ...)
  src/components/  Shared navigation, loading and route guards
  src/api.ts       Axios client, base URL from VITE_API_BASE_URL
  src/auth.ts      Token storage and auth helpers
```

## Setup

Prerequisites: Python 3.11–3.13, Node 20.19+ (Vite 7), and a PostgreSQL 14+
server.
(The backend pins in `backend/requirements.txt` predate Python 3.14 and will not
build there.)

The database server is yours to provide. Anything that speaks PostgreSQL works
- a system service, or a cluster you create yourself on a spare port - as long
as the `postgres_*` values in `backend/.env` point at it. Keeping that server
running is outside this repository's job.

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # then edit the postgres_* values
python init_db.py               # create the database, tables and seed data
python run.py                   # http://localhost:5000
```

The API is served under `/api/v1` and its Swagger UI is at
<http://localhost:5000/api/v1/docs>.

### Frontend

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

`frontend/.env` sets `VITE_API_BASE_URL` (defaults to
`http://localhost:5000/api/v1`) and the dev server port.

## Tests

```bash
cd backend && pytest            # database-free smoke tests
cd frontend && npm test         # Jest
```

The integration and service tests need a running test database — copy
`backend/.env.example` to `backend/.env` and fill in the `TEST_DB_*` values.
Without one, those tests are skipped.

A group of modules in `backend/tests` still target the data model from before
results replaced exams and import symbols that no longer exist (`db`,
`ExamType`, `AttendanceStatus`), so they fail during collection. `conftest.py`
lists them in `collect_ignore_glob` with a TODO instead of deleting them. They
are excluded from the run, not passing — rewriting them is outstanding work.
The same is true of the skipped cases in `src/__tests__/Register.test.tsx`.

## Choosing a database

PostgreSQL is the default. `backend/app/config.py` reads `DATABASE_TYPE` and
picks the matching connection settings:

```env
DATABASE_TYPE=postgres   # or mysql
```

With `postgres`, the `postgres_*` variables in `.env` are used; with `mysql`,
the `DB_*` variables are used instead. Nothing else in the app changes.

## Status

Working: JWT login and registration, role-based access, CRUD for students,
teachers, classes, levels, subjects and teacher-subject links, attendance
recording (single and bulk), and result entry.

Known gaps: the test suite is stale in places, tokens are kept in
`localStorage` with no refresh flow, and error handling in the API modules is
broad. These are tracked as issues in the repository.
