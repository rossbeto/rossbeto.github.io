# Portfolio card: redis-pattern-lab

<!-- Local card (data/projects.yml, mode: local). -->

## Title
redis-pattern-lab: Redis patterns as naive vs correct pairs

## Pitch
A lab that builds the common Redis patterns of a web backend as pitfall pairs: a naive version that looks right, a reproduction that breaks it, the correct version, and a measurement predicted before the run.
- Patterns are sans-I/O command plans, run by sync, async, scripted and explorer drivers.
- An interleaving explorer enumerates every schedule of two clients and checks an invariant: no sleeps, no flaky threads.
- `origin`, a slow simulated database, counts every load and knows the truth.
- Two Valkey instances (cache and state) behind Toxiproxy; experiments also run on Redis 8 and on fakeredis.
- Status: phases 001-005 of 18 done and verified (the engine, `origin`, and a two-level read-through cache; nine experiments, all confirmed).
- Phases 006-018 (invalidation, stampedes, locks with fencing, rate limiters, eviction, HA and cluster, Django, scorecard) are planned with deferred verification; none of them counts as verified yet.

## Media
- `make explore P=counter`: every schedule of two GET/SET counters: 6 schedules, 4 lose an update; INCR's 2 schedules lose none.
- `make lab-all`: every experiment on fakeredis (`SERVER=valkey` or `redis8` for real servers), then the generated pitfall catalogue.
- `uv run rplab cache get --tenant t001 --key plan:gold`: one read-through: origin loads +1, then +0.
- `make up && make doctor`: Valkey cache and state, Toxiproxy and origin on loopback ports, never 6379.
- `make verify P=NNN`: runs a phase's expensive checks and records a summary to paste into its verification table.

## Highlights
**The nine confirmed pitfalls (phases 003-005)**

| Experiment | Naive | Correct |
|---|---|---|
| `counter-race` | GET then SET: 4 of 6 schedules lose an update | INCR: 0 of 2 |
| `pickle-rce-canary` | `pickle.loads` runs the writer's code | msgpack envelope: read as a miss |
| `pickle-key-drift` | md5 of pickle: keys change with the protocol | canonical JSON keys: stable |
| `ttl-extension` | L1 copies a hit with a fresh TTL: up to 4 450 ms past expiry | L1 keeps the value's absolute expiry: 0 ms |
| `cache-penetration` | random missing ids: 100 % reach the origin, negative caching or not | Bloom filter: 0.9 % reach it |
| `big-value` | `DEL` of a 48 MB hash: 21 ms blocked | `UNLINK`: 0.9 ms |

- Also confirmed: setting `PYTHONHASHSEED` at runtime is a placebo; naive key formats collided 5 times in 20 pairs; eight readers of a 1 MB value raised another client's small-GET p99 7.2x; with the cache proxy blackholed, fail-open served 100 % (all from origin), fail-closed none.

**The read path**
- An optional process L1, then a Bloom filter, then L2, then the caller's loader with negative entries; the L1s are filled with the original deadline.
- Values use a versioned msgpack envelope, with zstd for large ones; no pickle anywhere.

**Rules the build enforces**
- import-linter contracts and grep checks: only drivers and clients import `redis`, no pickle, no `KEYS`, no blind client retries.
- A server feature probe records which commands each Valkey and Redis version supports.

**Honest status**
- Each later phase will ship with a TODO verification table and a scripted `make verify` run; until that is recorded, its results are not claimed.

**Lessons**
- Two clients times two round trips is only six schedules: enumerate them instead of hoping a threaded test hits the bad one.
- A cache that serves past expiry is a correctness bug; carry the absolute deadline with the value.
- Never deserialise with pickle what another process wrote.

## Tech stack
Python 3.14 · redis-py · Valkey 9 · Redis 8 · fakeredis · msgpack · zstandard · Toxiproxy · hypothesis · pytest · mypy · import-linter · uv · Docker Compose

## Links
- Repository: private for now; a walkthrough is available on request.
