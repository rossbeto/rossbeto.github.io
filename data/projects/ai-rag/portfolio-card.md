# Portfolio card: ai-rag

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ai-rag: cited answers from your documents, hybrid search

## Pitch
Ask a question about your own documents and get an answer that names the document and page it came from.
- A FastAPI service on Postgres with pgvector: upload, chunk, embed, search, answer.
- Search is hybrid: vector similarity and Postgres full text, merged by reciprocal rank fusion.
- Every answer carries citations: document id, title, page and the quoted text.
- The model is configuration: the Anthropic API, Amazon Bedrock, or a local Ollama model.
- CI calls no model: recorded responses are replayed under the real SDK client.
- Generated from my skeletons catalog: the `ai-rag` template, rendered with Copier.

## Media
- Upload: `curl -F file=@policy.pdf …/api/v1/documents` returns `202`; ingestion runs in the background.
- Ask: `POST /api/v1/ask` with `{"question": "…"}` returns the answer and its citations.
- Stream: `POST /api/v1/ask?stream=true` sends SSE events `delta`, `citations`, `refusal`, `done`.
- `make ci`: lint, types, tests, one pgvector test, config check, image build, smoke test.

## Highlights
**One answer path, three providers**

| | Anthropic API | Amazon Bedrock | Local: Ollama + `qwen3:8b` |
|---|---|---|---|
| Credentials | API key | the service's AWS role | none |
| Citations | native, per `document` block | native, per `document` block | `[n]` markers, mapped to the same `Citation` objects |
| Prompt caching | on (`cache_control` on the documents) | on | off |
| Refusal fallback | server-side fallback model | no | no |
| Allowed in stg/prod | yes | yes | no: settings refuse it |
| Cost | logged per call | logged per call | 0 |

**Details that matter**
- Code asks `capabilities()` what a provider can do, never which provider it is.
- Rank fusion is a small pure function: `score = Σ 1 / (60 + rank)`, so the two rankings never compare raw scores.
- Each search pulls 3 × top-k candidates from each side, then keeps the top 8 after fusion.
- The vector index is HNSW (cosine). The full-text column is a generated `tsvector` with a GIN index.
- The chunker splits on paragraphs and sentences: 1,200 characters, 150 of overlap, page number kept.
- A single sentence longer than a chunk is hard-split instead of breaking the limit.
- The chunker is tested with Hypothesis.
- Re-ingesting a document replaces its chunks. A failed ingestion marks the document `failed` with the error.
- Uploads over 20 MB get `413`; unsupported file types get `415`.
- A refusal (`stop_reason == "refusal"`) becomes a `422`, or a `refusal` event on the stream. A cut-off answer is logged.
- Prompts are versioned files (`answer.v1.md`, `cite-markers.v1.md`): a prompt change is a reviewed diff.
- Every model call logs one JSON line: model, tokens, cache reads and writes, cost in USD.
- import-linter keeps the chunker and rank fusion free of database, SDK and HTTP imports, and keeps search and answers free of FastAPI.

**Tests without spending tokens**
- Recorded mode puts a replay transport under the real Anthropic SDK client, so CI runs the real SDK code paths.
- Cassettes store only status, content type and body: no request headers, so no API key.
- Tests embed with a deterministic hashing embedder: no network, no model download.
- Real runs use Voyage AI (`voyage-3.5`, 1,024 dimensions) or fastembed on the machine.
- config-check refuses a prod that is not live or still uses the hashing embedder.

**Running it on a local model**
- "Local" is checked from the host name: loopback, a private IP or `host.docker.internal`. No DNS lookup.
- Thinking off, temperature 0, answers capped at 2,048 tokens, a 300 s timeout.
- SDK retries off: a slow local model must not be asked three times.
- With `EMBEDDINGS=local` too, the whole service runs offline.

**Lessons**
- Fuse ranks, not scores: cosine distance and `ts_rank` live on different scales, and reciprocal rank fusion never has to compare them.
- Ask what a provider can do, not which one it is: adding a local model meant switching citations and caching off in one `capabilities()` table.
- Embeddings are their own port: the chat model has no embeddings endpoint, so Voyage AI, fastembed and a test hasher plug in behind one `Embedder`.
- Replay at the HTTP layer and match only method and path: the real SDK still runs, and a prompt edit doesn't break every test.

## Tech stack
Python 3.14 · uv · FastAPI · PostgreSQL 18 + pgvector · SQLAlchemy 2 · Alembic · Anthropic SDK (API, Amazon Bedrock) · Ollama · Voyage AI · fastembed · pypdf · Pydantic · structlog · Server-Sent Events · Docker Compose · Testcontainers · Hypothesis · mypy strict · import-linter · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ai_rag
- README: [README](https://github.com/rossbeto/prj_ai_rag/blob/main/README.md)
