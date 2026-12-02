# Portfolio card: nuxt-ai-chat

<!-- Local card (data/projects.yml, mode: local). -->

## Title
nuxt-ai-chat: streaming chat UI with cited answers

## Pitch
A small Nuxt chat front end that streams answers token by token and shows where each answer came from.
- Generated from the `nuxt-ai-chat` template of my project template catalog, for its retrieval (RAG) backend.
- No model runs here: the backend calls the model, this app only shows the stream.
- The browser talks only to Nuxt; one server route is the only caller of the backend.
- With the backend in local mode (Ollama, `qwen3:8b`), the chat works with no API key and no spend.

## Media
- Run: `make dev`, then `http://127.0.0.1:12600`, against the backend in `NUXT_BACKEND_URL`.
- Checks: `make ci` runs ESLint, `nuxt typecheck`, Vitest and the Docker image build.
- Stream: `POST /api/chat` with `{"message": "..."}` returns `text/event-stream`.

## Highlights
**A thin BFF in front of the model backend**
- `server/api/chat.post.ts` forwards the message to the backend's `/api/v1/ask?stream=true`.
- It passes the SSE body straight through with `sendStream`: no buffering of the whole answer.
- The backend URL is server-side runtime config, so it never reaches the browser.
- Messages shorter than 3 characters are refused with a 422, before any backend call.

**Streaming, parsed by hand**
- `useChat()` reads the response with `fetch` and a `TextDecoderStream`, chunk by chunk.
- `parseSse()` splits the buffer into complete events and keeps the unfinished rest for the next chunk.
- `applyEvent()` folds each event into the message: `delta` appends text, `citations` sets sources, `refusal` sets an error.
- Unknown events, like `done`, leave the message unchanged.
- Both functions are pure TypeScript with no Vue, so Vitest tests them directly.

**Details that matter**
- Each citation shows the document title, the page and the quoted text.
- A refusal is shown as an alert, not mistaken for an empty answer.
- A failed request or a non-OK status becomes an error on that message; the conversation stays.
- The send button is disabled while an answer is streaming, so one question is in flight at a time.
- With a local model, citations come from the `[n]` markers the model writes.
- The image runs Node 26 as a non-root user (UID 10001).

**Lessons**
- Put a thin server route in front of the model backend: its address never reaches the browser.
- Stream straight through instead of buffering: the first token reaches the user as soon as it is written.
- Keep the stream parser pure: code with no framework in it is easy to test, half-received events included.
- Treat a refusal as its own state, not an empty answer, so the user knows why nothing came back.
- Make the model a backend setting: the same UI works with a cloud model or a free local one.

## Tech stack
Nuxt 4 · Vue 3 · Nitro · TypeScript (strict) · Server-Sent Events · Fetch Streams API · Vitest · ESLint · Docker · pnpm · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_nuxt_ai_chat
- README: [README](https://github.com/rossbeto/prj_nuxt_ai_chat/blob/main/README.md)
