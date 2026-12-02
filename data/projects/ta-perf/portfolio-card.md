# Portfolio card: ta-perf

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ta-perf: k6 and Locust load tests with per-stage thresholds

## Pitch
Load tests whose pass/fail limits are written down per stage, so "fast enough" is a checked number, not an opinion.
- Generated from the `ta-perf` template of my project template catalog.
- One read-heavy traffic mix against a notes app, written for both k6 and Locust.
- Users, duration, p95 latency and error-rate limits live in `thresholds/<stage>.json`, typed and validated.
- The PR pipeline generates no load: it checks the threshold files and the scripts only.

## Media
- Smoke load: `make load STAGE=local` (2 users, 10 s, against `http://127.0.0.1:14100`).
- Baseline: `make load STAGE=stg TARGET_URL=https://...`.
- Static checks: `make ci` (ruff, mypy strict, threshold tests, `k6 inspect`, Locust file compile).
- Output: k6 thresholds in the console; Locust CSV files in `results/`.

## Highlights
**Thresholds per stage (from `thresholds/*.json`)**

| Stage | Users | Duration | p95 | Errors | Runs |
|---|---|---|---|---|---|
| local | 2 | 10 s | < 1000 ms | ≤ 5 % | by hand |
| ci | 5 | 30 s | < 800 ms | ≤ 1 % | smoke load after a ci deploy |
| stg | 50 | 5 min | < 400 ms | ≤ 0.5 % | baseline before a release |
| prod | 10 | 1 min | < 300 ms | ≤ 0.1 % | off (`"enabled": false`) |

**Details that matter**
- A Pydantic model validates each file: 1 to 10,000 users, 5 s to 1 hour, an error rate between 0 and 1.
- The same model turns a stage into k6 `options` (`p(95)<…`, `rate<…`) and into Locust arguments.
- k6 fails the run itself when the p95 or the error rate crosses the stage's limit.
- Locust gets the same users and run time, with a spawn rate of a tenth of the users (at least 1).
- `make load` refuses a disabled stage before any traffic starts, so prod load needs a deliberate edit.
- A test keeps staging stricter than ci: lower p95, more users.
- The mix is the same in both tools: about 8 note lists, 3 page views and 1 create in every 12 requests.
- k6 runs from a pinned `grafana/k6:2.4.0` image, so nothing needs installing on the machine.
- `make ci` runs `k6 inspect` on the script, so a broken script fails the PR, not the release.

**Lessons**
- Write performance limits down per stage, as data: "fast enough" becomes a number a review can change.
- Drive both tools from one model, so k6 and Locust never disagree about the limits.
- Keep production load off by default: turning it on takes a deliberate, reviewed edit.
- Let the load tool fail the run on its thresholds: a slow build is a red build, not a chart someone must read.
- Check load scripts statically in every PR: a broken script is found in review, not on release day.

## Tech stack
Python 3.13+ · k6 · Locust · Pydantic · pytest · ruff · mypy strict · uv · Docker · GitHub Actions · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ta_perf
- README: [README](https://github.com/rossbeto/prj_ta_perf/blob/main/README.md)
