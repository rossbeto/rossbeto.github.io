# Portfolio card: python-io-concurrency-lab

<!-- Local card (data/projects.yml, mode: local). -->

## Title
python-io-concurrency-lab: one endpoint, every model

## Pitch
One I/O-bound Django endpoint, run under every common Python concurrency model and server, with the failures reproduced and the variants measured.
- The endpoint fans out to five downstream services and MySQL.
- It runs sequentially, on threads, on gevent and on asyncio, under gunicorn, uWSGI, uvicorn and granian.
- 28 hypothesis-driven experiments reproduce production failures, each with a verdict and numbers.
- Open-model k6 load tests compare each variant with a Little's Law prediction written before the run.
- Every chart and number in the docs is generated from committed result files.
- Status: phases 001-012 done, a v1.0.0 candidate. One laptop, one scenario: compare variants, not absolute numbers.

## Media
- `make sync test`: the fast suite, with no Docker and no network.
- `make lab E=slow-drip`: one experiment, recorded as JSON; `make lab-all` reruns all of them and regenerates the lab notebook.
- `make up V=wsgi-gevent`, then `curl 127.0.0.1:17080/api/v1/dashboard/42`: one variant behind nginx.
- `make demo-traces`: one request per variant from Jaeger, as a waterfall: the sequential staircase (238 ms) against the asyncio comb (61 ms).
- `make bench-quick`: a short open-model run of the served variant (after `make calibrate`).

## Highlights
**Failures reproduced and fixed**
- A read timeout is not a deadline: a 0.5 s read timeout let calls run 9 s against a dripping server; a deadline ended them at about 1 s in every model.
- A C MySQL driver blocks the gevent hub: 50 concurrent 100 ms queries took 5 s with mysqlclient, 0.1 s with PyMySQL.
- Django under gevent opens one DB connection per greenlet: 214 of 300 greenlets failed with error 1040; a bounded pool of 20 turned the errors into a queue.
- One slow optional dependency failed 80 % of requests through a shared client pool; a bulkhead sized with the pool brought it to 0.
- Thread pools and `gevent.spawn` drop the context: 6 orphan traces per request without a per-job copy, 0 with it.

**One core, many models**
- A sans-I/O domain with twin thin sync and async services; the concurrency model is an injected executor adapter.
- Five executors, four HTTP clients and four repositories pass one contract suite each.
- The business core imports no concurrency library, Django or HTTP client; import-linter fails the build otherwise. Monkey-patching lives in one boot module.
- Deadline logic is tested on virtual time, with no sleeps and no sockets.

**Measured, with the gaps shown**

| Variant (WSGI run) | Saturation (req/s) | Predicted |
|---|---|---|
| `wsgi-sync` | 15 | 16 |
| `wsgi-gthread` | 200 | 330 |
| `uwsgi-gevent` | 200 | 360 |

- Most predictions missed by more than 30 %: they assumed 100 % CPU, but an SLO breaks well before that, and CPU per request grew under load. The results page explains each gap instead of hiding it.
- ASGI migration traps measured: a sync view under ASGI cost 2-2.5x the CPU.

**Lessons**
- Derive each call's timeout from what is left of the request's deadline, not from a fixed read timeout.
- Under gevent, check every C extension and size the DB pool on purpose.
- Executors must carry the context, or tracing and request ids fall apart.
- Write the prediction first; a miss is a finding, not a failure.

## Tech stack
Python 3.13 / 3.14 / 3.14t · Django 5.2 · gevent · asyncio · anyio · gunicorn · uWSGI · uvicorn · granian · requests · httpx · aiohttp · MySQL 8.4 · nginx · k6 · OpenTelemetry · Jaeger · Prometheus · Grafana · py-spy · Docker Compose · pytest · hypothesis · mypy strict · import-linter · uv · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
