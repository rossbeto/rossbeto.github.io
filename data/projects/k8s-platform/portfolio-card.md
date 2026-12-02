# Portfolio card: k8s-platform

<!-- Local card (data/projects.yml, mode: local). -->

## Title
k8s-platform: GitOps repo for three EKS stages, Argo CD

## Pitch
One Git repository decides what runs on each Kubernetes cluster, so a deployment is a reviewed pull request.
- Generated from the `k8s-platform` template of my project template catalog.
- Argo CD runs an app of apps: cluster add-ons plus one Application per service and stage.
- Three stages, `ci`, `stg` and `prod`, each with its own EKS cluster, AWS account and Terraform state.
- The pull-request pipeline needs no cluster and no AWS credentials.

## Media
- Checks: `make ci` runs yamllint, ruff, pytest, config-check, kubeconform and Terraform fmt/validate/test/tflint.
- Promote: Actions, then *promote* (service, stage, tag), opens a PR; merging it deploys.
- Bootstrap: `kubectl apply -n argocd -f argocd/root-app.yaml`, once per cluster.
- Local: `make kind-argocd` installs Argo CD v3.6.3 on a local kind cluster.

## Highlights
**Three stages, one config schema**

| | ci | stg | prod |
|---|---|---|---|
| Availability zones | 2 | 2 | 3 |
| Public API endpoint | yes | no | no |
| Nodes | `t3.large`, 1-3 | `m6i.large`, 2-4 | `m6i.xlarge`, 3-10 |
| Spot instances | yes | no | no |
| NAT gateway | single | single | one per AZ |
| Chart revision | follows `main` | pinned release tag | pinned release tag |

**How a change reaches prod**
- The service repository builds an image tagged with the commit SHA; releases are `v*` tags.
- `envs/<stage>/<service>/values.yaml` holds the image tag; `app.yaml` holds the chart revision.
- An ApplicationSet with a git files generator turns each `envs/*/*/app.yaml` into one Application.
- The chart comes from the service repository; the stage values come from this repository.
- The *promote* workflow runs `promotion/bump_image.py`, commits on a `promote/...` branch and opens a PR.
- For stg and prod, a `v*` tag also pins `chartRevision` to that release.

**Details that matter**
- `bump_image.py` refuses mutable tags: only `v1.2.3`-style versions or 7-40 character commit SHAs pass. `latest` does not.
- It also refuses unknown stages and services, and edits line by line so comments and key order survive.
- An `AppProject` limits services to the `ci`, `stg` and `prod` namespaces, two known source repos and no cluster-scoped resources.
- Every Argo CD sync is automated with `prune` and `selfHeal`: drift on the cluster is reverted.
- `make config-check` makes all stages have the same keys, and enforces prod rules: 3 AZs, private endpoint, no spot, at least 3 nodes.
- Secrets never live in Git: External Secrets reads AWS Secrets Manager through an IRSA role that Terraform creates.
- That role is scoped to the stage's own account and region.
- The Terraform provider sets `allowed_account_ids`, so a prod plan cannot run against the wrong account.
- Each stage has its own S3 state key with native lock files (`use_lockfile`).
- `terraform test` plans the prod module against a mocked AWS provider and asserts it spans three AZs.
- Add-on chart versions are pinned in one file (`platform/versions.yaml`), and Renovate bumps them.
- GitHub Actions are pinned to commit SHAs, and the CI workflow has read-only permissions.

**Add-ons managed by Argo CD**
- External Secrets 1.2.0, ingress-nginx 4.14.0, cert-manager v1.20.0, kube-prometheus-stack 80.0.0.
- Kubernetes 1.34 on every stage.

**Lessons**
- Let Git be the deploy API: a promotion is a reviewed pull request, and the Git log shows what ran where.
- Pin by version or commit SHA, never by a moving tag: a promotion should mean exactly one image.
- Give each stage its own cluster and account: namespaces are not a real isolation boundary.
- Turn on self-heal: a hand fix that is not in Git gets reverted, so Git stays the single source of truth.
- Keep the PR pipeline offline: schema checks and mocked Terraform plans catch most mistakes without a cluster or credentials.

## Tech stack
Kubernetes 1.34 · Amazon EKS · Argo CD (ApplicationSet, app of apps) · Helm · Terraform (terraform-aws-modules VPC, EKS, IAM) · External Secrets · AWS Secrets Manager · IRSA · ingress-nginx · cert-manager · kube-prometheus-stack · kind · kubeconform · tflint · GitHub Actions · Renovate · Python 3 (uv, pytest, ruff)

## Links
- Repository: https://github.com/rossbeto/prj_k8s_platform
- README: [README](https://github.com/rossbeto/prj_k8s_platform/blob/main/README.md)
