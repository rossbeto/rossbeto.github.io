# Portfolio card: ta-playwright-py

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ta-playwright-py: pytest-playwright kit with prod-safe runs

## Pitch
A browser and API test framework you can point at local, ci, staging or production without fear of breaking anything.
- Generated from the `ta-playwright-py` template of my project template catalog.
- pytest-playwright drives a notes web app: its HTML page through page objects, its JSON API through a typed httpx client.
- One setting, `APP_ENV`, picks the target profile; production runs only tests marked read-only.
- The framework tests itself without a browser or a target, so the PR pipeline needs neither.

## Media
- Run: `make e2e` against the local profile; `APP_ENV=stg make e2e` against staging.
- Parallel: `WORKERS=4 make e2e` (pytest-xdist); CI fans out over four shards.
- Debug a failure: `playwright show-trace test-results/.../trace.zip`.
- Report: `make report` builds the Allure HTML report from `allure-results/`.

## Highlights
**Four target profiles, one suite**

| | local | ci | stg | prod |
|---|---|---|---|---|
| Target | `http://127.0.0.1:14100` | https only | https only | https only |
| Tests run | all | all | all | only `@pytest.mark.prod_safe` |
| `RETRIES` setting | 0 | 1 | 1 | must be 0 |
| Data cleanup after the run | yes | yes | yes | none (nothing is written) |
| Log format | console | json | json | json |

**Details that matter**
- Production safety is enforced twice: the settings refuse `PROD_SAFE_ONLY=false` in prod, and `make config-check` checks the env files.
- The settings also refuse retries in prod, with the reason in the error: a flaky prod check must be looked at.
- Deployed profiles must use https, and `localhost` or `127.0.0.1` in a ci, stg or prod file fails the config check.
- Page objects locate elements only by `data-testid`, and only in `pages/`.
- import-linter forbids pages from calling the API, and keeps the API client and test data free of Playwright.
- Architecture tests prove each rule fires: they plant a bad import in a copy of the code and expect the linter to fail.
- Test data goes through the API when the UI isn't what's under test: faster, and independent of the form.
- Every title carries the run id (`ta-<run>-<label>-<random>`), so parallel runs never collide.
- At the end of a run, a session fixture archives only that run's notes.
- Sharding needs no plugin: a CRC32 of the test id, modulo `SHARD_TOTAL`, picks each test's shard.
- On failure the run keeps a trace, a video and a screenshot; results are uploaded even when a shard fails.
- The page object is unit-tested with a fake page that records each fill and click.

**CI, two pipelines**
- `ci.yml` on every PR: lint, mypy strict, basedpyright, unit tests, config check, test collection and the runner image, on Python 3.13 and 3.14.
- `e2e.yml` by hand: pick ci, stg or prod, run four shards in the Playwright container and upload traces and Allure results.
- Actions are pinned to commit SHAs.
- The runner image is Playwright's own, with browsers included, and runs as a non-root user.

**Lessons**
- Make production safety a setting the code refuses to relax, not a convention people must remember.
- Create test data through the API and use the UI only for what is under test: faster and less brittle.
- No retries in prod: a flaky production check is a signal to investigate, not to hide.
- Tag every piece of test data with the run id, so parallel runs and cleanup never touch each other.
- Test the architecture rules themselves: a lint rule that never fires protects nothing.

## Tech stack
Python 3.13+ · Playwright · pytest · pytest-playwright · pytest-xdist · pytest-timeout · httpx · Pydantic · pydantic-settings · Allure · ruff · mypy strict · basedpyright · import-linter · deptry · uv · Docker · GitHub Actions · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ta_playwright_py
- README: [README](https://github.com/rossbeto/prj_ta_playwright_py/blob/main/README.md)
