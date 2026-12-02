# Portfolio card: py-flask

<!-- Local card (data/projects.yml, mode: local). -->

## Title
py-flask: Flask 3 service done the Flask way, on Postgres

## Pitch
The same service contract as my other Python templates, written the way Flask code is normally written rather than as FastAPI in disguise.
- Generated from the `py-flask` template of my catalog, on top of the shared `py-base` foundation.
- Same commands, same four environments, same container rules and the same notes example as the FastAPI template.
- The notes domain is the same pure module as in the FastAPI template; only the framework layer differs.
- Postgres 18 with Alembic migrations, served by gunicorn.

## Media
- Run: `make up` starts Postgres, migrations and the app on `http://127.0.0.1:14900`.
- API: `GET|POST /api/v1/notes`, `GET|PUT /api/v1/notes/<id>`, `POST /api/v1/notes/<id>/archive`.
- Health: `GET /healthz`, `GET /readyz` (`503` when the database does not answer).
- Smoke: `make smoke` runs the built image on ephemeral ports and checks readiness and a note round trip.

## Highlights
**What is idiomatic Flask here**
- An application factory, `create_app()`, which gunicorn calls directly: `gunicorn 'sk_py_flask:create_app()'`.
- Blueprints for the notes API and for health, registered in the factory.
- Flask-Smorest `MethodView` classes, with marshmallow schemas that validate the input and document the OpenAPI 3.1 spec.
- Flask-SQLAlchemy's `db.session`, initialised with `db.init_app(app)`, with `pool_pre_ping` on.
- Werkzeug's `<uuid:note_id>` URL converter instead of parsing ids by hand.
- `app.errorhandler` turns domain errors and every `HTTPException` into RFC 9457 problem details.
- Tests use Flask's test client against in-memory SQLite; the factory takes config overrides for that.

**The same contract as the other templates**

| | local | ci / stg | prod |
|---|---|---|---|
| `/openapi.json` | on | on | off |
| Logs | console | JSON | JSON |
| `DB_PASSWORD` | none (trust auth on 127.0.0.1) | `secretsmanager:` reference | `secretsmanager:` reference |
| `PUBLIC_BASE_URL` | 127.0.0.1 | https only | https only |

**Details that matter**
- Domain errors map to problem types: `note-not-found` (404), `note-archived` (409), `invalid-note` (422).
- Validation errors keep the field messages from marshmallow in an `errors` member.
- A `500` shows the exception locally and nothing in deployed environments.
- The service clamps page size to 100, whatever the query asks for.
- import-linter keeps the domain free of Flask, Flask-Smorest, SQLAlchemy and marshmallow, and the routes above the service.
- The app refuses to start in a deployed environment without an injected database password.
- The image runs as non-root user 10001 with a `HEALTHCHECK`; compose adds a read-only root file system, no capabilities and `no-new-privileges`.
- gunicorn runs 2 workers with 4 threads each.

**Lessons**
- The framework is the outer layer: the same pure domain runs under FastAPI and Flask, and only routes, schemas and storage change.
- Follow each framework's own idioms (factory, blueprints, Smorest, marshmallow) instead of copying another framework's style.
- One schema both validates the request and documents it in OpenAPI, so the two never drift apart.
- A factory that takes config overrides lets tests swap in SQLite without touching the code.
- The same commands, environments and container rules across templates mean one way to run and operate all of them.

## Tech stack
Python 3.14 · Flask 3.1 · Flask-Smorest · marshmallow · Flask-SQLAlchemy · SQLAlchemy 2 · Alembic · PostgreSQL 18 · psycopg 3 · gunicorn · pydantic-settings · structlog · Docker Compose · Testcontainers · pytest · mypy strict · import-linter · uv

## Links
- Repository: https://github.com/rossbeto/prj_py_flask
- README: [README](https://github.com/rossbeto/prj_py_flask/blob/main/README.md)
