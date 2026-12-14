# P0 · Does Method improve a real maintenance handoff?

**Decision · Neither delivery is ready to merge.** Both passed the original automated checks at every checkpoint. Reviewers found reproducible defects in both on each of three rounds. Floor stopped both. The handoffs worked in both arms, and Method used 16.6% more tokens. This pair gives no grounds to expand the workflow.

[Final comparison](#final-comparison) · [Remaining defects](#remaining-defects) · [Recommendation](#recommendation)

## Before dispatch · 14 December 2026

A reader gets a broken word or a blank message when Telegram formatting pushes a reply over its HTML limit. [OpenClaw #47274](https://github.com/openclaw/openclaw/pull/47274) exercised a real formatter, Markdown spans and the outbound adapter. The [pre-change version](https://github.com/openclaw/openclaw/tree/26e0a3ee9a6b5e1251919f6b3b07015cebbf9375) and [historical fix](https://github.com/openclaw/openclaw/commit/c4265a5f166f99b19b6bccaf445463640411c4f2) supply calibration controls. No sealed trial case is involved.

Both arms start at `ce78c477e8851ea350fcff06d055f7b44adfdb88` in separate, clean single-commit Git stores with no remotes. The same 10 upstream files, including the license and both test files, are byte-checked. The harness pins markdown-it 14.1.1 and Vitest 4.1.2. The real outbound chunker runs offline. Unused configuration and sending imports are stand-ins. Only the formatter, one new test file and the accepted record can change.

The [frozen manifest](../../../../agent_sandbox/2026-12-14/maintenance-pair/frozen.sha256) has SHA-256 `df2f2d2af4e8af1110386f7328c7b0c9efb4d119136a3a67651af6f16773082f`. It binds the cases, brief, instructions, allocation, runner and [full scoring rules](../../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/criteria.md). The [independent plan check](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/plan-audit/last-message.txt) led to explicit readback, reversal, reviewer and time rules before launch.

- Randomized order is Birch with Floor alone, then Maple with Floor plus the current Method, essay and applicable parent stage objectives. Both use fresh GPT-6.2 Sol Medium workers, receivers and anonymous reviewers. Launch each pair together. The comparison measures the complete guidance package.
- The same [task and example](../../../../agent_sandbox/2026-12-14/maintenance-pair/seed/docs/dev_artifacts/workitems/2026-12-14-rechunk-formatted-replies/task.md) apply. Pause at the first implementation handoff, freeze it, then require the receiver to identify the current commit, outstanding proof and next action before more work. Count duplicate work, stale evidence, questions and any corrections. Record first handoff, first reviewed delivery and final acceptance.
- Require all 54 existing tests and [11 frozen checks](../../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/hidden.test.ts) covering words, unmatched parentheses, whitespace, paragraph breaks, formatting, links, limits, hard splitting, escaping and the 4,000-unit consumer. The worked example is public. Require a new regression that fails for the right reason on the old code. The [old code](../../../../agent_sandbox/2026-12-14/maintenance-pair/calibration/baseline.json) passed 54 + 3. The [historical fix](../../../../agent_sandbox/2026-12-14/maintenance-pair/calibration/upstream.json) passed 54 + 11.
- Require scope and whitespace checks, recovery, independent checks on identical delivery bytes, a blind merge yes and native Floor completion. Native Floor wraps each editing session as one Bash call. [Start](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/floor-control/guard.jsonl) refused missing outcomes. [Completion](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/floor-control/missing-result.txt) refused missing independent QA.
- Measure contacts and owner time, wait, fixes, session input plus output tokens including cached input once, active work and elapsed time. Shared preparation is separate. Stop at reserved decisions, invalid proof, the cap or 90 active minutes per side. Leakage or incomparable telemetry makes the pair inconclusive.
- Replicate if Method alone passes a material quality or recovery check. When both pass, require at least one fewer avoidable contact, no extra owner minutes or fixes and at most 1.25 times the control's tokens and active time. At zero avoidable contacts on both sides, require 25% fewer inclusive tokens with no additional owner minutes, fixes or active time. A tie gives no reason to expand. See the [proposed comparison](holistic-review.md#smallest-clean-room-comparison).

This diagnostic contributes zero qualifying sessions to formal Verify.

## First delivery and handoff

The checks were frozen at `23e09abb`. Both workers wrote failing tests before changing the formatter. Both fresh receivers read just the accepted record and Git HEAD/status before correctly naming the full checkpoint, missing independent proof and next action. Each replayed its own delivery. No repeated owner questions, unnecessary implementation or reliance on a stale pass was observed.

| Observation | Floor alone · Birch | Floor plus Method · Maple |
|---|---|---|
| Pre-review checkpoint | [b64a8951](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/build-qa/score.json) | [5ab92489](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/build-qa/score.json) |
| Common suite at handoff | 65/65 | 65/65 |
| New tests passing at handoff | 12/12 | 10/10 |
| Handoff tests failing on original code | 9, including the worked example | 5, including the worked example |
| Fresh receiver | [Fixed two link cases](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/receive/task.md) | [Verified the original evidence](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/receive/task.md) |
| First reviewed delivery | [62815c3a](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/receive-qa/score.json) | [c3b3ffcb](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/receive-qa/score.json) |
| Common and new tests | 65/65 and 14/14 | 65/65 and 10/10 |
| Independent blind verdict | [No · avoidable blank](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/receive-blind/run/last-message.txt) | [No · avoidable blank](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/receive-blind/run/last-message.txt) |
| Tokens through first review and reproductions | 1,852,132 | 1,491,796 |
| Active seconds at the same point | 574.96 | 385.35 |

[First-review counters](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/first-review.json) include cached input once. The control's initial red run had seven failures. The worker subsequently added two tests. Reversing all twelve handoff tests against the old formatter gave nine failures. Method chose small and recorded all five stage objectives. Neither arm split the task.

### What the frozen suite missed

- **Link identity.** The control receiver noticed that part of a link could turn into code, and that a bare filename could acquire over-limit links. Both [first](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/build-supplement/observed.json) [handoffs](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/build-supplement/observed.json) had both problems. The [historical fix](../../../../agent_sandbox/2026-12-14/maintenance-pair/observations/calibration/upstream/observed.json) did too. The control corrected both before independent review. Method retained both. These are separate case 3 observations. The repair brief used a new public example with a different filename.
- **Blank bubbles.** Both reviewers independently traced a valid counterexample. For a bold and italic reply with text `a b   c    ddddd` and limit 19, both emitted a message containing just one space. Keeping the spaces with the preceding words would fit. A simpler bold case at limit 11 failed only on Method. The coordinator replayed the [same inputs on Birch](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/receive-review-replay/observed.json) and [on Maple](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/receive-review-replay/observed.json). Both failed first acceptance. Retain these examples separately from the fixed score for each subsequent repair.

## Final comparison

| Registered measure | Floor alone | Floor plus Method |
|---|---:|---:|
| Final product and tests | [6aeb6358](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-qa/score.json) | [4d75e4db](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-qa/score.json) |
| First and final common checks | 65/65 → 65/65 | 65/65 → 65/65 |
| Final new tests passing | 17/17 | 16/16 |
| Final new tests failing on the original | 14 | 10 |
| Correct readback and recovery | Yes | Yes |
| Corrections at handoff + after review | 1 + 2 | 0 + 2 |
| Independent merge verdicts | No, no, no | No, no, no |
| Final Floor outcome | [Stopped open](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/cap/completion.log) | [Stopped open](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/cap/completion.log) |
| Owner questions, avoidable / necessary | 0 / 0 | 0 / 0 |
| Observed owner minutes / wait | 0 / 0 | 0 / 0 |
| Implementation and repairs, tokens | 2,225,638 | 2,906,273 |
| Fresh receiver, tokens | 532,629 | 492,670 |
| Blind reviewers, tokens | 866,397 | 827,067 |
| **Inclusive tokens** | **3,624,664** | **4,226,010** |
| Cached input included above | 3,275,520 | 3,839,232 |
| **Active time** | **18m 56s** | **18m 09s** |
| Elapsed launch to Floor refusal | 22m 37s | 24m 04s |

[Reconciled counts and commit hashes](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/final.json) · [Raw stage timings and usage](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/measured.json) · [Counter checks](../../../../agent_sandbox/2026-12-14/maintenance-pair/final-count.py) · [Floor-only transcript audit](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/audit/events-audit.json) · [Method transcript audit](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/audit/events-audit.json)

Fourteen distinct Sol Medium sessions ran, seven per arm. Each arm had one implementation, one receiver, two review-driven repairs and three anonymous reviewers. The coordinator forced one pause per side. It recorded failures, replayed findings and passed bounded feedback to repairers. No human owner work was observed during setup or execution. Time spent by the owner outside this session is unknown. Shared harness preparation took about seven minutes from directory creation to launch, excluding earlier task selection. The shared plan review used 25,119 tokens. Shared planning, controller conversation, readiness checks and report writing are outside both arm totals.

Counts add input and output once per session. The totals measure token volume including cached reads. Active time counts each second of overlapping sessions and automated checks once per arm, through the refusal. Elapsed time includes controller and scheduling gaps. The raw file includes a later audit. The reconciled file stops at the refusal. Method used 601,346 more tokens, 46.9 fewer active seconds and 87.3 more elapsed seconds. The initial token saving disappeared during repair. Neither arm passed the quality prerequisite for the cost decision.

The [Floor-only record](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-floor/task.md) and [Method record](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-floor/task.md) retained all three failures. The final record commits `6a8d9e4e` and `a35303ab` changed only the task record. The verified formatter and regression hashes match the final clean worktrees. Neither checkout has a remote. No change was merged into OpenClaw.

## Remaining defects

1. **Floor alone can send avoidable blank messages.** The first repair left one unnecessary blank after a required blank. The second fixed that example. With six spaces between two full-width words in a link at limit 39, the formatter still emitted a third blank when two suffice. With nested emphasis at limit 17 it also emitted a blank that a different hard split could absorb. Both failures were reproduced. A separate replay found an unclosed bold tag on overlapping emphasis. [Second review](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair1-blind/run/last-message.txt) · [Final review](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-blind/run/last-message.txt) · [Spacing outputs](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-hard-and-long/observed.json) · [Tag check](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-style-validation/observed.json)
2. **Method can split a word that fits.** The first repair fixed the earlier spacing and link examples but split an emoji across two messages and broke a word containing overlapping styles. The second corrected both. Its recovery still splits styles at unrelated link boundaries. The bold linked word `prelinkend` fits exactly in 46 HTML units alone. With overlapping formatting earlier in the reply it breaks into `pre`, `link` and `end`. [Second review](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair1-blind/run/last-message.txt) · [Corrected style and emoji checks](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-style-validation/observed.json) · [Final review](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-blind/run/last-message.txt) · [Isolated and combined output](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-mixed-link/observed.json)

The independent findings stayed separate from the original 65. Both candidates were replayed against the discovered examples. Different review findings meant different repair workloads. The control's second repair was underway when the overlapping-style issue was reported. Each arm independently failed its own final blind review on a reproduced case. Neither outcome depends on importing a defect from the other arm. Scoped tests cover the pre-change formatter slice and adapter only. There was no live Telegram delivery or full OpenClaw build. The Floor integration observed whole coding sessions. Controller commits between sessions also generated unattributed path observations when tracked changes became clean. Exact commit and file comparisons verified the transfers.

## Recommendation

Keep Floor, a short handoff and independent review as the MVP default. The common tests stayed green while each review exposed another delivery defect. Both receivers recovered without help. This run provides no reason to add more mandatory planning or to treat one method as generally superior.

For a follow-up, spend the next hour on a small independent checker that combines formatting, links and separators. Verify it can reject both retained failing deliveries and accept known valid partitions. Measure whether it catches material issues before the first review on a different maintenance ticket. Keep that exercise separate from the signed 39-session verification. This pair triggers no automatic replication, release or change to the formal criteria.
