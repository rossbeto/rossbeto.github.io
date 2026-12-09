# Portfolio card: sso-integration-hub

<!-- Local card (data/projects.yml, mode: local). -->

## Title
sso-integration-hub: multi-tenant SSO over SAML and OIDC

## Pitch
A multi-tenant identity hub between customers' identity providers and two products, the way a SaaS company integrates enterprise SSO.
- Federation: one demo customer signs in through SAML 2.0, another through OIDC; home realm discovery picks the IdP from the email domain.
- The hub is itself an OIDC provider: each product gets JWTs with its own audience, tenant and roles.
- One login reaches both products, a C# Payroll app and a TypeScript Expenses app, with no second prompt.
- A SCIM 2.0 directory decides who may sign in; deprovisioning someone ends their live sessions in both products.
- An Admin API (OAuth client credentials, OpenAPI) onboards customers; staff use it through an admin console after signing in with MFA.
- Status: phases 001-008, 010 and 011 done; the offline part of phase 009 (Entra ID readiness) is done, its live run against a real Entra ID tenant is not.

## Media
- `make demo-reset` then `make dev`: Postgres and Keycloak (playing the customers' IdPs) start, tenants are seeded through the Admin API and users provisioned over SCIM.
- `make smoke`: scripted happy paths per phase against the running services, including a signing-key rotation drill with users signed in.
- `make e2e`: Playwright in a real browser: a SAML user reaches Expenses with no prompt, a user without a subscription is refused, an unprovisioned user is refused, a deactivated user is locked out.
- `make demo-up` / `make kind-up`: the same demo as containers or on a kind Kubernetes cluster, with the same issuer URL.
- `make test lint`: unit and architecture tests in both stacks, no Docker needed.

## Highlights
**Protocols, done carefully**
- Authorization code with PKCE S256 only; the hub refuses to mint a token without an audience.
- Rolling refresh tokens with reuse detection: a reused token revokes the whole family.
- SAML: signed AuthnRequests, pinned IdP certificates, a replay cache, `InResponseTo`, and an XML signature-wrapping test.
- The hub checks itself that the assertion is signed, because the SAML library accepted a signature on the Response alone.
- OIDC upstream: state, nonce and PKCE, issuer and audience pinned; for Entra ID, single-tenant issuers and "groups overage" refused.

**Identity lifecycle**
- SCIM 2.0 server (Users, Groups, filters, Entra-style PATCH); the directory is checked at every authorize and refresh, and it fails closed.
- HMAC-signed webhooks over the raw body, with one shared test vector verified in both C# and TypeScript.
- Single logout through OIDC Back-Channel Logout 1.0.
- Correlation on the IdP's immutable id (`oid` to SCIM `externalId`), so a reused email can't inherit an old account.
- Tenant policies: MFA per product with step-up (`acr_values` out, `acr` checked and put in the token), no silent downgrade.
- DNS TXT domain verification before a domain routes; a break-glass account whose every use is audited.

**Engineering**
- Domain / Application / Infrastructure / Web layers in both stacks, enforced by architecture tests and dependency-cruiser.
- Every negative test is named after the attack it stops (`docs/security.md` maps attack, defence, test).
- Integration tests on a throw-away Postgres (Testcontainers).
- Chiseled non-root images, kind with the restricted Pod Security Standard, CI on demand with actions pinned by SHA.
- Built with a coding agent from written phase plans; a doc lists where the agent was wrong and what caught it.

**Lessons**
- Test the guardrail itself: a dependency rule once reported "no violations" while skipping the check.
- Test the library against the attack, not only your configuration of it.
- Fakes miss what the database can't run: a query that passed every unit test failed at runtime and only the smoke test caught it.
- An operational claim like "nobody notices a key rotation" needs a drill against the running system.

## Tech stack
.NET 10 · ASP.NET Core · OpenIddict · ITfoxtec SAML 2.0 · EF Core + Npgsql · TypeScript · Node 24 · Fastify · openid-client · jose · Vue 3 + Vite · PostgreSQL · Keycloak · SCIM 2.0 · xUnit · Vitest · Testcontainers · Playwright · Docker · Kubernetes (kind, Kustomize) · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
