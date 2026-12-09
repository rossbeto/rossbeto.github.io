# Portfolio card: repository-collector

<!-- Local card (data/projects.yml, mode: local). -->

## Title
repository-collector: inventory and archive GitHub repos

## Pitch
A localhost tool that inventories every repository of one or more GitHub organisations, classifies them, and archives the chosen ones as verified, reproducible tarballs.
- A Django app (admin plus an htmx explorer), a `repocollector` CLI and a background worker, on PostgreSQL 17.
- Read-only towards GitHub by construction: one policy module refuses any write before it is sent.
- Every tag records why it was given: a rule and its evidence, inheritance from a child, or a person.
- Long work is queued as a job; a crash-safe PostgreSQL queue lets workers claim items, renew leases and recover after `kill -9`.
- Runs in local mode on WSL2 or in Docker Compose, with an offline demo on a fictional organisation of 40 local git repos.
- Status: v1.0 (phases 001-009) plus the Phase 010 enrichment work are implemented; one follow-up is on hold and one is still a proposal.

## Media
- `make demo-docker`: the offline demo at `127.0.0.1:8766`; pick a team facet, tick all, *Collect*, and watch the job page clone and archive live.
- `repocollector rebuild-repo --database`: snapshot every repo of the source to JSON, then import it with a diff.
- `repocollector classify --all` and `repocollector report unmapped-topics`: tags with provenance, and the topics no rule covers yet.
- `repocollector collect --tag <kind:slug> --jobs 4 --background`, then `repocollector jobs show <id> --follow`.
- `make test-unit` (no database) and `make test-e2e` (real git, a worker subprocess, PostgreSQL).

## Highlights
**What each claim rests on**

| Topic | Proof (test) |
|---|---|
| Queue claims with `FOR UPDATE SKIP LOCKED`, leases and heartbeat | eight threads claim every item exactly once; a `kill -9` is recovered by the next worker |
| Race-free bulk submit (`ON CONFLICT DO NOTHING`, partial unique index) | overlapping concurrent submits queue each repo once |
| No transaction held across I/O | the server ends a transaction left idle |
| Reproducible archives | the same commit gives the same sha256, even from a fresh clone |
| The token never leaks | it never reaches argv, `.git/config`, a log or the archive |
| Layering (ports, adapters, one composition root) | import-linter contracts and boundary greps in `make lint` |

**Read-only, enforced in code**
- Only `GET`/`HEAD` reach the GitHub API; the one exception is `POST /graphql` with three registered query documents, matched byte for byte.
- Subprocesses are allow-listed (`git clone/fetch/ls-remote`, `tar`, `zstd`, ...); `git push` and `gh api` are refused. Children get a scrubbed environment, their own process group and a timeout.
- AI calls go through a separate HTTP module that refuses GitHub hosts and cannot see the GitHub token.

**Safe by default**
- Imports never hard-delete: removals are soft, and an import that would remove more than 20 % of repos is refused.
- Archives are written to staging, checked with `tar -t`, then moved with an atomic rename; files first, database second. Each archive carries a metadata JSON file.
- Optional AES-256 protection (ZIP or gpg); the password never appears in argv, the environment or a log.
- Deleting a local clone never touches archives, and is refused when the archive is missing or the wrong size.
- Enrichment (Backstage files, teams, activity, README full-text search, AI tag suggestions) only runs by hand and shows its cost in GitHub requests first. AI tags wait in a review queue until a person accepts them; Claude or a local Ollama model.

**Packaging**
- Multi-stage, digest-pinned, non-root image with a read-only root filesystem, about 244 MB against a 250 MB budget; Trivy, pip-audit, SBOM and hadolint gates.
- CI runs lint, security (gitleaks), unit, database, e2e, image and a compose smoke test, and never calls a GitHub API.

**Lessons**
- One choke point beats many good intentions: a single read-only policy module, guarded by lint and tests, is easy to trust.
- Store waits and leases in the database, not in a sleeping thread: a paced job survives a restart or a cancel.
- Keep provenance with every tag; it makes reclassifying safe and lets manual tags and exclusions survive.
- Make the cost visible before a bulk action; rate limits and disk space are real limits.

## Tech stack
Python 3.13 · uv · Django 5.2 · htmx · PostgreSQL 17 (SKIP LOCKED, pg_trgm, full-text search) · psycopg 3 · httpx · Pydantic · Click · git and tar subprocesses · Claude API · Ollama · Docker Compose · gunicorn · systemd · pytest · Hypothesis · mypy · Ruff · import-linter · Trivy · gitleaks · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
