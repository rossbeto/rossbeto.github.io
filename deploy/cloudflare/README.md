# Cloudflare Workers (static assets)

| | |
|---|---|
| **Status** | locally verified: `wrangler dev` (wrangler 4.157.0) passes all 11 smoke checks (headers, 404 page, `/cv` → `/cv/`, CV PDF, `/_headers` not served); not live |
| Product | an **assets-only Worker** (no script): every request is a static-asset request, free and unlimited on Workers Free. Cloudflare recommends Workers over Pages for new projects |
| Production URL | `https://$CF_WORKER_NAME.$CF_SUBDOMAIN.workers.dev`, e.g. `https://cv.<your-subdomain>.workers.dev` |
| Preview URL | `https://<branch>-cv.<your-subdomain>.workers.dev` (`CF_PREVIEW_MODE=alias`) |
| Free-plan limits | 20,000 files per version, 25 MiB per file; static requests unlimited |

## Files
| File | What |
|---|---|
| `deploy.sh` | `doctor`, `local`, `preview`, `production` |
| `settings.env` | committed: `CF_WORKER_NAME`, `CF_SUBDOMAIN` (empty until you register), `CF_PREVIEW_MODE`, `CF_LOCAL_PORT` |
| `.env.example` | copy to `.env` (gitignored): `CLOUDFLARE_ACCOUNT_ID`, optionally `CLOUDFLARE_API_TOKEN` |
| `wrangler.jsonc` | the Worker: assets from `.deploy/cloudflare`, our `404.html` for unknown paths, `/cv` → `/cv/` |
| `_headers` | the five security headers (the same set on every host; a test checks it) |
| `package.json`, `package-lock.json`, `.npmrc` | the pinned `wrangler` |

## Local check (no account)
```bash
make deploy-local HOST=cloudflare                  # wrangler dev on http://127.0.0.1:8787
make deploy-smoke URL=http://127.0.0.1:8787        # in a second terminal
```

## Going live (about 15 minutes)
1. Sign up at dash.cloudflare.com (the Free plan, no card; rossbeto's GitHub or a personal email).
2. Workers & Pages → choose your **workers.dev subdomain**, e.g. `rossbeto`. Put it in `settings.env`:
   `CF_SUBDOMAIN=rossbeto`, and commit that change.
3. Note the **Account ID** (Workers & Pages → Overview, right column). Then:
   ```bash
   cp deploy/cloudflare/.env.example deploy/cloudflare/.env && chmod 600 deploy/cloudflare/.env
   # CLOUDFLARE_ACCOUNT_ID=…
   npx --prefix deploy/cloudflare wrangler login       # browser login: no token file on the laptop
   make deploy-doctor HOST=cloudflare                  # until every line is ✓ (ONLINE=1: wrangler whoami)
   ```
4. Preview, then production:
   ```bash
   make deploy-cloudflare                              # prints the preview URL
   make deploy-smoke URL=<preview url>
   make deploy-cloudflare TARGET=production            # from a clean, pushed main; creates the Worker
   make deploy-smoke URL=https://cv.<subdomain>.workers.dev
   ```
5. **For the workflow:** create a token at My Profile → API Tokens → Create Token → **Custom token**:
   - name: `gh-actions-cv-worker`;
   - permission: **Account → Workers Scripts → Edit** (add Account → Account Settings → Read only if
     wrangler asks for it);
   - account resources: **your account only**;
   - zone resources: none;
   - IP filtering: none;
   - TTL: about one year.

   Then, in GitHub → Settings → Environments → **New environment `cloudflare`**:
   - environment secret `CLOUDFLARE_API_TOKEN`;
   - environment variable `CLOUDFLARE_ACCOUNT_ID`.

   Run Actions → **deploy-cloudflare** (`branch: main`, `target: preview`, then `production`).
6. Set this README's status to "live" and add the URL to `deploy/README.md`.

## If the first real deploy differs (config-only fixes)
| Symptom | Fix |
|---|---|
| `Unknown argument: preview-alias` | `CF_PREVIEW_MODE=version` in `settings.env` |
| "You need a workers.dev subdomain" | choose one in the dashboard, then set `CF_SUBDOMAIN` |
| authentication error in CI only | the token must be an **environment** secret of `cloudflare` |
| doctor: no token and no login | `wrangler login`, or `CLOUDFLARE_API_TOKEN` in `.env` |

## Rotate, roll back, remove
- **Rotate the token:** create a new one, update the environment secret, run a preview, delete the old
  one. If it may have leaked, delete it **first**.
- **Roll back:** `npx --prefix deploy/cloudflare wrangler rollback --config deploy/cloudflare/wrangler.jsonc`,
  or Workers & Pages → cv → Deployments.
- **Remove:** delete the Worker `cv`, delete the token, delete the GitHub environment.
