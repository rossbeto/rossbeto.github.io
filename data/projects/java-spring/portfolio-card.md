# Portfolio card: java-spring

<!-- Local card (data/projects.yml, mode: local). -->

## Title
java-spring: Spring Boot 4 service with modules and profiles

## Pitch
A Spring Boot 4 service that is ready for real environments on day one: modules with checked boundaries, safe deployed profiles and a hardened image.
- Generated from the `java-spring` template of my template catalog, on top of the Java base template's quality gates.
- Java 25 and Maven; Spring Data JPA and Flyway on PostgreSQL 18, Actuator, Micrometer and OpenTelemetry.
- The example is a notes API plus a small HTML page with forms and no JavaScript, the target of my test-automation templates.
- One `make ci` runs lint, tests, the Testcontainers test, the config check, the image build and a smoke test.

## Media
- `make up`: app and Postgres on `127.0.0.1:14400`, management on `14401`.
- API: `POST /api/v1/notes`, then list (`limit`, `offset`, `include_archived`), get, update, `POST …/{id}/archive`.
- Probes: `GET :8081/actuator/health/liveness`, `…/readiness` (includes the database), `…/prometheus`.

## Highlights
**Four profiles, one set of keys**

| | local | ci / stg / prod |
|---|---|---|
| Database password | none: Postgres trusts 127.0.0.1 only | `${DB_PASSWORD}` from the platform; no default, so start-up fails without it |
| Database TLS | `sslmode=disable` | `sslmode=require` |
| Health details | always | never |
| Logs | plain text, DEBUG | ECS JSON |
| Trace sampling | 100 % | ci 100 %, stg 50 %, prod 10 % |
| Pool size | 5 | prod 20 |

**Details that matter**
- `make config-check` reads every `application-<env>.yml`: same keys everywhere, the secret only as a placeholder, no `localhost` or `127.0.0.1` in deployed profiles, prod logging at INFO or higher.
- `ProfilesTest` checks the same rules from Java, so a broken profile also fails the unit tests.
- Spring Modulith: `ModularityTest` verifies that modules use only each other's public API and have no cycles.
- Inside the `notes` module, ArchUnit keeps the layers: domain < application < persistence / web, and the domain free of Spring.
- The ArchUnit rules have negative fixtures that break them on purpose, to prove they fire.
- The domain is an immutable record (`Note`) that holds every rule: title 1-200 characters, body at most 10,000, archived notes are read-only, archiving twice changes nothing.
- The JPA entity is package-private; the rest of the service only sees the domain record.
- Hibernate only validates the schema (`ddl-auto: validate`); Flyway owns it, and `clean` is disabled.
- Errors are RFC 9457 problem details: 404 not found, 409 archived, 422 invalid.
- Page size is clamped to 1-100 in the service, whatever the client asks.
- Virtual threads on, graceful shutdown, `open-in-view` off, no stack traces in error responses.
- Metrics and probes live on a separate management port (8081), not behind the load balancer.

**The container**
- Multi-stage build: Maven wrapper on a JDK image, the layered jar extracted onto a JRE image.
- Runs as user 10001; compose adds a read-only root file system, `cap_drop: ALL` and `no-new-privileges`.
- `HEALTHCHECK` calls the liveness probe with a shell `/dev/tcp` request, so the image needs no curl.
- The smoke test starts the built image on ephemeral ports in its own compose project, then checks readiness, the page and the API.

**Testing**
- Unit tests on the domain and the service (an in-memory repository), MockMvc slice tests for the controller.
- One Testcontainers test (`NoteRepositoryIT`): Flyway migrates a real Postgres 18 and a note round-trips. It is time-boxed to 600 s.
- JaCoCo line coverage gate at 80 %.

**Lessons**
- Profiles hold only what differs, and every profile has the same keys: a key missing in prod is caught by `make config-check`, not at deploy time.
- A secret with no default fails fast: a deployed profile without `${DB_PASSWORD}` refuses to start instead of running half-configured.
- Flyway owns the schema and Hibernate only validates it, so every schema change is a reviewed migration.
- Keeping the JPA entity private to the persistence package lets the storage change without touching the business rules.
- Metrics and probes on their own port keep operational endpoints away from public traffic.

## Tech stack
Java 25 · Spring Boot 4.2 · Spring Modulith 2.2 · Spring Data JPA · Flyway · PostgreSQL 18 · Thymeleaf · Actuator · Micrometer · Prometheus · OpenTelemetry · Maven · JUnit 6 · MockMvc · Testcontainers · ArchUnit · jqwik · Error Prone · NullAway · JaCoCo · Docker Compose

## Links
- Repository: https://github.com/rossbeto/prj_java_spring
- README: [README](https://github.com/rossbeto/prj_java_spring/blob/main/README.md)
