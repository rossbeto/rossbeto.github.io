# Portfolio card: api-go-nethttp

<!-- Local card (data/projects.yml, mode: local). -->

## Title
api-go-nethttp: one API contract, Go standard library

## Pitch
The shared API contract written the way a Go team would: standard library server and router, no web framework, explicit wiring in `main`.
- One member of my "API family": the same OpenAPI contract in Python, Go, Java, .NET and Rust.
- `http.ServeMux` patterns, a pgx v5 pool, goose migrations embedded in the binary, `log/slog` JSON logs.
- A static binary in a distroless image, and Terraform for ECS Fargate in `infra/`.
- Docker is the only requirement: Go and golangci-lint run from pinned images (`scripts/tool.sh`).
- Generated from a template in my skeletons catalog.

## Media
- Routes: `mux.HandleFunc("GET /api/v1/items", api.listItems)`, no router library.
- Start: `make up`, then `GET http://127.0.0.1:13200/api/v1/items`.
- Contract: `make contract` runs the family's shared hurl file against the stack.
- Entrypoint: `/app/server serve | migrate | healthcheck`.

## Highlights
**Shared with the other four members**
- Same four endpoints, same RFC 9457 problems, same `X-Request-ID` echo, same hurl contract test.
- Same five env files and rules: deployed environments need TLS to the database and JSON logs.
- `serve` never migrates. The pipeline runs `migrate` as a one-off ECS task first.

**The Go choices**

| Concern | Choice in this member | Why |
|---|---|---|
| Router | `http.ServeMux` (method + path patterns, Go 1.22+) | all the contract needs, nothing to upgrade |
| Middleware | plain `func(http.Handler) http.Handler` | no framework type to learn |
| Database | pgx v5 `pgxpool` | native Postgres driver |
| Migrations | goose, SQL files in an `embed.FS` | the binary carries its schema |
| Config | `os.LookupEnv` + hand-written validation | no config library |
| Image | `CGO_ENABLED=0` static binary, distroless `static-debian13:nonroot` | no shell, no libc |

The README also lists when chi, Gin/Echo or Fiber would be the better pick.

**Details that matter**
- The handler chain reads as one line: `requestLog(log, recoverer(log, http.TimeoutHandler(mux, 10*time.Second, "")))`.
- The server sets `ReadHeaderTimeout` 5 s, `WriteTimeout` 15 s, `IdleTimeout` 60 s.
- Shutdown: `signal.NotifyContext` on SIGTERM, then `server.Shutdown` with a 20 s deadline.
- The pool is lazy (`MinConns = 0`, 2 s connect timeout): `/healthz` answers while the database is down.
- `/readyz` pings with its own 2 s `context.WithTimeout`.
- The recoverer turns a panic into a `500` problem, but re-panics `http.ErrAbortHandler` as the standard library expects.
- Migrations reuse the same pool through `stdlib.OpenDBFromPool`, so there is one connection setup.
- Distroless has no shell or curl: the binary's own `healthcheck` subcommand is the Docker `HEALTHCHECK`.
- `config.Load` takes a `Source` (lookup and read functions), so tests pass maps instead of touching the process.
- The repository interface lives in `internal/items`, on the consumer side.

**The layer rule, without a tool**
- `internal/archtest` parses imports with `go/parser`.
- `httpapi` may not import `internal/postgres`, pgx or `database/sql`.
- `items` may not import any web, database or third-party package.
- `TestTheRuleFires` proves the check can fail: the adapter does import pgx.

**Checks**
- `make lint`: `go vet`, gofumpt and goimports, golangci-lint v2 (gosec, errorlint, revive, noctx, bodyclose).
- `make test`: `go test -race -timeout 120s` with `httptest`, no listener; a script fails the build below 80 % coverage.
- `make test-int`: build tag `integration`, one Testcontainers Postgres, 600 s limit.

**Lessons**
- Since Go 1.22 the standard `ServeMux` matches methods and path patterns, so a router library is optional for an API this size.
- A distroless image has no shell or curl, so the binary carries its own `healthcheck` subcommand for Docker.
- Declare the repository interface where it is consumed (`internal/items`), the Go way, and keep the adapter replaceable.
- Inject the environment as functions (`config.Source`): settings tests pass maps and never touch the process.
- An architecture rule should be able to fail: a companion test confirms the adapter really imports pgx.

## Tech stack
Go 1.27 · net/http · pgx v5 · goose · log/slog · PostgreSQL 18 · testcontainers-go · golangci-lint · gofumpt · hurl · distroless · Docker Compose · Terraform · AWS ECS Fargate · RDS · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_api_go_nethttp
- README: [README](https://github.com/rossbeto/prj_api_go_nethttp/blob/main/README.md)
