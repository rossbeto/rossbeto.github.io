# Portfolio card: aws-platform-products

<!-- Local card (data/projects.yml, mode: local). -->

## Title
aws-platform-products: self-service AWS with plan guardrails

## Pitch
Standard AWS services as opinionated self-service products: a team writes a short request file and gets a compliant resource, all on a local emulator with no AWS account and no cost.
- A catalog of four products: S3 bucket, SNS topic, PostgreSQL on RDS, and a Kubernetes namespace on EKS.
- Secure defaults are not inputs: KMS, private access, TLS only, alarms, seven required tags, least-privilege policies as outputs.
- `ppctl`, a layered Python CLI: validate, render, plan, gate, apply exactly the saved plan, record in an inventory.
- Eleven Rego rules run on the Terraform plan JSON before apply; every rule has examples that must fail.
- Delivery through Git: a plan per change, a promotion gate from dev to prod, drift detection, remote state with S3 locking.
- Lab status: everything tested runs on the emulator and a local kind cluster; the real-AWS path is wired but has never been run.

## Media
- `make demo-reset demo`: a fresh emulator and kind cluster, then the narrated end-to-end demo (about 4 minutes) that applies a bucket, two topics, a database and a tenant, and reads the guardrails back.
- The same demo shows five rejections: unknown inputs (exit 1, twice), a prod replace stopped by policy (exit 2), a protected prod destroy (exit 4), and a hand-written bucket denied by the plan gate. It fails if any of them doesn't happen.
- On the kind cluster: a privileged pod and an over-quota pod are rejected, and another namespace can't reach the tenant.
- `make gitops-sim`: PR plan, merge, promotion gate, apply, drift and destroy on a throwaway repository (15 expected exit codes).
- `make lint test`: static checks and unit tests, no emulator needed.

## Highlights
**Products with fixed guardrails**
- The `s3-bucket` product has four team inputs; encryption, public access, TLS, naming and tags are not choices.
- Environment opinions live in the module: prod forces versioning and keeps data on destroy, dev stays cheap.
- `product.yaml` is the input contract, and a test checks that it never drifts from the module variables.
- `eks-tenant`: Pod Security `restricted`, a quota preset, default-deny networking, team RBAC and Pod Identity.
- `terraform test` with a mocked provider asserts each guardrail; each assertion was seen failing once.

**A rule is only real if a bad example fails**
- Rules see actions, not only values: a one-line FIFO switch on a prod topic is a delete and create, and is stopped.
- "Only catalog products": a resource outside a product module is denied, so the paved road is enforced.
- 36 Rego unit tests plus 11 real plan fixtures with exact expected rule ids.
- Exceptions are data with an owner, a reason and an expiry date; an expired one stops working.

**Engine and accounts**
- `ppctl` layers (cli, services, domain, ports, adapters) are import-linter contracts; about 130 tests run in under a second with fakes; `mypy --strict`.
- Each environment is its own emulated account with GitHub OIDC roles pinned to one repository; no stored keys.
- An emulator spike came first: every resource type applied, read back and planned again before any product was written.

**What is lab and what isn't**
- The emulator stores IAM policies but does not enforce them, and alarms don't fire: the demo checks configuration, not behaviour under attack.
- Organisation-level controls (SCPs, Config) are designed but not built.

**Lessons**
- Check the emulator before trusting it: a missing read-back API shows up as permanent drift.
- Gate on the plan, not on the inputs: the plan shows what will really be replaced or destroyed.
- Some failures are silent: alarms can't publish to a KMS-encrypted topic unless the key policy allows CloudWatch, and nothing reports it.

## Tech stack
Python 3.13 · uv · Typer · Rich · mypy strict · import-linter · pytest · Terraform 1.17 · OPA Rego (conftest) · tflint · AWS (S3, SNS, KMS, RDS, Secrets Manager, EKS, IAM) · Floci emulator · kind · kubectl · Docker Compose · GitHub Actions (OIDC)

## Links
- Repository: private for now; a walkthrough is available on request.
