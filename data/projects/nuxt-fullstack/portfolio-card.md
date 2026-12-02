# Portfolio card: nuxt-fullstack

<!-- Local card (data/projects.yml, mode: local). -->

## Title
nuxt-fullstack: Nuxt 4 app with Drizzle, Postgres, sessions

## Pitch
One Nuxt codebase for the pages and the API, for apps that do not need a separate backend.
- Generated from the `nuxt-fullstack` template of my project template catalog.
- Nitro server routes, Drizzle ORM on Postgres 18, sealed-cookie sessions with nuxt-auth-utils.
- The same Zod schemas validate the form in the browser and the body on the server.
- Per-stage config (`local`, `ci`, `stg`, `prod`) is plain `NUXT_*` env files, with secrets as references.

## Media
- Run: `make setup && make up`, then `http://127.0.0.1:14800` (local admin password `local-admin`).
- Checks: `make ci` runs ESLint, `nuxt typecheck`, Vitest, config-check, the image build and a smoke test.
- Smoke: `scripts/smoke.sh` checks `/api/readyz`, logs in, adds a note and lists it, with curl and a cookie jar.

## Highlights
**Server routes and the database**
- `server/api/notes`: list, create and archive; plus login, `healthz` and `readyz`.
- Drizzle schema in `server/db/schema.ts`; SQL migrations in `drizzle/`, made with `pnpm db:generate`.
- A one-off compose service applies the migration before the app starts.
- One `pg` pool with at most 10 connections, created on first use.
- `/api/readyz` runs `SELECT 1` and answers 503 when the database is down; `/api/healthz` checks nothing.
- Errors are problem-details shaped (`type`, `title`, `status`, `detail`).

**Auth and sessions**
- Writes need a session: create and archive call `requireUserSession`; reading notes does not.
- The demo login compares one admin password with `timingSafeEqual`, after a length check.
- An empty configured password always fails, so a missing secret cannot open the app.
- Sessions last 8 hours; the cookie key (`NUXT_SESSION_PASSWORD`) must be 32+ characters.
- The single-password login is a demo by design; nuxt-auth-utils' OAuth providers are the path to real users.

**Details that matter**
- `NoteIn` trims the title, requires it, caps it at 200 characters and caps the body at 10,000.
- The 200 limit is the same in Zod and in the `varchar(200)` column.
- `make config-check` requires `secretsmanager:` references for both secrets in ci, stg and prod, and refuses `localhost` there.
- The container runs as UID 10001, read-only, with all capabilities dropped, and its `HEALTHCHECK` calls `/api/healthz`.
- Local ports are bound to 127.0.0.1; local Postgres uses trust auth and is never deployed.
- The smoke test uses a unique compose project and ephemeral ports, and always tears down.

**Lessons**
- One codebase for pages and API is enough while no other client needs the API.
- Share one Zod schema between browser and server, and match it to the column, so the limits cannot drift.
- Fail closed on missing secrets: an empty configured password must never mean no password.
- Keep liveness and readiness apart: `healthz` keeps the container alive, `readyz` reports the database.
- Run migrations as a one-off step before the app starts, so replicas never race on the schema.

## Tech stack
Nuxt 4 · Vue 3 · Nitro · TypeScript (strict) · Drizzle ORM · drizzle-kit · PostgreSQL 18 · nuxt-auth-utils · Zod · Vitest · Docker Compose · pnpm · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_nuxt_fullstack
- README: [README](https://github.com/rossbeto/prj_nuxt_fullstack/blob/main/README.md)
