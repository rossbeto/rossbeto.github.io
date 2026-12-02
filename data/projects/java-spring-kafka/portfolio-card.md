# Portfolio card: java-spring-kafka

<!-- Local card (data/projects.yml, mode: local). -->

## Title
java-spring-kafka: Kafka outbox relay, idempotent consumer

## Pitch
A Spring Boot 4 service that publishes events to Kafka without losing them, and consumes them without counting any twice.
- Generated from the `java-spring-kafka` template of my template catalog, with the Java quality gates of the other templates.
- The pattern: a transactional outbox, a relay that marks a row only after Kafka acknowledged it, and an idempotent consumer.
- The delivery guarantee is stated plainly: at-least-once delivery; the consumer dedupes, so a redelivered event is counted once.
- Java 25, Maven, PostgreSQL 18 through `JdbcClient`, Kafka 4.1 in KRaft mode (no ZooKeeper).

## Media
- `make up`: app, Postgres and Kafka on 127.0.0.1 (Kafka on `14542`).
- Place an order: `POST /api/v1/orders` with `{"customer": "acme", "amountCents": 1999}` returns `201`.
- `make test-slow`: the whole path on real Kafka and Postgres (Testcontainers).

## Highlights
**The path of one event**

| Step | Class | What makes it safe |
|---|---|---|
| Write | `OrdersService.place` | the order row and the outbox row in one transaction |
| Outbox | `OutboxWriter` | `Propagation.MANDATORY`: it refuses to run outside the caller's transaction |
| Relay | `OutboxRelay` | `FOR UPDATE SKIP LOCKED`, batches of 100; marks `published_at` only after the ack |
| Send | `KafkaPublisher` | `acks=all`, idempotent producer, waits up to 10 s for the ack, throws otherwise |
| Receive | `OrderEventsListener` | auto-commit off, one record at a time (`ack-mode: record`) |
| Dedupe | `IdempotentHandler` | `INSERT … ON CONFLICT DO NOTHING` into `processed_messages` |
| Effect | the projection `customer_stats` | updated in the same database transaction as the dedupe row |
| Failure | `DefaultErrorHandler` | 3 retries, 1 s apart, then a dead-letter topic |

**Details that matter**
- `SKIP LOCKED` lets several app instances relay at once without sending a row twice.
- If a send fails, the relay transaction rolls back and the row stays pending for the next poll (every second).
- The outbox row id travels as a `message-id` header; the consumer dedupes on it.
- No header? The consumer falls back to topic, partition and offset as the id.
- A partial index (`WHERE published_at IS NULL`) keeps the relay's pending-rows query cheap.
- The event is versioned JSON (`"type":"order.placed","version":1`), keyed by order id.
- The domain record `Order` validates itself: a customer is required, the amount is 1 cent to 1,000,000.00; the table repeats the check (`amount_cents > 0`).
- Spring Modulith modules: `orders`, `outbox`, `consumer`, `shared`.
- Deployed profiles talk to Kafka over TLS (`security.protocol: SSL`) and take `${KAFKA_BOOTSTRAP}` and `${DB_PASSWORD}` from the platform.
- `make config-check` enforces that, plus database TLS, no health details and JSON logs in `ci`, `stg` and `prod`.

**Testing**
- `IdempotentHandlerTest`: a duplicate message id is skipped, a new one is handled, with a plain `Set` as the store.
- `OutboxRoundTripIT`: order, outbox, relay, Kafka, consumer, projection, on Testcontainers Kafka and Postgres; the count must be exactly 1, and nothing is left to relay.
- That slow test runs with `make test-slow`, outside `make ci`.
- The `make ci` smoke test starts the built image with Kafka and Postgres on ephemeral ports and places an order.

**Lessons**
- A database write and a Kafka send cannot share one transaction; the outbox turns them into one database transaction plus a relay.
- `Propagation.MANDATORY` turns a misuse (writing an event outside the business transaction) into an immediate error.
- Marking a row only after the ack means at-least-once delivery, so the consumer is built to dedupe from the start.
- The dedupe row and the effect commit together: a redelivery either finds both or neither.
- `SKIP LOCKED` lets the relay scale out to several instances without coordination.

## Tech stack
Java 25 · Spring Boot 4.2 · Spring for Apache Kafka · Apache Kafka 4.1 (KRaft) · PostgreSQL 18 · Spring JDBC (`JdbcClient`) · Flyway · Spring Modulith · Actuator · Micrometer · OpenTelemetry · Maven · JUnit 6 · Testcontainers · ArchUnit · Error Prone · NullAway · Docker Compose

## Links
- Repository: https://github.com/rossbeto/prj_java_spring_kafka
- README: [README](https://github.com/rossbeto/prj_java_spring_kafka/blob/main/README.md)
