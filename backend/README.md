# Backend — School Management API

Flask REST API for the school management system. See the [root README](../README.md)
for the project overview and full setup.

## Contributors

- Agaba Joshua
- Cash Frank
- Sam Gatabaazi

## Prerequisites

- Python 3.11–3.13
- PostgreSQL 14+ (default) or MySQL 8.0
- pip

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure the environment:

   ```bash
   cp .env.example .env
   ```

   `.env.example` documents every variable the app reads. It defaults to
   `DATABASE_TYPE=postgres`; set `DATABASE_TYPE=mysql` and fill in the `DB_*`
   values to use MySQL instead.

4. Create the schema and seed data:

   ```bash
   python init_db.py
   ```

5. Run the server:

   ```bash
   python run.py
   ```

   The API is served at `http://localhost:5000/api/v1` and Swagger UI at
   `http://localhost:5000/api/v1/docs`.

## Configuration

`app/config.py` holds all settings and reads them from `.env`:

- `DATABASE_TYPE` selects the `postgres_*` or `DB_*` block.
- `SECRET_KEY` and `JWT_SECRET_KEY` must be changed for anything other than
  local development.
- `CORS_ORIGINS` is a comma-separated list of allowed origins.
- `REDIS_URL` enables Redis-backed rate limiting; `memory://` keeps it
  in-process.

## Testing

```bash
pytest
```

The database-free smoke tests run everywhere. Integration and service tests
need a reachable test database; set `TEST_DB_*` in `.env` and they will run
instead of being skipped.

```bash
pytest -v
pytest --cov=app tests/
```

## Development guidelines

- Follow PEP 8.
- Add tests with new features.
- Use `fix:`, `feat:`, `chore:`-style commit prefixes.

## License

MIT — see [LICENSE](../LICENSE).
