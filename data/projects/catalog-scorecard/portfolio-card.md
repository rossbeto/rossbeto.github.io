# Portfolio card: catalog-scorecard

<!-- Local card (data/projects.yml, mode: local). -->

## Title
catalog-scorecard: Backstage catalog checks plus house rules

## Pitch
A small command line tool that checks Backstage `catalog-info.yaml` files in two layers: would Backstage accept the entity, and does it follow your house rules?
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- Layer 1 uses Backstage's own `@backstage/catalog-model` validators, so it rejects what the portal would reject.
- Layer 2 is a scorecard: each rule runs in `json-rules-engine`, the library behind Backstage's Tech Insights.
- Each check ends as `pass`, `fail`, `warning` or `unknown`.
- It prints two scores: the usual one, where `unknown` counts as a pass, and a "decided" score that leaves unknowns out.
- Early stage: one commit, 13 tests, runs on local files (not inside a Backstage instance).

## Media
- `npm test`: 13 tests with `node:test` (validation, scorecard, command line).
- `node bin/score.mjs examples/*.yaml`: one line per entity, e.g. `score 20%  decided 0%  unknown 1  groupOwner=fail lifecycle=fail ...`.
- `examples/bad-name.yaml`: a name with a space, reported as `INVALID` with Backstage's own error.
- Exit code 0 when every entity is valid, 1 when Backstage would reject one, 2 for a usage error.

## Highlights
**What it shows when you run it**
- Backstage accepts sloppy entities. An entity owned by a person, with lifecycle `prod`, no criticality and no support channel, is valid. House rules are your own job.
- "Unknown counts as a pass" can make a score lie. An entity with no cloud account annotation scores 100%. Add the annotation, the backup check can now fail, and the score drops to 80%. Teams could raise their score by deleting metadata.
- So the tool reports the usual score, a decided score and the unknown count side by side.

**The house rules (configurable)**

| Check | Passes when |
|---|---|
| `groupOwner` | `spec.owner` is set and is not a `user:` |
| `lifecycle` | production, experimental or deprecated (any case) |
| `criticality` | label is critical, high, medium or low |
| `support` | a support-channel annotation is set (placeholder prefix `acme.io/`) |
| `backup` | the database is backed up; `warning` if no database is linked; `unknown` without an account annotation |

**Design details**
- Facts are plain booleans, computed fail-closed: a missing or odd value is `false`.
- Facts that don't live in the catalog (backup state) are passed in as `external` facts.
- Rules and allowed values live in two small files (`house-rules.mjs`, `scorecard.mjs`), so another team can swap in its own.
- Only validity sets the exit code; a low score does not fail the build unless you add a threshold.

**Lessons**
- Schema validity and good practice are different questions; keep them in separate layers.
- Always show the unknown count next to a score, or missing data reads as compliance.
- Fail-closed facts keep the rules simple to reason about and to test.

## Tech stack
Node.js 20+ · JavaScript (ES modules) · @backstage/catalog-model · json-rules-engine · js-yaml · node:test

## Links
- Repository: private for now; a walkthrough is available on request.
