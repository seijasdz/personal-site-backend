# CMD Portfolio Backend

Production-grade backend platform for the CMD Portfolio.

## Architecture

- Modular Monolith
- Vertical Slice Architecture
- Ports & Adapters
- CQRS Lite

## Requirements

- Python 3.13
- [uv](https://docs.astral.sh/uv/)

## Project Structure

```text
src/
├── core/
│   ├── config/
│   └── logging/
├── shared/
│   └── health/
├── modules/
├── infra/
│   └── database/
├── presentation/
│   └── health/
└── main.py

tests/
├── unit/
├── integration/
└── e2e/
```

## Development Setup

Install dependencies once:

```bash
uv sync --group dev
```

### Run locally

Follow these steps in order every time you bring up the project:

```text
cp .env.example .env
        ↓
docker compose up
        ↓
alembic upgrade head
        ↓
seed dev admin (first time only)
        ↓
uvicorn
```

**1. Environment**

```bash
cp .env.example .env
```

Adjust values in `.env` if needed.

**2. JWT keys**

Generate Ed25519 keys before starting the backend (required for auth):

```bash
mkdir -p config/jwt

openssl genpkey -algorithm Ed25519 \
  -out config/jwt/signing.pem

openssl pkey \
  -in config/jwt/signing.pem \
  -pubout \
  -out config/jwt/verifying.pem
```

**3. Infrastructure**

```bash
docker compose up
```

**4. Database schema**

Apply migrations to create tables:

```bash
uv run alembic upgrade head
```

**5. Dev admin user (first time only)**

Set seed credentials in `.env` (or export them), then run:

```bash
# Add to .env:
# SEED_ADMIN_EMAIL=admin@example.com
# SEED_ADMIN_PASSWORD=your-dev-password
# SEED_ADMIN_DISPLAY_NAME=Dev Admin          # optional
# SEED_ADMIN_ROLE=superadmin                 # optional: superadmin, admin, editor

uv run python scripts/seed_dev_admin.py
```

The script is idempotent: it skips creation if the email already exists. For local development only — do not use in production.

**6. Application**

```bash
uv run uvicorn main:app --reload
```

Stop local infrastructure when finished:

```bash
docker compose down
```

## Configuration

Application settings are loaded through `core.config.load_settings()`.

Supported environment variables:

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Application display name | `CMD Portfolio Backend` |
| `APP_ENV` | Runtime environment (`local`, `development`, `staging`, `production`, `test`) | `local` |
| `DEBUG` | Debug mode flag | Derived from `APP_ENV` |
| `LOG_LEVEL` | Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) | `INFO` |
| `DATABASE_URL` | PostgreSQL connection URL. Accepts `postgresql+asyncpg://`, `postgresql://`, or `postgres://`; normalized to async SQLAlchemy format at startup | Required |
| `CORS_ALLOWED_ORIGINS` | Comma-separated browser origins allowed for CORS (e.g. `http://localhost:3000` or `https://portfolio.example.com,https://admin.example.com`) | Required |
| `JWT_SIGNING_KEY` | Ed25519 private key PEM content | Required unless `JWT_SIGNING_KEY_PATH` is set |
| `JWT_VERIFYING_KEY` | Ed25519 public key PEM content | Required unless `JWT_VERIFYING_KEY_PATH` is set |
| `JWT_SIGNING_KEY_PATH` | Path to Ed25519 private key PEM file | Required unless `JWT_SIGNING_KEY` is set |
| `JWT_VERIFYING_KEY_PATH` | Path to Ed25519 public key PEM file | Required unless `JWT_VERIFYING_KEY` is set |
| `STORAGE_*` | S3-compatible object storage settings | Required |

Settings are validated at startup. Invalid configuration is rejected before the application boots.

## Production configuration

Production behaviour is controlled entirely through environment variables. No deployment-specific values are hardcoded in the application.

Set `APP_ENV=production` and provide production values for all required settings. Copy `.env.example` as a starting point, then override:

| Variable | Local example | Production example |
|---|---|---|
| `APP_ENV` | `local` | `production` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | `https://portfolio.seijasdz.com,https://admin.seijasdz.com` |
| `STORAGE_ENDPOINT` | `http://localhost:9000` | `https://<account-id>.r2.cloudflarestorage.com` |
| `STORAGE_USE_SSL` | `false` | `true` |

Storage credentials and database URL must also be set for the target environment.
The bucket must already exist before the application starts.

### JWT secrets

JWT keys can be supplied in two provider-agnostic ways. Precedence:

1. `JWT_SIGNING_KEY` and `JWT_VERIFYING_KEY` (PEM content in environment variables)
2. `JWT_SIGNING_KEY_PATH` and `JWT_VERIFYING_KEY_PATH` (PEM files on disk)
3. Startup failure if neither source is complete

**Local development** — generate key files and reference them by path:

```bash
mkdir -p config/jwt
openssl genpkey -algorithm Ed25519 -out config/jwt/signing.pem
openssl pkey -in config/jwt/signing.pem -pubout -out config/jwt/verifying.pem
```

**Production / containers** — inject PEM content as secrets (no files in the image):

```env
JWT_SIGNING_KEY="-----BEGIN PRIVATE KEY-----
...
-----END PRIVATE KEY-----"
JWT_VERIFYING_KEY="-----BEGIN PUBLIC KEY-----
...
-----END PUBLIC KEY-----"
```

Works with Docker secrets, Kubernetes secrets, and any platform that injects
multiline environment variables. Do not commit key material to the repository.

When PEM environment variables are set, path variables are ignored.

See `docs/reports/backend-production-deployment-audit.md` for the full deployment checklist.

## Production deployment

The backend runs in any container platform that supplies environment variables.
No deployment provider is hardcoded.

### Prerequisites

1. PostgreSQL database reachable from the container
2. S3-compatible object storage bucket (pre-created)
3. Ed25519 JWT keys via `JWT_SIGNING_KEY` / `JWT_VERIFYING_KEY` or mounted PEM files
4. Database schema applied (see [Migrations](#migrations-1))

The application does **not** run migrations at startup.

### Startup command

Canonical production command:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
```

| Flag / variable | Purpose |
|---|---|
| `--host 0.0.0.0` | Bind on all interfaces inside the container |
| `PORT` | HTTP port injected by the platform; defaults to `8000` when unset |
| No `--reload` | Hot reload is for local development only |

A [Procfile](Procfile) at the repository root declares the same command for
platforms that read it (Heroku, Railway, Render, and others).

Local production-style smoke test:

```bash
PORT=8080 uv run uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
```

### Required environment variables

Set at minimum:

| Variable | Notes |
|---|---|
| `APP_ENV` | `production` |
| `DATABASE_URL` | See below |
| `CORS_ALLOWED_ORIGINS` | Comma-separated frontend origins |
| `STORAGE_*` | S3-compatible storage credentials |
| `JWT_SIGNING_KEY` / `JWT_VERIFYING_KEY` | Ed25519 PEM content (preferred in production) |
| `JWT_SIGNING_KEY_PATH` / `JWT_VERIFYING_KEY_PATH` | Alternative: mounted PEM files |

### DATABASE_URL

The application accepts three equivalent PostgreSQL URL forms:

| Input | Normalized to |
|---|---|
| `postgresql+asyncpg://user:pass@host:5432/db` | unchanged |
| `postgresql://user:pass@host:5432/db` | `postgresql+asyncpg://...` |
| `postgres://user:pass@host:5432/db` | `postgresql+asyncpg://...` |

Normalization happens in `core.config.database.validate_database_url` during
settings load. No wrapper scripts or provider-specific code is involved.

Other drivers (for example `postgresql+psycopg2://`) are rejected.

## Logging

Structured logging is configured through `core.logging.configure_logging()`.

Application loggers are accessed through `core.logging.get_logger()`.

Logging behavior is driven by existing settings:

- `APP_ENV` selects the output renderer
- `LOG_LEVEL` controls the minimum log level

## Database

The async database engine is created through `infra.database.create_engine()`.

The async session factory is created through `infra.database.create_session_factory()`.

Engine and session creation use `DATABASE_URL` from the centralized settings system.

Database connectivity is verified through `infra.database.check_database_health()`.

## Health

Operational health is exposed at `GET /health`.

The endpoint reports database connectivity using the existing infrastructure health check.

## Docker Compose

Local development infrastructure is provided through `docker-compose.yml`.

Services:

| Service | Image | Host Port | Purpose |
|---|---|---|---|
| `postgres` | `postgres:17-alpine` | `5432` | PostgreSQL database |
| `minio` | `minio/minio:RELEASE.2022-12-02T19-19-22Z` | `9000`, `9001` | Object storage |

Default connection URLs in `.env.example` align with these services.

Persistent data is stored in named volumes `postgres_data` and `minio_data`.

## CI

GitHub Actions validates the project on every push and pull request.

The workflow runs:

- Ruff
- Pyright
- Pytest
- Alembic configuration validation

Workflow file: `.github/workflows/ci.yml`

## Migrations

Database migrations are managed with Alembic.

Migration files live in `migrations/versions/`.

Alembic reads `DATABASE_URL` from the centralized settings system (including
the same URL normalization as the application).

### Production migration workflow

| Question | Answer |
|---|---|
| When do migrations run? | Before the application starts, or as a separate deploy step |
| Who runs them? | The deployment pipeline or operator — not the application process |
| Does startup run migrations? | No |

Apply migrations explicitly:

```bash
uv run alembic upgrade head
```

Run this command:

- on first deploy to create the schema
- on every deploy that includes new migration files
- before starting or restarting application containers

If the application starts against a database that has not been migrated, the
first database query will fail because tables do not exist.

Run unit tests:

```bash
uv run pytest tests/unit/core/config tests/unit/core/logging tests/unit/infra/database tests/unit/presentation/health tests/unit/migrations
```

## License

Private — CMD Portfolio
