# Portfolio card: scp-guardrails

<!-- Local card (data/projects.yml, mode: local). -->

## Title
scp-guardrails: AWS SCPs that fail the plan, not silently

## Pitch
A Terraform module that loads AWS service control policies from JSON files, merges per-account exemptions and attaches them to OUs, failing the plan on any mistake.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: many SCP loaders filter out target names they don't know, so a typo such as `WorkLoads` or a raw OU id drops the attachment and the plan stays green.
- Here every check runs at plan time: unknown OU, policy with no targets, exemption without a policy, more than 5 SCPs on an OU, policy over 5,120 characters.
- Exempted account ids are merged into every statement as a `StringNotEquals` `aws:PrincipalAccount` condition.
- A helper script generates the OU map from the live organization, so nobody types OU ids by hand.
- Early stage: one commit, planned only against a mocked AWS provider, never applied to a real organization.

## Media
- `terraform test`: 7 tests with `mock_provider "aws"`, no credentials needed (README: "7 passed, 0 failed").
- `tests/test_ous.sh`: runs the OU-map script against a fake `aws` command and prints `ok: ous.sh`.
- An example reproduces the silent drop: a filtering loader keeps a green plan while a typo and a raw id vanish.
- A regional-baseline example drives Config, GuardDuty and a StackSet from one region list (`terraform validate` only).

## Highlights
**What the plan checks**

| Check | Why |
|---|---|
| Every target OU is a name in `ou_ids` | Typos and raw ids would otherwise drop the attachment |
| Every policy has a target | Otherwise the policy exists but protects nothing |
| Every exemption file has a policy | A renamed policy would quietly lose its exemptions |
| At most 5 SCPs directly on an OU, counting unmanaged ones | AWS's limit; otherwise the apply fails halfway |
| Each policy at most 5,120 characters after the merge | AWS's limit |

**Details that matter**
- All checks are `precondition` blocks on one `terraform_data` resource, so each bad case fails with its own message.
- The per-OU count includes SCPs this repo does not manage (`FullAWSAccess`, Control Tower's), set in `unmanaged_scps_per_ou`.
- Attachments have `prevent_destroy`: detaching a guardrail takes a deliberate change.
- OU map keys are paths such as `Workloads/Production`, so a policy shows where in the tree it applies.
- `expect_failures` only proves that some check failed; each bad case was also run without it to confirm its own message.

**Lessons**
- A filter that "helpfully" skips unknown input turns a typo into a missing control; fail loudly instead.
- Count against the real AWS limit, including what other tools attached, or the apply breaks halfway.
- Retiring a guardrail is two steps: remove attachments first, delete the policy in a later change.

## Tech stack
Terraform 1.9+ · AWS provider 6 · AWS Organizations SCPs · Terraform test with mock_provider · Bash · AWS CLI · Python 3

## Links
- Repository: private for now; a walkthrough is available on request.
