# Portfolio card: py-django

<!-- Local card (data/projects.yml, mode: local). -->

## Title
py-django: Django service with reusable Job/JobItem module

## Pitch
A Django service that turns one request into many units of background work, and finishes each job exactly once even when workers crash.
- Generated from the `py-django` template of my catalog, on top of the shared `py-base` foundation.
- Django 6 with a Django Ninja API on Postgres, the admin, a small HTML page and Celery on Redis.
- The `jobs` app is generic: a feature registers a job kind, `jobs` knows no feature (an import-linter contract).
- The same image runs `web` (uvicorn, ASGI), `worker`, `beat` and `migrate`.

## Media
- Run: `make up` starts web, worker, beat, Redis, Postgres and migrations on `http://127.0.0.1:14200`.
- Create: `POST /api/v1/jobs` with `Idempotency-Key: k1` and `{"kind": "notes.archive_old", "params": {"days": 30}}`.
- Follow: `GET /api/v1/jobs/<id>` (counts and progress %), `GET …/items?status=failed`, `POST …/cancel`, `POST …/retry`.
- Admin: jobs with progress, items inline, cancel and retry actions.

## Highlights
**How a job works**
- A job has a `kind`, `params` and one item per unit of work.
- A kind is an `ItemHandler`: `plan(params)` runs once and returns the payloads, `handle(payload)` runs per item.
- Job statuses: `pending → running → succeeded | failed | partially_failed | cancelled`. Every transition is checked against a table in the pure domain.
- `RetryableError` (or any unexpected exception) retries with exponential backoff and full jitter: base 2 s, cap 300 s, 3 attempts by default.
- `PermanentError` fails the item at once.
- Cancel: pending items are cancelled now; running items finish and still count.
- Retry: only a failed or partially failed job, and only its failed items, from attempt 1.

**Leases and SKIP LOCKED**
- An item is claimed with `SELECT … FOR UPDATE SKIP LOCKED` and leased to one worker (`JOB_LEASE_SECONDS`, 300).
- The handler runs outside any transaction, so a slow item holds no lock.
- The outcome and the job counters (`F()` updates) are written in one transaction that locks the job row first.
- So the final status is set exactly once, without Celery chords.
- A worker that outlived its lease finds the item taken over, and its outcome is dropped.
- A worker that dies loses its lease and the item runs again: handlers must be idempotent, and the example one is.

**Three executors, one port**

| `JOB_EXECUTOR` | How items run | Used for |
|---|---|---|
| `celery` | one task per item, `acks_late`, retries as delayed messages | this project |
| `db` | `manage.py run_job_worker` polls Postgres; the rows are the queue | no broker needed |
| `inline` | in process | unit tests |

**Details that matter**
- Work is enqueued with `transaction.on_commit`, so a worker never sees an item before it exists.
- Beat runs `jobs.requeue_stale` every 60 s to re-send items whose message may be lost; a duplicate is harmless because the task claims first.
- `Idempotency-Key` is a unique constraint on (`kind`, key): the same key returns the first job (`200`), other params are a `409`.
- A concurrent request with the same key that loses the race gets the winner's job, not an error.
- Integration tests on Postgres: four workers never run one item twice (60 items), an expired lease is taken over, concurrent finishes set the status once.
- Settings: `base.py` holds everything; ci, stg and prod change only HTTPS, secure cookies and HSTS (1 hour, 1 day, 1 year + preload).
- `SECRET_KEY`, `DB_PASSWORD` and `REDIS_PASSWORD` are `secretsmanager:` references when deployed; the app will not start without them.

**Lessons**
- Delivery is at least once and handlers are idempotent; exactly once is kept for the one thing that needs it, the final status.
- A lease instead of a long-held lock: the handler runs outside any transaction, and a dead worker's item comes back on its own.
- Locking the job row first gives one finisher at a time, which replaces Celery chords with a plain transaction.
- Enqueue on commit: a worker can never pick up an item that the database has not stored yet.
- The executor is a port, so the same services run on Celery, on a Postgres poller or inline in tests.

## Tech stack
Python 3.14 · Django 6.1 · Django Ninja · Celery · Redis 8 · PostgreSQL 18 · psycopg 3 · uvicorn · whitenoise · structlog · pydantic-settings · Docker Compose · Testcontainers · pytest · mypy strict (django-stubs) · basedpyright · import-linter · uv

## Links
- Repository: https://github.com/rossbeto/prj_py_django
- README: [README](https://github.com/rossbeto/prj_py_django/blob/main/README.md)
