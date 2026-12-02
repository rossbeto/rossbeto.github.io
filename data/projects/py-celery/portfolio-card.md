# Portfolio card: py-celery

<!-- Local card (data/projects.yml, mode: local). -->

## Title
py-celery: FastAPI producer and Celery worker on RabbitMQ

## Pitch
A Celery setup where a lost, duplicated or redelivered message never corrupts a job, because the state lives in Postgres and not in the broker.
- Generated from the `py-celery` template of my catalog, on top of the shared `py-base` foundation.
- A FastAPI producer, a Celery worker and beat on RabbitMQ, with job state in Postgres (SQLAlchemy 2 and Alembic).
- The same job model and pure domain rules as the catalog's Django template, without Django.
- Flower shows the workers and tasks locally; it is a local-only tool.

## Media
- Run: `make up` starts api, worker, beat, Flower, Postgres, RabbitMQ and migrations on 127.0.0.1 (API on port 14300).
- Create: `POST /api/v1/jobs` with `Idempotency-Key: k1` and `{"kind": "text.stats", "params": {"texts": ["one two", "three"]}}`.
- Follow: `GET /api/v1/jobs/<id>` (status, counts, progress %), `GET …/items` (one result per text).
- Worker: `celery -A sk_py_celery.worker:app worker -Q default,jobs`.

## Highlights
**Celery settings that matter**

| Setting | Value | Why |
|---|---|---|
| `task_acks_late` + `task_reject_on_worker_lost` | on | a crashed worker's message is delivered again |
| `worker_prefetch_multiplier` | 1 | one worker does not hoard long tasks |
| `task_soft_time_limit` / `task_time_limit` | 240 s / 300 s | a stuck task is stopped |
| `task_ignore_result`, no result backend | on | the state is in Postgres |
| serializer | JSON only | no pickle |
| queues | `default`, `jobs` | bulk work does not block housekeeping |

**Task semantics**
- One message per item on the `jobs` queue; the task first claims its item with `SELECT … FOR UPDATE SKIP LOCKED`.
- A duplicate or redelivered message finds the item claimed or finished and is skipped.
- The claim is a lease (`JOB_LEASE_SECONDS`, 360); a worker that dies loses it and the item runs again.
- The settings refuse to load if the lease is shorter than the hard time limit, or the soft limit is not below the hard one.
- The outcome and the job counters are written in one transaction that holds the job row lock, so the final status is set once, without chords.
- Work is sent only after the transaction that created it has committed.
- Beat runs `jobs.requeue_stale` every 60 s and re-sends items that are overdue or whose lease expired.

**Retries and idempotency**
- `RetryableError`, or any unexpected exception, retries with exponential backoff and full jitter, sent as a delayed message (`countdown`).
- `PermanentError` fails the item at once; the example kind uses it for bad params and texts over 100,000 characters.
- `POST …/retry` runs a failed job's failed items again, from attempt 1.
- Handlers must be idempotent; the example `text.stats` is a pure function of its payload, so running it twice is harmless.
- `Idempotency-Key` on job creation holds under concurrent requests (an integration test).

**Details that matter**
- Forked worker children drop the parent's database connections (`os.register_at_fork`).
- Deployed environments must use TLS to the broker (`BROKER_TLS=true`, so `amqps://` on port 5671) and the Celery executor; the settings and `make config-check` both enforce it.
- `DB_PASSWORD` and `BROKER_PASSWORD` are `secretsmanager:` references when deployed; the processes refuse to start without them.
- Worker concurrency is per environment: 2 locally and in ci, 4 in stg, 8 in prod.
- Integration tests use Testcontainers Postgres and RabbitMQ and a real Celery worker: concurrent workers, lease takeover, cancellation, lost messages re-sent.

**Lessons**
- The broker carries messages, Postgres keeps the truth: no result backend, and job state survives the broker.
- Claiming before working makes a duplicate or redelivered message harmless, so `acks_late` is safe to turn on.
- Time limits and leases have to agree: the settings require the lease to outlast the hard time limit.
- Separate queues keep bulk work from delaying housekeeping such as `requeue_stale`.
- JSON only, no pickle: what a message can contain is plain data.

## Tech stack
Python 3.14 · Celery · RabbitMQ 4 · Flower · FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL 18 · psycopg 3 · Pydantic · structlog · uvicorn · Docker Compose · Testcontainers · pytest · mypy strict · basedpyright · import-linter · uv

## Links
- Repository: https://github.com/rossbeto/prj_py_celery
- README: [README](https://github.com/rossbeto/prj_py_celery/blob/main/README.md)
