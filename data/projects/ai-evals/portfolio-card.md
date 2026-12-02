# Portfolio card: ai-evals

<!-- Local card (data/projects.yml, mode: local). -->

## Title
ai-evals: eval harness and CI gate for a RAG service

## Pitch
Before a prompt or model change ships, check that the answers are still right, still cited, and still honest.
- An evaluation harness for my `ai-rag` service: a golden set, code graders, a model judge and a pass/fail gate.
- Cheap checks run on every case; the paid judge runs only while a dollar budget lasts.
- The gate turns the result into an exit code, so a pipeline can stop a bad change.
- CI spends nothing: it grades recorded answers with recorded judge verdicts.
- Generated from my skeletons catalog: the `ai-evals` template, rendered with Copier.

## Media
- `make eval`: recorded answers and verdicts, writes `reports/eval.json` and `reports/eval.md`.
- `make eval-live`: a live sample of cases against the running service, with a live judge and a budget cap.
- `JUDGE_PROVIDER=local JUDGE_MODE=live make eval`: the same run with a judge on a local Ollama model.
- `make compare`: the same idea in promptfoo, next to DeepEval and Ragas configs in `compare/`.

## Highlights
**Three layers of checks**

| | Code graders | Model judge | Gate |
|---|---|---|---|
| Where | `graders/code.py` | `graders/judge.py` + `prompts/judge.v1.md` | `gate.py` |
| What | facts present, cites an expected source, declines unanswerable questions, at most 2,500 characters | score 1-5 and faithfulness to the cited passages | pass rate ≥ 0.8, citation rate ≥ 0.9, judge score ≥ 3.5 |
| Cost | free, exact | tokens, capped by `BUDGET_USD` (2.0) | free |
| Runs on | every case | cases until the budget is spent | the run summary |

**Per stage**

| | ci | stg | prod |
|---|---|---|---|
| Answers | recorded | live service, sample of 20 | live service, sample of 5 (monitoring) |
| Judge | recorded | live | live |

**Details that matter**
- The golden set includes a question the documents can't answer. Passing means declining it, with no citations.
- The judge's verdict is structured: `messages.parse` into a Pydantic `Verdict` (score 1-5, `faithful`, reasoning).
- A judge pass needs both: a score at or above the minimum, and `faithful` true.
- No verdict counts as a fail, not a pass.
- No judge score at all (recorded run or budget spent) does not fail the gate; a score below the threshold does.
- The gate and the code graders are pure: import-linter forbids the SDK and HTTP clients there.
- Live samples are stable: a fixed seed (7) picks the same cases each run, so runs compare.
- The target is a port: `HttpTarget` calls `/api/v1/ask`, `RecordedTarget` reads `datasets/recorded/<case id>.json`.
- A `422` that says the model declined is recorded as a refusal, not a crash.
- The rubric is a versioned file: changing what "good" means is a reviewed diff.
- The Markdown report is ready to paste into a PR comment or a job summary.
- A local 8B judge is documented as a wiring check, not a quality gate: CI keeps the recorded judge.

**Why not just a framework**
- The README compares this harness with promptfoo, DeepEval and Ragas, with one small config for each.
- The own harness keeps the rules, thresholds and graders typed and unit-tested, with no framework in the way.

**Lessons**
- Grade cheap first: exact code checks run on every case, and the paid judge only adds what code can't see, such as faithfulness.
- A budget belongs inside the loop: the runner stops calling the judge once `BUDGET_USD` is spent, instead of finding out on the invoice.
- Know what a weak judge is for: a local 8B model checks the wiring, while the quality gate stays with a strong model.
- Own harness or framework is a trade-off: your rules and thresholds, typed and tested, against ready-made metrics and viewers, so the README shows both.

## Tech stack
Python 3.14 · uv · Anthropic SDK · Ollama · Pydantic · httpx · structlog · pytest · mypy strict · import-linter · promptfoo · DeepEval · Ragas · Copier

## Links
- Repository: https://github.com/rossbeto/prj_ai_evals
- README: [README](https://github.com/rossbeto/prj_ai_evals/blob/main/README.md)
