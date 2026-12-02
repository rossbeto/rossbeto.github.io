# Portfolio card: java-base

<!-- Local card (data/projects.yml, mode: local). -->

## Title
java-base: Java 25 library with a strict quality toolchain

## Pitch
A Java 25 library where the build itself refuses sloppy code, so every project started from it begins with the same guard rails.
- Generated from the `java-base` template of my template catalog; the service templates (Spring, Micronaut) build on it.
- Maven, through the wrapper; one `make ci` runs exactly what the pull request pipeline runs.
- The example feature is small on purpose: count the words of a text and return the most frequent ones.
- The same feature exists in the Python base template, so the two stacks can be compared side by side.

## Media
- `make ci`: `mvnw verify` with Checkstyle, Error Prone + NullAway, tests and the coverage gate.
- `make mutation`: PIT mutation testing on the domain package.
- `make fmt`: Spotless with google-java-format.

## Highlights
**One gate per concern**

| Concern | Tool | Rule |
|---|---|---|
| Formatting | Spotless, google-java-format | `spotless:check` fails on any diff |
| Names and sizes | Checkstyle | only that: formatting is Spotless', bugs are Error Prone's |
| Bugs and nulls | Error Prone + NullAway | NullAway is an error in `@NullMarked` packages (JSpecify mode), `-Werror` |
| Behaviour | JUnit 6, AssertJ, jqwik | example tests and property tests |
| Layers | ArchUnit | `domain` < `ports` < `adapters` / `app` |
| Test depth | JaCoCo | line coverage at least 85 % |
| Test strength | PIT | at least 80 % of mutants killed in `domain` |

**Details that matter**
- Four packages: `domain` (pure logic), `ports` (`TextSource`), `adapters` (`FileTextSource`), `app` (the `TopWords` use case).
- ArchUnit also checks that the domain does no I/O: no `java.io`, `java.nio.file`, `java.net` or `java.sql`.
- The rules are tested too: `ArchitectureRulesNegativeTest` runs them against fixture classes that break each rule on purpose, and expects them to fail.
- Ties are broken alphabetically, so the result is deterministic.
- A jqwik property checks it on random text: never more than `n` results, sorted by count, no duplicates.
- Words are matched with a Unicode pattern (`\p{L}`) that keeps inner apostrophes and hyphens.
- Value objects are records that validate themselves: a `WordCount` with a blank word or a count below 1 cannot exist.
- The file adapter wraps I/O failures in one port exception (`TextSourceException`), so callers never see `IOException`.
- The Maven Enforcer plugin requires Java 25 and Maven 3.9 or later.
- No JDK installed? `scripts/find-jdk.sh` finds one (Gradle cache, SDKMAN, `/usr/lib/jvm`) or downloads Temurin into `.tools/`, checks its SHA-256, and needs no `sudo`.
- CI pins every GitHub Action to a commit SHA, with read-only permissions, and cancels superseded runs.
- Renovate keeps the versions current.

**Lessons**
- One tool per concern: Spotless formats, Checkstyle checks names and sizes, Error Prone finds bugs, so no two tools fight over the same rule.
- Rules need tests too: the ArchUnit rules take the base package as a parameter, so fixture classes can break them and prove they fire.
- Coverage shows what ran, mutation testing shows what the tests would catch: PIT is aimed at the domain, where the logic lives.
- Null safety is opt-in per package (`@NullMarked`), so it can be adopted gradually without weakening the packages that have it.
- Setup should not need admin rights: the JDK script downloads into the project and checks the checksum before unpacking.

## Tech stack
Java 25 · Maven (wrapper) · JUnit 6 · AssertJ · jqwik · ArchUnit · Error Prone · NullAway · JSpecify · Spotless · google-java-format · Checkstyle · JaCoCo · PIT · GitHub Actions · Renovate · Copier

## Links
- Repository: https://github.com/rossbeto/prj_java_base
- README: [README](https://github.com/rossbeto/prj_java_base/blob/main/README.md)
