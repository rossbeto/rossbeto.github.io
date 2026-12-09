# Portfolio card: tiny-cluster-deployer

<!-- Local card (data/projects.yml, mode: local). -->

## Title
tiny-cluster-deployer: a small fleet deployer over SSH

## Pitch
A planned small, correct fleet deployer in Python: one versioned artefact, shipped over SSH through a bastion to machines behind HAProxy, with rolling, blue/green and canary rollouts.
- Status: phase 3 of 17, groundwork only. There are no deploys yet.
- Done: a uv workspace with architecture guardrails, a fake datacenter in containers, and a strict inventory config.
- The fake datacenter: a bastion, an SSH CA, HAProxy on `lb-1`, four web nodes, an admin node and MySQL 8.4, about 500 MB idle.
- Planned: an async task DAG, pooled SSH through the bastion, release directories with an atomic switch, automatic rollback, deploy locks with fencing tokens, and a traffic probe that measures failed requests during a deploy.
- Planned comparisons: the same app rolled out on kind, and an AWS CDK app (synth only).

## Media
- `make secrets && make up`: builds and starts the fleet, waits for health, then runs 11 topology checks.
- `make ssh N=web-1`: a shell on a node through the bastion, using a lab `ssh_config` that never touches `~/.ssh`.
- `uv run tcd config validate -c cluster.example.toml`: every issue at once, e.g. "unknown key 'rollout.max_unavailble' — did you mean 'max_unavailable'?".
- `uv run tcd inventory -c cluster.example.toml --select role=web,pool=green`: hosts picked by selectors.
- `uv run tcd config graph -c cluster.example.toml --format mermaid`: the fleet as a diagram.

## Highlights
**SSH trust without shortcuts (done)**
- Hosts are trusted because a CA signed them: no `StrictHostKeyChecking=no`, no `ssh-keyscan`, no first-use prompt.
- The operator certificate is valid for 8 hours; sshd accepts certificates only (`AuthorizedKeysFile none`).
- The bastion holds no keys and no shell; it forwards only to named nodes on port 22.
- A node signed by a rogue CA (`make up-faults`) is there so clients can be shown to refuse it.
- The host cannot reach the private network: `internal: true` alone still let it connect by IP, so the network also uses an isolated gateway, and a topology check asserts both.

**Inventory config (done)**
- Strict pydantic models: no type coercion, unknown keys rejected with a "did you mean" hint.
- Semantic rules S01-S15 check cross-field problems, such as a batch larger than the web pool.
- Overlays per environment, with `config show --origins` to see which file set each value.
- Secret-looking keys are refused: the inventory names secrets, it never holds them.

**What the plan commits to**

| Phase | Planned experiment |
|---|---|
| 008 | rolling deploy with 0 failed requests at 200 rps; all-at-once as the baseline |
| 009 | refuse a rollback to a release that cannot read the new schema |
| 011 | a paused deployer's stale writes rejected by fencing tokens |
| 012 | a deterministic simulator with at least 2 000 seeds per strategy |

- Each experiment is written as hypothesis, reproduction, verdict; none of these has been run yet.

**Lessons**
- Docker's `internal` network is not isolation from the host; test the boundary, don't assume it.
- An SSH CA removes a whole class of "just disable host key checking" shortcuts.
- A config validator should report every problem in one run, with a hint, not stop at the first.

## Tech stack
Python 3.14 · asyncio · asyncssh · pydantic · typer · rich · OpenSSH certificates · HAProxy 3.0 · MySQL 8.4 · Docker Compose · pytest · mypy strict · import-linter · uv · Flask, gunicorn, AWS CDK, kind (planned)

## Links
- Repository: private for now; a walkthrough is available on request.
