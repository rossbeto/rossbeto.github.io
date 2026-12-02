# Portfolio card: ta-robot

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ta-robot: Robot Framework UI and API suites on Playwright

## Pitch
Keyword-driven acceptance tests that testers and analysts can read, built with the same care as production code.
- Generated from the `ta-robot` template of my project template catalog.
- Robot Framework with the Browser library (Playwright) for the UI and RequestsLibrary for the JSON API of a notes app.
- The same scenarios as my pytest-playwright and Java kits, so the three styles can be compared side by side.
- Python keyword libraries are typed and unit-tested; the `.robot` files are linted and dry-run in CI.

## Media
- Run: `make e2e` runs the suites with pabot, 4 processes, against the local profile.
- Production: `APP_ENV=prod make e2e` runs only tests tagged `prod-safe`.
- Results: `results/log.html` and `results/report.html`.
- PR checks: `make ci` (ruff, Robocop, mypy, keyword unit tests, dry run, config check, image).

## Highlights
**Robot Framework or pytest-playwright? (from the README)**

| | ta-robot | ta-playwright-py |
|---|---|---|
| Who writes tests | testers and analysts | engineers |
| Reuse | keywords in `.resource` files + Python libraries | page objects + fixtures |
| Parallel | pabot | pytest-xdist |
| Reports | `log.html` / `report.html` built in | Allure + Playwright traces |
| Static checks | Robocop for `.robot`, mypy for the libraries | ruff + mypy on everything |

**Details that matter**
- One typed settings class reads `config/<APP_ENV>.env`; a Robot variable file (`variables.py`) hands it to the suites.
- So the URL, browser, headless mode and timeout come from the same validated source as every other kit in the catalog.
- The settings refuse a non-https target in ci, stg and prod, and refuse `PROD_SAFE_ONLY=false` or any retries in prod.
- Locators by `data-testid` live only in `resources/notes_page.resource`; the suites read like user steps.
- Test data is created through a Python keyword library (`Create Note Via API`), not by clicking through the form.
- `Unique Title` puts the run id in every title, so parallel pabot processes never collide.
- Suite teardown archives only this run's notes, and never in prod, where nothing is written.
- The negative API check expects a 404 with `application/problem+json`, not just any error.
- import-linter keeps the test-data library offline and the API keywords browser-free; architecture tests prove both rules fire.
- `make dryrun` parses every suite and resolves every keyword and variable, with no browser and no target.
- Robocop runs with all rules selected, as a linter and as a format check.
- The keyword libraries are unit-tested against an in-memory fake API (httpx `MockTransport`), cleanup included.

**CI**
- `ci.yml` runs `make ci` on Python 3.13 and 3.14, with actions pinned to commit SHAs.
- The runner image is Playwright's, with the Browser library's Node side installed, and runs as a non-root user.

**Lessons**
- Pick Robot Framework when testers write the tests and pytest when engineers do; shared scenarios make the choice measurable.
- Keep logic in typed Python keywords and the `.robot` files declarative: logic gets unit tests, suites read like user steps.
- Run both kits on the same Playwright engine, so the comparison is about style, not the browser driver.
- A dry run catches unresolved keywords and variables before any browser starts.
- One validated settings source across kits means one place to enforce https and the prod rules.

## Tech stack
Python 3.13+ · Robot Framework 7 · Browser library (Playwright) · RequestsLibrary · pabot · Robocop · httpx · Pydantic · pydantic-settings · pytest · ruff · mypy strict · basedpyright · import-linter · uv · Docker · GitHub Actions · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ta_robot
- README: [README](https://github.com/rossbeto/prj_ta_robot/blob/main/README.md)
