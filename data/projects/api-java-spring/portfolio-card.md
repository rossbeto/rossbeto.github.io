# Portfolio card: api-java-spring

<!-- Local card (data/projects.yml, mode: local). -->

## Title
api-java-spring: one API contract, Spring Boot 4 on Tomcat

## Pitch
The shared API contract on the most common Java stack, kept thin: Spring Boot 4, embedded Tomcat, virtual threads and plain SQL.
- One member of my "API family": the same OpenAPI contract in Python, Go, Java, .NET and Rust.
- `JdbcClient` instead of JPA, Flyway, `ProblemDetail` errors, ECS-format JSON logs.
- The strict Java quality gates: Error Prone, NullAway, Spotless, Checkstyle, JaCoCo, ArchUnit.
- Terraform for ECS Fargate in `infra/`.
- Generated from a template in my skeletons catalog.

## Media
- Start: `make up`, then `GET http://127.0.0.1:13400/api/v1/items`.
- Contract: `make contract` runs the family's shared hurl file against the stack.
- Migrations: the image's `migrate` command starts Spring without a web server, runs Flyway, exits.
- Mutation tests on demand: `make mutation` (PIT, kept out of `make ci`).

## Highlights
**Shared with the other four members**
- Same four endpoints, same RFC 9457 problems, same `X-Request-ID` echo, same hurl contract test.
- Same `APP_ENV` model with `config/<APP_ENV>.env` files, and the same deployed-environment rules.
- `serve` never migrates.

**The Java choices**

| Concern | Choice in this member |
|---|---|
| Server | Spring Boot 4.2 with embedded Tomcat |
| Concurrency | `spring.threads.virtual.enabled`: blocking JDBC on virtual threads |
| Database | `JdbcClient` with plain SQL on a Hikari pool, no JPA |
| Migrations | Flyway, enabled only under the `migrate` profile |
| Errors | `@RestControllerAdvice` extending `ResponseEntityExceptionHandler` |
| Logs | Spring Boot structured logging, `ecs` format when `LOG_FORMAT=json` |
| Image | layered jar on `eclipse-temurin:25-jre`, user 10001 |

The README also covers Jetty/Undertow, Quarkus/Micronaut and Javalin/Helidon as alternatives.

**Details that matter**
- Spring profiles are not the environment switch. Like the other four languages, `APP_ENV` picks `config/<APP_ENV>.env`, imported as properties.
- The only profile is `migrate`: `WebApplicationType.NONE`, Flyway runs, `SpringApplication.exit` returns the code.
- `AppProperties` is a record that validates itself in its compact constructor: deployed environments need `DB_HOST`, TLS and JSON logs.
- The Hikari pool is lazy (`initializationFailTimeout` -1, 2 s connection timeout): the app starts while the database is down.
- Graceful shutdown with a 20 s phase timeout, inside the 30 s ECS allows.
- `RequestIdFilter` puts the id into the MDC, so every log line of the request carries it.
- The Docker `HEALTHCHECK` uses bash `/dev/tcp`, not `java … healthcheck`: no JVM start every 10 s.
- Jackson writes `snake_case`, so `created_at` matches the contract without annotations.
- JVM memory follows the container limit: `-XX:MaxRAMPercentage=75`.

**Checks**
- NullAway runs as an error in JSpecify mode on main code; Error Prone also runs on tests.
- ArchUnit: `web` never depends on `persistence` or JDBC; `domain` has no Spring, Jackson or Jakarta.
- `theRulesCanFire` proves the rule is not empty: `JdbcItemRepository` really depends on Spring JDBC.
- Web tests use MockMvc on the real context with a fake repository; jqwik property tests cover the limit rule.
- JaCoCo fails the build under 80 %; JUnit's default timeout is 120 s per test.
- `make test-int`: `*IT` tests with Failsafe and one Testcontainers Postgres.

**Lessons**
- Virtual threads make blocking JDBC cheap, so plain `JdbcClient` code scales without a reactive stack.
- Choose `JdbcClient` over JPA for a starter: plain SQL, fewer moving parts; the full JPA version is a separate template.
- One environment model across five languages (`APP_ENV` plus env files) beats Spring profiles here; the only profile, `migrate`, is a command, not an environment.
- Probe health without starting a JVM: bash `/dev/tcp` keeps a 10 s HEALTHCHECK cheap.
- Prove an ArchUnit rule has teeth with a positive case (`theRulesCanFire`), otherwise an empty package passes silently.

## Tech stack
Java 25 · Spring Boot 4.2 · Tomcat · virtual threads · JdbcClient · HikariCP · Flyway · PostgreSQL 18 · JUnit 5 · jqwik · ArchUnit · Testcontainers · Error Prone · NullAway · Spotless · Checkstyle · JaCoCo · PIT · Maven · hurl · Docker Compose · Terraform · AWS ECS Fargate · RDS · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_api_java_spring
- README: [README](https://github.com/rossbeto/prj_api_java_spring/blob/main/README.md)
