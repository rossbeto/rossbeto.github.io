# Portfolio card: aws-access-kit

<!-- Local card (data/projects.yml, mode: local). -->

## Title
aws-access-kit: lint access repos and OIDC trust policies

## Pitch
A Python CLI of checks for a developer AWS access setup: per-account access repositories, the IAM trust policies they create, and credential refresh timing.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: per-account access repositories (IAM roles, Terraform backends, deploy workflows) drift in quiet ways, e.g. a backend glob that matches nothing deploys nothing and fails nothing.
- `repo` lints the stages, profiles, backend files and the deploy and PR workflows of an access repository.
- `trust` lints IAM roles from `aws iam get-account-authorization-details`: GitHub OIDC audience and subject, one repository, protected subjects, and what an unprotected subject can do.
- `expiry` and `names` compute `credential_process` timing and deterministic SSO profile section names.
- Python 3.10+ and PyYAML, no AWS or network calls; early stage, one commit, checked on example repos and generated IAM data only.

## Media
- `python3 -m unittest -v`: 33 tests in about 0.2 s.
- `python3 -m aws_access_kit repo examples/repo-good`: 0 errors; `repo examples/repo-gaps`: 8 errors, 9 warnings.
- `python3 -m aws_access_kit trust examples/auth-details-gaps.json --prod`: 7 errors, 3 warnings.
- `python3 -m aws_access_kit expiry --min-session 900`: boto3 renews every 1800 s, the Go SDK every 2700 s.

## Highlights
**Some findings**

| Code | Level | Meaning |
|---|---|---|
| `DEPLOY-GLOB-EMPTY` | error | A backend pattern matches no file, so nothing deploys and nothing fails |
| `DEPLOY-NO-ENVIRONMENT` | error | A deploy job without a GitHub environment: no approval gate, and the OIDC subject is the ref |
| `PR-PLAN-NOT-GUEST` | error | A PR plan with a writing profile; PR code is untrusted, so plans must use the read-only role |
| `OIDC-NO-AUD`, `OIDC-WILDCARD-REPO` | error | The trust does not pin the audience or one repository |
| `UNTRUSTED-WRITE`, `UNTRUSTED-SECRET-READ` | error | A role reachable from a PR, branch, tag or wildcard can write or read secrets |
| `GUEST-READS-DATA` | error | `ReadOnlyAccess` reachable from an unprotected subject without a data-read deny |

**Details that matter**
- Protected OIDC subjects are `environment:<name>` and `ref:refs/heads/main`; everything else counts as untrusted.
- The repo check also wants production after a lower stage, flags mutable `@main` refs and floating Terraform, and checks bucket names against the stage's account.
- `expiry` warns when a `min_session_length` would make SDKs renew on every call.
- Output lines are `LEVEL CODE where: message`; exit code 1 on an error, so it can gate CI.
- Limits: AWS-managed policies are known by name only; the write test is a verb heuristic; the data-read deny list is not a full catalogue.

**Lessons**
- The OIDC trust policy is the real security boundary of a CI role; pin audience, repository and protected subjects.
- "Nothing matched" should be an error: silent no-ops hide broken deploys.
- Credential refresh timing differs per SDK; compute it instead of guessing.

## Tech stack
Python 3.10+ · PyYAML · AWS IAM (trust policy analysis) · GitHub Actions OIDC · AWS IAM Identity Center (SSO) profiles · Terraform backends · unittest

## Links
- Repository: private for now; a walkthrough is available on request.
