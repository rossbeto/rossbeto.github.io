# Portfolio card: py-fastapi

<!-- Local card (data/projects.yml, mode: local). -->

## Title
py-fastapi: async FastAPI service with API conventions

## Pitch
A FastAPI service where the boring production details are already decided: errors, health, config, tracing and the container.
- Generated from the `py-fastapi` template of my catalog, on top of the shared `py-base` foundation.
- Async SQLAlchemy 2 and Alembic on Postgres 18, behind a repository port with an in-memory fake for tests.
- The example is a small notes API (create, list, get, update, archive) plus a server-rendered HTML page.
- `make ci` includes Testcontainers Postgres, a real uvicorn server, a Docker build and a smoke test of the image.

## Media
- Run: `make up` starts app, Postgres and migrations on `http://127.0.0.1:14100`.
- API: `POST /api/v1/notes` returns `201` with a `Location` header; `GET /api/v1/notes?limit=20&offset=0`.
- Health: `GET /healthz` (liveness, with the build version), `GET /readyz` (`503` when the database does not answer).
- Errors: every one is `application/problem+json` (RFC 9457).

## Highlights
**API conventions**
- Routes live under `/api/v1/…`; the request and response schemas are separate from the domain on purpose.
- Input schemas use `extra="forbid"`: an unknown field is a `422`, not silently ignored.
- Paging is bounded: `limit` 1 to 100, `offset` 0 or more.
- Domain errors map to problem types: `note-not-found` (404), `note-archived` (409), `invalid-note` (422), `validation` (422 with the field errors).
- A `500` shows the exception locally and nothing in deployed environments.
- Archiving is idempotent: archiving an archived note changes nothing; editing one is a `409`.
- `/openapi.json` and `/docs` exist only when `DOCS_ENABLED=true`: never in prod.
- The HTML page uses plain forms with POST/redirect/GET, no JavaScript, so browser tests can drive it.

**What changes per environment**

| | local | ci / stg | prod |
|---|---|---|---|
| API docs | on | on | off |
| Logs | console | JSON | JSON |
| `DB_PASSWORD` | none (trust auth on 127.0.0.1) | `secretsmanager:` reference | `secretsmanager:` reference |
| URLs and CORS | 127.0.0.1 | https only, no `*` | https only, no `*` |
| DB pool | 5 | 5 | 10 |

**Details that matter**
- `create_app()` is a factory: tests pass an in-memory repository, production gets the SQL one.
- The app refuses to start in a deployed environment when the database password was not injected.
- `/healthz` checks nothing on purpose; `/readyz` runs `SELECT 1`. Both are left out of the access log and of tracing.
- Every log line carries `env`, `service`, `version` and the current `trace_id`.
- OpenTelemetry spans for FastAPI and SQLAlchemy; they are exported over OTLP only when an endpoint is set.
- Integration tests run migrations down and up and check that the schema matches the models.
- The image is multi-stage with uv: non-root user 10001, a read-only root file system and a `HEALTHCHECK`.
- Compose drops all capabilities, sets `no-new-privileges` and binds every port to 127.0.0.1.

**Lessons**
- API schemas and domain objects are kept apart on purpose: the public contract can stay stable while the rules change.
- Liveness and readiness answer different questions, so they are two endpoints, and only readiness touches the database.
- An app factory with an injectable repository keeps most tests fast and free of any database.
- Spans are created even without an exporter, so trace ids are always in the logs.
- Plain HTML forms with POST/redirect/GET make the page easy to test from a browser and to use without JavaScript.

## Tech stack
Python 3.14 · FastAPI · Pydantic · async SQLAlchemy 2 · asyncpg · Alembic · PostgreSQL 18 · uvicorn · Jinja2 · OpenTelemetry · structlog · Docker Compose · Testcontainers · pytest · mypy strict · basedpyright · import-linter · ruff · uv

## Links
- Repository: https://github.com/rossbeto/prj_py_fastapi
- README: [README](https://github.com/rossbeto/prj_py_fastapi/blob/main/README.md)
