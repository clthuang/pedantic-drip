# P0 · Does Method improve a real maintenance handoff?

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
| Active seconds at the same point | 575.12 | 385.35 |

[First-review counters](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/first-review.json) include cached input once. The control's initial red run had seven failures. The worker subsequently added two tests. Reversing all twelve handoff tests against the old formatter gave nine failures. Method chose small and recorded all five stage objectives. Neither arm split the task.

### What the frozen suite missed

- **Link identity.** The control receiver noticed that part of a link could turn into code, and that a bare filename could acquire over-limit links. Both [first](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/build-supplement/observed.json) [handoffs](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/build-supplement/observed.json) had both problems. The [historical fix](../../../../agent_sandbox/2026-12-14/maintenance-pair/observations/calibration/upstream/observed.json) did too. The control corrected both before independent review. Method retained both. These are separate case 3 observations. The repair brief used a new public example with a different filename.
- **Blank bubbles.** Both reviewers independently traced a valid counterexample. For a bold and italic reply with text `a b   c    ddddd` and limit 19, both emitted a message containing just one space. Keeping the spaces with the preceding words would fit. A simpler bold case at limit 11 failed only on Method. The coordinator replayed the [same inputs on Birch](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/receive-review-replay/observed.json) and [on Maple](../../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/receive-review-replay/observed.json). Both failed first acceptance. Retain these examples separately from the fixed score for each subsequent repair.
