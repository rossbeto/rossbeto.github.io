# Portfolio card: java-micronaut

<!-- Local card (data/projects.yml, mode: local). -->

## Title
java-micronaut: Micronaut 5 service on Gradle Kotlin DSL

## Pitch
The same notes API as my Spring template, built on Micronaut 5 and Gradle, so the two frameworks can be compared on one feature.
- Generated from the `java-micronaut` template of my template catalog.
- Java 25, Gradle Kotlin DSL with a version catalog, Micronaut Data JDBC and Flyway on PostgreSQL 18.
- Work often done with reflection at run time is done here by annotation processors at compile time: data repositories, JSON serializers, validation.
- The same formatting, null-safety, architecture and coverage gates as the Maven templates, as Gradle tasks.

## Media
- `make up`, then `curl -X POST localhost:14500/api/v1/notes -H 'Content-Type: application/json' -d '{"title": "hi"}'` returns `201`.
- API: `/api/v1/notes` create, list (`limit`, `offset`, `include_archived`), get, update, archive.
- Probes: `GET :8081/health/liveness`, `GET :8081/health/readiness`.

## Highlights
**Spring template vs this one**

| | java-spring | java-micronaut |
|---|---|---|
| Build | Maven wrapper | Gradle wrapper, Kotlin DSL, `libs.versions.toml` |
| JDK | found or downloaded by a script | Gradle toolchain, downloaded by the foojay resolver |
| HTTP | Spring MVC on virtual threads | Netty, with the I/O executor on virtual threads |
| Persistence | Spring Data JPA, package-private entity | Micronaut Data JDBC, a package-private record entity |
| JSON | Jackson, reflection | Micronaut Serde, `@Serdeable`, generated at compile time |
| Errors | `@RestControllerAdvice`, `ProblemDetail` | `ExceptionHandler` beans returning `application/problem+json` |
| Environments | `SPRING_PROFILES_ACTIVE` | `MICRONAUT_ENVIRONMENTS` |
| Image | layered jar | `installDist` output, started by its launcher script |

**Details that matter**
- The same layering inside `notes/`: domain < application < persistence / web, checked by ArchUnit, with negative fixtures that break each rule on purpose.
- The domain record `Note` holds every rule: trimmed title, size limits, archived notes are read-only, archiving twice changes nothing.
- A jqwik property test (200 tries) on the domain, next to the example-based tests.
- Errors follow RFC 9457: 404 not found, 409 archived, 422 invalid.
- Error Prone runs on all code; NullAway is an error, and `-Werror` is on, for production code in JSpecify `@NullMarked` packages.
- Spotless (google-java-format) and Checkstyle with zero warnings allowed.
- JaCoCo line coverage gate at 80 %, wired into `check`.
- `application-<env>.yml` for local, ci, stg and prod; `make config-check` checks they have the same keys, take `${DB_PASSWORD}` only, use TLS to the database and hide health details.
- The image runs as user 10001, with a `HEALTHCHECK` on the liveness probe over a shell `/dev/tcp` request.

**Testing**
- The controller is tested as a plain object, with the real service on an in-memory repository: no server, fast.
- One integration test (`NotesApiIT`, tag `integration`): the HTTP stack, Flyway and Micronaut Data on a real Postgres 18 in Testcontainers.
- It runs with `make test-int`, outside `check`, with a 120 s default timeout per test.

**Lessons**
- Same domain, different framework: with the rules in a plain record, the framework is a detail at the edges.
- Compile-time processing moves mistakes in repositories and serializers from run time to the build.
- Test the controller as a plain object for fast feedback, and keep one real-database test for the wiring.
- A Gradle toolchain with the foojay resolver replaces a JDK download script: the build fetches the Java it needs.
- A version catalog keeps every version in one file, so dependency bumps are easy to group and review.

## Tech stack
Java 25 · Micronaut 5.2 · Netty · Micronaut Data JDBC · Micronaut Serde · Micronaut Validation · Flyway · PostgreSQL 18 · Gradle (Kotlin DSL, version catalog) · JUnit 6 · jqwik · AssertJ · ArchUnit · Testcontainers · Error Prone · NullAway · Spotless · Checkstyle · JaCoCo · Docker Compose

## Links
- Repository: https://github.com/rossbeto/prj_java_micronaut
- README: [README](https://github.com/rossbeto/prj_java_micronaut/blob/main/README.md)
