# Portfolio card: agentic-harness

<!-- Local card (data/projects.yml, mode: local). -->

## Title
agentic-harness: guidelines, guardrails and evals for agents

## Pitch
What a platform team gives developers so that coding agents (Claude Code, Copilot, any `AGENTS.md` tool) work safely and the same way across many repositories, for a fictional organisation.
- Guidelines as code: one versioned YAML pack renders `AGENTS.md`, `CLAUDE.md` and `.github/copilot-instructions.md`, with a drift check.
- Guardrails in layers from one policy file: a deny list, a PreToolUse hook that fails closed, a pre-commit secret scan and an audit log.
- Skills with evals that compare pass rate and cost with and without the harness; record/replay makes the gate free and offline.
- An MCP server (`guideline-lookup`) in Python, TypeScript and C#, checked by one contract suite through a real MCP client.
- A read-only audit agent: one planning call, scoped workers, and a code evaluator that rejects findings it cannot verify.
- Status: phases 001-012 done. The model recordings are not committed yet, so the eval numbers are not measured and the tests use scripted models.

## Media
- `make demo`: the 5-minute story on a fresh copy of a sample repo: guidelines applied, drift detected, guardrails blocking, an MCP lookup, a report. Replay, no network, $0.
- `harness hook pre-tool-use` with a `git push` payload: a deny with rule `AGT-001`; `git status` passes with no output.
- `git commit` in the sample repo: blocked by the pre-commit scan (`SEC-001`) with file and line.
- `make mcp-contract`: the same 13 contract tests against the Python, TypeScript and C# servers.
- `make telemetry-up` then `make telemetry-demo`: a local Grafana adoption dashboard fed by the audit log over OpenTelemetry.

## Highlights
**Guidelines and guardrails**
- Teams keep their own notes: the harness owns only a managed block and a lock file with hashes.
- Rules carry machine checks, verified against a sample repo with deliberate violations.
- An error inside the hook denies; the hook path is stdlib only, and a test proves it imports no heavy package.
- False positives are an adoption risk, so the policy tests include an allowed table, such as prose that mentions "password".
- Org-wide managed settings that no repo can switch off.

**Agents**
- A manual tool loop on the Anthropic API: parallel tool calls, budgets per worker and per run, refusal handling, cost from usage.
- Memory with provenance and expiry: a fact whose source changed is not used; semantic recall with sqlite-vec.
- A multi-repo upgrade job works on scratch copies and delivers patches; a person applies each one.
- A single-agent vs orchestrated comparison, to show when multi-agent is not worth it (needs a recorded run).

**Platform**
- A pack change is a release: built reproducibly (same sha256 from two clean clones), pinned, diffed, rolled out repo by repo.
- Agent review workflows in GitHub Actions: manual trigger, least privilege, budget-capped, changed files only.
- A guideline document generated from the pack and checked in CI, so it can't drift from what is enforced.

| Measured in the repo | Number |
|---|---|
| Automated tests (`make ci`) | 665 passing |
| Rules / hook rules / always-denied permissions | 21 / 5 / 4 |
| Skills / eval cases | 3 / 6 |
| Dashboard panels | 23 |

**Lessons**
- Grade with code where code can check; keep a model judge for what it cannot.
- Verify model output before anyone sees it: a finding without evidence is rejected with a reason.
- Record/replay turns model calls into deterministic, free tests, but the real numbers still need a recorded run.

## Tech stack
Python 3.13 · uv · mypy strict · import-linter · pytest · Anthropic API · MCP (Python SDK, TypeScript, C# / .NET 10) · sqlite-vec · OpenTelemetry · Prometheus · Grafana · Docker Compose · GitHub Actions · pre-commit · gitleaks

## Links
- Repository: private for now; a walkthrough is available on request.
