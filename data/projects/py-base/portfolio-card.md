# Portfolio card: py-base

<!-- Local card (data/projects.yml, mode: local). -->

## Title
py-base: the Python foundation every template builds on

## Pitch
The shared starting point for every Python project in my template catalog: tooling, layers and per-environment config, already wired and checked.
- A project generated from the `py-base` template of my catalog: a small Typer CLI on Python 3.14.
- Every Python service template (FastAPI, Django, Celery, Flask) reuses its settings class, logging and checks.
- One command, `make ci`, runs locally exactly what the PR pipeline runs.
- The example feature ("top words") is small on purpose, and the README lists every file to delete with it.

## Media
- Run: `make run` prints the most frequent words of the README (`APP_ENV=local`).
- Check: `make ci` = setup, lint, typecheck, test, config-check.
- Config: `make config-check` validates `config/{local,ci,stg,prod}.env` and loads each one into the typed settings.

## Highlights
**One settings class, four environments**

| | local | ci | stg | prod |
|---|---|---|---|---|
| `DEBUG` | true | false | false | false |
| `LOG_FORMAT` | console | json | json | json |
| `LOG_LEVEL` | DEBUG | DEBUG | INFO | INFO |
| Enforced by | types only | the settings class and `config-check.toml` | same | same, plus a level of INFO or higher |

**Details that matter**
- `APP_ENV` picks `config/<env>.env`; environment variables win over the file.
- The code defaults are the prod-like ones, so a missing file never turns debug on.
- The settings refuse to load with `debug` on in ci, stg or prod.
- Secrets are never in the files: a value may only be a reference (`secretsmanager:`, `ssm:`, `env:`).
- `require_secrets()` makes a deployed process stop at start-up when the platform did not inject a secret.
- `scripts/config_check.py` checks four things: same keys in every file, no secret literals, per-environment invariants, no `localhost` in deployed files.
- It uses only the standard library, so any stack in the catalog can run it.
- Layers (`domain` < `ports` < `app` < `cli`) are enforced by import-linter, and the domain may not import pydantic, structlog or Typer.
- `tests/architecture` copies the source, adds a deliberate bad import, and proves each contract really fails.
- Logs are structlog: readable locally, JSON when deployed, with `env`, `service` and `version` on every line.

**Tooling that runs on every change**
- ruff (format and a wide rule set), mypy `--strict` and basedpyright.
- deptry for unused or missing dependencies; pip-audit for known vulnerabilities.
- pytest with branch coverage that fails under 85 %, Hypothesis property tests, and warnings treated as errors.
- Pre-commit hooks: gitleaks, a private-key check, ruff, and Conventional Commits via commitizen.
- CI runs `make ci` on Python 3.13 and 3.14, with GitHub Actions pinned by digest; Renovate keeps them current.
- `copier update` pulls later template improvements into the project.

**Lessons**
- Safe defaults live in code: the defaults are the prod-like values, so a missing or broken file can only make the app stricter.
- Secrets are references, not values: the files stay safe to commit, and the platform owns the real secret.
- An architecture rule needs a test that breaks it: a contract that has never failed proves nothing.
- One command for laptop and pipeline (`make ci`) means no CI-only behaviour to debug.
- The config checker uses only the standard library, so every stack in the catalog can share it.

## Tech stack
Python 3.14 · uv · Typer · pydantic-settings · structlog · ruff · mypy strict · basedpyright · import-linter · deptry · pytest · Hypothesis · pip-audit · pre-commit · gitleaks · commitizen · MkDocs Material · Copier · GitHub Actions · Renovate

## Links
- Repository: https://github.com/rossbeto/prj_py_base
- README: [README](https://github.com/rossbeto/prj_py_base/blob/main/README.md)
