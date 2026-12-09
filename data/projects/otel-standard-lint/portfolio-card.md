# Portfolio card: otel-standard-lint

<!-- Local card (data/projects.yml, mode: local). -->

## Title
otel-standard-lint: check observability rules before deploy

## Pitch
A linter for the parts of an observability standard you can check before anything is deployed: collector configs, resource attributes, log records and alert definitions.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- Five subcommands: `collector`, `attrs`, `records`, `alarms`, `dt-alerts`.
- The rules are configurable house rules: required attributes, log types, priorities and alert categories are constants in one file.
- Static only: it reads files, it never runs a collector.
- Python 3.10+ with PyYAML only; 31 unit tests.
- Early stage: one commit, tested on example files.

## Media
- `python3 -m unittest -v`: 31 tests, grouped by attributes, collector, Lambda, records, alarms and command line.
- `python3 -m otel_standard_lint collector examples/lambda-good.yaml --runtime lambda --env prd --catalog-name orders --function-timeout 30`: a note that the worst-case drain time is 24 s, with 6 s headroom in 30 s.
- `python3 -m otel_standard_lint records examples/records.ndjson --fail-under 0.95`: per-service share of compliant log records; exit 1 below 95%.
- `aws cloudwatch describe-alarms --output json > alarms.json && python3 -m otel_standard_lint alarms alarms.json`: tag and routing checks on real alarm output.

## Highlights
**What each command checks**

| Command | Checks |
|---|---|
| `collector` | OpenTelemetry Collector YAML: logs only go to the central log pipeline (a Kinesis stream), metrics to Dynatrace are delta, required resource attributes, a `log.type` default, `memory_limiter` first, no debug exporters in prd |
| `attrs` | an `OTEL_RESOURCE_ATTRIBUTES` string: required keys, a `service.name` naming rule, valid `log.type` values |
| `records` | OTLP/JSON log records per service: required attributes, `log.type`, body, severity, trace id |
| `alarms` | CloudWatch alarms routed to Incident.io: `[team:][priority:][service:][runbook:]` tags, runbook on `24x7` alarms, topic in the same region, `OKActions` set |
| `dt-alerts` | Dynatrace alert definitions: name format, routing priority, runbook URL |

**Rules with a reason**
- Lambda freezes the sandbox when the handler returns, so queued telemetry is lost. The linter wants the decouple processor last, retries and the sending queue off, and queue size x exporter timeout below the function timeout.
- `log.type` must be written exactly (`audit`, not `Audit`): a router that compares exactly sends `Audit` to the general store.
- Dynatrace accepts delta metrics only, so `cumulativetodelta` is expected before it (a warning, since producers can send delta themselves).
- SNS alarm actions can't cross regions, and an alarm without `OKActions` never resolves its incident.
- Naming checks catch env and region names inside `service.name` (such as a `-prd` suffix) without false hits on similar words.

**Practical details**
- Pass what the app's SDK already sets (`--resource-attributes`, `--service-name`), so the collector isn't blamed for missing keys. Resource detectors count for the attributes they add.
- `${env:X}` values count as set; their content can't be checked.
- Every command exits 1 on an error-level finding; `--min-level warn` hides notes. A CI loop over all collector configs is in the README.

**Lessons**
- Most observability mistakes are visible in config before deploy; a linter is cheaper than a missing log in an incident.
- Encode the reason with each rule, or nobody will trust the finding.
- Keep the standard's values in one constants file, so the same checks fit another team's standard.

## Tech stack
Python 3.10+ · PyYAML · unittest · OpenTelemetry Collector · OTLP/JSON · AWS CloudWatch · Incident.io · Dynatrace

## Links
- Repository: private for now; a walkthrough is available on request.
