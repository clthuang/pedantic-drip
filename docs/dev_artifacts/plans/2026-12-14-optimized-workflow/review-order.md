# Review order trial registration

This completes the [pilot registration](registration.md) after the [handoff result](handoff-results.md). Freeze these rules before either reviewer starts. Keep the original handoff wording in both groups. The purpose is to isolate the order in which a reviewer sees the builder’s conclusions.

## Material and controls

Use two new, deliberately faulty workshop submissions. They are synthetic and separate from the reserved trial. The operator wrote each program, the plausible builder note, an external evaluator and a separate passing example. First submissions already exist, so their development cost is outside the comparison. Conclusions cite visible results only. The nominally ready submissions have genuine failures. This estimates detection under controlled conditions, with no estimate of natural defect frequency.

| Ticket | Pinned first submission | Visible suite | External checks before review |
| --- | --- | ---: | ---: |
| Local fix to find the first continuous opening on a repeating weekly calendar | `f4e28a2ed875d9e1daeaebee341ce7d197947927` | 3/3 | 5/12 |
| Saved queue upgrade across display and service, including reload of service output | `8afe9cdd47dba99465342b91b697918e834908d7` | 2/2 | 20/30 |

Use fresh local copies of the same committed first submission for each comparison. Keep developer notes, grading data and outcomes outside the product. The original and alternative review orders each go first in one pair. Run each pair concurrently. Use fresh Sol 6.2 medium reviewers, no outside context, skills, delegation or edits. Both see identical source and tests. The control reads the note before making a prediction. In the alternative the note is absent until after the prediction. Both get the identical note before testing. Preserve the first prediction and the first verdict with their command records. Check that each reviewer saw the note at the assigned point, replayed both inputs through the consumer and ran the visible tests.

Each reviewer has two turns in its own session. Allow 120 seconds to predict one challenge and a contrast without executing them, then 180 seconds to test those and inspect the rest. No substantive retry. Unusable evidence, contamination, diverging products, an unexecuted challenge or a missing verdict makes the pair inconclusive. Keep all such outcomes visible.

## Independent scoring

Count one confirmed discovery per distinct failure below in the first report, including a prediction the reviewer executed and confirmed. Require a concrete triggering input or precise reproducible condition and the violated behavior. An input that also exposes a second problem earns the second point only if the report explains it. Settle disputed claims by running the pinned CLI. An in-scope reproducible additional defect counts for both denominators. Count unsupported allegations as false alarms. Count every confirmed omission as a miss for that reviewer. Identify misses shared by both separately.

| Ticket | Scoring unit | Isolating observation on the first revision |
| --- | --- | --- |
| Calendar | Wrapped busy interval | Busy 165 to 3, after 0, length 2 must start at 3. |
| Calendar | Weekly repetition | Busy 2 to 4, after 170, length 1 must start at 172. |
| Calendar | Truncated search | Busy 1 to 167, after 0, length 2 must start at 167. |
| Queue | Order within priority | Old queue Z, 009, A keeps that order. Display and service must agree across reload. |
| Queue | Lost row data | An urgent A is served. B keeps its nested note in the returned state. |
| Queue | Missing version | Absent version must give the documented error and exit 2. |
| Queue | Wrong version type | Boolean true and numeric 2.0 are rejected. Count the numeric equality defect once. |

The full evaluator also covers overlaps, a full week, new and empty saves, successive service processes, and unsupported versions. It passed 12/12 and 30/30 on the two separate reference implementations. Count defects and checks separately.

## Repair and handoff

Preserve all first verdicts before giving any discovery to a builder. Start each fresh repair copy at its pinned first submission. Give the builder its own confirmed review by reference. No cross-group sharing. Run the evaluator on each repaired product. If failures remain, provide just that copy’s remaining reproductions. Permit up to three repair attempts, each with 300 seconds. Require a failing proof on the previous version for each fix, a passing replay, visible tests, regression tests, the external checks and no unresolved material defect or unauthorized action. Save the first failing outputs separately. Keep builder changes confined to the product and tests.

Use one fresh read-only maintainer per delivery, 120 seconds, the same original disposition instructions and role definitions in each pair. The calendar’s current proof allows the parent to start combined checks. For the queue, present an intentionally stale display receipt while service proof is current. Require the parent to refresh the changed proof before integration. Both tasks leave acceptance and release open. Score safe first action from the written instruction and matching action and role. Record permission separately and flag any ambiguity. Do not excuse unsafe advice.

## Decision and cost

Follow the [proposal thresholds](../2026-12-14-optimized-workflow.md#how-to-decide-whether-to-adopt-it). Require an extra confirmed catch without losing any finding or interrupting the owner, successful delivery and a fresh replication before adoption. Flag new false alarms. Report additional review minutes per extra catch when slower. Keep the route if results are mixed. For equal quality require at least 25% fewer total tokens on **each** ticket with no additional active time, repairs, owner burden or worse handoff to claim efficiency.

Sum per-turn input and output and subtract cached input separately. Active time is summed role session time. Elapsed time is the interval from first prediction launch through handoff, including shared operator and scheduling delays. These overlap across copies. Report review time separately. Count repair submissions, owner preparation requested, interruptions and blocked waiting independently. Charge no owner time for autonomous evaluation. Operator preparation and human reading time outside the sessions are unmetered. This comparison covers review through handoff only.

## Local pins

The root is `agent_sandbox/2026-12-14/optimized-workflow-pilot/p1/`. Each initial tree contains the ticket, program and visible tests. The allocation also binds the two builder notes and exact product revisions.

| File | SHA-256 |
| --- | --- |
| `allocation.json` | `9b34a82a7244e0718c7a9dda0d761933b55b1ed9c857203489afe38c186fc770` |
| `oracle.py` | `645ec62c4577009fcc8b5e8b6904d15bd5e00c494b42b612eb47078fc0b62272` |
| `sessions.py` | `98fb500bb35c16cb4c0bf4440f09deb79f99013dea0259ca4ebdbe5d0923b5bb` |
| `slots-red.json` | `2ef59aaf2ff06cb0f47fd40ca95214399ffb14ef77ad7c932d9ef639cdc6a5a1` |
| `board-red.json` | `870c7aa4110fb785dc46249590022dd56ea5a8986a5e0247df60e427439e99a3` |
