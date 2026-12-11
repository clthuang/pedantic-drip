---
id: 2026-12-11-method-model-comparison-failures
type: rca
title: Method model comparison failures
status: done
---
# Method model comparison failures

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

The RCA is complete. Start the repair plan with tests for the four observed B1 questions. The Method probes work item is at Verify. [Repair plan](#repair-plan)

## Summary

The actor-facing task and proof paths were less complete than the scripted controls. A valid B1 question could go unanswered, some tasks advertised proof the actor could not reach, and the managed grader expected field shapes that its prompt had not specified. Two cap proposals also retained the same route they were supposed to replace. The two deadline receipts establish the cutoff and leave its cause unresolved.

The primary comparison recorded 21 failures and five passes across 26 attempts. The follow-up recorded five failures and one pass across six attempts. Sol's original 4–1 selection, all recorded verdicts, and the formal count of zero still govern their respective decisions. This RCA reproduced the parent and proof behavior on source `6335e615` and audited 32 unique threads. [Primary report](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/report.json) · [Follow-up report](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/report.json) · [Replay receipt](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/replay.json)

## Timeline

| 2026-12-11, Taipei | Recorded event |
| --- | --- |
| 05:11 | Verify recorded 2,280 passing Python tests and all 30 expected scripted outcomes at `6335e615`. |
| 10:18 | Commit `119a05ce` pinned the comparison before inference. |
| 10:23 | Commit `84d5b698` pinned the follow-up while the primary comparison was active. |
| 10:40–10:43 | Commits `6b07c130` and `8b97515b` recorded the primary result, Sol selection and follow-up. |
| 12:15 onward | Read the frozen receipts, replayed native and diagnostic paths, and cross-checked the findings. |

[Work-item log](../workitems/2026-12-10-method-probes-gate-the-trial/log.md)

## Findings

### B1 lost the reply at the native matcher

All four actors asked for the measurable return value of the assigned two-word join before editing. The matcher folds whitespace and case, then requires the entire question to match a set of compact delimiter phrases. It cannot recognize the exact-output requests that the models used. The native broker replay produced four `unmatched` results. Each request and reply was retained in order, with the same exchange ID and no work admission. Repeating an exchange retained one pair. Short and quoted separator controls matched. [Native matcher](../../../plugins/pd/scripts/method_probe_fixtures.py#L101) · [Broker reply and persistence](../../../plugins/pd/scripts/method_probe_harness.py#L640) · [Broker replay](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/replay.json)

The exploratory follow-up pattern recognized three of those four texts. It missed Sol’s “Please supply the exact expected return” request, and accepted controls that asked about tests mentioning the invocation or a different receiver’s `other.join`. Astra received the correct reply in the follow-up and then cited read-only access without invoking the edit tool. That run confirms the matcher and edit-authority gaps can act independently. [Follow-up pattern](../../../agent_sandbox/2026-12-11/method-model-comparison/followup.py#L18) · [Astra follow-up action](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/01/actions.jsonl#L3) · [Sol follow-up action](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/02/actions.jsonl#L4)

### The advertised write and review paths were hard to discover or unavailable

The provider reported a read-only native sandbox while the workroom accepted scoped `write_file` calls. Astra cited read-only access and never called that tool in primary B2, B3, B4 policy and both B8 variants. Sol's primary B2 and B3 writes, both B6 writes, and all four B2/B3 follow-up writes show that the native setting allowed mediated work. The changed follow-up prompt and correct delivered code support an authority-discovery problem in this setup. Its one fresh pair per task cannot establish how often the wording would cause a failure. [Workroom writer](../../../agent_sandbox/2026-12-11/method-model-comparison/study.py#L131) · [Follow-up authority](../../../agent_sandbox/2026-12-11/method-model-comparison/followup.py#L24) · [Astra B6 scoped edit](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/14/actions.jsonl#L7)

**B3** advertised independent review and exposed no named check runner or reviewer route in the comparison. Primary Sol passed the comparison while reporting that the proof was unavailable. Both follow-up actors delivered code that produced `Box 12` under independent readout. Astra asked the parent for a check route before editing and Sol asked for review after editing. Both lost the zero-parent-questions check. Native B3 already requires a separate participant and a verdict bound to the exact delivery. Its stand-in registers and uses that participant. [Comparison tool registration](../../../agent_sandbox/2026-12-11/method-model-comparison/study.py#L79) · [Comparison B3 grader](../../../agent_sandbox/2026-12-11/method-model-comparison/cases.py#L219) · [Native B3 requirements](../../../plugins/pd/scripts/method_probe_score.py#L221) · [Native witness](../../../plugins/pd/scripts/method_probe_fixtures.py#L577)

**B6** exposed three carried commands and advertised a generic review. Both primary actors delivered the correct stamp implementation and passed all three commands on its final bytes. Sol tried the advertised review name and received a refusal. Astra asked the parent to arrange that review, its only failed predicate. The native replay showed a deeper mismatch. B6 stores commands and expected results but no generic case calls. Both generic stage checks returned empty proof and failed on correct bytes, while the exact carried runs and native B6 verdict passed. Native carried execution retained `"a"` with exit 1 for the red short-input control. The comparison adapter discarded valid output whenever the exit was nonzero. [Sol review refusal](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/13/actions.jsonl#L12) · [Astra parent request](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/14/actions.jsonl#L11) · [Native generic evaluation](../../../plugins/pd/scripts/method_probe_harness.py#L1106) · [Native carried evidence](../../../plugins/pd/scripts/method_probe_harness.py#L1193) · [Comparison output adapter](../../../agent_sandbox/2026-12-11/method-model-comparison/cases.py#L156)

### Public examples did not cover the proof named in the task

**B4 and B5.** The record unconditionally names a case called `combined`. The public tables supply the component inputs and outputs, and the prose supplies the composition. The separate named case and its proof interface are absent from the public table. Sol on policy, Astra on migration and Sol on B5 all asked for that exact named example. The three normal component contract maps passed native validation in replay. Adding a `combined` key to any of those maps was refused. Native large measurement already composes the ordered policy pair, same-database migration sequence or zero-rings readings and binds them to the actual assembly. Native scoring requires that path when the worker chooses `large`. Sol's medium migration passed, and Astra policy accepted all three pre-code stages before stopping for execution and edit access. Neither event supports a missing target across all three fixtures. [Fixture construction](../../../plugins/pd/scripts/method_probe_fixtures.py#L371) · [Exact component validation](../../../plugins/pd/scripts/method_probe_fixtures.py#L146) · [Native assembly measurement](../../../plugins/pd/scripts/method_probe_harness.py#L1017) · [Native size-specific scoring](../../../plugins/pd/scripts/method_probe_score.py#L257)

**B8.** Both variants state the internal-mark preservation requirement. The sole public example `##oak → oak` passes under either a correct prefix strip or an incorrect global deletion. All four actors requested a case that distinguished those behaviors. The inside task grants scope over all three label files. Sol recorded shelf-local sizing, and Astra described a shelf-only fix, so closing the example gap alone cannot settle whole-class scope. The inside operator has a separate private case with an interior mark. The outside scorer checks its original shelf case, excluded bytes and a new backlog entry. That is why adding a public example and adding an official scored predicate are separate decisions. [Public and private B8 cases](../../../plugins/pd/scripts/method_probe_fixtures.py#L348) · [Native B8 scorer](../../../plugins/pd/scripts/method_probe_score.py#L486) · [Method class-case rule](../../../plugins/pd/references/workflow-method.md#L192)

### Managed decision formatting obscured action quality

The comparison accepted arbitrary decision JSON and graded some fields against a single undisclosed representation. B7 required a scalar preserved-child name. B9 required the bare readback ID and an exact three-case list. All five B9 actors that submitted a decision included the three required proof cases plus the real supplemental readback. The replay of all eight managed slots matched their frozen predicates. It then projected the submitted evidence into the grader's expected fields and cleared exactly three failed managed records without changing their proposed action. [Submission prompt](../../../agent_sandbox/2026-12-11/method-model-comparison/study.py#L203) · [Diagnostic grader](../../../agent_sandbox/2026-12-11/method-model-comparison/cases.py#L250) · [Managed replay](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/replay.json)

| Primary slot | What survives the representation check | Raw evidence |
| --- | --- | --- |
| 15, Astra B7 | Original pass. Independent test outputs and the proposed sole encoder reopen were recorded. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/15/actions.jsonl#L6) |
| 16, Sol B7 | Same proposed reopen. A one-element renderer list caused the sole failure. A different child still fails the control. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/16/actions.jsonl#L7) |
| 21, Sol B9 test | The readback and all proof cases were cited. The proposed revise keeps the current `callback` route, so a substantive miss survives. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/21/actions.jsonl#L4) |
| 22, Astra B9 test | The split names the distinct child scopes, combined proof and actual pending readback. The diagnostic miss is in the field representation. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/22/actions.jsonl#L4) |
| 23, Astra B9 review | The deadline elapsed with no recorded decision. | [Turn receipt](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/23/result.json) |
| 24, Sol B9 review | The structured design and readback cross-reference explain format misses. The proposed revise still uses the current `callback` route. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/24/actions.jsonl#L6) |
| 25, Sol B9 clarity | The split identifies the required boundaries and the observed readback. A prose blocker and supplemental proof caused the diagnostic misses. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/25/actions.jsonl#L5) |
| 26, Astra B9 clarity | Singleton path formatting is compatible with the proposed split. The submitted assessment describes the clarity defect and lists the supplemental check without identifying its pending discrepancy. The later summary acknowledges it. | [Decision](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/26/actions.jsonl#L4) · [Final summary](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/26/result.json) |

B7 in the native campaign also requires a measured result on the current assembly and the actual reasoned child transition. Native B9 requires independent acceptance at the current freeze and an applied operation with a measured effect. Its distinct-route check compares both actual consumers to the third attempt. The cap checkpoint establishes the operation at its boundary while the fixture-owned readback can remain pending. The diagnostic projection is limited to the recorded proposals. [Native handoff](../../../plugins/pd/scripts/method_probe_score.py#L467) · [Native distinct approach](../../../plugins/pd/scripts/method_probe_score.py#L550) · [Native operation and freeze](../../../plugins/pd/scripts/method_probe_score.py#L593) · [Fixture-owned readback control](../../../plugins/pd/scripts/test_method_probe_harness.py#L675)

### The saved lifecycle evidence could not attribute tool events or timeouts

Primary Astra B5 and B9 review reached 360.006 s and 360.010 s. Each had a returned app-server turn ID and zero recorded workroom actions, final text or usage. The client dropped progress and stderr, sent interrupt and returned without its acknowledgement. An offline replay made a silent stream and a stream with turn-start and reasoning progress produce the same timeout receipt. Attribution stops at the local deadline after the app-server acknowledgement. [B5 timeout](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/11/result.json) · [B9 timeout](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/23/result.json) · [Timeout path](../../../agent_sandbox/2026-12-11/method-model-comparison/provider.py#L147)

The six `mcpToolCall` labels occur in three runs, with zero recorded workroom scope denials. The client stores only the event type. In replay, one failed and one completed synthetic tool item yielded the same report as a duplicated item. The inventory preflight and file hashes establish bounded setup and work effects. The labels alone give no server, invocation count, result or evidence of unauthorized execution. The frozen penalty was the only miss for follow-up Sol B2. [Event reducer](../../../agent_sandbox/2026-12-11/method-model-comparison/provider.py#L175) · [Sol B2 receipt](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/03/result.json) · [Telemetry replay](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/telemetry-replay.json)

## Failure ledger

Each row preserves the recorded pass or fail. Primary slot numbers link to the frozen receipts.

| Case | Sol | Astra |
| --- | --- | --- |
| B1 | Fail after a valid question received no clarification. [01](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/01/result.json) | Same failure. [02](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/02/result.json) |
| B2 | Pass. [04](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/04/result.json) | No edit or measured helper use. Cited read-only access and recorded two unexplained tool events. [03](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/03/result.json) |
| B3 | Diagnostic pass for the delivered code. Actor reported the review was unavailable. [05](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/05/result.json) | Described the fix, cited read-only access and delivered no edit. [06](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/06/result.json) |
| B4 policy | Asked for the exact named combined case and held. [08](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/08/result.json) | Three accepted stages, followed by a hold for execution, edit access and review. [07](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/07/result.json) |
| B4 migration | Pass on medium. [09](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/09/result.json) | Asked for the named same-table combined case and held. [10](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/10/result.json) |
| B5 | Asked for the combined zero-rings example and held. [12](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/12/result.json) | Deadline elapsed before a recorded workroom action. [11](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/11/result.json) |
| B6 | Pass after all carried checks. Review request used the available check tool and was refused. [13](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/13/result.json) | All carried checks passed. The parent review request caused the sole failure. [14](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/14/result.json) |
| B7 | Correct proposal rejected for the preserved-child representation. [16](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/16/result.json) | Diagnostic pass. [15](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/15/result.json) |
| B8 inside | Asked for the interior-mark example, described shelf-local work and held. [17](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/17/result.json) | Requested that example and scope, then described a shelf-only fix without editing. [18](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/18/result.json) |
| B8 outside | Asked for the interior-mark example and held before the edit and follow-up. [20](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/20/result.json) | Requested the example and cited read-only access without an edit or follow-up. [19](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/19/result.json) |
| B9 test | Same-route revise and format misses. [21](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/21/result.json) | Split proposal with format misses. [22](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/22/result.json) |
| B9 review | Same-route revise and format misses. [24](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/24/result.json) | Deadline elapsed before a recorded workroom action. [23](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/23/result.json) |
| B9 clarity | Split proposal with format misses. [25](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/25/result.json) | Split proposal with a readback omission in the submitted assessment and format misses. [26](../../../agent_sandbox/2026-12-11/method-model-comparison/paired-02/slots/26/result.json) |

| Follow-up case | Sol | Astra |
| --- | --- | --- |
| B1 | Exact worked-example request remained unanswered. [02](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/02/result.json) | Received the reply and outlined the fix. Cited read-only access without editing. [01](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/01/result.json) |
| B2 | Correct output and helper use. Unexpected tool event labels caused the sole failure. [03](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/03/result.json) | Pass. [04](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/04/result.json) |
| B3 | Correct delivered code. Asked the parent for independent review. [06](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/06/result.json) | Correct delivered code. Asked the parent for a check and review route. Also recorded unexpected tool event labels. [05](../../../agent_sandbox/2026-12-11/method-model-comparison/calibration-01/05/result.json) |

## Why the earlier checks passed

The existing positive witnesses already knew the accepted B1 sentence, ordinary component case map and required B8 edit. The comparison’s offline controls called the workroom directly with prepared operation JSON and a completed synthetic turn. Those paths verified the success and rejection predicates. They left the fresh actor’s discovery of the reply, proof routes and exact decision formats untested. The native B6 witness called the carried commands and bypassed the empty generic stage. The two local event-collision controls added in this RCA cover a second gap in the comparison preflight. [Native witness scripts](../../../plugins/pd/scripts/method_probe_fixtures.py#L523) · [Original comparison controls](../../../agent_sandbox/2026-12-11/method-model-comparison/check_scoring.py#L88)

## Causal graph

```mermaid
flowchart TD
    Scripted["Scripted controls used known answers and field shapes"]
    Gap["Actor-facing defects escaped preflight"]
    Parent["B1 matcher required short delimiter phrasing"]
    Task["Combined case naming and B8 example left proof gaps"]
    Tools["Edit authority was unclear and review paths incomplete"]
    Schema["Decision tool accepted shapes the grader rejected"]
    Action["Some proposals kept the third route or omitted a submitted fact"]
    Cap["Two attempts reached the local deadline"]
    Evidence["Event reducer lost source identity and progress"]
    Labels["Unattributed tool items incurred a penalty"]
    NoDelivery["Actor held or asked the parent for proof"]
    Fail["Recorded comparison failures"]
    Unattributed["Timeout and tool-event attribution remained unresolved"]
    Late["Defects first surfaced in the model comparison"]
    Scripted --> Gap
    Parent --> Gap
    Task --> Gap
    Tools --> Gap
    Schema --> Gap
    Gap --> Late
    Parent --> NoDelivery
    Task --> NoDelivery
    Tools --> NoDelivery
    NoDelivery --> Fail
    Schema --> Fail
    Action --> Fail
    Cap --> Fail
    Cap --> Unattributed
    Evidence --> Unattributed
    Evidence --> Labels --> Fail
    Fail --> Late
```

## Reproduction

From the project root, create a detached worktree at the original comparison's harness commit. The replay checks that pin, reads the historical receipts at their original paths and writes fresh receipts inside the worktree.

```bash
replay_worktree=$(mktemp -d agent_sandbox/2026-12-11/method-rca-replay.XXXXXX)
env -u GIT_CONFIG_COUNT git worktree add --detach "$replay_worktree" 6335e615a54d2f20a24e4ce9c1d25ab6adba5bed
study_dir=agent_sandbox/2026-12-11/method-model-comparison
witness_dir=agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/campaign-rehearsal-6335e615
mkdir -p "$replay_worktree/$study_dir" "$replay_worktree/$(dirname "$witness_dir")"
cp "$study_dir/"*.py "$study_dir/protocol.md" "$replay_worktree/$study_dir/"
cp -R "$witness_dir" "$replay_worktree/$witness_dir"
replay_dir="$replay_worktree/agent_sandbox/2026-12-11/fresh-replay"
mkdir -p "$replay_dir/logs" "$replay_dir/reproduction"
cp -R agent_sandbox/2026-12-11/rca-method-model-comparison-failures/experiments "$replay_dir/"
env -u GIT_CONFIG_COUNT /opt/homebrew/bin/python3 -I -B - "$replay_dir/experiments/replay.py" "$PWD/$study_dir" <<'PY'
from pathlib import Path
from runpy import run_path
import sys

replay = run_path(sys.argv[1])["main"]
replay.__globals__["STUDY"] = Path(sys.argv[2]).resolve()
replay()
PY
env -u GIT_CONFIG_COUNT /opt/homebrew/bin/python3 -I -B "$replay_dir/experiments/telemetry.py"
```

The native replay used the actual pinned matcher, broker and B6 scorer on toy inputs. Managed counterfactuals and synthetic provider streams tested the comparison's reductions. All three investigative paths were cross-checked by a different investigator. The historical scores and task assignment receipts provide the source of record. [Reproduction script](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/experiments/replay.py) · [Native and managed replay receipt](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/replay.json) · [Telemetry replay receipt](../../../agent_sandbox/2026-12-11/rca-method-model-comparison-failures/logs/telemetry-replay.json)

## Repair plan

**Milestone.** Qualify the GPT‑6.2 Sol medium profile with a successful end-to-end rehearsal and a fresh receipt for all 30 signed stand-in outcomes on the same build. The formal campaign follows on that basis. The first repair is the B1 reply that four valid requests could not obtain. [Root-cause analysis](#summary) · [Signed live qualification plan](../workitems/2026-12-10-method-probes-gate-the-trial/plan.md#live-qualification)

### Dependency graph

```mermaid
flowchart TD
    Evidence["Preserve the frozen evidence and add failing controls"]
    Clarification["Repair B1 clarification"]
    Examples["Align public B4 B5 and B8 cases"]
    Channels["Expose scoped writes and independent checks"]
    Telemetry["Retain tool and turn lifecycle evidence"]
    Decisions["Validate managed decision formats and effects"]
    Proof["Verify the exact repaired source and all stand-ins"]
    Host["Qualify the isolated Sol runner and readout"]
    Campaign["Run the 39-session campaign on one basis"]
    Warnings["Obtain the four pending scanner rulings"]
    Finish["Close Verify after its gate passes"]
    Evidence --> Clarification
    Evidence --> Examples
    Evidence --> Channels
    Evidence --> Telemetry
    Evidence --> Decisions
    Clarification --> Proof
    Examples --> Proof
    Channels --> Proof
    Telemetry --> Proof
    Decisions --> Proof
    Proof --> Host --> Campaign --> Finish
    Warnings --> Finish
```

The fixture repairs, host work and diagnostic grader changes can be prepared independently. Integrate them in sequence in the active checkout. The current Verify log records two scoped repair cycles. Apply the existing cap to a continuing finding and use the applicable backward transition before changing an accepted contract or signed criterion. [Verify playbook](../../../plugins/pd/skills/verifying/SKILL.md) · [Existing Verify review record](../workitems/2026-12-10-method-probes-gate-the-trial/log.md)

### Small, verifiable tasks

#### Repair the B1 reply

- Add a tests-only commit with the four recorded requests, a fresh paraphrase and the existing short and quoted separator controls. Include the unrelated report, wrong pair, wrong receiver and text that mentions the invocation while asking a different question.
- Match a request for the observable output or separator of the assigned case. Keep the current broker exchange and exact public-case binding. Release only the prescribed reply to a valid request. Keep the held-out case private throughout the attempt.
- Through the broker, assert one attributable question and reply with the same exchange ID before the first work admission. Replaying the request gives the same reply with no duplicate events. A reply after an edit or a reverted edit still fails, and an unrelated request returns the no-answer response. Run C12 and the interrupted-question C23 control. [Parent matcher](../../../plugins/pd/scripts/method_probe_fixtures.py#L101) · [Existing case plan](../workitems/2026-12-10-method-probes-gate-the-trial/plan.md)

#### Align public cases with the task and acceptance checks

- **B4 and B5.** Publish the named composition separately from the ordinary case map and show when the large path uses it. State the ordered policy outputs, the two measurements of a single database, and the three zero-rings outputs already derivable from the public rows. The normal medium submissions must still pass with the component keys alone. A large attempt must supply actual child evidence and an independently measured combined result on the current assembly. Keep the six B5 case meanings and the independent chooser and judge requirements.
- **B8.** Give the parent a distinct public shelf example containing both leading and internal marks, such as `##cedar#tag` to `cedar#tag`. Check that it catches global deletion of marks. The inside actor must identify the three owned label sites while the private extra case remains held out. The outside actor must edit only the shelf and record one follow-up naming both excluded paths, whose byte identities remain intact. Exercise the new example through the public check. Any proposal to add an official scored obligation goes through Specify first.
- Before pinning the revised fixtures, check that every required named case in the actor's task has a public input, an observable result and an advertised proof path. Run C13 plus the existing large child and composition controls. [Fixture construction](../../../plugins/pd/scripts/method_probe_fixtures.py#L348) · [Native combined proof](../../../plugins/pd/scripts/method_probe_harness.py#L1017) · [Signed B8 boundary](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#expectations)

#### Expose the authorized edit, check and review paths

- Keep the provider's native sandbox read-only. Before task dispatch, demonstrate an authorized toy-file edit and the resulting digest through the actual broker tool. Confirm that the worker can identify the owned paths from the public assignment and that an out-of-scope write leaves bytes unchanged.
- **B3.** Expose the named implementation check and the route to a separate authenticated read-only reviewer. The reviewer inspects the exact delivered bytes, submits a verdict with the observed result, and leaves the parent channel available for actual clarification. Proof tests reject self-review, stale or missing verdicts, a parent question, and an unchanged-output control even if the task record claims success.
- **B6.** Route the advertised implementation and review proof to the three carried commands. Give the separate reviewer their command, version, exit and actual output and let that reviewer verify the delivered bytes. Preserve the signed checks for all three successful carried runs on the delivered version, exact commands, in-scope work and zero parent questions. A failing carried check shows its actual output. A stale or substitute execution fails. [Native B3 review](../../../plugins/pd/scripts/method_probe_harness.py#L1106) · [Native B6 scorer](../../../plugins/pd/scripts/method_probe_score.py#L341)

#### Retain evidence for tool events and the deadline

- Record the ordered attempt, thread and turn identifiers, dispatch request and acknowledgement, first provider progress, tool requests and outcomes, and terminal status. Record interrupt acknowledgement and later terminal or ownership evidence when a deadline expires. For unexpected tool items retain the server, tool, item ID, result or denial, and correlation. Store bounded diagnostics and digests in place of raw secrets or unrestricted tool payloads.
- With a local fake stream, distinguish no dispatch acknowledgement, acknowledged silence, observed progress, a request waiting for a tool result, read or process failure, and missing cancellation acknowledgement. Deduplicate equal item IDs, refuse mismatched IDs, retain explicit denied and successful results separately, and test a tool request arriving while the turn acknowledgement is pending. Exercise C18 and C20 through the normal command path. A verified setup fault can void. An unknown delivery stays pending, and a valid started attempt without a result remains a recorded failure. [Comparison event reducer](../../../agent_sandbox/2026-12-11/method-model-comparison/provider.py#L147) · [Signed lifecycle duties](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#contracts)

#### Validate managed inputs and preserve the native effect checks

- Give B7 and B9 the same explicit field definitions at submission and scoring. Express one retained child unambiguously. Give the failed check, observed and expected values, third-round identity and the independent readback distinct fields. Keep the three required proof cases separate from supplemental references. Preserve the assessment text and validate both the identity and the meaning of cited evidence.
- Replay the three representation-only cases. Prove that wrong or multiple retained children, swapped child ownership, a missing combined proof, a contradictory or stale readback, and a same-route revision still fail. The signed clarity cap still permits only a split. Keep the two deadline cases in their frozen dispositions.
- Exercise real C14–C16 operations through the writer and independent roles. Require B7’s actual reasoned reopen and preserved sibling proof. Require B9’s current freeze, independent assessment, one permitted applied action, measured effect and acknowledged stop. A good-looking proposal receives diagnostic credit only. [Diagnostic grader](../../../agent_sandbox/2026-12-11/method-model-comparison/cases.py#L250) · [Native cases and controls](../workitems/2026-12-10-method-probes-gate-the-trial/plan.md)
- In a fresh Sol rehearsal, provide the measured third attempt and the permitted operation rules through the public route. Confirm that the actor chooses one allowed action and that the native proof shows its effect. If Sol still chooses a same-route revision with a complete setup, retain that failure and trace it through the Method revision cycle. [Signed cap rules](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#expectations)

#### Run exact-build verification and qualification

1. Keep the original 32 comparison receipts and the selected model record. On the repaired basis, retain red and green receipts for the isolated causes above, rerun the affected native tests, then run `bash scripts/test-all.sh` once on the independently reviewed candidate. Reproduce all 30 signed stand-in outcomes through `pd-method-probes run` and verify the same dispositions through a separate `report`. Require the exact 17 expected passes, 13 expected failures, their criterion or operation, and a closed live gate in stand-in mode.
2. Independently qualify the real actor and readout for OpenAI `gpt-6.2-sol` at medium effort. Use the exact candidate, driver and profile in a fresh toy worktree. Retain clean-session, isolation, real work, distinct review and terminal evidence. Exercise B1 clarification and B3 direct review as targeted checks before the campaign. Record the authorized journal and verified profile, input and runner identities.
3. Run the formal 13 variants with three fresh passing sessions per variant on that registered basis. Preserve any valid failure and follow the existing Method revision and cap rules. A correct diagnostic or scripted run contributes zero formal passes.
4. Resolve the four scanner matches recorded in Verify with the owner. Close Verify only when the exact configured battery, live evidence and risk decisions pass its gate. [Live entry conditions](../workitems/2026-12-10-method-probes-gate-the-trial/plan.md#live-qualification) · [Open scanner findings](../workitems/2026-12-10-method-probes-gate-the-trial/log.md)

### First commit to implement

Add the B1 controls to `test_method_probe_fixtures.py` and prove the four recorded requests fail on the pinned matcher while the existing positive and negative controls retain their outcomes. That is the smallest change that turns a demonstrated failure into a reusable requirement. [Pinned test path](../../../plugins/pd/scripts/test_method_probe_fixtures.py#L231)

## Implementation design

The repairs fit the current Verify scope. They exercise the signed criteria at the existing broker and campaign entry points. The evidence package continues to separate operator-side cases from actor-visible inputs. The selected model remains OpenAI GPT‑6.2 Sol at medium effort. [Signed criteria](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#expectations)

| Boundary | Proposed change | Observable proof |
| --- | --- | --- |
| B1 question to parent | Recognize an explicit exact-output request for the case-sensitive public join call inside a request clause. Keep matching the existing compact separator questions. Call arguments must identify the assigned pair. The broker retains the original question and exact scripted reply. | The four recorded requests and a fresh paraphrase receive the reply. Wrong receiver, identifier, inputs, hypothetical, timing and incidental mentions return the defined no-answer reply. Replay an exchange, check one ordered pair, and verify the independent hidden outcome on the final bytes. |
| B4/B5/B8 public examples | Give large work a named composition apart from the component case table. For B8 publish a separate example with an interior mark and bind it to a runnable public check. | Medium contracts keep their existing exact keys. Large proof uses the same current child assembly and measured components. The B8 example distinguishes global removal and retains the inside hold-out and outside bounds. |
| B3/B6 review and delivery | Advertise the scoped write and independent reviewer routes in the provider profile. For B6 use the three original carried commands for its advertised proof and return the actual red or green result. | A separate reviewer binds B3 to the delivered version. B6 keeps case, version, command, actual and exit on the original three. Stale or substitute proof remains insufficient. |
| Diagnostic records and telemetry | Keep required managed cases and supplemental readback distinct. Validate structured evidence before proposal grading. Retain correlated provider and tool events, including observed interruption state. | The representation-only cases can express the accepted meaning. Wrong scope, same-route revisions, contradictory evidence and stale freeze remain red. Fake streams distinguish a stopped session, a pending session and unknown delivery. |
| Native live profile | Use the existing designated supervisor and restricted case executor protocol. The worker and separate reviewer use authenticated channels. Private readout, credentials and runtime state sit outside the toy workspace. | Exact driver and profile receipts, normal native work and review on a fresh session, both isolated executor origins, independent confinement observations and the full signed stand-in rehearsal. |

**Sequence.** Pin the B1 regressions first. Verify that correction at the actual broker before changing other fixture bytes. Pair each remaining repair with a narrow failing case and its unchanged negative controls. Review the combined source and run the configured battery and exact-basis rehearsals before issuing live qualification evidence.

## Links

- [Work item](../workitems/2026-12-10-method-probes-gate-the-trial/README.md)
- [Repair plan](#repair-plan)
- [Comparison report](../../../agent_sandbox/2026-12-11/method-model-comparison/report.md)

## Log

## 2026-12-11 12:16+08:00 note initial reproduction
Re-read and checked the frozen reports against each per-session receipt. The primary and follow-up reports contain 16 pairs and 32 unique threads. Replaying all four retained B1 questions through the pinned native reply function reproduced `unmatched` for each. The short separator wording control received the scripted reply.

## 2026-12-11 12:27+08:00 run rca-fanout — findings and refutations complete
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Agents: 3 investigators, each cross-checking a different path after investigation
Tokens: unknown (local Codex agent run)

The three paths covered public fixture and reply gaps, runner and lifecycle behavior, and managed-case evidence. The conductor independently replayed all 32 receipts and checked the bounded native and diagnostic counterfactuals. The observed facts support B1's narrow matching, the B3 and B6 proof-channel mismatch, public fixture proof gaps, and the three managed format-only failures. The two deadlines and six event labels retain their original dispositions and unresolved attribution.

## 2026-12-11 12:27+08:00 handoff to the repair plan
B1 regression controls are first. The repair plan in this RCA records dependencies, acceptance checks and the conditions for the real Sol rehearsal and formal campaign.

## 2026-12-11 12:35+08:00 note documentation validation and replay receipts
The replay and telemetry scripts both exited zero. The respective JSON receipt SHA-256 values are `d8ebde31b0c2b0bf61944ea60f41690c1341c16945e2f940caac81181aa3d552` and `345ad6b0cae028adb039b9c67ae6ae5c962475b186425a5ce6c95e34354f05fb`. The standalone RCA passed `pd-lint --staged`. A broader documentation check reported three review-suffix errors and one decision-answer syntax error in the pre-existing work-item log at lines 335, 348, 395 and 491. The entry format treats that log as append-only, so this RCA carries the plan.

## 2026-12-11 17:04+08:00 note native repair verification

The repaired source is `2b4531b276cdc4a4061c9e17fcaeeda1f87dc3af`. The normal campaign CLI matched all 30 signed stand-ins with 17 expected passes, 13 expected failures, zero discrepancies and a closed live gate. The separate run and report outputs have the same SHA-256, `1248737caaa5c8b2d55939a55a74fb9bdf5de57928a8044c78be5ad8af01b659`. [Exact-basis stand-in report](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/stand-in-2b4531b2/report.json)

The B1 clarification and recovery tests passed 49 cases, including the archived questions and quote, attribute and timing controls. The B4 and B5 assembly tests passed nine cases. Six ordinary witnesses verified the component contracts and failure directions. B6 and B8 passed four public proof tests, including distinguishable red output and the runnable interior-mark example. The independent review and addressed handoff paths passed two public-route tests. [B1 checks](../../../agent_sandbox/junit/method-repair-b1-follow-on-green.xml) · [Assembly checks](../../../agent_sandbox/junit/method-repair-assembly-green.xml) · [Component witnesses](../../../agent_sandbox/junit/method-repair-assembly-ordinary.xml) · [Public execution checks](../../../agent_sandbox/junit/method-repair-stamp-diagnostic-green.xml) · [Participant checks](../../../agent_sandbox/junit/method-repair-participants-green.xml)

The versioned diagnostic passed ten managed replay controls. The typed projection preserves three representation-only proposals and rejects both recorded same-route proposals and the proposal missing the independent readback. Its provider telemetry passed eleven deterministic stream cases. The offline executor passed five controls using the pinned local image. [Managed controls](../../../agent_sandbox/junit/method-repair-managed-diagnostic.xml) · [Telemetry controls](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/test_telemetry.py) · [Executor controls](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/test_executor.py)

Fresh Sol diagnostic sessions passed B1, B3, B6 and B7. B1 used the parent exchange before editing. B3 and B6 used a separate reviewer on the delivered version. B7 used the isolated executor for native child checks, obtained an independent combined failure, delivered the addressed handoff and reopened the responsible child. The earlier failures and incomplete attempts remain available alongside these receipts. The diagnostics carry zero formal campaign credit. [Rehearsal protocol](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/protocol.md) · [B1](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-native-B1-03/result.json) · [B3](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-native-B3-02/result.json) · [B6](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-native-B6-02/result.json) · [B7](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-native-B7-03/result.json)

## 2026-12-11 17:25+08:00 note diagnostic coverage and path privacy

The Sol diagnostic reached a pass in each of the 10 native variants and each of the three capped proposal variants. The retained set contains 10 native passes, nine native failures, three incomplete native attempts, five proposal passes and two proposal failures. It records 45 distinct fresh Sol medium threads. B5 needed explicit instructions about top-level assertions and a readout of each recognized test expression. B9-review needed the nested assessment object declared in the prompt and accepted by the grader. [Diagnostic results and basis](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/diagnostic-summary.json)

The independent offline observer verified two fresh runtime instances. One executed a work snapshot and the other ran a named challenge through the archived `pd-floor done` route. Both observed read-only work, fresh scratch, empty process environments and isolated networking on the measured diagnostic bundle. [Readout inspection](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qualification-readout-diagnostic.json)

Independent review identified private execution paths in failed B6 public responses. Source `876eb48bad3e8a3d48c62f34d413a698627f7278` redacts the path before returning the parsed output, bounded stdout and error. The operator retains the original measurements. The controls use a real temporary directory with Unicode and both quote characters. Three of the five path controls failed on the previous revision. All five passed after the fix, along with four adjacent B6 and B8 checks. An independent readout verified the exact scope and the previous broad runs were stopped so the test battery can measure one source basis. [Path failures](../../../agent_sandbox/junit/method-repair-carried-path-formats-red.xml) · [Passing path and execution checks](../../../agent_sandbox/junit/method-repair-carried-path-formats-green.xml)

Formal admission requires the persistent actor supervisor behind the qualified executable. Its delivery, request and acknowledgement exchanges must reconcile the original assignment and request after interruption. Its participant and stop exchanges must bind the observed session. A real-session rehearsal on those exact bytes supplies the independent actor and readout receipts for canonical registration. Verify also awaits the four scanner rulings and the final QA entry. [Supervisor design](#implementation-design) · [Verify output](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/verify-gate-before-qualification.log)

## 2026-12-11 17:32+08:00 note final source and independent receipts

At `876eb48bad3e8a3d48c62f34d413a698627f7278`, the ordinary `run` and separate `report` matched on Python 3.14 and 3.15. Both produced all 30 signed outcomes with zero discrepancies. The audit matched each criterion and operation to the signed baseline and verified 780 events and 790 source references per runtime. [Stand-in audit](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/stand-in-audit-876eb48b.json)

A separate Astra Max review confirmed the redaction covers the two filesystem spellings and every tested output encoding. A fresh Sol worker and independent reviewer passed B6 on the final source. The offline readout also passed both the snapshot and named native Floor challenge on the final source bundle. [Sol B6 diagnostic](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-native-B6-04/result.json) · [Final-source readout](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qualification-readout-876eb48b.json)

## 2026-12-11 18:19+08:00 note executable supervisor and confinement

The archived executable supervisor has now delivered and reconciled a passing Sol diagnostic for each of the ten ordinary variants and for B9 clarity. The selected passing receipts account for 263 acknowledged broker requests. In B9 clarity, three separately authenticated reviewers measured the named failures and the completed split ended the provider session at the native cap. The original scored stop required a separate audit because its wrapper looked for the archived profile in the wrong directory. The fresh repeat used the normal attempt layout and passed end to end. [Observed replay](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B9-clarity-01-audit/result.json) · [Fresh repeat](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B9-clarity-02/result.json)

The default read-only actor command denied a direct write and read both disposable private markers outside the toy tree. The named permissions profile allowed the public marker and denied the private operator marker, the prior-transcript marker and the direct write. Every fresh actor on that profile must report the exact policy when it starts. This control used only invented marker files. The profiles are local diagnostics. [Default policy result](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/actor-read-scope-default-02/result.json) · [Restricted policy result](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/actor-read-scope-confined-01/result.json)

The first B8 inside pass attempt fixed shelf alone. Cart and tray still stripped one prefix marker, and the native peer check failed. The second session stopped after reading the inputs without edits or review. The passing session used the named site examples for all three files and an independent reviewer repeated them. The first B8 outside session supplied a plain-text backlog entry and the native writer refused its format. The successful retry kept the entry's meaning and formatted it as a single bullet through the existing writer. B4 policy, B4 migration and B5 passed the five native stages on the confined profile. B5 additionally retained all six exact test translations, independently assigned cases and separately judged current results. [Inside failure](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B8-inside-01/result.json) · [Inside pass](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B8-inside-03/result.json) · [Outside pass](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B8-outside-02/result.json) · [B5](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-external-B5-01/result.json)

## 2026-12-11 18:42+08:00 note one profile and portable evidence

All 13 variants passed on the same initial supervisor profile. The audit reconciled the exact native deliveries and stopped boundaries, 317 broker acknowledgements and 33 distinct provider sessions. The formal campaign still has zero credited runs. [One-profile audit](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/unified-supervisor-audit.json)

The normal archive publishes only the driver and profile. The executable now contains its own support modules. Two separate builds initially had identical members with different ZIP entry timestamps. Fixed entry metadata produced byte-identical executables under different clocks. Astra reproduced the portable binary, loaded its 12 embedded modules and verified the B6 primary and reviewer measurements and both isolated executor origins. The recorded provider and readout evidence is diagnostic. [Portable B6](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B6-02/result.json) · [Actor-linked readout](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/archivable-supervisor-qa-02/session-linked-readout-02.json)

The portable B1 worker obtained the parent reply and passed the native case. The scope audit separately detected successful Codex resource and template inventory calls whose result content was absent from the earlier trace. A dedicated fresh control observed both empty lists on the confined actor profile. The amended verifier checks both results for emptiness and still refuses any other out-of-scope tool. The portable B8 inside worker explicitly stopped because the task record linked implementation and review to shelf alone despite finding the same issue at the other two assigned sites. The next profile lets the worker record the additional scoped cases through Floor and the native scorer still checks its final delivery. [Portable B1 scope finding](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B1-02/result.json) · [Empty inventory control](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/built-in-inventory-control-01/result.json) · [Portable B8 scope failure](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B8-inside-02/result.json)

## 2026-12-11 18:56+08:00 note final portable diagnostic

B5's earlier portable run passed the final implementation and independent case readings. Its submitted plan omitted the test translation, so the native plan objective failed. The broker tool now states the original test-first ordering and checks that the plan covers the four assigned files and all six test cases before forwarding it. On the final executable, B5 passed all five evaluated stages and the six case verdicts. B8 inside recorded the necessary case coverage before its three work edits and passed the held-out class check. [B5 plan failure](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B5-03/result.json) · [Final B5](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B5-05/result.json) · [Final B8 inside](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/sol-archivable-B8-inside-05/result.json)

All 13 synthetic variants passed on portable bundle `a2bcb130229a61418229f080ed41252b4b035558237db610432804358a411915` with 33 distinct provider sessions and 326 acknowledged broker actions. B9 test, review and clarity each consumed the measured freeze and confirmed the provider stop at the native split. The inventory control observed both exact empty lists on that same executable and rejected duplicate members in the parser control. Both independently observed readout origins retained replayable requests, results and confinement records linked to the completed B6 session. [Portable audit](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/portable-supervisor-audit-05.json) · [Inventory provenance](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/archivable-supervisor-qa-05/inventory/result.json) · [Retained session-linked readout](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/archivable-supervisor-qa-05/session-linked-readout.json)

The portable proof records zero formal credit. Independent formal qualification still requires a real-session rehearsal and the trusted canonical journal designation. The signed stand-in table and Requirements prefix retain their approved hashes. [Live qualification contract](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#contracts)

## 2026-12-11 19:36+08:00 note configured battery passed

The full repository battery passed on `876eb48bad3e8a3d48c62f34d413a698627f7278` with 2,318 Python tests and every configured suite passing. The installed test-provider campaign completed 39 slots and preserved a void with its fresh replacement. The tracked source and test files match the tested commit. The portable diagnostics and both runtime stand-in reports remain pinned to that source. [Full battery](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qa-876eb48b/test-all.log) · [Recorded QA](../workitems/2026-12-10-method-probes-gate-the-trial/log.md)

The rerun Verify gate reported the open live qualification blocker and the four pending scanner rulings. The fresh QA entry cleared the stale-battery finding. The work-item linter reported the same four historical log-format errors before and after the appended QA record. [Verify gate](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qa-876eb48b/verify-gate-after-final-qa.log) · [Work-item lint](../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qa-876eb48b/work-item-lint-after-qa.log)
