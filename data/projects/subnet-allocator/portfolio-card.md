# Portfolio card: subnet-allocator

<!-- Local card (data/projects.yml, mode: local). -->

## Title
subnet-allocator: stable subnet layout from YAML

## Pitch
A pure Terraform module that lays out application subnets in a shared VPC from a small YAML file, giving each group a fixed slot so its addresses never move.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: computing subnet positions from a sorted list of groups means a new group that sorts first shifts everyone after it, and mixed sizes can collide.
- Each group takes a fixed `slot` in one of two halves of a `/16`: 16 large `/21` slices or 64 small `/23` slices.
- Each slice is cut into 9 subnets: private, isolated and load-balancer, one per AZ, with the last eighth left free.
- No provider and no AWS calls: the module only outputs subnets; an example feeds them to `aws_subnet` and RAM shares.
- Early stage: one commit, tested with Terraform tests and a Python overlap check, never applied.

## Media
- `terraform test`: 10 tests, nothing to download (README: "10 passed, 0 failed").
- `python3 -m unittest -v tests.test_check_overlap`: 3 tests of the independent overlap checker.
- `echo 'local.subnets' | terraform console`: shows the layout for your own `subnets.yaml` without creating anything.
- Piping the output to `scripts/check_overlap.py 10.64.0.0/16` prints `ok: 18 subnets, no overlap, all inside 10.64.0.0/16`.

## Highlights
**Layout of a /16 (e.g. 10.64.0.0/16)**

| Subnets | Large slice (/21) | Small slice (/23) |
|---|---|---|
| `private-a/b/c` | 3 x /23 | 3 x /25 |
| `isolated-a/b/c` | 3 x /26 | 3 x /28 |
| `lb-a/b/c` | 3 x /26 | 3 x /28 |

**Details that matter**
- `adding_a_group_that_sorts_first_moves_nothing`: adding group `aaa` leaves every existing subnet where it was.
- The plan fails on a shared slot, a slot out of range, an unknown size, a duplicate name, a bad 12-digit account id, or a VPC that is not a `/16`.
- `envs` maps an environment to the account the subnets are shared with; a `prd` VPC builds only groups with a `prd` entry.
- The overlap check uses Python's `ipaddress`, not Terraform's maths, as a second opinion in CI.

**Lessons**
- Positions derived from sort order are unstable; an explicit, reviewed slot is boring and safe.
- A second, independent check of address maths is cheap and catches what one implementation misses.
- A freed slot should not be reused until its subnets are really gone.

## Tech stack
Terraform 1.9+ · Terraform test · YAML · AWS VPC and RAM (example) · Python 3 standard library (ipaddress, unittest)

## Links
- Repository: private for now; a walkthrough is available on request.
