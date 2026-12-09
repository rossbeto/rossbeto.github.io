# Portfolio card: skeleton

<!-- Local card (data/projects.yml, mode: local). -->

## Title
skeleton: project templates that test themselves

## Pitch
A catalog of Copier templates for Python and Java projects, each ready for CI, staging and production from the first commit.
- Web services, workers, test automation, AI services, infrastructure as code and Kubernetes.
- Every template tests itself: CI renders it and runs the rendered project's own `make ci`.
- Rendered defaults are committed, so each template also reads as plain reference code.
- Status: the first templates are verified; the later ones are generated and only partly tested.

## Media
- `uv run sk list`: the templates in the catalog.
- `uv run sk new hello ../my-project`: render a template, then `make ci` in the result.
- `uv run sk update <dir>`: pull template improvements into a generated project.

## Highlights
**What is in the catalog**
- Python: FastAPI, Django with a reusable job module, Celery workers, a base library with a strict QA toolchain.
- Java: a Java 25 base library, Spring Boot 4.
- IaC: the same service shape in AWS CDK (Python and Java), Terraform and CloudFormation, with a parity test.
- Test automation: Playwright (pytest) and Robot Framework against the FastAPI example.
- Kubernetes: a GitOps platform repository with Argo CD.

**Lessons**
- A template is only trustworthy if CI renders it and runs the result.
- One shared stage config keeps the IaC variants honest.

## Tech stack
Copier · uv · Python 3.13+ · Java 25 · FastAPI · Django · Celery · Spring Boot · AWS CDK · Terraform · CloudFormation · Playwright · Robot Framework · Argo CD · GitHub Actions

## Links
- Repository: private for now; a walkthrough is available on request.
