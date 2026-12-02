# Portfolio card: ta-java

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ta-java: Playwright for Java and REST Assured test kit

## Pitch
A Java test-automation kit for teams whose test code should live in the same language and build tool as their services.
- Generated from the `ta-java` template of my project template catalog.
- Playwright for Java drives the UI of a notes app; REST Assured checks its JSON API and sets up test data.
- JUnit 6 on Java 25 with Maven; the same scenarios as my pytest-playwright and Robot Framework kits.
- The scenarios are kept apart from the framework's own tests, so a PR build needs no browser and no target.

## Media
- Run: `make e2e` against the local profile; `make e2e PROFILE=stg` against staging.
- Production: `make e2e PROFILE=prod` runs only `@Tag("prod-safe")` tests.
- PR checks: `make ci` (Spotless, Checkstyle, the framework's tests, and every scenario compiled).
- Report: `make report` builds the Allure report from `target/allure-results`.

## Highlights
**Two kinds of tests, two Maven plugins**

| | Framework tests | Scenarios (`*E2E`) |
|---|---|---|
| Plugin | Surefire | Failsafe |
| Needs a browser or a target | no | yes |
| Runs in | `make test`, `make ci` | `make e2e` only |
| Example | `TargetProfileTest`: every profile loads, an unknown one fails | `NotesUiE2E`, `NotesApiE2E` |

**Details that matter**
- `TargetProfile` is a record loaded from `profiles/<profile>.properties`, picked with `-Dprofile=`.
- Any profile other than local must use an https target, or loading it fails.
- Production is guarded twice: `make e2e` adds `-Dgroups=prod-safe`, and write tests also skip themselves with `Assumptions.assumeFalse(prodSafeOnly)`.
- Page objects use `getByTestId` only, and `open()` waits for the notes list before it returns.
- The archive scenario creates its note through the API, then archives it in the browser: fast setup, real UI check.
- Each test gets a fresh browser context; one browser per test class.
- The negative API check expects a 404 with `application/problem+json`.
- Test titles carry a random UUID, so runs do not collide.
- Error Prone runs on every compile, the test code included, and Checkstyle covers the test sources too.
- `scripts/find-jdk.sh` finds a JDK 25, or downloads Temurin into `.tools/` and checks its SHA-256: no sudo needed.

**Lessons**
- Write tests in the same language and build tool as the services, so the developers who own the code also own the tests.
- Split framework tests from scenarios with Surefire and Failsafe: the PR build stays fast and needs no browser.
- Guard production in two layers, tag selection and an in-test assumption, so one mistake is not enough to write to prod.
- Set up through the API, assert through the UI: each browser test checks one real behaviour.
- Bootstrap the JDK with a checksum-verified download: a reproducible build without sudo.

## Tech stack
Java 25 · Maven (wrapper) · JUnit 6 · Playwright for Java · REST Assured · AssertJ · Allure · Surefire · Failsafe · Error Prone · Spotless (google-java-format) · Checkstyle · JaCoCo · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ta_java
- README: [README](https://github.com/rossbeto/prj_ta_java/blob/main/README.md)
