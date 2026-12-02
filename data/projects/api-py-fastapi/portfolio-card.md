# Portfolio card: api-py-fastapi

<!-- Local card (data/projects.yml, mode: local). -->

## Title
api-py-fastapi: one API contract, Python and FastAPI member

## Pitch
A small Python API with every production habit in place, written so it can be compared line by line with the same API in four other languages.
- The first member of my "API family": one OpenAPI contract, implemented in Python, Go, Java, .NET and Rust.
- This member also set the shared rules: endpoints, config files, `make` targets, the contract test.
- FastAPI on uvicorn, SQLAlchemy Core on psycopg 3, Alembic, and Terraform for ECS Fargate in `infra/`.
- Generated from a template in my skeletons catalog.

## Media
- Start: `make up`, then `GET http://127.0.0.1:13100/api/v1/items?limit=2`.
- Bad input: `GET /api/v1/items?limit=0` returns `422` as `application/problem+json`.
- Contract: `make contract` runs the shared `tests/contract/api.hurl` against the running stack.
- One image, three commands: `python -m sk_api_py_fastapi serve | migrate | healthcheck`.

## Highlights
**What all five members share**
- Four endpoints: `/api/v1/ping` (no database), `/api/v1/items` (Postgres), `/healthz`, `/readyz` (2 s).
- Every error is an RFC 9457 problem. Never a stack trace.
- `X-Request-ID` is echoed back, or generated when missing.
- The same `contract/openapi.yaml`, the same hurl file, the same `make quick` / `make ci` targets.
- `serve` never migrates: several tasks starting at once must not race on the schema.
- Three modes: local compose, "localsim" (the ECS task definition run against a local AWS emulator), and cloud.

**The Python choices**

| Concern | Choice in this member |
|---|---|
| Server | uvicorn, run directly (no Gunicorn: ECS scales tasks) |
| Handlers | plain `def`, so blocking database calls run in FastAPI's thread pool |
| Database | SQLAlchemy Core on psycopg 3, raw `SELECT … LIMIT :limit` |
| Migrations | Alembic, `0001_items` creates the table and three seed rows |
| Settings | pydantic-settings, frozen, rules checked per `APP_ENV` |
| Layer rule | import-linter: two `forbidden` contracts in `pyproject.toml` |
| Image | `python:3.14-slim-trixie`, built with uv from the lock file, user 10001 |

**Details that matter**
- The pool is bounded: `pool_size` from `DB_POOL_MAX`, `max_overflow=0`, `pool_timeout=2`, `pool_pre_ping=True`.
- Connections open lazily: the app starts, and `/healthz` answers, while the database is down.
- A database failure becomes `DatabaseUnavailableError`, then a `503` problem, never a 500.
- `secretsmanager:`, `ssm:` or `env:` values are treated as "not set", so a placeholder can't pass as a password.
- In `ci`, `stg` and `prod` the app refuses to start without `DB_HOST`, with `DB_SSLMODE` below `require`, or with text logs.
- The domain module (`items.py`) imports no FastAPI, Starlette or Pydantic. import-linter fails the lint if it does.
- A unit test loads `contract/openapi.yaml` and checks FastAPI serves exactly its paths and methods.
- `/docs` is off in `prod`. The `Server` header is off too.
- Graceful stop: `timeout_graceful_shutdown=20`, inside the 30 s ECS gives before SIGKILL.
- The access log is one JSON line per request: method, path, status, `duration_ms`, `request_id`.

**Checks that keep it honest**
- `make lint`: ruff (lint and format), import-linter, deptry, `mypy --strict`.
- `make test`: in-process client with a fake repository, coverage at least 80 %, `filterwarnings = error`, 120 s timeout per test.
- `make test-int`: one Testcontainers Postgres for migrations, the query and readiness.

**Lessons**
- Run uvicorn directly, without Gunicorn: on ECS the platform scales tasks, so one process per container is enough.
- Plain `def` handlers beat `async def` with a blocking driver: FastAPI moves them to its thread pool, and the event loop never stalls.
- Keep migrations out of `serve`: when several tasks start at once, only a one-off `migrate` task touches the schema.
- Open database connections lazily: liveness (`/healthz`) stays independent of the database, readiness (`/readyz`) reports it.
- Treat a secret reference as "not set": a forgotten `secretsmanager:` placeholder stops the app at start instead of failing at the first query.

## Tech stack
Python 3.14 · FastAPI · uvicorn · Pydantic · pydantic-settings · SQLAlchemy 2.1 Core · psycopg 3 · Alembic · PostgreSQL 18 · pytest · Testcontainers · ruff · mypy strict · import-linter · hurl · Docker Compose · Terraform · AWS ECS Fargate · RDS · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_api_py_fastapi
- README: [README](https://github.com/rossbeto/prj_api_py_fastapi/blob/main/README.md)
