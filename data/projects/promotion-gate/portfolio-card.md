# Portfolio card: promotion-gate

<!-- Local card (data/projects.yml, mode: local). -->

## Title
promotion-gate: promote only what was really tested

## Pitch
A small GitHub Actions check that allows a ci -> stg -> prd promotion only when the earlier stage tested this exact commit with the named jobs.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: GitHub marks a run successful when a job is skipped, so a disabled security scan still gives a green run and an unscanned image gets promoted.
- This gate asks for jobs by name, so a skipped job counts as missing.
- It checks the ref is `main`, the version is a full 40-character SHA, and the SHA is reachable from `main`.
- For prd it reads the newest stg run for that SHA: a newer failure overrides an older pass.
- Python standard library only, read-only GitHub REST calls; early stage, tested with a fake GitHub, not yet run against a live repository.

## Media
- `python3 -m unittest -v`: `Ran 13 tests ... OK`, with a fake GitHub, no network or token.
- `python3 -m promotion_gate --target stg --version <sha> --apis api --regions eu-west-1,us-east-1 --ref refs/heads/main`: exit 0 allowed, 1 refused, 2 config error.
- A refusal prints an `::error` line, which Actions shows as an annotation.
- `examples/deploy-promote.yml`: the gate as the first job of a promote workflow (example, not run).

## Highlights
**What each target requires**

| Target | Evidence |
|---|---|
| stg | A successful `deploy-ci.yml` run for the SHA with `snyk / snyk` and `smoke (<api>, <region>) / test` for every API and region |
| prd | The newest completed promote run titled `Deploy <sha> to stg`, on `main`, with `smoke-stg (<api>, <region>) / test` for each pair |

**Details that matter**
- `check()` takes the GitHub API as an injected function, so the decision is tested without HTTP.
- `test_stg_rejects_green_run_with_snyk_skipped`: a green ci run without the scan job is refused.
- The gate checks *what* was tested; required reviewers on the `prd` environment decide *whether* to ship.
- It assumes build-once: the image is tagged with the commit SHA in ci and never rebuilt.
- Limits: first 100 runs and jobs per request, fixed workflow and job names, API and region lists from the command line.

**Lessons**
- "The run was green" is weaker evidence than "these jobs passed for this commit".
- Keep the decision a pure function and inject the API: cases are easy to add and fast to run.
- Look up the newest result, not any passing result, or an old pass hides a new failure.

## Tech stack
Python 3.10+ standard library · GitHub REST API (read-only) · GitHub Actions · unittest

## Links
- Repository: private for now; a walkthrough is available on request.
