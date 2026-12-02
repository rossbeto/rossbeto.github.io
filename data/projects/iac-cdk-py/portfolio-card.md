# Portfolio card: iac-cdk-py

<!-- Local card (data/projects.yml, mode: local). -->

## Title
iac-cdk-py: one AWS service in three stages, Python CDK

## Pitch
One container service on AWS, built three times (ci, stg, prod), each stage sized and protected by its own config file.
- An AWS CDK v2 app in Python: a shared ECR repository, then network, data, service and deploy-access stacks per stage.
- Generated from a template in my skeletons catalog; there are Terraform, CloudFormation and Java CDK versions of the same infrastructure.
- Synth and tests need no AWS credentials and no CDK CLI: availability zones are explicit, so no context lookup runs.
- It deploys to a local AWS emulator. Real AWS is a manual step that the Makefile refuses unless `ALLOW_REAL_AWS=yes` is set.

## Media
- Everything the PR pipeline runs: `make ci` (ruff, import-linter, mypy strict, basedpyright, pytest, config-check, synth of all stages).
- Local AWS: `make emu-up`, then `make deploy STAGE=ci` (Floci by default, `AWS_TARGET=aws-emulator` for the other one).
- Promote a tested image: `make iac-synth STAGE=stg` with `-c image_tag=<tag>`.

## Highlights
**How the stages differ (from `config/<stage>.yaml`)**

| | ci | stg | prod |
|---|---|---|---|
| AZs / NAT gateways | 2 / 1 | 2 / 1 | 3 / 3 |
| Tasks (min-max) | 1-1, Fargate Spot | 2-3, Fargate | 2-6, Fargate |
| Database | t4g.micro, single-AZ, 1-day backups | t4g.small, 7 days, protected | m7g.large, Multi-AZ, 30 days, protected |
| WAF (AWS common rule set) | off | count | block |
| Data on stack deletion | destroyed | destroyed | retained / snapshot |

**Details that matter**
- The prod rules are checked twice: a pydantic `StageConfig` refuses an unsafe prod when the app loads it, and `make config-check` refuses it in review.
- The rules: 3 AZs, one NAT gateway per AZ, flow logs, at least 2 on-demand tasks, Multi-AZ, deletion protection, 30 days of backups, alarms, WAF in block mode, HTTPS.
- `StageConfig` is strict: unknown keys are rejected and the model is frozen.
- cdk-nag (`AwsSolutionsChecks`) runs on every stack, and any finding fails synth.
- Each stage file lists the findings it accepts, each with a written reason. ci accepts more of them (no flow logs, single-AZ) than prod.
- A test proves the gate is on: an unencrypted S3 bucket must fail synth.
- import-linter enforces the layers (app > stage > stacks > config), and the config module must not import CDK. Tests break both rules on purpose and check that the linter catches them.
- Template snapshots per stage: any change to the generated CloudFormation shows up in review (`make snapshots` re-records them).
- The database password never becomes an environment value: it is injected from Secrets Manager.
- The ECS service has a deployment circuit breaker with rollback and CPU autoscaling at 60 %.
- GitHub Actions deploys through OIDC: the role trusts only this repository's workflow running in the GitHub Environment named like the stage. No long-lived AWS keys.
- One image for all stages: it is built once in the ci account and promoted by tag. The ECR repository has immutable tags, scan on push, and keeps 50 images.

**Deploying to local AWS emulators**
- `make deploy` synthesises a bootstrap-less variant (`-c target=emulator`) with no tasks, because emulators do not run containers.
- Before deploying, `scripts/emu.sh assert-local` refuses to continue unless the caller account is the emulator's `000000000000`.
- Floci is started with stub resources off, so an unsupported CloudFormation type fails instead of reporting `CREATE_COMPLETE`.
- The same synthesised stacks deploy to two emulators, Floci and AWS Emulator, so neither is trusted alone.
- Health checks, the ALB data plane and autoscaling are pinned down by template assertions.

**Lessons**
- Set availability zones explicitly instead of looking them up: synth stays deterministic and needs no credentials.
- Check the prod rules when the config loads and again in review: an unsafe stage fails before any CloudFormation exists.
- Accept a security finding only per stage and with a written reason, never with a global suppression.
- Build once and promote the same image: what was tested is exactly what reaches prod.
- Two emulators catch more than one: run the same stack on both before trusting either.

## Tech stack
Python 3.13/3.14 · AWS CDK v2 (aws-cdk-lib 2.278) · cdk-nag · pydantic · uv · pytest (branch coverage, 85 % floor) · ruff · mypy strict · basedpyright · import-linter · deptry · pip-audit · Docker Compose · Floci · AWS Emulator · GitHub Actions (OIDC)

## Links
- Repository: https://github.com/rossbeto/prj_iac_cdk_py
- README: [README](https://github.com/rossbeto/prj_iac_cdk_py/blob/main/README.md)
