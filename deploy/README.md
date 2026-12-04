# Optional mirrors: Vercel, Netlify, Cloudflare

GitHub Pages (`pages.yml`) is the site. Everything here is optional: the same prebuilt `site/` can also
be served by Vercel, Netlify or Cloudflare, on free plans. Each host is self-contained in its own folder,
with its own workflow and its own secrets.

| Host | Status | Folder | Local check (no account) | Real deploy (account needed) | Workflow |
|---|---|---|---|---|---|
| Cloudflare Workers (static assets) | locally verified (`wrangler dev` + all 11 smoke checks), not live | [`cloudflare/`](cloudflare/README.md) | `make deploy-local HOST=cloudflare` | `make deploy-cloudflare [TARGET=production]` | `deploy-cloudflare.yml` |
| Netlify | static checks only so far (the emulator needs the CLI installed; see its README), not live | [`netlify/`](netlify/README.md) | `make deploy-local HOST=netlify` | `make deploy-netlify [TARGET=production]` | `deploy-netlify.yml` |
| Vercel | static checks only (no emulator without an account), not live | [`vercel/`](vercel/README.md) | `make deploy-local HOST=vercel` (stages only) | `make deploy-vercel [TARGET=production]` | `deploy-vercel.yml` |

Live URLs: none yet. Record them here when a host goes live.

## How it works
- **Build once, upload files.** `make deploy-build` runs the full `make check` with the CV PDF required.
  The host's CLI then uploads `site/` as plain files. No host builds anything, and none is connected to
  Git, so a push deploys nothing.
- **Mirror mode.** `site_url` stays `https://rossbeto.github.io/` everywhere. Canonical links point
  search engines there, while visitors keep browsing the mirror they landed on, because links are
  relative.
- **One script per host, four subcommands.** All four stage `site/` into `.deploy/<host>/` (gitignored;
  `site/` is never changed), so the local emulator serves exactly what a real deploy uploads:

  | `deploy/<host>/deploy.sh …` | Account? | Does |
  |---|---|---|
  | `doctor [--online]` | no | lists what a real deploy still needs: ✓ or ✗, and the next step for each ✗ |
  | `local` | no | serves the staged site with the host's emulator on 127.0.0.1 |
  | `preview` | yes | a real upload to a temporary URL (any branch) |
  | `production` | yes | the live URL: `main` only; on the laptop also clean and pushed |
- **Config in three layers, no code:**
  1. `deploy/<host>/settings.env` (committed): names, URLs, switches;
  2. `deploy/<host>/.env` (gitignored, from `.env.example`): your ids, optionally a token;
  3. the GitHub environment `<host>`: the token (secret) and the ids (variables) for the workflow.

  The environment wins over `.env`, which wins over `settings.env`.
- **Switches for what only a real deploy can settle** (both options are written and tested):
  `VERCEL_MODE=prebuilt|static`, `CF_PREVIEW_MODE=alias|version`, `NETLIFY_PREVIEW_ALIAS=on|off`.
- **Workflows** (Actions → `deploy-<host>` → Run workflow) take `branch` and `target`:
  - a guard job refuses production off `main` before anything is built;
  - `build-site.yml` builds the branch **without secrets**;
  - the deploy job runs this workflow's own copy of `deploy/<host>/` (never the branch's) on the built
    files, then runs the smoke test.
- **Pinned CLIs:** `deploy/<host>/package.json` holds one exact version, plus a lockfile (installed with
  `npm ci`; bump the version by hand; Dependabot is parked as `.github/dependabot`). `.npmrc` keeps registry URLs out of the lockfile.

## Commands
```bash
make deploy-build                        # the release build (all checks, CV PDF required)
make deploy-local HOST=cloudflare        # emulator on http://127.0.0.1:8787 (Ctrl-C to stop)
make deploy-smoke URL=http://127.0.0.1:8787
make deploy-doctor HOST=netlify          # what going live still needs
make deploy-lint                         # shellcheck, actionlint, zizmor (Docker, uvx)
DRY_RUN=1 deploy/vercel/deploy.sh preview site   # print the real command instead of running it
```

## Going live (later)
Config only, no code change. The steps for each host are in its README ("Going live"):
1. register (free, no card; use rossbeto's GitHub or a personal email, **not** a work account);
2. fill in `.env`, and `settings.env` if a name differs;
3. run `make deploy-doctor HOST=<host>` until every line is ✓;
4. `make deploy-<host>` (preview), then `make deploy-smoke URL=<url>`;
5. production from a clean, pushed `main`;
6. create the GitHub environment and run the workflow.

## Secrets
- **Tokens never go in git.** On the laptop, prefer each CLI's own browser login (no token file). In
  CI, use **environment** secrets of the GitHub environment named after the host, never repository
  secrets.
- Use separate tokens for the laptop and CI, each with an expiry date. Revoke a token first, then
  replace it, if it may have leaked.
- Exact steps for each host are in its README.
