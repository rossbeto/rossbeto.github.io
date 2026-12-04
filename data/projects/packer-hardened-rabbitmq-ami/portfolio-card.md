# Portfolio card: packer-hardened-rabbitmq-ami

<!-- Local card (data/projects.yml, mode: local). Images are files listed in `media`; links are absolute. -->

## Title
packer-hardened-rabbitmq-ami: a secure RabbitMQ server image

## Pitch
Build a RabbitMQ server image once, then start servers from it that are secure from the first boot, with no password inside the image.
- Packer builds an AWS machine image (AMI) on Debian 13. Ansible hardens the OS, and RabbitMQ 4 is installed at fixed versions and runs in a systemd sandbox.
- Nothing that must differ per server is in the image: no SSH keys, no machine id, no Erlang cookie, no passwords.
- At first boot the server mounts its data disk, starts RabbitMQ, then loads its users and queues from AWS Secrets Manager.
- Ported from working production scripts: every old fix is kept, and each one now has a test.
- Tested at four levels, up to a Debian 13 container that boots like a real server, before any AWS bill.

## Media
- ![First boot: the data disk, the sandboxed broker, loading users and queues, and what is never in the image](media/boot-sequence.svg)
- ![Four test levels, from static checks to the first real AWS build, with the number of checks at each level](media/verification-ladder.svg)

## Highlights
**First boot, in three steps**

| Step | What it does | Why it matters |
|---|---|---|
| 1. `rmq-data-volume` | finds the data disk, formats it only if it is blank, mounts it by label | never the root disk, never wipes data |
| 2. `rabbitmq-server` | starts in a systemd sandbox, admin UI on localhost only | exposure score down from 9.4 to 7.0 |
| 3. `rmq-definitions-bootstrap` | reads the secret name from an instance tag, loads users and queues, waits until they are really there, removes `guest` | runs once; runs again on demand to change passwords |

**Details that matter**
- The image only accepts IMDSv2, is encrypted, and has exactly one disk. A script checks the real AMI, not only the template.
- Passwords are never in git or in Terraform state. A small Python tool turns them into salted SHA-256 hashes, and a person uploads the result. Terraform creates the secret empty.
- That tool refuses weak setups before upload: md5 hashes, full permissions on everything, bindings to queues that don't exist.
- Three demo users get only the rights they need: one publishes, one consumes, one monitors. A test client checks that each one is refused where it should be.
- SSH: keys only, one group only, allowed networks only. SSM Session Manager is the normal way in.
- Boot order comes from systemd only. Waiting for cloud-init froze the boot in the original, and a test now forbids it.
- The build downloads its evidence (Lynis report, package list, versions) before the security gate, so a failed build still says why.
- CI holds no AWS key: GitHub OIDC trusts one repository and one environment. The build role can only stop machines it started, in one region.
- Pull requests run every check without cloud access. A build in AWS is started by hand.

**Hard problems, now covered by tests**
- On Nitro instances the root disk looks like any other EBS disk, and the old script could pick it as the data disk. Now the root disk is excluded under every name, and `mkfs` only runs on an empty disk.
- `rabbitmqctl import_definitions` returns before it has finished. When passwords change, the users already exist, so "the users exist" proves nothing. The script now also compares each user's password hash, without printing it.
- The old template said `encrypt_boot = false`, but the AWS account encrypted the image anyway. Now encryption is on by choice and checked on the real disk.
- A small test disk put RabbitMQ in a disk alarm, and the client hung for 22 minutes: RabbitMQ blocks publishers, it doesn't reject them. Now every client has a timeout, checks look for alarms first, and the data disk must be at least 10 GiB.

**Testing at four levels**

| Level | What runs | Count |
|---|---|---|
| L0 static | linters, `packer validate` (with 5 runs that must fail), actionlint, zizmor, trivy | 0 findings |
| L1 unit | pytest (rules over the config, the password tool at 100 % coverage) · bats · terraform test | 230 · 144 · 12 |
| L2 container | a Debian 13 container with real systemd, 4 real boots | 9 scenarios |
| L3 AWS | the first real build, done by a person, with a runbook | 35 checks |

- The container level found three problems that static checks could not: a health check that would have failed the first real build, the 22-minute hang, and the password-change race.

**Lessons**
- Bake what is the same on every server into the image; deliver what differs at boot.
- Check the result, not the setting: read the real AMI's disks, not the template.
- "The command returned" is not "the work is done": wait for proof.
- A container with real systemd is a cheap stand-in for a VM, and it finds real problems.
- Turn each old production fix into a test, or the next port loses it.

## Tech stack
Packer 1.16 · amazon-ebs · Debian 13 · RabbitMQ 4.0 · Erlang 27 · Ansible (devsec.hardening) · Bash · systemd · AWS EC2/EBS/KMS/IMDSv2/SSM/Secrets Manager · Terraform 1.17 (terraform test) · GitHub Actions + OIDC · bats · pytest · hypothesis · Lynis · trivy · Docker · uv

## Links
- [Repository](https://github.com/rossbeto/prj_packer_rabbitmq)
- [README](https://github.com/rossbeto/prj_packer_rabbitmq/blob/HEAD/README.md)
- [Security controls: for each one, the threat, the code and the check](https://github.com/rossbeto/prj_packer_rabbitmq/blob/HEAD/docs/security-controls.md)
- [Runbook for the first real build](https://github.com/rossbeto/prj_packer_rabbitmq/blob/HEAD/docs/first-real-build.md)
- [Architecture](https://github.com/rossbeto/prj_packer_rabbitmq/blob/HEAD/docs/architecture.md)
