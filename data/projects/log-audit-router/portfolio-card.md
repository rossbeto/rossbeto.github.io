# Portfolio card: log-audit-router

<!-- Local card (data/projects.yml, mode: local). -->

## Title
log-audit-router: keep audit logs out of the general lake

## Pitch
A small Python library and CLI that routes OpenTelemetry log records to a general output, a restricted output and an APM copy, by `log.type` and severity.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: exact string matching on `log.type` lets `Audit` or `audit ` land in the general log lake, and a severity-only APM filter also ships audit records to the APM vendor.
- Here `log.type` is lower-cased and trimmed once, and the normalised value is written back onto the record.
- What an untagged record means is an explicit policy (`--untagged restricted|application`), restricted by default.
- Restricted records never reach the APM copy; the copy is WARN+ and truncated to fit a size limit.
- Python standard library only, OTLP/JSON input; early stage, one commit, unit tests only.

## Media
- `python3 -m unittest -v`: `Ran 13 tests ... OK`.
- `python3 -m log_audit_router examples/payloads.ndjson`: 5 payloads give 2 general, 4 restricted, 1 APM.
- `... --untagged application`: the same file gives 4 general, 2 restricted, 2 APM.
- `... --out out/`: writes `general.ndjson`, `restricted.ndjson` and `apm.ndjson`.

## Highlights
**Three outputs**

| Output | Gets | Typical sink |
|---|---|---|
| `general` | everything not restricted | the general log bucket |
| `restricted` | `log.type` `audit` or `access`, and untagged by default | an audit bucket with its own key |
| `apm` | a WARN+ copy of non-restricted records, truncated to fit | an APM vendor |

**Details that matter**
- A record-level `log.type` wins; a resource-level tag fills untagged records.
- Anything that isn't OTLP/JSON (text, binary, `{}`, 100,000 nested brackets) is kept as a raw record with `router.parse_error`, never dropped.
- Undecodable bytes are stored as hex; clients cannot set `router.*` attributes.
- `fit()` truncates the body with a marker and re-measures, so JSON escaping cannot push a record over the limit; records that still don't fit are counted as dropped.
- `severityNumber` wins; otherwise `severityText` by name; unknown text is 0.

**Lessons**
- Normalise a routing key once, at the edge, and store the result, so every consumer reads the same value.
- Make defaults for untagged data explicit and fail-safe; hidden defaults drift between teams.
- Routing to a third-party tool needs its own sensitivity filter, not only a severity filter.

## Tech stack
Python 3.10+ standard library · OpenTelemetry logs (OTLP/JSON) · NDJSON · unittest

## Links
- Repository: private for now; a walkthrough is available on request.
