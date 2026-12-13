---
id: 2026-12-10-method-probes-gate-the-trial
type: workitem
title: Gate the emergence trial with synthetic Method probes
status: active
phase: verify
mode: standard
stage: production
branch: workitem/2026-12-10-method-probes-gate-the-trial
---
# Gate the emergence trial with synthetic Method probes

<!-- State lives only in the frontmatter above; history only in log.md (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

The formal campaign at `876eb48b` recorded five passes and a binding B2/3 failure. The delivery matched both private outputs and made zero calls to the existing helper. The closed result remains in the canonical journal. [Original campaign report](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/formal-report-01.json)

The first revised formal set at `cbb27471` recorded 12 passes, including all three B2 helper-use runs. It closed on B4 policy when the worker chose small for a changed cutoff. The code and five stage checks passed. The Method handoff records the sizing failure. Another revised set requires 39 fresh passes, an agreeing separate report and a passing Verify gate. [Revised campaign report](../../../../agent_sandbox/2026-12-12/method-goal-verification/formal-06-01/report.json) · [Method handoff](../2026-12-02-principles-method-for-every-task/log.md)

The owner approved the scoped Method proof at `a9e4356b`, and the fresh reader passed both sizing cases. The same source passed the full repository battery with 2,346 Python tests, all 30 expected stand-in outcomes, and the policy and ordinary small-task controls. The fresh formal set passed 33 slots, including all B2 reuse and B4 policy slots. It closed on B9 review after the third review failure, freeze and independent assessment when the host timed out before the authorized action. The remaining five slots are unstarted. [Binding report](../../../../agent_sandbox/2026-12-12/method-goal-verification/formal-08-03/report.json) · [Exact QA transcript](../../../../agent_sandbox/2026-12-12/method-goal-verification/qa-08.log) · [Method reader proof](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-policy-reader-result.json)

The guarded driver passed five isolated live controls and ten offline timing checks. B12 binds the timeout to the current guide and trial model across driver changes. The owner approved the one-set ruling. The guarded driver passed independent qualification. The exact admission checks, stand-ins and repository battery are required before a fresh live set. [Root cause](../../rca/2026-12-12-method-formal-probe-shortfall.md#second-revised-cohort) · [Guarded driver diagnostics](../../../../agent_sandbox/2026-12-12/method-goal-verification/b9-deadline-rca/diagnostic-summary.json) · [Proposed ruling](../../../../agent_sandbox/2026-12-12/method-goal-verification/b9-deadline-rca/prospective-b12-draft.md)

## Links

- [log](log.md)
- [roadmap](../../plans/2026-12-02-principle-driven-problem-solving-every.md)
- [Criteria](shape.md)
- [Implementation plan](plan.md)
- [Autonomous verification brief](verification-goal.md)
