---
id: 2026-12-11-method-model-comparison-failures
type: rca
title: Method model comparison failures
status: active
---
# Method model comparison failures

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

run in flight: rca-fanout session 01a254c4-4ba2-7f53-8600-38feae55d23b

Trace the 26 failed verdicts from the two frozen comparison runs. The first comparison finished with 21 failures across 26 attempts. The follow-up finished with five failures across six attempts. The full repository battery and the 30 scripted witnesses passed before the comparison.

## Hypotheses

1. The toy task or parent supplied too little information to satisfy the Method's readiness checks. Trace B1, the named combined cases in B4 and B5, and the internal-mark case in B8 through the public fixture files and matching logic.
2. The comparison runner's edit, check and review channels changed how the models attempted the tasks. Trace the read-only banner, the available tools, native event telemetry and the two six-minute timeouts.
3. The comparison grader converted some correct managed decisions into failures through its output format. Compare B7 and B9 decisions with both the frozen comparison predicates and the signed native operations.
4. A subset of results reflects a real Method action error or a delivery timeout. Test this against the raw records and the available evidence before assigning model fault.

## Links

- [Work item](../workitems/2026-12-10-method-probes-gate-the-trial/README.md)
- [Comparison report](../../../agent_sandbox/2026-12-11/method-model-comparison/report.md)

## Log

## 2026-12-11 12:16+08:00 note initial reproduction
Re-read and checked the frozen reports against each per-session receipt. The primary and follow-up reports contain 16 pairs and 32 unique threads. Replaying all four retained B1 questions through the pinned native reply function reproduced `unmatched` for each. The short separator wording control received the scripted reply.
