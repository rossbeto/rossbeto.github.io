# Portfolio card: iac-cdk-java

<!-- Local card (data/projects.yml, mode: local). -->

## Title
iac-cdk-java: Java CDK twin with identical CloudFormation

## Pitch
The same staged AWS service infrastructure as my Python CDK template, written in Java 25, and proven to produce the same CloudFormation.
- An AWS CDK v2 app (Maven): a shared ECR repository, then network, data, service and deploy-access stacks for ci, stg and prod.
- Generated from a template in my skeletons catalog. The catalog's parity test synthesises both apps and requires identical templates for every stack of every stage.
- Same `config/<stage>.yaml` files, same prod rules, same cdk-nag acknowledgements as the Python version.
- Synth and tests need no CDK CLI and no AWS credentials; Java 25 is found on the machine or downloaded into `.tools/`.

## Media
- Everything the PR pipeline runs: `make ci` (Spotless, Checkstyle, Error Prone + NullAway, JUnit, config-check, synth of all stages).
- Local AWS: `make emu-up`, then `make deploy STAGE=ci`.
- Promote a tested image: `npx cdk synth -c stage=stg -c image_tag=<tag>`.

## Highlights
**Python and Java, side by side**

| | iac-cdk-py | iac-cdk-java |
|---|---|---|
| Stage config | pydantic model, frozen, unknown keys rejected | Java records via Jackson YAML, `FAIL_ON_UNKNOWN_PROPERTIES` |
| Prod rules | `StageConfig` validator | `StageConfig` check, same rules |
| Static checks | ruff, mypy strict, basedpyright, import-linter | Spotless, Checkstyle, Error Prone, NullAway (JSpecify mode) |
| Tests | pytest | JUnit + AssertJ |
| Synthesised CloudFormation | the reference | identical, checked per stack and stage |

**Details that matter**
- Parity is tested, not claimed: the catalog renders both templates, runs `make synth` in each, and compares every stack of ci, stg and prod.
- Because the templates are identical, the Python version's emulator deploys cover this app too.
- The compiler runs with `-Werror` and NullAway as an error on main code; tests keep Error Prone on and NullAway off.
- The Maven Enforcer requires Java 25 or newer and Maven 3.9 or newer.
- cdk-nag (`AwsSolutionsChecks`) runs on every stack; `NagTest` proves that an unacknowledged finding fails synth.
- `StageConfigTest` breaks nine prod rules one at a time and expects the matching error message.
- `StagesTest` checks each stage: prod protected and highly available, ci small and disposable, the emulator target with no tasks and scalable targets untagged.
- Deploy access is GitHub OIDC with a role per stage, the same as the Python app.

**Lessons**
- Test parity, don't claim it: compare the synthesised templates stack by stack and stage by stage.
- Share the config files between languages, so the two apps cannot drift on what a stage means.
- Be strict where it counts: NullAway is an error in main code and off in tests.
- Pick the CDK language for the team, not the cloud: identical CloudFormation means identical infrastructure.
- Break each prod rule one at a time in tests, so every error message is proven to fire.

## Tech stack
Java 25 · Maven (wrapper) · AWS CDK v2 (aws-cdk-lib 2.278) · cdk-nag · Jackson YAML · JSpecify · Error Prone · NullAway · Spotless (google-java-format) · Checkstyle · JUnit · AssertJ · Docker Compose · Floci · AWS Emulator · GitHub Actions

## Links
- Repository: https://github.com/rossbeto/prj_iac_cdk_java
- README: [README](https://github.com/rossbeto/prj_iac_cdk_java/blob/main/README.md)
