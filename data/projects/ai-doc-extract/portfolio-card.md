# Portfolio card: ai-doc-extract

<!-- Local card (data/projects.yml, mode: local). The repository is private: no repo links here. -->

## Title
ai-doc-extract: invoice data from PDFs, local or cloud LLM

## Pitch
Upload invoices, get validated data back, and let a person check only the doubtful ones.
- A Django service: each upload becomes a Celery job with one item per document, then an extracted invoice, then business rules, then a review queue.
- The model is configuration, not code: one Anthropic SDK client talks to the Anthropic API, Amazon Bedrock or a local Ollama model.
- Dockerized: one image runs web, worker, beat and migrations, next to Postgres and Redis, and is built for ECS Fargate.
- CI calls no model: it replays recorded model responses through the real SDK.

## Media
- Upload: `curl -F files=@invoice.pdf …/api/v1/extraction/uploads` returns `202` and a job id.
- Result: `GET …/uploads/<id>` returns the status, the invoice and the issues found.
- Review: Django admin, then Extractions, filter `needs_review`, approve or reject.

## Highlights
**Three providers, one code path**

| | Anthropic API | Amazon Bedrock | Local: Ollama + `qwen3:8b` |
|---|---|---|---|
| Where the document goes | Anthropic | your AWS account and region | nowhere: it stays on the machine |
| Credentials | API key | IAM role | none |
| PDF input | native document block | native document block | text, extracted with pypdf |
| Structured output | `messages.parse` into Pydantic | `messages.parse` into Pydantic | JSON schema enforced by Ollama, then validated in code |
| Bulk | Message Batches, half price | one job item per document | one job item per document |
| Cost | logged per call | logged per call | 0 |

**Details that matter**
- Code asks `capabilities()` what a provider can do, never which provider it is.
- "Local" really means local: the base URL must be loopback, a private IP or `host.docker.internal`.
- That check reads the host name and does no DNS lookup, so a public name can't pass by resolving to 127.0.0.1.
- Staging and production refuse the local provider.
- The prompt is a versioned file (`extract.v1.md`): a change to it is a reviewed diff.
- Every answer is validated twice: against the schema while it is generated, then by Pydantic.
- The rules a model shouldn't be trusted with are plain code: the lines must add up to the total within 0.02.
- The other rules: no future dates, no zero total, and a confidence of at least 0.85.
- Anything else goes to the review queue instead of being saved as fact.
- Each job item is claimed with `SELECT … FOR UPDATE SKIP LOCKED` and leased to one worker. If the worker dies, the item runs again.
- Refusals and truncated answers are detected (`stop_reason`), not mistaken for empty invoices.

**Getting good answers from a small local model**
- Temperature 0: extraction needs the same answer every time, not creativity.
- Thinking off: on a laptop CPU an 8B model writes a few tokens per second, and hidden reasoning would cost hundreds of them first.
- Constrain the output instead of asking for it: Ollama's `format` only lets the model produce JSON that matches the schema.
- Send text, not a PDF: the document goes inside `<document>` tags, with a marker for each page.
- Short, literal instructions: copy fields as printed, don't correct them, and lower the confidence when a field is unreadable.
- Expect Markdown fences around the JSON anyway, and strip them before parsing.
- Retry once, with the validation errors in the message. If it still fails, a person decides.
- Keep the model loaded (`keep_alive` 30 min), cap the answer at 2,048 tokens and allow a 300 s timeout.
- Turn off the SDK's automatic retries: a slow model must not be asked three times.

**Using a cloud model without wasting money**
- Bulk runs use Message Batches: the same request at half the price, with results matched by `custom_id`.
- Each call logs its model, tokens, cache reads and cost in USD, on one JSON line.
- Effort and adaptive thinking are settings, so each stage pays only for the reasoning it needs.

## Tech stack
Python 3.13 · Django 6.1 · Django Ninja · Celery · Redis 8 · PostgreSQL 18 · Anthropic SDK (API, Amazon Bedrock) · Ollama · Qwen3 8B · Pydantic · pypdf · structlog · uvicorn · Docker Compose · Testcontainers · mypy strict · import-linter

## Links
- Source: private for now; a walkthrough is available on request.
- Generated from a project template in my skeletons catalog, then extended with the local-model provider.
