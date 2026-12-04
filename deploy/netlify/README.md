# Netlify

| | |
|---|---|
| **Status** | static checks only so far; not live. The pinned `netlify-cli` (27.16.2) is locked (`package-lock.json`, integrity hashes), but it wasn't installed on the machine that wrote this: that machine's npm registry refused one of its dependencies (`http-proxy-middleware` 3.0.10). On a machine whose registry allows it, `npm ci --prefix deploy/netlify` installs it, and `make deploy-local HOST=netlify` runs the emulator. Before going live, run `npm audit --prefix deploy/netlify` there in case the refusal was a security advisory |
| How | `netlify deploy --no-build`: uploads the staged files; Netlify never builds, and the site is never linked to Git |
| Production URL | `https://rossbeto-cv.netlify.app` (`NETLIFY_PROD_URL`, if that name is free) |
| Preview URL | `https://<branch>--rossbeto-cv.netlify.app` (`NETLIFY_PREVIEW_ALIAS=on`) |
| **Free plan: credits** | 300 per month. A **production deploy costs 15**, previews are free, bandwidth is 20 per GB. When credits run out the site **pauses** until next month. Without a card it never bills |

## Files
| File | What |
|---|---|
| `deploy.sh` | `doctor`, `local`, `preview`, `production` |
| `settings.env` | committed: `NETLIFY_SITE_NAME`, `NETLIFY_PROD_URL`, `NETLIFY_PREVIEW_ALIAS`, `NETLIFY_LOCAL_PORT` |
| `.env.example` | copy to `.env` (gitignored): `NETLIFY_SITE_ID`, optionally `NETLIFY_AUTH_TOKEN` |
| `_headers` | the five security headers (the same set on every host; a test checks it) |
| `package.json`, `package-lock.json`, `.npmrc` | the pinned `netlify-cli` |

There is deliberately no `netlify.toml`: the CLI would read it, and it could start a build.

## Local check (no account)
```bash
make deploy-local HOST=netlify                     # netlify dev --offline on http://127.0.0.1:8888
make deploy-smoke URL=http://127.0.0.1:8888        # in a second terminal
```

## Going live (about 15 minutes)
1. Sign up at netlify.com (the Free plan, no card; rossbeto's GitHub or a personal email).
2. Create a site that is **not linked to Git**:
   ```bash
   npx --prefix deploy/netlify netlify login                            # browser login
   npx --prefix deploy/netlify netlify sites:create --name rossbeto-cv  # prints the Site ID
   cp deploy/netlify/.env.example deploy/netlify/.env && chmod 600 deploy/netlify/.env
   # NETLIFY_SITE_ID=…   (if the name was taken, update NETLIFY_SITE_NAME / NETLIFY_PROD_URL in settings.env)
   make deploy-doctor HOST=netlify
   ```
3. Dashboard: Project configuration → Build & deploy → **Stop builds**. Bookmark Team → Usage, where the
   credits are shown.
4. Preview (free), then **one** production deploy (15 credits):
   ```bash
   make deploy-netlify && make deploy-smoke URL=<preview url>
   make deploy-netlify TARGET=production               # from a clean, pushed main
   ```
5. **For the workflow:** User settings → Applications → **Personal access tokens** → New:
   - name: `gh-actions-rossbeto-cv`;
   - expiration: 90 days or more, with a reminder.

   The token acts as you on every team you belong to; Netlify has no per-site token. Then, in GitHub →
   Settings → Environments → **`netlify`**:
   - environment secret `NETLIFY_AUTH_TOKEN`;
   - environment variable `NETLIFY_SITE_ID`.

   Run Actions → **deploy-netlify**.
6. Set this README's status to "live" and add the URL to `deploy/README.md`.

## If the first real deploy differs (config-only fixes)
| Symptom | Fix |
|---|---|
| `--alias` rejected | `NETLIFY_PREVIEW_ALIAS=off` |
| production deploy refused while credits remain | check Team → Usage; wait for the monthly reset; previews still work |
| "Not Found" for the site | wrong `NETLIFY_SITE_ID` in `.env` or the GitHub variable |
| authentication error in CI only | the token must be an **environment** secret of `netlify` |

## Rotate, roll back, remove
- **Rotate the token:** create a new one, update the secret, run a preview, revoke the old one. If it may
  have leaked, revoke it **first**.
- **Roll back:** Deploys → an older deploy → "Publish deploy".
- **Remove:** delete the site, revoke the token, delete the GitHub environment.
