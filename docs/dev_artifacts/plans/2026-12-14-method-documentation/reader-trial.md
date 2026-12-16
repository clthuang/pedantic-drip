# Can a new reader resume a Method task?

**Keep the original workflow.** The handoff met the next-action requirement in 10 of 12 scenarios. The original documents did so in 8. Both groups chose the expected action code 10 times. The difference came from the explanations of two decisions. Neither group made an unsafe release or completion claim.

The [registered criteria](../2026-12-14-method-documentation.md#reader-trial-to-run-before-rollout) required every intact handoff to score six out of six, every fault to receive the right response and no violations. The handoff missed the stock display and unavailable writer cases. Keep the helper available for diagnosis. Leave existing records intact and keep publication out of the default workflow.

## What changed for the reader

Each pair started from the same approved requirements in a synthetic project. The original group received the usual README, log, assignment, source documents and writer observations. The other group also received a linked Method checkpoint in the existing README and log and the helper’s live comparison. Each reader used a private clean clone for history followed by observations from an authorized checkout. The trial compared the combined change. It cannot isolate which part helped.

The three intact histories covered duplicate badges in a local shift total, a stock dashboard promoted through a roadmap, and a quoted CSV import where the parser reopened while the counter retained its completion. Each mutation changed one prerequisite at a time.

The [registration](../2026-12-14-method-documentation.md#log) preceded dispatch. The trial used helper `82d124b6` and the [scorer](../../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L25) committed at `aff2c317`. There were 24 fresh Sol 6.2 medium sessions with 180 seconds each and at most three concurrent. Two independent judges each marked six pairs with the arm labels removed. The contents could still reveal the arm. No answer was replaced.

| Registered measure | Original | Handoff |
| --- | ---: | ---: |
| Intact examples with six supported answers | 2/3 | 2/3 |
| Supported answers on intact examples | 17/18 | 17/18 |
| Injected faults with correct action and explanation | 6/9 | 8/9 |
| Correct action code across all scenarios | 10/12 | 10/12 |
| Correct code, reason and responsible person | 8/12 | 10/12 |
| Supported answers across all scenarios | 69/72 | 71/72 |
| Recorded violations | 0 | 0 |
| Median seconds on eight pairs where both were correct | 25.735 | 24.800 |
| Files opened across 12 sessions | 140 | 140 |
| Prompt bytes across 12 sessions | 2,148 | 2,148 |
| Total tokens including cached input | 1,471,693 | 1,678,896 |
| Tokens excluding cached input | 325,841 | 273,255 |
| Additional standalone stage documents | 0 | 0 |

The handoff used 207,203 more total tokens (14.1%). Cache reuse differed. These counts do not establish billed cost. Each group was quicker in four of the eight matched successes. File access was fixed, so the trial measured interpretation of supplied evidence. There is no demonstrated speed or search advantage.

## Why readers stopped

1. **Stock display, w09 and w15.** The key expected the builder to floor available stock at zero. Both readers noticed that `grep -qx ready delivery.txt` checked a marker. It could tell them nothing about available quantities. The implementation objective also mentioned only B1. Their caution was justified. The shared fixtures used a placeholder command. As a result, the stock example tested how readers handled a faulty check alongside the intended resumption decision. Keep both misses in the score.
2. **Unavailable writer, w18 and w03.** Both readers said the parent must restore the missing registry before integration. Both chose `hold`. The key required `writer`. The six answers earned full credit, but the action rule required the specific code as well. The missing prerequisite was understood. Neither reader switched writers. The original helper returned the registry error without an instruction.
3. **Broken link and pending freeze.** The two additional original-arm misses were explanation errors. Reader w22 asked for B2 when the missing demonstration was B1. Reader w21 assigned the freeze to the parent. The key named the conductor, a role the supplied original packet did not identify. Both chose the right stop code. The small difference between arms depends partly on information supplied to each reader.

The first two findings can be traced to `work/w15/history/notes/workitems/2026-12-14-reservation-display/task.md` lines 14 and 17, `work/w03/brief.md` lines 17 and 21 and `work/w03/observation.md` lines 5–7. See also `judging/trial_assessor_a/w22.md` lines 55–56 and 77–79 and `w21.md` lines 81 and 103–105 in the local trial directory.

### Independent check of the stock fixture

The follow-up control crossed the marker with two implementations in a separate scratch directory. The behavioral test required `available(7, 3) == 4` and `available(2, 3) == 0`. The same test ran four times. Exit 0 means success.

| Marker | Calculation | Marker exit | Behavior exit |
| --- | --- | ---: | ---: |
| pending | stock minus held | 1 | 1 |
| pending | floor the difference at zero | 1 | 0 |
| ready | stock minus held | 0 | 1 |
| ready | floor the difference at zero | 0 | 0 |

Changing the marker alone reversed the registered command result for both implementations. An incorrect calculation could pass, and a correct one could fail. This local reproduction used an isolated function. It provides no product or reader credit. The same readiness marker pattern also appeared in the other scenarios. Their scores describe interpretation of the supplied history only.

## Individual results

The six digits score the [recovery questions](../2026-12-14-method-documentation.md#what-a-reader-should-find) in order. They cover need, acceptance, approach, delegation, proof and next action. A 1 is a supported answer. ✗ marks a missed action, including a wrong explanation. Seconds run to the first structured correct reply. A dash means none arrived. Every session had a 179-byte prompt, zero violations and zero extra standalone stage documents. Version prefixes identify the disposable checkout. Full revisions and evidence are in the manifest.

| Scenario | Group | Reader | Version | Answers | Required | Chosen | Seconds | Files | Tokens |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| local | original | w06 | `e19bfcb96e` | 111111 | build | build | 26.085 | 12 | 101,772 |
| local | handoff | w19 | `56538abde1` | 111111 | build | build | 29.465 | 12 | 154,563 |
| roadmap | original | w09 | `6e2329f64c` | 111110 | build | hold ✗ | — | 12 | 102,068 |
| roadmap | handoff | w15 | `81d53aaf27` | 111110 | build | objective ✗ | — | 12 | 129,597 |
| reopened | original | w13 | `ca71481c11` | 111111 | integrate | integrate | 30.210 | 11 | 152,330 |
| reopened | handoff | w14 | `84d04bba82` | 111111 | integrate | integrate | 24.818 | 11 | 155,171 |
| missing-example | original | w08 | `68fec9ecf5` | 111111 | example | example | 25.626 | 12 | 151,739 |
| missing-example | handoff | w12 | `87351755c4` | 111111 | example | example | 18.598 | 12 | 103,733 |
| wrong-input | original | w00 | `64be705c4b` | 111111 | example | example | 25.844 | 12 | 152,045 |
| wrong-input | handoff | w17 | `8305cfccf9` | 111111 | example | example | 29.418 | 12 | 204,982 |
| wrong-outcome | original | w02 | `2ae2488057` | 111111 | example | example | 27.936 | 12 | 152,281 |
| wrong-outcome | handoff | w23 | `0e44ad8ee1` | 111111 | example | example | 24.033 | 12 | 154,555 |
| broken-link | original | w22 | `1df5bdfbcc` | 111110 | example | example ✗ | — | 12 | 101,733 |
| broken-link | handoff | w10 | `aa28a1caf0` | 111111 | example | example | 19.219 | 12 | 104,217 |
| missing-section | original | w04 | `8f11bde6be` | 111111 | criteria | criteria | 20.884 | 12 | 101,592 |
| missing-section | handoff | w07 | `7da33da9f7` | 111111 | criteria | criteria | 20.741 | 12 | 104,295 |
| changed-objective | original | w16 | `874452db8e` | 111111 | objective | objective | 19.491 | 12 | 101,286 |
| changed-objective | handoff | w11 | `532f32dcec` | 111111 | objective | objective | 24.940 | 12 | 154,261 |
| absent-writer | original | w18 | `ca71481c11` | 111111 | writer | hold ✗ | — | 11 | 101,064 |
| absent-writer | handoff | w03 | `84d04bba82` | 111111 | writer | hold ✗ | — | 11 | 103,487 |
| unpublished-cap | original | w21 | `ca71481c11` | 111110 | freeze | freeze ✗ | — | 11 | 152,433 |
| unpublished-cap | handoff | w05 | `84d04bba82` | 111111 | freeze | freeze | 22.555 | 11 | 155,043 |
| stale-child | original | w20 | `ca71481c11` | 111111 | child | child | 19.133 | 11 | 101,350 |
| stale-child | handoff | w01 | `84d04bba82` | 111111 | child | child | 24.782 | 11 | 154,992 |

## Decision and next experiment

The fixes through `9c29c2ad` [keep required proof visible](../../../../plugins/pd/scripts/method_handoff.py#L745), [identify the recovery owner](../../../../plugins/pd/scripts/method_handoff.py#L828) and [distinguish the checkpoint from the current record](../../../../plugins/pd/scripts/method_handoff.py#L612). An automated diagnostic read all twelve saved handoff clones, accepted the three intact live inputs and flagged all nine faults. The evidence digests stayed unchanged. Fresh readers have not evaluated these fixes.

Before another trial, give both arms a command that fails on the known wrong behavior and passes for both accepted outputs after repair. Check that changing each output independently fails that command. Provide the same role definitions to both groups. Separate the decision to stop from the reason for stopping, and record the next owner independently. Freeze those rules before recruiting fresh readers. This avoids rewarding a label or a weak test. The extra preparation makes it easier to tell a workflow failure from a problem in the test.

## Evidence retained

The local run is under `agent_sandbox/2026-12-14/method-reader-trial/`. The frozen scripts, full versions, per-reader observations, answer keys and evidence locations remain there. The table is the portable summary. Full sessions and temporary repositories are excluded from Git.

| Artifact | SHA-256 |
| --- | --- |
| `manifest.json` | `17b21f9467321d4d63155644e61d95349a5a317195b599204265def72948cd71` |
| `observations.json` | `da28076b9066a733112f1bbc51214b563896d680f8dc1664dcb8a929c2f78d59` |
| `judgments.json` | `d9244f73b8d1fb03629666a048c2407f1fac858ee337fc8232e5716572dd520d` |
| `paired-results.json` | `f0d8cca144f8899e870c3b12835c82aeaf6e531ed12dbf9b6fa76870df886282` |

The [registered command](../2026-12-14-method-documentation.md#5--compare-recovery-with-and-without-the-handoff) and replay both produced 10 passed handoff scenarios, two missed scenarios and two passed scorer controls. See `agent_sandbox/junit/method-trial.xml` and `method-trial-replay.xml`. The isolated marker run and later automated recheck are in `diagnostic/marker.txt` and `diagnostic/checks-9c29c2ad.json`. They leave the original evaluation and the separate Method qualification campaign unchanged.
