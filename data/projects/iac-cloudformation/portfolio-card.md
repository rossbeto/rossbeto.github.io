# Portfolio card: iac-cloudformation

<!-- Local card (data/projects.yml, mode: local). -->

## Title
iac-cloudformation: plain CloudFormation YAML, three stages

## Pitch
One container service on AWS in three stages (ci, stg, prod), as plain CloudFormation YAML with no templating layer.
- What you review is exactly what CloudFormation runs: five templates, stage switches as `Conditions`, stacks linked by exports.
- Generated from a template in my skeletons catalog; it builds the same resources as the CDK and Terraform versions, from the same config files.
- A small Python script turns `config/<stage>.yaml` into parameters and tags, after checking the prod rules.
- Real AWS gets change sets for a person to review; nothing is executed automatically.

## Media
- Everything the PR pipeline runs: `make ci` (cfn-lint, cfn-guard, ruff, mypy strict, pytest, config-check, params).
- Local AWS: `make emu-up`, `make deploy STAGE=ci`, then `make destroy STAGE=ci && make emu-down`.
- Real AWS review: `ALLOW_REAL_AWS=yes make changeset STAGE=ci` prints what each stack would change.

## Highlights
**Two kinds of rules, two checkers**

| Rule depends on | Checked by | Examples |
|---|---|---|
| the stage's values | `scripts/params.py` and `make config-check` | prod: 3 AZs, NAT per AZ, at least 2 on-demand tasks, Multi-AZ database with 30 days of backups, WAF block, HTTPS |
| nothing (always true) | cfn-guard (`guard/rules.guard`) | encrypted private buckets, RDS-managed password, snapshot on delete, TLS 1.2+, no secret-looking names in a task's environment, ECR immutable and scanned |

**Details that matter**
- Stacks are separate and linked by exports (`<service>-<stage>-vpc-id`, `…-db-secret-arn`), not nested: nested stacks need an S3 bucket for child templates, and separate stacks review one at a time.
- `params.py` refuses to write parameters for an unsafe prod, so a bad config never reaches CloudFormation.
- It writes one `.params` file per stack, one `tags` file and the deploy order into `.build/<stage>/`.
- Six cfn-guard rules. `tests/fixtures/broken.yaml` breaks every one of them on purpose, and a test checks that each rule fails on it.
- The secret-name rule also looks inside an `Fn::If`, and a test proves it by adding a token to the real service template.
- cfn-guard 3.3.0 is downloaded into `.tools/` and checked against the release's SHA-256 before use.
- `scripts/changeset.sh` creates one change set per stack and prints the action, resource and replacement for each. It never executes them.
- The Postgres version is pinned to an exact minor, `17.9`: cfn-lint rejects a bare major version.
- The ECR repository has `DeletionPolicy: Retain`: deleting the stack must not lose the tested images.

**Deploying to local AWS emulators**
- `make deploy` renders parameters with `--emulator`: no tasks, no stack tags, no GitHub OIDC provider (the deploy role is still created).
- All four stacks deploy to a local emulator: shared 1, network 24, data 3 and service 16 resources.

**Lessons**
- Skip the templating layer: what you review is exactly what CloudFormation runs.
- Prefer separate stacks linked by exports over nested stacks: no artifact bucket, and each stack is reviewed on its own.
- Split rules by what they depend on: stage values in a script, always-true invariants in policy as code.
- Use change sets for real AWS: a person sees every replacement before it happens.
- Prove every guard rule with a fixture that breaks it on purpose.

## Tech stack
AWS CloudFormation (YAML) · cfn-lint · cfn-guard 3.3 · Python 3.14 · uv · pytest · ruff · mypy strict · AWS CLI · Docker Compose · Floci · AWS Emulator · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_iac_cloudformation
- README: [README](https://github.com/rossbeto/prj_iac_cloudformation/blob/main/README.md)
