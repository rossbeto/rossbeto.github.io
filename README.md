# A Coder's CV

Source of **https://rossbeto.github.io**: my CV, project write-ups and technical posts.
Built with [MkDocs](https://www.mkdocs.org) and [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/),
deployed to GitHub Pages by GitHub Actions. Every workflow is manual (Actions → *workflow* → Run
workflow, with a `branch` input): a push deploys nothing; run `pages` on `main` to publish.

## Run it locally

```bash
make sync       # install from uv.lock (needs uv)
make serve      # http://127.0.0.1:8001, reloads on save
make check      # lint, import contracts, tests, strict build, link check, forbidden terms (what CI runs)
```
No Python on the machine? `make docker-serve` runs the same preview in a container.

The CV PDF needs WeasyPrint's system libraries (Pango; `apt install libpango-1.0-0
libpangoft2-1.0-0 libharfbuzz-subset0`). Without them `make generate` skips the PDF with a
warning and the site simply has no "Download PDF" link; `make docker-pdf` makes it in a container
instead. CI sets `PORTFOLIO_PDF=required`, so a deploy always has it.

## Layout

| Path | What |
|---|---|
| `data/cv.yml` | **the CV**: one source for the CV page, the PDF, the profile column and the home header (JSON Resume shape) |
| `docs/` | the pages (Markdown) and assets; `docs/cv/index.md` and `docs/cv/*.pdf` are generated |
| `docs/projects/` | one page per project (front matter feeds the generated index and home cards); hand-written, or synced from the project's repo |
| `data/projects.yml` | projects synced from their own repos' portfolio cards, pinned to a commit |
| `docs/blog/posts/` | blog posts (Material blog plugin); how to write one: `docs/blog/README.md` |
| `src/portfolio/` | `portfolio generate`: validates `data/cv.yml` and post front matter, writes the generated files and the CV PDF (gitignored); print layout in `templates/cv_print.*` |
| `generated/` | generated Markdown pulled into pages with `pymdownx.snippets` (home: latest posts) |
| `overrides/` | Material theme overrides: the profile column on the left of every page |
| `mkdocs.yml` | site configuration, navigation, the profile values |
| `tests/` | the site builds in strict mode; the profile is on every page; no email or placeholder is published |
| `scripts/` | offline link check, forbidden-terms check (hashed list) |
| `deploy/` | optional mirrors on Vercel, Netlify and Cloudflare: one folder per host (config, script, pinned CLI, README) |

## Edit the CV

Edit `data/cv.yml`, then `make generate` (or `make serve`, which runs it once at start; re-run
`make generate` while it is running). Validation names the field: `work[0].highlights[1]:
placeholder '[X]'`. Capabilities shown only in a personal lab carry `proof: projects/<page>.md`
and get a **lab** badge. No email or phone: the site never publishes them.

The same run writes `docs/cv/NguyenHienLam-CV.pdf` (A4). Over 3 pages fails the build. To keep
the PDF short, `x_print: false` on an entry keeps it on the web page only.

## Add a project

1. Copy `docs/projects/_template.md.example` to `docs/projects/<slug>.md` and fill in the front
   matter (`stage`, not `status`: Material reserves that key). Keep `repo_public: false` until
   the repository is public; the site then never links to it (a test checks).
2. Put media under `docs/assets/projects/<slug>/` (GIFs ≤ 1 MB, other images ≤ 300 KB; a test
   checks) and use a small poster image for the card.
3. Add one line under `Projects` in the `nav` of `mkdocs.yml` (the strict build fails if you
   forget), then `make check`.

`featured: true` puts the card on the home page (up to 3).

## Sync a project page from a portfolio card

A project's write-up is a **portfolio card** (template: `docs/projects/_card_template.md.example`)
with exactly these `##` sections: **Title, Pitch, Media, Highlights, Tech stack, Links**; a
missing, empty, repeated or unknown section stops the sync and names it. Each entry in
`data/projects.yml` picks where the card lives:

| `mode` | Card and media | Network | Repo links in the card |
|---|---|---|---|
| `repo` (default) | `docs/portfolio-card.md` in a **public** repo, at `ref` (a full commit SHA) | HTTPS + `git ls-remote` | point at the file **at that commit** |
| `local` | `data/projects/<slug>/portfolio-card.md` and its media, in this repo | none | public repo (`repo_public: true`): at `branch`; private repo: refused |

1. Add the entry with `media` (the files to copy; paths in the repo, or relative to the local
   folder) and the site-only `meta` (summary, stage, kind, tags, poster image). For `local`, put
   the card and media in `data/projects/<slug>/`.
2. `make projects-sync` writes `docs/projects/<slug>.md` and `docs/assets/projects/<slug>/…`.
   Images must be listed in `media` (no hotlinking). Add the nav line, `make check`, commit.
3. Later updates: repo cards, the `sync-projects` workflow (run it manually) bumps the refs and
   opens a pull request; local cards, edit the files and re-run `make projects-sync`. CI runs
   `make projects-check`, which fails if a synced page was edited by hand.

A private repo's card must be `local`; the page then never links to the repo (a card that links
into it, or names its URL, is refused).

## Add a post

1. Copy `docs/blog/posts/_template.md.example` to `docs/blog/posts/<slug>.md` (it starts as `draft: true`).
2. Write; `make serve` shows drafts, the build never publishes them.
3. Go through the checklist in `docs/blog/README.md`, remove `draft: true`, run `make check`, push.

`portfolio generate` (run by `make build`, `make serve` and the tests) checks the front matter: a
title over 60 characters, a description over 155, 2–5 tags, unknown keys, or a `[X]` gap stop the
build and name the file.

## Site quality

| What | How |
|---|---|
| Share previews | every page has Open Graph / Twitter tags (title, description, one site card). After changing name, label or tagline: `make social-images`, commit the PNGs. Check a link with the [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/) after deploy |
| Search engines | `sitemap.xml` (from `site_url`), `docs/robots.txt`; key pages have their own `description` (a test checks) |
| Fonts | Inter and JetBrains Mono are served from `docs/assets/fonts/` (`theme.font: false`): no request to Google Fonts |
| Demo media | MP4 (`<video muted autoplay loop controls>`, with caption and label) instead of GIFs, about 8x smaller; the GIF stays as the fallback link |
| Accessibility | `make a11y`: axe-core (WCAG 2.1 AA) on the built site, light and dark, in Docker; two known issues in Material's own markup are listed in `scripts/a11y_check.py` |
| Performance | Lighthouse by hand (Chrome DevTools → Lighthouse) on home, CV, a project and a post |
| Toolchain | `make zensical`: trial build with Zensical (pinned), Material's successor; it builds this site unchanged |
| Analytics | none (no cookies, nothing to consent to). To add later: a cookie-free counter such as GoatCounter via Material's `extra.analytics` |

## Optional mirrors (Vercel, Netlify, Cloudflare)

GitHub Pages is the site. The same prebuilt `site/` can also be served by Vercel, Netlify or Cloudflare
(free plans). Each host has its own folder in [`deploy/`](deploy/README.md), its own manual workflow
(`deploy-<host>`, with `branch` and `target: preview|production`), and its own GitHub environment for its
token. `site_url` stays github.io (the canonical URL). None of them is live yet: going live needs an
account and config values only, no code change.

```bash
make deploy-local HOST=cloudflare        # the host's emulator on 127.0.0.1 (no account needed)
make deploy-smoke URL=http://127.0.0.1:8787
make deploy-doctor HOST=cloudflare       # what a real deploy still needs
```

## Contact

[Open an issue](https://github.com/rossbeto/rossbeto.github.io/issues/new?template=contact.yml)
(issues are public) or message me on [LinkedIn](https://www.linkedin.com/in/lam-nguyen-723b279/).

## Licence

Code and content: [MIT](LICENSE).
