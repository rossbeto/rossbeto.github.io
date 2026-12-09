# Portfolio card: cookie-tamper-ext

<!-- Local card (data/projects.yml, mode: local). -->

## Title
cookie-tamper-ext: per-site cookie rules in the browser

## Pitch
A Chrome and Firefox extension that removes, adds or rewrites cookies for a site, driven by declarative per-domain rules.
- Four actions per rule: remove, add new (only if absent), modify (only if present), and new-or-modify.
- One TypeScript codebase builds both Chrome MV3 and Firefox MV3 packages, locally and in CI.
- Layers point inward: `src/core` is pure (no browser API, no I/O, no clock); only `src/platform` touches `browser.*`.
- The layering rules are enforced by ESLint and regression-tested, so a violation fails the build.
- A separate docs repository holds a 10-phase master plan, four research notes, step-by-step build guides and phase summaries.
- Status: Phase 0001 of 9 (plus one optional) is done. Toolchain, architecture and both builds are in place; cookie tampering and the UI are planned, not built yet.

## Media
- `pnpm dev` / `pnpm dev:firefox`: dev server with hot reload; the placeholder options page and popup open.
- `pnpm build && pnpm build:firefox`: production builds in `.output/chrome-mv3/` and `.output/firefox-mv3/`.
- `pnpm test`: unit tests plus `tests/architecture/layering.test.ts`, which proves the import rules fire.
- `pnpm e2e`: Playwright loads the unpacked build in a real Chromium and opens the extension pages.
- `pnpm check`: lint, format check, typecheck and tests, the same as CI minus builds and e2e.

## Highlights
**The design (planned in the docs repository)**
- Matching is label-wise: a rule for `example.com` covers `a.example.com`, but never `myexample.com`.
- When several rules match, they apply least specific last, so a parent domain overrides a subdomain.
- Lookup goes through a domain index: cost grows with host labels, not with the number of rules. Target: under 5 ms at 1,000 rules.
- The URL field rejects protocol prefixes and public suffixes (`co.uk`, `github.io`) with specific error messages.
- Two pure functions carry the hard part: `fold()` merges matched actions into one intent per cookie, `resolve()` turns that into the minimal set of writes. Applying twice should write nothing the second time.
- A match preview in the options page will show the order and the net effect, because override ordering is not intuitive.

**Why `browser.cookies` and not declarativeNetRequest**

| Mechanism | Verdict (research note 0001) |
|---|---|
| `browser.cookies` | chosen: writes the cookie jar, can read current state first |
| declarativeNetRequest `modifyHeaders` | rejected: rules are blind, cannot express "only if present" |
| blocking `webRequest` | not available to normal MV3 extensions |
| `document.cookie` in a content script | rejected: cannot see `HttpOnly` cookies, runs after the request |

**What Phase 0001 delivered**
- WXT + TypeScript strict + React 19 + Tailwind CSS v4; a pure `Logger` with a verbose gate and a first clock port.
- Verification recorded: 15 unit tests in 3 files, 3 e2e tests, a 240 kB Chrome build.
- Five architecture probes write a throwaway file into the real source tree, run ESLint, and assert the exact violation; a positive control proves a legal import still passes.
- Not yet verified: launching the Firefox build in a real Firefox, and CI on a real pull request.
- Runtime dependency budget of six packages, because an extension with cookie permissions is read closely in store review.

**Lessons**
- WXT builds Firefox as Manifest V2 by default; pinning MV3 early avoided a later rewrite.
- Auto-imports hide `browser` as a global, so the lint rule cannot see a violation; explicit imports make the boundary enforceable.
- A manual negative check stops working silently; turning it into a test keeps it honest, at the cost of a slower suite (about 12 s).
- Permissions grow with the phases that need them (`storage` only for now), so the review surface stays visible.

## Tech stack
TypeScript (strict) · WXT (Vite) · React 19 · Tailwind CSS v4 · Chrome MV3 · Firefox MV3 · Vitest · fake-browser · Playwright · ESLint 9 · Prettier · pnpm · Node 22 · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
