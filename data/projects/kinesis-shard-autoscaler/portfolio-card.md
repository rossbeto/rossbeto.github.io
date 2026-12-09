# Portfolio card: kinesis-shard-autoscaler

<!-- Local card (data/projects.yml, mode: local). -->

## Title
kinesis-shard-autoscaler: scaling rules and a simulator

## Pitch
The decisions a Kinesis Data Streams shard autoscaler has to make, as pure Python functions, plus a simulator that replays a traffic curve through them.
- A small study of a common platform pattern; the aim is to generalise the idea and improve it later.
- The problem: provisioned-mode streams don't scale on their own, and home-made autoscalers tend to flap or use up AWS's daily resize quota.
- Usage factor = max(bytes, records) / capacity per 5-minute period, since a shard binds on 1 MiB/s or 1,000 records/s first.
- Scale up x1.5 at >= 0.6 in 2 of 3 periods; scale down -25% below 0.25 for 3 hours; floor and ceiling.
- At most 10 resizes per rolling 24 h, with 4 kept in reserve for scale-up.
- Decision logic only: no AWS calls; the AWS wiring is described in the README but not included or tested.

## Media
- `python3 -m unittest -v`: `Ran 21 tests ... OK`.
- `python3 -m shard_autoscaler floor --peak-mib 5 --peak-records 3000`: prints a floor of 9 shards.
- `python3 -m shard_autoscaler simulate --floor 5 --ceiling 40 --peak-mib 10 --trough-mib 0.3 --days 3`: each resize with time, shard counts, usage and reason, then a summary.
- `simulate --csv my-stream.csv`: replays your own 5-minute traffic (`mib_s,records_s`).

## Highlights
**Rules, and why each exists**

| Rule | Why |
|---|---|
| 15-minute cooldown after any resize or refusal | Let the alarms see real traffic at the new count |
| No scale-down until 3 hours after any resize | The alarm re-scores its window at the new count and fires again, so a stream can step down several times in an hour |
| Reconcile first | If the alarms assume a different shard count than the stream has, rewrite them; never scale on that verdict |
| Raise a stream below the floor, whichever alarm fired | A raised floor takes effect without waiting for a scale-up |
| Steps within AWS's 2x / 0.5x per call | Big proportional jumps overshoot into the other alarm |

**Details that matter**
- State (cooldown, resize history) is a short string, e.g. stored in an alarm field, so no database is needed; garbage parses as empty.
- A refusal also starts the cooldown; quota entries age out after 24 hours.
- Simulator tests: a floor above the peak never resizes, deep daily troughs cycle with no 24-hour window over 10 resizes, a 4x spike is absorbed.
- `recommend_floor` keeps the measured peak strictly below the 0.6 scale-up line.
- Limits: the simulator applies a resize at the next period and has no per-shard skew.

**Lessons**
- Pure decision functions make a control loop testable; the AWS glue becomes thin.
- Budget the resize quota explicitly, keeping a reserve for the surge that matters.
- A simulator over realistic curves finds flapping before production does.

## Tech stack
Python 3.10+ standard library · Amazon Kinesis Data Streams (model only) · CloudWatch metric math (design) · unittest

## Links
- Repository: private for now; a walkthrough is available on request.
