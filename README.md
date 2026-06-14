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
│   ├── database/
│   ├── redis/
│   └── taskiq/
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
| `DATABASE_URL` | PostgreSQL connection URL (SQLAlchemy format) | Required |
| `REDIS_URL` | Redis connection URL (`redis://` or `rediss://`) | Required |
| `TASKIQ_BROKER_URL` | Taskiq broker URL (`redis://` or `rediss://`) | Required |

Settings are validated at startup. Invalid configuration is rejected before the application boots.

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

## Redis

The async Redis client is created through `infra.redis.create_redis_client()`.

Client creation uses `REDIS_URL` from the centralized settings system.

Redis connectivity is verified through `infra.redis.check_redis_health()`.

## Taskiq

The Taskiq broker is created through `infra.taskiq.create_taskiq_broker()`.

Broker creation uses `TASKIQ_BROKER_URL` from the centralized settings system.

## Health

Operational health is exposed at `GET /health`.

The endpoint reports database and Redis connectivity using existing infrastructure health checks.

## Docker Compose

Local development infrastructure is provided through `docker-compose.yml`.

Services:

| Service | Image | Host Port | Purpose |
|---|---|---|---|
| `postgres` | `postgres:17-alpine` | `5432` | PostgreSQL database |
| `redis` | `redis:7-alpine` | `6379` | Redis cache and messaging |

Default connection URLs in `.env.example` align with these services.

Persistent data is stored in named volumes `postgres_data` and `redis_data`.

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

Alembic reads `DATABASE_URL` from the centralized settings system.

Run unit tests:

```bash
uv run pytest tests/unit/core/config tests/unit/core/logging tests/unit/infra/database tests/unit/infra/redis tests/unit/infra/taskiq tests/unit/presentation/health tests/unit/migrations
```

## License

Private — CMD Portfolio
