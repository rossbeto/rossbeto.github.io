# Portfolio card: event-pipeline-lab

<!-- The portfolio site (prj_porfolio_mk) parses exactly these six `##` sections. Keep the headings;
images must be files listed in `media`. Links are absolute (a local card resolves no relative link
into the repo). Checked by tests/unit/test_portfolio.py. -->

## Title
event-pipeline-lab: shop events to a lake, every row counted

## Pitch
How do you show that an event pipeline loses nothing and counts nothing twice? Run it, then check every row against an answer you knew in advance.
- The path: an HTTP intake, a stream, a processor, an S3 raw zone, then a Delta table. It all runs on one laptop, on a local AWS emulator.
- A generator plays 90 days of a made-up online shop and adds faults on purpose: duplicates, late events, broken JSON, personal data where it should not be. It also writes down what should happen to every message.
- A reconcile tool compares each step with that answer. On the main test run, all 72,227 messages are accounted for, and none is lost or written twice.
- One setting switches the stream from Kinesis to Kafka. The numbers stay exactly the same.

## Media
- ![The path of one event: generator, intake API, stream, processor, raw zone, landing and Delta table, with rejected data going to a bad-data bucket and rule breakers to a dead-letter queue](media/pipeline-flow.svg)
- ![The numbers of the main test run, the same on Kinesis, Kafka with JSON and Kafka with Avro: 72,227 generated, 694 rejected, 2,081 duplicates removed, 69 dead-lettered, 69,383 written](media/same-numbers.svg)

## Highlights
**Every row has an explanation**
- The generator saves the expected outcome of every message: accepted, rejected and why, duplicate, dead-lettered.
- `epl-reconcile` checks three stages: what reached the stream, what the processor wrote, and the whole chain down to the Delta table.
- Main test run (seed 42): 72,227 generated, 694 rejected, 71,533 accepted, 2,081 duplicates removed, 69 dead-lettered, 69,383 written. Raw zone, landing and Delta all hold 69,383 rows.

**Nothing lost, nothing written twice**
- For each batch, the checkpoint, the duplicate check and the output go into one SQLite transaction. Either all of it is saved, or none of it is.
- Output first goes to an outbox in that same transaction, then to S3 with names that never change. A retry writes the same file again; it never adds a second one.
- Drill: kill the processor with `kill -9` in the middle of a run, then start it again. The reconcile still matches exactly, with 0 duplicates.

**Bad data has a place to go**
- The intake rejects bad events and stores each one with its reason: 358 schema errors, 125 not an object, 108 unknown format and 103 invalid JSON.
- Events that break an order rule, such as a return after the return window, go to a dead-letter queue. You can test a rule fix on a copy first, then replay those events.

**Privacy before the lake**
- Customer and device ids become keyed pseudonyms (HMAC). The block with email, phone, street address and card digits is dropped. Emails and card numbers in free text are masked too.
- A PII scan reads the landing area after each run. On every run here it found nothing.
- Databricks reads only the raw zone, after this filter. Its jobs are ready but switched off.

**Same pipeline, Kinesis or Kafka**

| | Kinesis (AWS emulator) | Kafka (Redpanda), JSON | Kafka, Avro |
|---|---|---|---|
| Main test run | all checks pass | the same numbers | the same numbers |
| Record size (average) | 428 B + 250 B envelope | 428 B, native headers | 236 B |
| p99 at 1,000 msg/s | 717 ms | 334 ms | 1,660 ms (Python encoding) |
| Failed messages | 0 | 0 | 0 |

- Services only see a small interface. One test suite runs against memory, Kinesis and Kafka.
- Avro: the schema is generated from the JSON Schemas. The Schema Registry uses BACKWARD compatibility: a new optional field is accepted, and a breaking change is rejected, in the registry and in CI.

**Run like a service**
- 7 alerts, each linked to a runbook section, and a Grafana dashboard with 15 panels.
- 5 failure drills, each with pass/fail checks: processor crash, S3 outage, poison burst, schema drift, a 10× traffic spike. Every alert fired at least once.
- The drills found two bugs, a shutdown deadlock and an alert set too high to ever fire, and one limit: the emulator keeps only the newest 10,000 records per shard.

**Testing**

| Suite | Tests |
|---|---:|
| Unit (with the in-memory transport) | 317 |
| Integration on the AWS emulator | 12 |
| Kafka contract and integration | 11 |
| Spark and Delta | 3 |
| End-to-end runs (Kinesis, Kafka JSON, Kafka Avro) | 3 of 3 match |

## Tech stack
Python 3.13 · FastAPI · AWS Emulator (Kinesis, S3, SQS, IAM, STS) · boto3 · Kafka (Redpanda 25.2) · confluent-kafka · Avro (fastavro) · Schema Registry · SQLite · PySpark 4.2 · Delta Lake 4.4 · Databricks Asset Bundles (off) · Prometheus · Grafana · Docker Compose · Terraform 1.17 · GitHub Actions · pytest · hypothesis · mypy strict · ruff · uv

## Links
- [Repository](https://github.com/rossbeto/prj_event_pipeline_lab)
- [README](https://github.com/rossbeto/prj_event_pipeline_lab/blob/HEAD/README.md)
- [What the lake gets: the handoff contract](https://github.com/rossbeto/prj_event_pipeline_lab/blob/HEAD/contracts/handoff-contract.md)
- [Kinesis and Kafka compared, with measurements](https://github.com/rossbeto/prj_event_pipeline_lab/blob/HEAD/docs/adr/0006-transport-interface-and-header-envelope.md)
- [Runbook: one section per alert](https://github.com/rossbeto/prj_event_pipeline_lab/blob/HEAD/ops/runbook.md)
- [Capacity and load test](https://github.com/rossbeto/prj_event_pipeline_lab/blob/HEAD/docs/capacity.md)
