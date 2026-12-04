# Vercel (Hobby)

| | |
|---|---|
| **Status** | static checks only (Vercel has no emulator without an account); not live |
| How | `VERCEL_MODE=prebuilt`: a hand-made Build Output API folder (`.vercel/output/config.json` + `static/`) and `vercel deploy --prebuilt`. Vercel never builds, and the project is never linked to Git |
| Fallback | `VERCEL_MODE=static`: the plain folder + `vercel.json`, then `vercel deploy`. Use it if the first real deploy rejects the prebuilt folder, or `/cv/` or the 404 page misbehaves |
| Production URL | `https://rossbeto-cv.vercel.app` (`VERCEL_PROD_URL`, if that name is free) |
| Free plan | **personal, non-commercial use** (a personal portfolio is fine); 100 deployments per day |

## Files
| File | What |
|---|---|
| `deploy.sh` | `doctor`, `local` (stages only), `preview`, `production` |
| `settings.env` | committed: `VERCEL_PROJECT_NAME`, `VERCEL_PROD_URL`, `VERCEL_MODE` |
| `.env.example` | copy to `.env` (gitignored): `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`, optionally `VERCEL_TOKEN` |
| `config.json` | prebuilt mode: the five security headers, then the files, then `404.html` with status 404 |
| `vercel.json` | static mode: no framework, no build, trailing slashes, the same headers |
| `package.json`, `package-lock.json`, `.npmrc` | the pinned `vercel` CLI |

## Local check (no account)
`make deploy-local HOST=vercel` only stages `.deploy/vercel/`, so you can look at what would be uploaded.
`make check` tests both configs (the header parity test and the route order).

## Going live (about 15 minutes)
1. Sign up at vercel.com (Hobby, no card; rossbeto's GitHub or a personal email).
2. Create the project **without connecting a Git repository**:
   ```bash
   npx --prefix deploy/vercel vercel login
   (cd deploy/vercel && npx vercel link --yes --project rossbeto-cv)   # writes deploy/vercel/.vercel/project.json (gitignored)
   cat deploy/vercel/.vercel/project.json                              # "orgId", "projectId"
   cp deploy/vercel/.env.example deploy/vercel/.env && chmod 600 deploy/vercel/.env
   # VERCEL_ORG_ID=…  VERCEL_PROJECT_ID=…
   make deploy-doctor HOST=vercel
   ```
3. Dashboard → the project → Settings:
   - **Deployment Protection → Vercel Authentication off.** Otherwise preview URLs return 401 to the
     smoke test and everyone else. The content is public anyway.
   - Framework Preset: Other.
   - Git: leave it unconnected.
4. Preview, then production:
   ```bash
   make deploy-vercel && make deploy-smoke URL=<preview url>
   # an error about the prebuilt output, or smoke checks 3 or 4 failing -> VERCEL_MODE=static in settings.env
   make deploy-vercel TARGET=production                # from a clean, pushed main
   ```
5. **For the workflow:** Account Settings → Tokens → Create:
   - name: `gh-actions-rossbeto-cv`;
   - scope: your account;
   - expiration: 90 days or one year.

   Vercel tokens can't be limited to one project. Then, in GitHub → Settings → Environments → **`vercel`**:
   - environment secret `VERCEL_TOKEN`;
   - environment variables `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID`.

   Run Actions → **deploy-vercel**.
6. Keep whichever `VERCEL_MODE` worked (and commit it). Set this README's status to "live" and add the
   URL to `deploy/README.md`.

## If the first real deploy differs (config-only fixes)
| Symptom | Fix |
|---|---|
| 401 on the preview URL | Vercel Authentication off (dashboard) |
| an error about `.vercel/output` or `builds.json`, or `/cv/` returns 404 | `VERCEL_MODE=static` |
| "Project not found" | wrong `VERCEL_ORG_ID` or `VERCEL_PROJECT_ID` |
| authentication error in CI only | the token must be an **environment** secret of `vercel` |

## Rotate, roll back, remove
- **Rotate the token:** create a new one, update the secret, run a preview, delete the old one. If it may
  have leaked, delete it **first**.
- **Roll back:** Deployments → an older production deployment → Instant Rollback.
- **Remove:** delete the project, delete the token, delete the GitHub environment.
