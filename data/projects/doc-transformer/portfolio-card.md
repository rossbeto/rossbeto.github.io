# Portfolio card: doc-transformer

<!-- Local card (data/projects.yml, mode: local). -->

## Title
doc-transformer: documents to vocabulary-annotated posts

## Pitch
A Django service that turns a document into a two-column page for English learners, with a vocabulary column, and posts it to a publishing platform.
- Input: PDF, DOCX, TXT, Markdown or a URL, parsed into one `ParsedDocument` shape.
- Transform: vocabulary terms with definitions, translation into a target language and IPA pronunciation, rendered to HTML or PDF.
- Publish: Facebook, WordPress or YouTube, with credentials encrypted at rest.
- A web UI, a REST API, Celery jobs and one `doctr` CLI all call the same service layer.
- Built MVP-first: three small CLI prototypes (input, transform, post) were finished and then ported into the Django app.
- Status: the core of phases 0-3 is ported and tested; live posting with real platform credentials is still to be checked.

## Media
- `uv run doctr doc upload article.pdf`, then `doctr transform create <doc-id> --format html --lang vi --extract nlp`.
- `doctr transform run <t-id> --async`: renders in a Celery worker; the web UI polls the status with HTMX.
- `doctr transform output <t-id> -o out.html`: the two-column page, content on the left, vocabulary on the right.
- `docker compose up --build`: web, worker, PostgreSQL and Redis.
- `uv run pytest -m "not slow"`: the test suite with network, translation and AI mocked, skipping spaCy and WeasyPrint tests.

## Highlights
**Providers at every boundary**

| Family | Providers |
|---|---|
| Input | PDF (PyMuPDF), DOCX, TXT, Markdown, URL (httpx + BeautifulSoup) |
| Output | HTML (Jinja2 templates), PDF (WeasyPrint) |
| Post | Facebook (Graph API), WordPress (REST + application password), YouTube (Data API v3) |

- Adding a format or platform means one class that implements the base class, registered in the app's `ready()`. Nothing else changes.
- Services take and return plain objects, never a request, a Click context or a Celery task. That is what let the MVP code move into Django.

**Vocabulary extraction**
- Two methods: NLP (spaCy noun chunks and selected entities) or AI (Claude with a JSON schema for structured output).
- The first NLP run was noisy: stray quotes, timestamps like `02:30`, a bare `a`, and an alphabetical sort that let digits win. The port drops determiners, pronouns and numbers, adds a regex guard, and ranks by frequency.
- Translation is one batched request with a throttled per-term fallback. Failures are not fatal; missing translations are retried at the next render.
- IPA results with the library's "unknown word" marker are dropped instead of shown.

**Safety details**
- Fetched HTML is stripped of scripts, iframes, `on*=` handlers and `javascript:` URLs; output is served with `script-src 'none'` and previewed in a sandboxed iframe.
- Post jobs do not auto-retry: retrying a post that half-succeeded can create duplicates, so a person retries from the UI or API.
- Open items, written down: no SSRF guard on URL fetch yet (fine for one trusted user), and a more reliable translation backend is needed. The free endpoint rate-limited every request during the live test.

**Lessons**
- MVPs as experiments, not mini-phases: the final MVP code, not the original plan, is what gets ported.
- Write the deviations down: a summary per MVP and one for the port records what changed and why (for example YouTube instead of Blogspot).
- Keep the service layer free of framework objects; it is the part that survived the move from CLI to Django.

## Tech stack
Python · uv · Django 5.2 · Django REST Framework · Celery · Redis · PostgreSQL · HTMX · Tailwind CSS · Click · Rich · PyMuPDF · python-docx · spaCy · deep-translator · eng-to-ipa · Anthropic SDK · Jinja2 · WeasyPrint · Fernet (cryptography) · pytest-django · factory-boy · Docker Compose · Ruff

## Links
- Repository: private for now; a walkthrough is available on request.
