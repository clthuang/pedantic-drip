# Deferred and to observe

The owner accepted the four Verify scanner findings below for the MVP. The locations are from the scanner on source commit `876eb48bad3e8a3d48c62f34d413a698627f7278`. [Owner decision](log.md#2026-12-12-15060800-decision-scanner-findings-for-the-mvp)

| Finding | Observed behavior | Revisit when |
| --- | --- | --- |
| Q2, migration | The operator's fixture reader creates `labels` in an in-memory SQLite database. [Fixture reader](../../../../plugins/pd/scripts/method_probe_fixtures.py#L487) | The reader begins opening a persistent database or the migration reaches real user data. |
| Q3, security | A random identifier correlates observations from a single fixture run. [Measurement](../../../../plugins/pd/scripts/method_probe_fixtures.py#L555) | A consumer starts using the identifier as a credential or permission grant. |
| Q4, security | The harness records a retained measurement reference alongside the judge and tested version. [Result writer](../../../../plugins/pd/scripts/method_probe_harness.py#L1164) | A consumer uses that reference to grant access or record a result without checking the judge and version. |
| Q5, security | A test creates a `cap-operation-authorization.json` fixture in its scratch repository. [Cap test](../../../../plugins/pd/scripts/test_method_probe_harness.py#L2126) | A production path starts writing or consuming the fixture as live authority. |

Recheck the scanner against each substantive release candidate. Revisit any row whose behavior changes and review any new match on its own evidence. Continue MVP verification through the live runner and formal probe gate. [Qualification plan](plan.md#live-qualification)

Defer additional admission mechanisms, fixture-specific coaching and deeper recursion pending product evidence. Observe owner preparation and interruption time, exact-version proof, and the quality of resumption on ordinary work. [Early holistic review](holistic-review.md)

## Runner follow-up

- **Free-form parent questions.** The B1 rehearsal asked for the exact output of the supplied join case with the introductory phrase “For case 1,”. The fixture returned its no-answer reply. Removing that phrase made the same matcher recognize the question. The runner offers a numbered-case tool that asks for the expected outcome through the existing parent broker. Keep the failed free-form example and revisit the matcher if a run needs a form of clarification the typed tool cannot express. [Independent replay](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/independent-live/observation-01/patch-review-with-smokes.json)
- **Prior log formatting.** The work-item linter still flags three historical review-heading suffixes and the answer label in the model-selection entry. Preserve the original entries and their references when addressing those findings. [Baseline lint](../../../../agent_sandbox/2026-12-11/method-probe-repair-rehearsal/qa-876eb48b/work-item-lint-after-qa.log)
- **Split witness context.** The canonical scripted split witnesses use minimal child `## Why` sections. Focused checks exercise the same readout with worked examples, fenced material and explanatory text after the bounds field. If that context recurs in a scored failure, compare the writer-owned record with the observer output before revising the witness. [Independent review](../../../../agent_sandbox/2026-12-12/method-goal-verification/b9-positional-production-review.json)
- **In-flight host tool timing.** The guarded diagnostic driver checks the active deadline before admitting another call. An already-admitted synchronous call can return beyond the window. Observe effect and authenticated terminal times when qualifying a driver. If a hard completion limit becomes part of the contract, verify the limit where the native writer publishes its effect. [Timing analysis](../../rca/2026-12-12-method-formal-probe-shortfall.md#repair-and-checks)
- **Room to recover from a rejected proof.** All six B5 workers across the two latest sets reached the 30-call limit. In the failed run, a later record-write request was denied after the reviewer finished. Observe remaining calls on reviewer return, requests for another independent readback, and verified completion in the real-work trial. Revisit the interaction when receipts show that recovery repeatedly stops at the limit. [B5 analysis](../../rca/2026-12-12-method-formal-probe-shortfall.md#guarded-cohort)

## Evidence to collect on real tasks

- **Staffing and review.** The [calendar comparison](calendar-factorial.md#mvp-decision) found no consistent benefit from an extra builder on one ticket. Track which reviewer first discovers an interaction, whether an independent handoff prevents a defect, owner time, calls and total usage. Repeat the two staffing levels on a different ticket before adding a default specialist.
- **Reopening on new evidence.** Both [recovery runs](maintenance-recovery.md) split into rendering and partitioning. A second independent example reopened one renderer and its parent. Keep proof for unaffected work. Revisit deeper delegation if a child still cannot be verified as one coherent task.
- **User-visible choices.** On an old calendar with two contradictory rows, the local study kept the conflict and inferred no acceptance. Before shipping a comparable migration, define what proves a prior acceptance. On formatted messages, observe whether people prefer avoiding blank messages even if that requires an extra word cut. These are study observations and imply no change to deployed behavior.
