---
id: 2026-12-14-why-green-maintenance-checks-missed
type: rca
title: Why green maintenance checks missed review failures
status: done
---
# Why green maintenance checks missed review failures

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

Investigation complete on 14 December 2026. Both pilot tasks remain open at their original limits. The request covers diagnosis. A future evaluation of recovery requires separate criteria because the pilot prevented the full process from running.

## Symptom

On 14 December 2026 the two Telegram formatter candidates passed the 54 original and 11 registered checks at all four checkpoints. Both still failed independent acceptance and review three times. Determine why this happened, whether the Method led to a further breakdown, and how Floor relates to the earlier fixed cycle.

## Hypotheses investigated

1. The shared suite can pass despite defects in combinations of rendering and partitioning. A version mismatch or a bad reviewer interpretation could instead account for the discrepancy.
2. The formatter changes solved different parts of the contract locally. A shared baseline limitation or impossible size budget could instead explain both failures.
3. The coordinator and the supplied constraints limited failure recovery. The alternative is that the Method ran a full breakdown and assessment that the report omitted.

## What the pilot measured

**Both candidates failed acceptance. Floor stopped both from being marked done.** The coordinator ran an experiment with shared controls. Both workers had a brief, example, time limit, forced handoff, tests and independent review. The Method worker also received the guide, principles and parent stage objectives. [Worker dispatch, lines 23–26](../../../agent_sandbox/2026-12-14/maintenance-pair/workers.py#L23) · [Pilot design, lines 3–7](../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/criteria.md#L3)

| Term | Role |
| --- | --- |
| Floor | The minimum checks attached to a task. Starting requires a reason and observable outcomes. Completion requires the listed checks to pass. Recorded verdicts must be independent and current. A separate merge check requires review, QA and security. The pilot exercised start and completion only. |
| Method | Guidance on how to reason about scope, select stages, divide work, verify combined results and reconsider an approach that keeps failing. |
| Earlier standard cycle | The game pilot used the v8.2.0 sequence of Criteria → Contracts → Plan → Execute → Verify, with a pre-code review. That was a different comparison. |

[Floor design, lines 77–84](../plans/2026-12-02-principle-driven-problem-solving-every.md#L77) · [Floor checks, lines 135–143 and 222–252](../../../plugins/pd/floor/checks.py#L135) · [Earlier comparison, lines 16 and 27](../../../agent_sandbox/2026-12-14/maintenance-pair/../lantern-lock-pilot/protocol.md#L16)

## Why green tests coexisted with broken messages

### 1. Most shared tests never reached the changed behavior

I traced the final versions in disposable copies. A test counts once per path reached, even if it made several calls. The instrumented and untouched runs had identical test names and outcomes. Recovery means the specific helper implicated in each final review.

| Tests | Total | Entered formatter chunking | Entered HTML overflow retry | Entered the implicated recovery helper |
| --- | ---: | ---: | ---: | ---: |
| Existing | 54 | 3 | 2 | 0 |
| Added before launch | 11 | 11 | 10 | 0 |
| **Shared total, either arm** | **65** | **14** | **12** | **0** |
| Additional Floor-only tests | 17 | 17 | 15 | 2 |
| Additional Method tests | 16 | 16 | 14 | 1 |

I made each recovery helper throw immediately in a separate copy. All 65 shared tests still passed on each side. Two submitted Floor-only tests and one Method test failed with the injected error. The workers' tests reached these paths, but their examples left nearby combinations untested. [Floor-only trace](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/birch-coverage.json) · [Method trace](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/maple-coverage.json) · [Floor-only forced failure](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/birch-challenge.json) · [Method forced failure](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/maple-challenge.json)

The shared tests covered the original defect. Eight additions failed on the old formatter. They were weak evidence for what happens when multiple rules apply at once. For example, one test exercised a long token, another exercised repeated spaces and another a link. The adapter case used uniform bold prose. None combined a necessary hard split with a run of spaces, or overlapping styles with a separate inline link. Passing the historical fix was also insufficient. It failed both first-review spacing examples in the replay. [Registered inputs, lines 17–45](../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/hidden.test.ts#L17) · [Replayed outputs](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/replayed.json)

### 2. The implementations failed for different reasons

**Floor only · a local repair gave up too early.** A linked message at limit 39 leaves five characters per piece after markup. With five spaces between full-width words, the final code emitted one necessary blank. With six spaces, two were necessary and it emitted three. It tried to put the entire separator in one message and abandoned recovery when that failed, leaving a later avoidable blank. It also treated previously split word fragments as fixed boundaries. On the separate limit-17 case, changing one such boundary would absorb the blank. [Formatter, lines 522–527 and 557–601](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/reproduction/birch-repair2/extensions/telegram/src/format.ts#L522) · [Two reproduced examples](../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/repair2-hard-and-long/observed.json)

**Floor plus Method · one repair changed how unrelated text was measured.** The formatter correctly kept a bold word containing a link intact at 46 units. When bold and spoiler formatting crossed earlier in the message, recovery rebuilt styles across every link boundary. This added two redundant bold tag pairs, 14 units, around the later link. The same word became three pieces at 46, two at 59 and one at 60. With a non-overlapping prefix it stayed whole at 46. This combined failure first appears in the Method arm's first review-driven repair. The second repair fixed the isolated overlap but retained the interaction. [Formatter, lines 510–538](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/reproduction/maple-repair2/extensions/telegram/src/format.ts#L510) · [Controlled variants](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/variants.json)

The pattern also appeared through the offline adapter at its configured limit of 4,000. Synthetic long targets and labels reproduced the spacing and word effects. Overlapping styles followed by repeated prose exposed an unclosed bold tag on Floor alone, also present in the original and historical reference. These are existence checks. They do not measure frequency in production or Telegram server behavior.

## Did the Method trigger further breakdown?

**It reassessed size once and kept the task small. No child tasks or independent assessment at the stopping point were recorded.**

| Taipei time, 14 December | Evidence |
| --- | --- |
| 11:09 | Method chose small because the worked example and local retry boundary appeared sufficient. |
| 11:15–11:20 | Both fresh receivers recovered. The first reviewers found blank messages. The first repairs passed both spacing examples and the link checks. |
| 11:24–11:28 | Fresh reviewers found additional separator and emoji or overlapping-style defects. |
| 11:29 | Method explicitly kept the task small because it still used the same boundary and checks. It made a second repair. |
| 11:31–11:33 | The third review of each candidate found a reproducible defect. The regression commands passed 71 and 70 local tests. Floor stopped at acceptance. The separate 11 registered tests ran outside these commands. |

[Method decisions, lines 43–46](../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/repair2-floor/task.md#L43) · [Floor-only stop](../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/birch/cap/completion.log) · [Method stop](../../../agent_sandbox/2026-12-14/maintenance-pair/receipts/maple/cap/completion.log) · [Replayed Floor counters and roles](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/ledger.json)

The guide treats repeated trouble as a reason to reassess. A split needs separable responsibilities, measurable child outcomes and a parent check on the combined work. An independent assessor at a review or QA limit should examine scope, design and approach. Possible outcomes include a split, a change in approach or a documented stop. A reviewer judging a patch does a different job. [Split rule, lines 132–160](../../../plugins/pd/references/workflow-method.md#L132) · [Failure rule, lines 202–217](../../../plugins/pd/references/workflow-method.md#L202) · [Assessment, lines 249–269](../../../plugins/pd/references/workflow-method.md#L249)

**The pilot did not exercise that full process.** I set up these constraints to keep the two arms comparable.

- I prohibited recursive agent calls, allowed changes to a single record and two code files, and restricted repairers to supplied failures. A worker could flag missing authority or propose a split. Neither worker did. No managed task tree was enrolled. The accepted Method record has two decisions and no split, escalation, combination or assessment. [Common brief, lines 1–3](../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/common.txt#L1) · [Allowed paths, lines 10 and 42–43](../../../agent_sandbox/2026-12-14/maintenance-pair/common.py#L10) · [Repair scope](../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/repair.txt)
- I required a fresh blind verdict after each repair. The Method specifies one post-code review followed by up to three fixes judged by runnable checks. The extra reviews exposed genuine defects beyond the previously known cases. They changed the stopping conditions as well. [Pilot rules, lines 5 and 13–16](../../../agent_sandbox/2026-12-14/maintenance-pair/protocol/criteria.md#L5) · [Method principles, lines 346–359](../../../plugins/pd/references/workflow-principles.md#L346)
- Each rejection was recorded against the same named acceptance and review checks. Floor counts consecutive failures per check, even when the specific defect changes. Replaying its code on each ledger produced **open, open, capped** for both checks. The initial rejection plus two rejected repairs spent the limit. The controller verified the refusal and ended the experiment. It never called an assessor. [Counter, lines 60–73](../../../plugins/pd/floor/checks.py#L60) · [Verdict recording, lines 23–36](../../../agent_sandbox/2026-12-14/maintenance-pair/record-results.py#L23) · [Stop logic, lines 3–17](../../../agent_sandbox/2026-12-14/maintenance-pair/termination.py#L3)

## Causal chain

```mermaid
flowchart TD
  A[Shared tests miss recovery paths] --> B[Shared suite stays green]
  C[Recovery rules interact] --> D[Defects remain after repairs]
  D --> E[New review examples reproduce defects]
  F[Fresh review required after each repair] --> E
  E --> G[Three failures per named check]
  G --> H[Floor refuses completion]
  I[Single task and terminal pilot limit] --> J[No independent assessment or child tasks]
  H --> J
```

## What this establishes

The coverage gap explains the green suite. The formatter logic explains the broken examples. The pilot's coordination rules explain why the runs stopped without a breakdown. A stale checkout, a merely subjective review or an impossible budget does not account for the reproduced failures. Identical reviewed bytes produced the failures, and valid alternatives fit in the same budgets.

The result supports independent checks for interacting behaviors. It cannot establish whether the full Method would have decomposed the problem successfully, whether a third repair would have worked or how the fixed cycle would have performed. Extra reviews improved discovery while compromising the comparison of recovery policies. No changed score, further repair, qualification attempt or cap reset is part of this investigation.

## Reproduction and scope

The [replay](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/replay.py) verifies the frozen manifest, exports the eight exact Git checkpoints and checks the six review bindings before running the suite and additional examples. The original formatter and the saved historical fix are separate controls. The [coverage trace](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/coverage.py) and [forced failures](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/challenge.py) operate only on copies. [Sensitivity checks](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/experiments/variants.mjs) vary the separator, prefix and limit. The [ledger check](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/ledger.py) reads the retained facts and evaluates the actual Floor counters in memory. The linked raw receipts are local to this checkout. All three causal hypotheses survived independent challenge. Findings about the interaction defects are diagnostics collected outside the original score.

## Links

- [Pilot and registered protocol](../workitems/2026-12-10-method-probes-gate-the-trial/maintenance-pair.md)

## Log

## 2026-12-14 11:40+08:00 note open the comparison investigation

Read the retained evidence at 0b834a18. Reproduce from independent copies and keep findings separate from the frozen pilot.

## 2026-12-14 11:41+08:00 note reproduce the discrepancy

Re-exported all eight candidate checkpoints from the two Git stores. Verified the six reviewed hashes against their blind review bindings. The 65 shared checks were green in all eight new runs. The original formatter failed eight of the eleven additions. The reference passed the common suite. Replayed the extra cases on all ten copies. [Local replay](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/replayed.json)

## 2026-12-14 11:42+08:00 run rca-fanout — finished
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b  Agents: 3. Tokens: 0. Journal: agent_sandbox/2026-12-14/rca-maintenance-checks/logs/independent/result.json

The CLI rejected the original schema before any investigator response. The local adapter specified a closed response object for the retry. No change to the repository workflow or the hypotheses.

## 2026-12-14 11:44+08:00 run rca-fanout — finished
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b  Agents: 6. Tokens: 10092. Journal: agent_sandbox/2026-12-14/rca-maintenance-checks/logs/rca-run/result.json

The repository workflow ran with three read-only Sol Medium investigators and three independent refuters through a local Codex adapter. All three explanations survived challenge. These are diagnostic reviews of retained evidence. They did not resume the pilot or act as its missing cap assessment. [Results](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/rca-run/result.json)

## 2026-12-14 11:47+08:00 note complete the requested diagnosis

Verified the implicated branches in disposable copies and replayed the counters in memory. The pilot evidence and production workflow are unchanged. The open question for a future evaluation is how a conductor handles an actual assessment and any justified split under a fixed check set.
