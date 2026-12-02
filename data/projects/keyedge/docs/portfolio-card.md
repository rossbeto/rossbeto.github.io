# Portfolio card: keyedge

<!-- The portfolio site (prj_porfolio_mk) parses exactly these six `##` sections. Keep the headings; images must
be files in this repository. Tested by scripts/tests/test_docs_policy.py (make docs-policy). -->

## Title
keyedge: Generated tokens and a native sidecar

## Pitch
How do you issue and rotate tokens safely, and check every request next to the service without making the
checker the next outage? A Java 25 lab, run entirely on two local AWS emulators:
- a control plane that stores only peppered hashes, with idempotent creation and overlap rotation;
- a GraalVM-native sidecar: cached verdicts with single flight, a lock-free limiter proven with jcstress,
  a breaker with a fail-static policy, adaptive concurrency;
- the same infrastructure as CDK in Java and in Python, proven byte-identical, run as a real ECS task;
- measured claims with predictions written first, including three that the data refuted.

## Media
- ![The native edge as a percentage of the JVM edge: start-up, memory, p99 latency and CPU](media/native-vs-jvm.svg)
- ![Errors versus offered load for structured concurrency, futures on virtual threads and the Reactor twin](media/vt-vs-reactor.svg)

## Highlights
- **Two emulators, one contract:** the same tests and CDK templates on Floci and AWS Emulator.

## Tech stack
Java 25 · Micronaut 5 · GraalVM native image · virtual threads · structured concurrency · Project Reactor · DynamoDB · Secrets Manager · SSM · KMS · AWS CDK (Java and Python) · cdk-nag · Floci · AWS Emulator · jcstress · JMH · jqwik · PIT · ArchUnit · OpenTelemetry · Prometheus · Grafana · k6 · SOPS + age · cosign · Docker Compose · GitHub Actions

## Links
- [Repository README](https://github.com/rossbeto/prj_keyedge)

