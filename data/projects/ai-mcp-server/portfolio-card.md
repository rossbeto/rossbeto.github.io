# Portfolio card: ai-mcp-server

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ai-mcp-server: MCP server, stdio locally, OAuth over HTTP

## Pitch
A Model Context Protocol server that lets an AI model search and add a team's notes, safe to run on a desktop or behind TLS.
- Built on the official MCP Python SDK (`mcp` 2.x): tools, a resource template and a prompt.
- Two transports: stdio for desktop clients, Streamable HTTP for deployed stages.
- Over HTTP it is an OAuth resource server: it verifies bearer tokens, it does not issue them.
- Tested with a real MCP client connected in process, no network.
- Two examples: Claude calling it through the Messages API MCP connector, and a local model calling it over stdio.
- Generated from my skeletons catalog: the `ai-mcp-server` template, rendered with Copier.

## Media
- `make run-stdio`: what a desktop MCP client starts.
- `make run-http`: Streamable HTTP on `http://127.0.0.1:12300/mcp`, no auth, local only.
- `make inspector`: the MCP Inspector against the stdio server.
- `uv run examples/local_model_client.py "What is our refund policy? Cite the note."`: a local model uses the tools.

## Highlights
**What it exposes**

| Kind | Name | Does |
|---|---|---|
| tool | `search_notes(query, limit)` | notes containing every word, at most 20 |
| tool | `add_note(title, body, tags)` | adds a note, returns its id |
| resource template | `note://{note_id}` | one note as Markdown |
| prompt | `summarize(topic)` | search, read and summarise, citing note ids |

**Per stage**

| | local | ci / stg / prod |
|---|---|---|
| Transport | stdio | Streamable HTTP, port 8000 in the image |
| Auth | off | JWT bearer tokens, required |
| Issuer and JWKS | none | must be https URLs |
| Required scope | - | `notes:read` |

**Details that matter**
- Tokens are checked against the identity provider's JWKS: signature (RS256 or ES256), issuer, audience, expiry.
- A bad token returns no identity instead of an exception.
- Tests sign tokens with a locally generated RSA key and reject a wrong audience, a wrong issuer and an expired token.
- Settings refuse HTTP without auth in a deployed stage, and refuse non-https issuer, JWKS or public URLs.
- Logs go to stderr: over stdio, stdout belongs to the protocol.
- Bad input is a tool error the model can read, not a crashed server (an empty title is tested).
- The data store is plain Python: import-linter forbids it from importing `mcp` or `jwt`, so it can be swapped for a real API.
- The image runs as a non-root user (uid 10001).

**Two ways for a model to call it**
- Claude, hosted: `examples/claude_connector.py` uses the Messages API MCP connector (`mcp_servers` plus an `mcp_toolset` tool). It needs a public HTTPS URL and a token.
- Local: `examples/local_model_client.py` starts the server over stdio and runs a small tool loop against Ollama's Anthropic-compatible endpoint.
- The local loop stops after 6 turns, uses temperature 0, thinking off and no SDK retries.

**Lessons**
- Verify tokens, don't issue them: as a resource server, the identity provider keeps the hard part and the server checks issuer, audience and scope.
- Over stdio, stdout is the protocol: logging to stderr keeps a stray log line from corrupting a message.
- Keep the domain out of the protocol layer: the notes store knows nothing about MCP, so it can be replaced by a real system's API.
- Test with a real client instead of mocks: the in-process `mcp.Client` exercises listing, calling, reading and tool errors exactly as a desktop client would.
- A hosted connector needs a public URL; a local stdio loop gives the same experience with no URL, no key and no spend.

## Tech stack
Python 3.14 · uv · MCP Python SDK · Streamable HTTP · OAuth 2.0 resource server · PyJWT (JWKS) · Pydantic · structlog · Anthropic SDK · Ollama · Docker · pytest · mypy strict · import-linter · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ai_mcp_server
- README: [README](https://github.com/rossbeto/prj_ai_mcp_server/blob/main/README.md)
