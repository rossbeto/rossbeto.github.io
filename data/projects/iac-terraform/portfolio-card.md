# Portfolio card: iac-terraform

<!-- Local card (data/projects.yml, mode: local). -->

## Title
iac-terraform: one AWS service in three stages, Terraform

## Pitch
One container service on AWS in three stages (ci, stg, prod), written in Terraform with one root module per stage.
- Modules for network, data, service, shared ECR and deploy access, composed by a `stage` module that also validates the prod rules.
- Generated from a template in my skeletons catalog; it builds the same resources as the CDK template, from the same config files.
- Docker is the only requirement: Terraform 1.17, tflint 0.66 and Trivy 0.76 run from pinned images (`scripts/tf.sh`).
- Tests plan against a mocked AWS provider, so they need no credentials. Deploys go to a local AWS emulator.

## Media
- Everything the PR pipeline runs: `make ci` (init, fmt check, validate, tflint, Trivy, `terraform test`, config-check).
- Local AWS: `make emu-up`, `make deploy STAGE=ci`, then `make destroy STAGE=ci && make emu-down`.
- Real AWS, by hand only: `ALLOW_REAL_AWS=yes make plan STAGE=ci`.

## Highlights
**One root per stage, not workspaces**

| | envs/ci | envs/stg | envs/prod |
|---|---|---|---|
| Config | `config/ci.yaml` | `config/stg.yaml` | `config/prod.yaml` |
| State | own S3 key, native lockfile | own S3 key, native lockfile | own S3 key, native lockfile |
| Account guard | `allowed_account_ids` | `allowed_account_ids` | `allowed_account_ids` |
| Default tags | env, service, owner, cost-center, managed-by | same | same |

**Details that matter**
- Each stage reads its own YAML file with `yamldecode`, so a pull request shows exactly which stage changes.
- `allowed_account_ids` stops a plan that runs with the wrong account's credentials.
- State is locked with S3's native lockfile (`use_lockfile = true`): no DynamoDB table to manage.
- The prod rules are variable validations in `modules/stage`, checked at plan time, and also in `config/config-check.toml`, checked in review.
- 21 `terraform test` runs across six modules, all in plan mode with `mock_provider "aws"`.
- Every stage file must plan, and six unsafe variants must fail (two AZs in prod, WAF in count mode, no certificate, Spot capacity, single-AZ database, min above max).
- The database uses `manage_master_user_password`: RDS keeps the password in Secrets Manager, so it never appears in Terraform state or in a file.
- The task gets `DB_PASSWORD` as a secret reference, never as an environment value, and a test checks it.
- Trivy fails on HIGH and CRITICAL findings. The four accepted ones are in `.trivyignore`, each with its reason (for example, the ALB is public by design).
- tflint runs the Terraform recommended preset and the AWS rule set.
- Promotion: `-var image_tag=<tag>` deploys exactly the image tested in the previous stage.

**Local emulator runs without touching real state**
- `scripts/tf-emulator.sh` writes a gitignored `emulator_override.tf` per root: local state under `.emulator/`, the emulator's account, no default tags, path-style S3.
- It refuses `AWS_TARGET=aws` and checks that the caller account is the emulator's `000000000000`.
- The ci stage (2 shared and 44 ci resources) applies on both Floci and AWS Emulator, and `make destroy` cleans it up.
- Destroy keeps the image repository on purpose, like the CDK and CloudFormation versions: losing it loses every tested image.

**Lessons**
- One root per stage over workspaces: separate state and provider config, and no wrong-workspace accidents.
- Guard the account in the provider: a plan with the wrong credentials stops before it reads anything.
- Let RDS manage the master password, so it never lands in Terraform state.
- Test the failures too: plans that must fail prove the validations really guard prod.
- Write emulator overrides to a gitignored file, so local runs never touch real state.

## Tech stack
Terraform 1.17 (OpenTofu-compatible HCL) · AWS provider 6.x · terraform test with mock providers · tflint + AWS rule set · Trivy · S3 backend with native locking · Docker · Floci · AWS Emulator · Python config-check · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_iac_terraform
- README: [README](https://github.com/rossbeto/prj_iac_terraform/blob/main/README.md)
