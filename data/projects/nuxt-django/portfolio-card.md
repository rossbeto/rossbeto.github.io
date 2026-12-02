# Portfolio card: nuxt-django

<!-- Local card (data/projects.yml, mode: local). -->

## Title
nuxt-django: Nuxt 4 SSR front end over a Django API

## Pitch
A server-rendered Nuxt app and a Django API that behave like one site, so cookies and CSRF just work.
- Generated from the `nuxt-django` template of my project template catalog.
- `web/` is Nuxt 4 with SSR and strict TypeScript; `api/` is the catalog's Django service, with its own checks.
- Two pages: notes, and a background job with a live progress bar.
- One `docker compose` stack: Nuxt, Django, a Celery worker and beat, Postgres 18 and Redis 8.

## Media
- Run: `make up`, then Nuxt on `http://127.0.0.1:14700` and the API on `http://127.0.0.1:14710`.
- Types: `pnpm --dir web gen:api` regenerates the TypeScript client from `/api/v1/openapi.json`.
- Checks: `make ci` runs ESLint, `nuxt typecheck`, Vitest, the image build, then the API's own `make ci`.
- End to end: `make smoke` starts the stack and runs a Playwright test from Nuxt through to Django.

## Highlights
**One origin, not CORS**
- Nuxt proxies `/api/**` to Django with a `routeRules` entry.
- The browser sees one origin, so Django's session and `csrftoken` cookies work as they are.
- `useApi()` echoes the token in `X-CSRFToken`, only on POST, PUT, PATCH and DELETE.
- During SSR it reads the cookie from the incoming request headers; in the browser, from `document.cookie`.
- The Django address (`NUXT_API_ORIGIN`) is server config; in compose it is the internal `http://web:8000`.

**The contract with the backend**
- The API publishes an OpenAPI document; `@hey-api/openapi-ts` turns it into `app/client/types.gen.ts`.
- Pages use those types (`NoteOut`, `JobOut`), so an API change shows up as a type error.
- Errors from the API are RFC 9457 problem details (`application/problem+json`).
- The note form is checked with Zod first (title required, at most 200 characters), then by the API.

**Background jobs from the UI**
- `/jobs` starts `notes.archive_old` (30 days) and polls the job every second until it leaves `pending`/`running`.
- On the API side, each job has one item per note.
- Each item is claimed with `SELECT … FOR UPDATE SKIP LOCKED` and leased to one worker (`JOB_LEASE_SECONDS=300` in prod).
- If a worker dies, its lease runs out and the item runs again, so handlers must be idempotent.
- Job creation takes an `Idempotency-Key` header.

**Details that matter**
- The Nuxt container runs as UID 10001, read-only, with all capabilities dropped and a 384 MB memory limit.
- Every port is bound to 127.0.0.1.
- The image has a `HEALTHCHECK`, and Nuxt starts only after Django reports healthy.
- `make config-check` checks the API's env files: deployed stages need https URLs, no `*` host and `secretsmanager:` references for secrets.
- It also refuses `localhost` in deployed stages, and prod keeps the API docs off.
- Playwright runs against the real stack and keeps a trace only on failure.

**Lessons**
- Proxy the API through the front end instead of opening CORS: one origin keeps session cookies and CSRF working as they are.
- Generate the client from the OpenAPI document: an API change becomes a type error, not a runtime surprise.
- Validate twice, for different reasons: Zod gives instant feedback, and the API stays the authority.
- Leases with `SKIP LOCKED` make work safe to retry, as long as every handler is idempotent.
- Keep the backend address in server config: the browser never learns the internal topology.

## Tech stack
Nuxt 4 · Vue 3 · TypeScript (strict) · Zod · @hey-api/openapi-ts · Vitest · Playwright · Django 6 · Django Ninja · Celery · PostgreSQL 18 · Redis 8 · Docker Compose · pnpm · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_nuxt_django
- README: [README](https://github.com/rossbeto/prj_nuxt_django/blob/main/README.md)
