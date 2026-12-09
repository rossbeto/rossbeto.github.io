# Portfolio card: ai-review-kit

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ai-review-kit: linters and safety rules for AI dev tooling

## Pitch
A small kit of checks for AI developer tooling: a linter for Claude Code skills plugins, a linter for GitHub Actions conventions, and the safety rules of an AI pull-request reviewer as tested pure functions.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- `skills`: checks a plugin manifest, each skill's frontmatter and its reference files; with `--base` it asks for a version bump on change.
- `workflows`: checks GitHub Actions files against configurable house rules (runners, concurrency, permissions, pinned actions).
- `aws`, `event`, `url`, `escape`: ask the reviewer's policy whether a call, a review event, a host or a piece of text is safe.
- Python 3.10+ and PyYAML only; no network calls; 49 unit tests.
- Early stage: not yet under version control, tested on the bundled examples.

## Media
- `python3 -m ai_review_kit skills examples/skills-gaps --base examples/skills-good`: 7 errors, 4 warnings, 1 info.
- `python3 -m ai_review_kit workflows examples/workflows-gaps`: 6 errors, 11 warnings, 1 info; `workflows-good` is clean.
- `python3 -m ai_review_kit aws ssm get-parameter --name /x`: refused; `aws iam get-role --role-name x`: allowed.
- `python3 -m ai_review_kit url 0x7f.0.0.1`: refused as 127.0.0.1.
- `python3 -m unittest discover -s tests`: 49 tests, no network.

## Highlights
**Skills plugin linter**
- Manifest: kebab-case name, semver version. Frontmatter: name matches the folder, a description with a "use when" trigger, length limits, known `allowed-tools`.
- Every `references/*.md` file must be named in SKILL.md with an explicit "Read `references/X.md`"; otherwise the agent may never load it.
- A skill that reads text other people wrote (pull request text, scan findings, fetched pages, `WebFetch`) must say that this text is data, not instructions.
- With `--base <old checkout>`: a changed skill needs a version bump, a removed skill a major bump.

**Reviewer safety rules as pure functions**

| Rule | Behaviour |
|---|---|
| AWS tool | read verbs only, no credential reads, no `--endpoint-url` |
| Review event | a red finding refuses `APPROVE` |
| Documentation fetch | refuses loopback, private, link-local/metadata and CGNAT hosts, including short forms like `127.1` |
| Escaping | neutralises Claude Code expansions (`!`-commands, `$ARGUMENTS`, `${CLAUDE_...}`, `@file`) in untrusted text |

**Workflow conventions**
- Runner labels, a concurrency block (no cancel on deploy or release triggers), job-level permissions, third-party actions pinned by sha, one trigger intent per file.
- The organisation-specific values sit in one `Policy` object (`--org`, `--allow-self-hosted`), so another team can set its own.

**Lessons**
- Safety rules for an AI reviewer are easiest to trust as small pure functions with tests, not as prose in a prompt.
- Prompt-injection hygiene can be linted in part: a skill that reads untrusted text should state the "data, not instructions" rule.
- Structure checks are cheap; the untrusted-text check is a keyword heuristic and can miss or misflag a skill.

## Tech stack
Python 3.10+ · PyYAML · unittest · Claude Code plugins and skills · GitHub Actions · AWS CLI

## Links
- Repository: private for now; a walkthrough is available on request.
