# Portfolio card: api-dotnet-aspnet

<!-- Local card (data/projects.yml, mode: local). -->

## Title
api-dotnet-aspnet: one API contract, ASP.NET Minimal APIs

## Pitch
The shared API contract in C#, on .NET 10 LTS: Minimal APIs on Kestrel, EF Core, and the framework's own problem details.
- One member of my "API family": the same OpenAPI contract in Python, Go, Java, .NET and Rust.
- Kestrel is the server: no IIS, no nginx in the container.
- A chiseled, non-root runtime image, and Terraform for ECS Fargate in `infra/`.
- Docker is the only requirement: the SDK runs from its pinned image (`scripts/tool.sh`).
- Generated from a template in my skeletons catalog.

## Media
- Start: `make up`, then `GET http://127.0.0.1:13500/api/v1/items`.
- Contract: `make contract` runs the family's shared hurl file against the stack.
- New migration: `make migration NAME=AddSomething` (dotnet-ef from the local tool manifest).
- Entrypoint: `dotnet SkApiDotnetAspnet.Api.dll serve | migrate | healthcheck`.

## Highlights
**Shared with the other four members**
- Same four endpoints, same RFC 9457 problems, same `X-Request-ID` echo, same hurl contract test.
- Same five env files and rules; references like `secretsmanager:…` count as "not set".
- `serve` never migrates: `migrate` calls `Database.MigrateAsync()` and exits.

**The .NET choices**

| Concern | Choice in this member | Alternative in the README |
|---|---|---|
| Endpoints | Minimal APIs, `MapGroup("/api/v1")`, `TypedResults` | MVC controllers |
| Host | `WebApplication.CreateSlimBuilder`, Kestrel | — |
| Data | EF Core + Npgsql, `AddDbContextPool`, `AsNoTracking` reads | Dapper |
| Errors | `IExceptionHandler` + `IProblemDetailsService` | — |
| Logs | built-in JSON console logger, UTC timestamps | Serilog |
| Image | `aspnet:10.0-noble-chiseled`, no shell, `$APP_UID` | — |

**Details that matter**
- `make lint` runs `dotnet ef migrations has-pending-model-changes`: the build fails if the model and the migrations drift.
- `Directory.Build.props`: nullable on, warnings as errors, `AnalysisLevel latest-recommended`, code style enforced in the build.
- Central package management: every package version sits in `Directory.Packages.props`.
- Log calls use `[LoggerMessage]` source generators, not string formatting at run time.
- The request id goes into a logging scope, so every line of the request carries it.
- Request timeout 10 s (`AddRequestTimeouts`), shutdown timeout 20 s (`HostOptions`).
- `AddServerHeader = false` on Kestrel; `InvariantGlobalization` on.
- A database failure maps to `503`; anything unexpected to a `500` problem with no detail.
- The chiseled image has no shell or curl: the app's own `healthcheck` argument is the Docker `HEALTHCHECK`.
- The solution uses the XML `.slnx` format.

**Checks**
- Unit tests drive the whole app in process: `App.Build` takes a fake repository and a hook that calls `UseTestServer`.
- NetArchTest: `Web` never depends on `Data`, EF Core or Npgsql; `Items` stays framework-free.
- `TheRulesCanFire` asserts the opposite case fails, so the rules are not empty.
- Tests run on Microsoft.Testing.Platform with a 120 s timeout; a script fails the build under 80 % line coverage.
- `make test-int`: one Testcontainers Postgres for migrations, the query and the ping.

**Lessons**
- Stay on LTS for a starter: .NET 10 is supported to November 2028, while .NET 11 is a short-term release.
- Minimal APIs give the same routing as MVC controllers with less ceremony; the README keeps controllers as the alternative.
- Read-only queries use `AsNoTracking`: EF Core skips change tracking it would never use.
- Make migration drift a lint error (`has-pending-model-changes`) instead of a surprise at deploy time.
- A chiseled image has no shell, so the app's own `healthcheck` argument serves as the Docker probe.

## Tech stack
C# · .NET 10 LTS · ASP.NET Core Minimal APIs · Kestrel · EF Core 10 · Npgsql · PostgreSQL 18 · xUnit v3 · Microsoft.Testing.Platform · NetArchTest · Testcontainers · hurl · chiseled Ubuntu image · Docker Compose · Terraform · AWS ECS Fargate · RDS · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_api_dotnet_aspnet
- README: [README](https://github.com/rossbeto/prj_api_dotnet_aspnet/blob/main/README.md)
