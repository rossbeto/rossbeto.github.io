# Portfolio card: java-spring-ai

<!-- Local card (data/projects.yml, mode: local). -->

## Title
java-spring-ai: Spring AI service on Claude or a local model

## Pitch
A Spring Boot 4 service that shows the main LLM patterns in Java, and whose test suite never calls a model.
- Generated from the `java-spring-ai` template of my template catalog, with the Java quality gates of the other templates.
- Spring AI covers chat, streaming, tool calls, structured output and RAG; the Anthropic Java SDK covers what Spring AI does not expose: citations and Message Batches.
- The model is configuration: Claude through the Anthropic API, or a model on the laptop through the `local-model` profile.
- RAG runs on PostgreSQL with pgvector, with embeddings computed locally (ONNX), because Anthropic has no embeddings endpoint.

## Media
- Chat: `POST /api/v1/chat` returns a reply; the model may call the `quoteShipping` tool.
- Stream and structure: `GET /api/v1/chat/stream?message=` (server-sent events), `POST /api/v1/chat/summary` (into a `TicketSummary` record).
- RAG: `POST /api/v1/rag/documents`, then `POST /api/v1/rag/ask`.
- Direct SDK: `POST /api/v1/direct/cited`, `POST /api/v1/direct/batches`, `GET /api/v1/direct/batches/{id}`.

## Highlights
**Claude or a local model, same code**

| | Anthropic API (default) | Profile `local-model` |
|---|---|---|
| Where the request goes | Anthropic | a server on this machine: Ollama 0.14+, llama.cpp `llama-server` or LM Studio |
| How | Spring AI's Anthropic client | the same client, pointed at the local server's Anthropic-compatible `/v1/messages` |
| Model | `claude-opus-5-5` | `qwen3:8b` (`LLM_LOCAL_MODEL`) |
| Key | `ANTHROPIC_API_KEY`, injected per stage | none (a dummy value the client requires) |
| Answer length | `max-tokens` 16,000 | `max-tokens` 2,048, temperature 0 |
| Chat, streaming, tools, structured summary | yes | yes |
| Citations, Message Batches | yes | `501 Not Implemented` |
| Cost | tokens | 0 |

**Details that matter**
- The system prompt is a versioned file (`prompts/support.v1.st`): a prompt change is a reviewed diff.
- The prompt tells the model to use the tool for any shipping price and never guess one.
- The tool's logic (`ShippingQuote`) is plain Java in the domain: EU or not, price per kg, 0-30 kg, delivery days.
- ArchUnit keeps that domain free of Spring, Spring AI and the Anthropic SDK; negative fixtures prove the rule fires.
- Citations: each document goes in as a document block with `citations.enabled`, and the answer comes back with its cited passages.
- A refusal (`stop_reason`) becomes a `422`, not an empty answer.
- Message Batches: one request per question, matched back by `custom_id` (`q-0`, `q-1`, …).
- `DirectController` checks the provider and answers `501` on a local model, instead of failing somewhere deeper.
- The vector table is a Flyway migration (`vector(384)`, HNSW index, cosine distance); Spring AI's own schema creation is turned off.
- Deployed profiles (`ci`, `stg`, `prod`) take the key only as `${ANTHROPIC_API_KEY}`, and `make config-check` and `ProfilesTest` enforce it.
- The `local-model` profile is only added to local runs (`make run-local-model` sets `local,local-model`).

**Testing without a model**
- `make ci` makes no model calls: WireMock serves recorded responses (`src/test/resources/recorded/*.json`) to both the Spring AI client and the SDK.
- Web tests use an in-memory vector store and a fake embedder: no database, no network, no key, no model download.
- WireMock keeps one port for the whole test JVM, because Spring caches the application context, and with it the model URL, across test classes.
- `LocalModelTest` checks that the local profile points at `127.0.0.1:11434` and that citations and batches answer `501` there.
- One Testcontainers test: Flyway creates the pgvector table on a real Postgres, then stores documents and runs a similarity search.
- `make chat-live` is the only target that spends tokens, and it says so.

**Running a small local model**
- Temperature 0 and short answers (2,048 tokens): a laptop CPU writes only a few tokens per second.
- Spring AI adds format instructions to the prompt, so the structured summary also works on the local model.
- An 8B model is much weaker than Claude: the profile proves the wiring, not the quality of the answers.

**Lessons**
- Use the framework for what is portable (chat, tools, RAG) and the provider's SDK for what is not (citations, Message Batches).
- Let the model decide and the code calculate: the price comes from a pure-Java tool, never from the model's guess.
- Recorded responses make the suite free, fast and deterministic, and still exercise the real clients.
- An explicit `501` for a missing capability beats a confusing failure deep inside a request.
- The vector schema is a reviewed migration, not something the library creates on start-up.

## Tech stack
Java 25 · Spring Boot 4.2 · Spring AI 2.1 · Anthropic Java SDK · Claude · Ollama · Qwen3 8B · PostgreSQL + pgvector · ONNX embeddings (Transformers) · Flyway · Project Reactor · Spring Modulith · Maven · JUnit 6 · MockMvc · WireMock · Testcontainers · ArchUnit · Error Prone · NullAway · Docker Compose

## Links
- Repository: https://github.com/rossbeto/prj_java_spring_ai
- README: [README](https://github.com/rossbeto/prj_java_spring_ai/blob/main/README.md)
