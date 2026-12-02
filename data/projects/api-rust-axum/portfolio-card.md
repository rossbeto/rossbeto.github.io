# Portfolio card: api-rust-axum

<!-- Local card (data/projects.yml, mode: local). -->

## Title
api-rust-axum: one API contract, Rust with axum and sqlx

## Pitch
The shared API contract in Rust: axum on tokio, sqlx for Postgres, and middleware taken from the tower ecosystem.
- One member of my "API family": the same OpenAPI contract in Python, Go, Java, .NET and Rust.
- Migrations are embedded in the binary; TLS to the database is rustls, so there is no OpenSSL.
- A binary in a distroless image, and Terraform for ECS Fargate in `infra/`.
- Docker is the only requirement: `make setup` builds a pinned toolchain image once (`rust:1.100` + cargo-llvm-cov).
- Generated from a template in my skeletons catalog.

## Media
- Start: `make up`, then `GET http://127.0.0.1:13600/api/v1/items`.
- Contract: `make contract` runs the family's shared hurl file against the stack.
- Entrypoint: `/app/server serve | migrate | healthcheck`.
- Gates: `make lint` (clippy pedantic, `-D warnings`) and `make test` (coverage at least 80 %).

## Highlights
**Shared with the other four members**
- Same four endpoints, same RFC 9457 problems, same `X-Request-ID` echo, same hurl contract test.
- Same five env files and rules: deployed environments need the database host, TLS and JSON logs.
- `serve` never migrates.

**The Rust choices**

| Concern | Choice in this member |
|---|---|
| Web | axum 0.8 on tokio and hyper |
| Middleware | tower-http: `SetRequestIdLayer`, `PropagateRequestIdLayer`, `CatchPanicLayer`, `TimeoutLayer` |
| Database | sqlx with runtime-checked queries (`query_as`), lazy pool |
| Migrations | `sqlx::migrate!("./migrations")`, embedded at compile time |
| Logs | tracing + tracing-subscriber, JSON |
| Image | release build (thin LTO, stripped) on distroless `cc-debian13:nonroot` |

The README compares actix-web, Rocket and Diesel/SeaORM.

**Details that matter**
- Queries are checked at run time, not with the `query!` macros: the build never needs a database or an offline cache.
- The README states the cost: a typo in SQL fails in `make test-int`, not at compile time.
- `ItemRepository` returns a boxed future, so handlers hold it as `Arc<dyn ItemRepository>` and tests swap in a fake.
- A panic becomes a `500` problem through `CatchPanicLayer::custom`; a slow request ends after 10 s.
- `/readyz` wraps the ping in `tokio::time::timeout` of 2 s.
- The pool uses `connect_lazy_with` and a 2 s acquire timeout: `/healthz` answers while the database is down.
- Shutdown: `axum::serve(…).with_graceful_shutdown(…)` on SIGTERM, then `pool.close()`.
- The `healthcheck` command writes a raw `GET /healthz HTTP/1.0` over a `TcpStream`: no HTTP client crate just for a probe.
- `unsafe_code = "forbid"` in `Cargo.toml`.

**Checks**
- Router tests call `tower::ServiceExt::oneshot` with a fake repository: no listener, no port.
- Each router test is wrapped in `tokio::time::timeout`.
- One test points the real repository at a closed port and expects `503` within the timeout.
- `tests/architecture.rs` reads the source: `items.rs` must not use axum, sqlx or tower; `http.rs` must not use sqlx.
- `make test`: `cargo llvm-cov --fail-under-lines 80`.
- `make test-int`: the `integration` feature, one Testcontainers Postgres, 600 s limit.

**Lessons**
- Runtime-checked sqlx queries keep the build free of a database or an offline cache; the README names the trade-off: SQL errors surface in the integration tests, not the compiler.
- A boxed future in the repository trait keeps it object-safe, so `Arc<dyn ItemRepository>` lets tests swap in a fake without generics everywhere.
- Building on tower means request ids, panic catching and timeouts come as shared, ready-made layers.
- rustls instead of OpenSSL keeps the runtime image small and free of a system TLS library.
- A probe does not need an HTTP client crate: a few bytes over a `TcpStream` are enough for `healthcheck`.

## Tech stack
Rust (edition 2024) · axum · tokio · hyper · tower-http · sqlx · rustls · tracing · serde · thiserror · PostgreSQL 18 · testcontainers · cargo-llvm-cov · clippy · hurl · distroless · Docker Compose · Terraform · AWS ECS Fargate · RDS · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_api_rust_axum
- README: [README](https://github.com/rossbeto/prj_api_rust_axum/blob/main/README.md)
