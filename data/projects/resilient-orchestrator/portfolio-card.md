# Portfolio card: resilient-orchestrator

<!-- Local card (data/projects.yml, mode: local). -->

## Title
resilient-orchestrator: sagas over unreliable services

## Pitch
One partner call creates an account in four unreliable downstream services, with no distributed transaction, and the lab shows how to keep that correct.
- A saga engine records each step before calling out, treats "I don't know whether it committed" as a real `UNKNOWN` state, and compensates only what it knows succeeded.
- A transactional outbox, one confirming relay and inbox consumers carry the events over RabbitMQ.
- A level-triggered reconciler repairs what compensation could not.
- A seeded simulator (`fleet`) lies, stalls and duplicates on demand, behind Toxiproxy.
- A scorecard removes one resilience pattern at a time to show what each one is worth.
- Status: all 15 planned phases done. A lab: fictional domain, simulated services, numbers from one laptop.

## Media
- `make test`: the fast suite with no Docker and no real time, including 2 000 seeded simulation worlds.
- `uv run orchlab sim --seed 42 --profile hostile --trace`: one simulated world, step by step.
- `make up` then `scripts/demo_post.sh demo-key-0001 c-1`: `POST /v1/accounts` answers 201, or 202 with an operation if slower.
- `make kill-worker`: SIGKILL one of the two workers; the other resumes its sagas after the lease.
- `uv run orchbench run metastable-brownout`: about 35 min, five profiles times three repetitions, then `orchbench report` writes the scorecard and charts.

## Highlights
**Saga engine and deterministic simulation**
- A pure decider, write-ahead intent, `UNKNOWN` as a state, and leases fenced by an epoch on the database clock.
- 2 000 seeded fault schedules on every test run (100 000 on demand), checked against eight invariants.
- Bug hunts remove one guard at a time: each removal lets the simulator find a seed that breaks an invariant.
- The simulation found two design bugs during development, and a float bug in the virtual clock.

**Messaging and repair**
- 0 lost and 0 duplicated events through a broker restart, a consumer kill, an SMTP outage and a relay crash.
- The classic bugs are reproduced on purpose: ack before processing, no publisher confirms, transient messages.
- The reconciler uses two sightings, re-checks and owner checks, and converges from hand-made damage.

**Measured, including where I was wrong**

| Scenario | Result |
|---|---|
| 20 s brownout, full resilient profile | recovered in 2 of 3 runs (about 10 s) |
| Same, without the circuit breaker | never recovered in 3 of 3 runs |
| Profile sending idempotency keys the downstream ignores | 37 duplicates; 0 once the engine probes before retrying |

- The metastable failure was not the retry storm I predicted (1.00 attempts per call). Attempts that outlived their caller's deadline filled the client's connection pool. The refuted prediction is kept in the findings.

**Other parts**
- `reskit`: a stdlib-only resilience library with one fixed order: deadline, retry and budget, breaker, bulkhead, attempt timeout.
- Client certificates issued at runtime and used over mutual TLS without touching a disk (memfd).
- 18 import-linter contracts enforce the layers; a check fails the build on ad-hoc retries outside the one retrying layer.
- 29 reproduced failure modes in a catalogue, each with a hypothesis, numbers and a fix.

**Lessons**
- Treat "unknown outcome" as a state: resolve it by probing, don't guess.
- Retry in exactly one layer; a deadline turns a minutes-long worst case into a number you choose.
- Write predictions down before a benchmark run; the interesting result was the one that disagreed.
- In production I would use Temporal and CDC, but keep the idempotency and `UNKNOWN` resolution logic.

## Tech stack
Python 3.14 · asyncio · FastAPI · PostgreSQL 18 · SQLAlchemy 2 · psycopg 3 · Alembic · RabbitMQ 4 (quorum queues) · Valkey · httpx · Toxiproxy · OpenTelemetry · Jaeger · Prometheus · Grafana · k6 · hypothesis · import-linter · uv · Docker Compose · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
