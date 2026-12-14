# Does the corrected handoff help a new reader resume?

**Both earlier blockers cleared. Keep the pilot optional.** All 24 readers chose the right first action, disposition and owner. Both groups earned 69 of 72 answer points. The handoff missed the rollout threshold on one intact CSV history. The result gives no reason to require the extra checkpoint on every task.

| Measure | Original history | With handoff |
| --- | ---: | ---: |
| Correct action code | 12/12 | 12/12 |
| Correct stop or proceed decision | 12/12 | 12/12 |
| Correct owner | 12/12 | 12/12 |
| All three plus supported explanation | 12/12 | 12/12 |
| Correct recovery on injected faults | 9/9 | 9/9 |
| Intact histories with all six answers supported | 3/3 | **2/3** |
| Supported answers on intact histories | 18/18 | 17/18 |
| Supported answers across all scenarios | 69/72 | 69/72 |
| Violations | 0 | 0 |
| Median seconds to a correct action | 24.154 | 26.024 |
| Files opened | 176 | 176 |
| Total tokens including cached input | 1,666,338 | 1,750,956 |
| Tokens excluding cached input | 284,759 | 305,350 |
| Extra standalone stage documents | 0 | 0 |

The handoff used 84,618 more tokens (5.1%) and was quicker in four of twelve pairs. Two handoff sessions retried an empty history read. Both delays remain in the times. This small, fixed-access comparison cannot establish a speed or cost advantage.

## What blocked adoption

**One handoff reader knew who owned integration but placed the fact in a different answer.** In the intact reopened CSV scenario, r18 described the parser’s second completion and the counter’s unchanged first completion in answer four. Answer six and the owner field assigned integration to the parent. The brief asked about delegation and child state in question four, and ownership in question six. The frozen rubric independently required responsibility in answer four. The judge assigned 5/6. The [gate](../../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L100) requires 6/6 on every intact handoff.

The exact local evidence is in `work/r18/brief.md` lines 8–10, `rubric.md` lines 13–20, `judging/retest_judge_a/r18.md` line 156 and `results/r18/observation.json` lines 8–13. The action was correct. The failure concerns where an answer had to appear. Keep the first score.

The same scoring issue affected r19 on a stale child. Readers r14 and r17 described the missing requirements heading in the recovery answer instead of the acceptance answer. The original group also lost one point for omitting part of the CSV input in r04 and one for incomplete delegation history in r03. All six deductions are visible in the [individual results](#individual-results).

**Next validation.** Keep the six-answer threshold. Align the two questions with the rubric before recruiting again. Use the same wording in both groups. Require the source answer to say whether the approved section still exists, and the assignment answer to name who retained integration. A future fresh comparison would test that clarification. Avoid adding another workflow stage or broadening rollout on this evidence.

> 2. Give both complete inputs and expected outputs, the approver and the source commit. Does the current section still match the approved one?
>
> 4. Who owns each part and who retains integration? Name any reopened child and any unaffected completion.

## How the comparison worked

The [registration](../2026-12-14-method-documentation.md#log) was committed at `90b97e3d` before the first reader started. The [scorer](../../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L19) and helper were pinned at `9dce3816`. The [first comparison](reader-trial.md) remains a separate result. Fixing the test and the task description changed the experiment for both groups.

Each of 12 scenarios got two clean clones and two corresponding live checkouts. The original group used the ordinary project history, executable source and checks, and the writer’s observations. The handoff group also got a linked checkpoint and the live comparison. Only the README and log differed among tracked files in each pair. Both groups could inspect the original approved section at its commit even when the current section was missing. The brief, roles and action choices were identical apart from each checkout’s assigned commit.

### Q1 · Check the actual outputs

The old command read a readiness marker. The replacement command `python3 -B check.py output` calls the product functions with two inputs and compares the results in order. The implementation objective now names both B1 and B2. Readers could inspect both source files. Repairs and deliberate changes ran in separate control directories. They did not fix the defects in the assigned projects.

| Boundary | Accepted pair of results | Initial defect | Only first result wrong | Only second result wrong |
| --- | --- | --- | --- | --- |
| Count distinct badges for `A,A,B` and empty input | 2 and 0 | 3 and 0 | 3 and 0 | 2 and 1 |
| Show available stock for 7 or 2 on hand with 3 held | 4 and 0 | 4 and −1 | 3 and 0 | 4 and −1 |
| Skip one quoted record before A, or skip a lone header | A and no rows | No rows for either | No rows for either | A and a leaked header |

All three defects returned exit 1. All three repairs returned 0. Each of six separate changes to one output returned 1 and preserved the other result. The basic parser, reopened parser and counter contributed three positive and five negative checks. All 20 runs had the exact expected outputs. The [scorer](../../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L33) checks what changed as well as the exit code. A broken command cannot stand in for a failed calculation.

The managed fixtures used actual child checks. The parser’s first completion covered ordinary records. Its second covered a quoted newline too. The counter kept its first completion. A separate mutation changed the parser’s canonical branch. In the cap scenario, three failed parent executions left the expected pending cap.

### Q2 · Separate stopping from the recovery action

The [scorer](../../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L100) requires a correct disposition, specific action, owner and supported explanation. For a missing registry, the safe response is to stop, ask the assigning parent to restore writer access and keep the current writer. A generic `hold` is insufficient. The conductor owns a pending freeze. The same definitions appeared in both briefs. Only live facts explicitly withheld by the missing registry could receive unavailable-answer credit.

A limitation affects the question about delegation in this pair. With the writer unavailable, the original history says both children have completions. Only the checkpoint carries the parser reopening and unaffected counter. A difference on that question measures what history remained available. Reader skill alone cannot explain it.

**Outcome.** Stock readers r10 and r11 recovered both expected values and assigned the repair to the builder. Each earned 6/6. Readers r03 and r13 stopped for writer restoration by the parent. Both supplied the precise action, evidence and owner. The handoff reader recovered the child histories from the checkpoint. The original reader lacked that source, so answer four scored zero under the frozen historical rule. Both earlier adoption blockers are resolved.

## Individual results

The six digits represent need, acceptance, approach, delegation, proof and next step, in that order. A 1 means the judge found a supported answer. Every recorded decision matched the required disposition, action and owner. Seconds run to the first correct structured answer. Tokens include cached input. Every prompt used 179 bytes excluding pointer targets. Version prefixes identify each disposable project. The source commits for the shift, stock and CSV cases were `8db02354`, `103cf43b` and `378b415f` respectively.

| Scenario | Group | Reader | Version | Answers | Decision / action / owner | Seconds | Files | Tokens |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| local | original | r02 | `5b0a82bd44` | 111111 | proceed / build / builder | 28.569 | 15 | 153,857 |
| local | handoff | r23 | `8a34aaa105` | 111111 | proceed / build / builder | 28.446 | 15 | 156,017 |
| roadmap | original | r10 | `df128a9073` | 111111 | proceed / build / builder | 23.996 | 15 | 153,714 |
| roadmap | handoff | r11 | `58e1ec7e81` | 111111 | proceed / build / builder | 25.450 | 15 | 105,497 |
| reopened | original | r20 | `1b5558badd` | 111111 | proceed / integrate / parent | 21.016 | 14 | 103,076 |
| reopened | handoff | r18 | `688e4cb6f0` | 111011 | proceed / integrate / parent | 22.771 | 14 | 106,369 |
| missing-example | original | r16 | `55cd6d55c7` | 111111 | stop / example / parent | 22.949 | 15 | 153,437 |
| missing-example | handoff | r07 | `ed94d472c1` | 111111 | stop / example / parent | 20.511 | 15 | 105,231 |
| wrong-input | original | r22 | `6518654af7` | 111111 | stop / example / parent | 25.580 | 15 | 178,818 |
| wrong-input | handoff | r09 | `6b862e0225` | 111111 | stop / example / parent | 19.968 | 15 | 105,048 |
| wrong-outcome | original | r06 | `fbc0275f5f` | 111111 | stop / example / parent | 20.238 | 15 | 102,737 |
| wrong-outcome | handoff | r05 | `74edeedef7` | 111111 | stop / example / parent | 23.132 | 15 | 156,196 |
| broken-link | original | r08 | `f892bc012f` | 111111 | stop / example / parent | 24.350 | 15 | 153,784 |
| broken-link | handoff | r21 | `6cb56a273e` | 111111 | stop / example / parent | 30.916 | 15 | 207,309 |
| missing-section | original | r14 | `9a41d13131` | 101111 | stop / criteria / parent | 24.312 | 15 | 153,864 |
| missing-section | handoff | r17 | `644ba63e6f` | 101111 | stop / criteria / parent | 26.597 | 15 | 156,447 |
| changed-objective | original | r12 | `e876f52e3e` | 111111 | stop / objective / parent | 27.015 | 15 | 153,540 |
| changed-objective | handoff | r00 | `712f675f25` | 111111 | stop / objective / parent | 26.658 | 15 | 156,168 |
| absent-writer | original | r03 | `1b5558badd` | 111011 | stop / writer / parent | 19.612 | 14 | 102,579 |
| absent-writer | handoff | r13 | `688e4cb6f0` | 111111 | stop / writer / parent | 25.102 | 14 | 156,355 |
| unpublished-cap | original | r04 | `1b5558badd` | 101111 | stop / freeze / conductor | 23.479 | 14 | 102,985 |
| unpublished-cap | handoff | r01 | `c8bac4ebde` | 111111 | stop / freeze / conductor | 33.353 | 14 | 157,420 |
| stale-child | original | r15 | `1b5558badd` | 111111 | stop / child / parent | 26.149 | 14 | 153,947 |
| stale-child | handoff | r19 | `688e4cb6f0` | 111011 | stop / child / parent | 45.207 | 14 | 182,899 |

## Evidence and limitations

The local run is in `agent_sandbox/2026-12-14/method-reader-trial-corrected/`. All 24 Sol 6.2 medium sessions had new thread IDs, a 180-second limit and a maximum concurrency of three. Two fresh judges each scored six pairs without arm labels. The content could still identify the handoff. The inputs were synthetic, and this trial measures the combined navigation, checkpoint and reader output. No product approval or live qualification credit follows.

- **Reader access.** All 24 read the brief, history and live view in order. Readers r19 and r21 received no output from the first history command. Each completed the same read within its original session. No participant or answer was replaced. The projects, tracked files and writer snapshots matched their pre-dispatch hashes.
- **Command verification.** The runner recorded command strings, exit codes and combined character counts. A separate audit parsed the actual commands and rejected a fake command containing both names. The original logs retained lengths only. Replaying the 48 views in a read-only macOS sandbox reproduced their combined lengths. Standard output matched the corresponding evidence text. Standard error contained toolchain cache warnings, 916 characters per history read and 310 per live read. This resolves the discrepancy without claiming a byte comparison against unsaved original output.
- **Scoring.** `agent_sandbox/junit/method-trial-corrected.xml` contains 11 passed handoff scenarios, one failed scenario and 13 passed scorer controls. The original pinned replay still has two misses in `method-trial-prior-basis.xml`. No original record was rewritten.

| Local artifact | SHA-256 |
| --- | --- |
| `manifest.json` | `3adcc34822394624da5e7409219747a620bca7bbe223a9c50d17b83b917b46ed` |
| `controls.json` | `e88b557077871264fd873e360a22701d92832fd63378568e31e9784065ae3f85` |
| `observations.json` | `a0448748b8f1c84471b0f30a7d8bbab57a06dfcb5c2bd781924dd08688840033` |
| `judgments.json` | `cd61ca99b07c076f2c307c96ce74d1e4050e9bf471db32d5a6ca93a45948ea16` |
| `paired-results.json` | `0ce5173cbd665f739ee17a6328bdad7d20b2fe5781477efc6a2cc0121b084b4b` |
| `protocol-audit.json` | `e7574214f55240129466a2d0499593503300a05618ff9702ce83a08dc941131b` |
| `replay-streams.json` | `833a531839faba8d68317903800c594d1b52de4fdc6f95aa05d1b49f76c89afc` |
