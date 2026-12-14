---
id: 2026-12-14-why-green-maintenance-checks-missed
type: rca
title: Why green maintenance checks missed review failures
status: active
---
# Why green maintenance checks missed review failures

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now
run in flight: rca-fanout session 01a254c4-4ba2-7f53-8600-38feae55d23b

Investigating why green shared tests coexisted with two refused completions. The maintenance pair is closed. Neither checkout nor its accepted results will be changed.

## Symptom

On 14 December 2026 the two Telegram formatter candidates passed the 54 original and 11 registered checks at all four checkpoints. Both still failed independent acceptance and review three times. Determine why this happened, whether the Method led to a further breakdown, and how Floor relates to the earlier fixed cycle.

## Hypotheses

1. The shared suite can pass despite defects in combinations of rendering and partitioning. A version mismatch or a bad reviewer interpretation could instead account for the discrepancy.
2. The formatter changes solved different parts of the contract locally. A shared baseline limitation or impossible size budget could instead explain both failures.
3. The coordinator and the supplied constraints limited failure recovery. The alternative is that the Method ran a full breakdown and assessment that the report omitted.


## Links

- [Pilot and registered protocol](../workitems/2026-12-10-method-probes-gate-the-trial/maintenance-pair.md)

## Log

## 2026-12-14 11:40+08:00 note open the comparison investigation

Read the retained evidence at 0b834a18. Reproduce from independent copies and keep findings separate from the frozen pilot.

## 2026-12-14 11:41+08:00 note reproduce the discrepancy

Re-exported all eight candidate checkpoints from the two Git stores. Verified the six reviewed hashes against their blind review bindings. The 65 shared checks were green in all eight new runs. The original formatter failed eight of the eleven additions. The reference passed the common suite. Replayed the extra cases on all ten copies. [Local replay](../../../agent_sandbox/2026-12-14/rca-maintenance-checks/logs/replayed.json)
