# Portfolio card: ai-agent

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ai-agent: tool-using agent with human approval and budgets

## Pitch
An AI agent service that may search on its own but must ask a person before it does anything with effects.
- A FastAPI service on Postgres: each task is a stored run, advanced one model call at a time.
- Read-only tools run at once; a risky tool parks the run until a person approves or rejects it.
- Every run has a budget in tokens, tool calls and seconds, checked before each step.
- Every model call, tool call, approval and budget stop is a stored step, so a run can be audited and resumed.
- Two runtimes behind one port: its own Messages API loop, or Anthropic's hosted Managed Agents (beta).
- Generated from my skeletons catalog: the `ai-agent` template, rendered with Copier.

## Media
- Start: `POST /api/v1/runs` with `{"task": "Email Ann our refund policy"}`.
- Decide: `POST /api/v1/runs/<id>/approve` or `/reject`.
- Audit: `GET /api/v1/runs/<id>/steps` lists every step of the run.
- `make test`: the loop on recorded model responses (search, email parked, approved, answer).

## Highlights
**Two runtimes, one contract**

| | `messages-api` (default) | `managed-agents` |
|---|---|---|
| Who runs the loop | this service, one Messages API call per step | Anthropic, in a session |
| Our tools | tool calls in the model's response | custom tools, answered by the service |
| Approval gate | yes | yes |
| Providers | Anthropic API, Amazon Bedrock, local Ollama | Anthropic API only: settings refuse the rest |
| In CI | recorded responses | a fake session |

**Details that matter**
- `needs_approval()` is a small pure function: `send_email` needs a person, `search_notes` does not.
- A parked run simply waits: there is no timeout that turns silence into "allow".
- A rejection goes back to the model as a tool error: "A person declined this action. Do not retry it; tell the user it was not done."
- `send_email` only writes to an outbox table: no mail leaves the service.
- Budget defaults: 200,000 tokens, 20 tool calls, 600 s. A stopped run keeps its reason, such as "tool-call budget spent (20 of 20)".
- At most 25 steps per request, so one call can't loop forever.
- The run keeps its full message history in Postgres, so it resumes after an approval or a restart.
- Approving a run that isn't waiting for approval is refused, not replayed.
- A refusal (`stop_reason == "refusal"`) ends the run as `failed` with the model's reason.
- Tool schemas are strict: `"strict": true` and no extra properties.
- The system prompt is a versioned file (`agent.v1.md`).
- Every model call logs one JSON line with tokens and cost; the run adds them up.

**Running it on a local model**
- `LLM_PROVIDER=local` points the same SDK at Ollama: the same tools, approval gate and budget.
- The base URL must be local (loopback, private IP or `host.docker.internal`), checked without a DNS lookup.
- Thinking off, temperature 0, answers capped at 2,048 tokens, no SDK retries.
- Staging and production refuse the local provider.

**Lessons**
- Approval is data, not a waiting thread: the pending call is stored and the run parked, so it survives a restart and anyone can resume it.
- Tell the model what a person decided: a rejection as a tool error makes it report "not done" instead of retrying or pretending.
- Own loop or hosted loop is a trade-off: every step visible and testable, against Anthropic running the loop and billing session runtime.
- Keep policy pure: `needs_approval()` and `Budget.exceeded()` are plain functions, easy to test and easy to extend with input-based rules.

## Tech stack
Python 3.14 · uv · FastAPI · PostgreSQL 18 · SQLAlchemy 2 · Alembic · Anthropic SDK (Messages API, Managed Agents beta, Amazon Bedrock) · Ollama · Pydantic · structlog · Docker Compose · pytest · mypy strict · import-linter · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ai_agent
- README: [README](https://github.com/rossbeto/prj_ai_agent/blob/main/README.md)
