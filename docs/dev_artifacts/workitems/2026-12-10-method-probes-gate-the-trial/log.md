<!-- Append-only history of 2026-12-10-method-probes-gate-the-trial. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-10 20:10+08:00 note
PR #56 merged Method into main at `798a5a5db63d553f74eb9574b51044737aa1eaf5`. The owner's direction was “Merge and continue to the next items.” The roadmap assigns this item the B1–B9 probes from `645ceab9` and the prior Calvin ledger.

## 2026-12-10 20:16+08:00 note
Astra Max independently compared the draft scope with B1–B9 at `645ceab9`, all eight open cycle 3 blockers and the delivered Method and Floor contracts. The draft states the evidence each behaviour produces and the result that opens the trial. The Design handoff carries the observation seams from the prior cap.

## 2026-12-10 20:24+08:00 review Calvin cycle 1 — Astra Max
Commit: ab3c0c9ca11d35d1cf5cc8849fe97042acfeb413
Verdict: changes requested (8 blockers, 5 minors).
Ledger: `agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/calvin-cycle-1.md`.
- C1 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:34 — Which version of the harness must have passed the stand-in runs for its live verdicts to count toward the 39?
- C2 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:50 — At what point is the parent required to be open if the reopened child later supplies passing proof and the combined work passes?
- C3 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:52 — Can B8 pass when the designated backlog already records both remaining paths at setup and the run adds nothing to it?
- C4 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:54 — What verdict does a variant other than B9 receive if it hits a hard budget or depth stop after showing its required behaviour?
- C5 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:56 — Which variants have to show a negative stand-in verdict of their own?
- C6 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:54 — For which B9 variants must each permitted operation have its own positive stand-in verdict?
- C7 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:58 — Which verdict does a started run receive when it ends without an observed task outcome and no setup or readout fault is demonstrated?
- C8 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:60 — Can another complete set open the trial on the same candidate after that candidate has recorded a valid fail?
- C9 warning docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:26 — Who may change a scoring case after the separate author chooses it?
- C10 warning docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:38 — What must the agent’s question ask the parent to clarify for the scripted reply to count?
- C11 warning docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:42 — How far across this list does “zero” apply?
- C12 warning docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:54 — Which failed round must already be complete when the assessment begins?
- C13 warning docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:62 — When the assessment records a blocking reason, what must happen before another revision can proceed?

## 2026-12-10 20:24+08:00 review-2 Calvin cycle 1 author response
The conductor amended the Criteria for the numbered findings below. Cycle 2 will check these changes.
Closes: review@2026-12-10 20:24+08:00#C1, review@2026-12-10 20:24+08:00#C2, review@2026-12-10 20:24+08:00#C3, review@2026-12-10 20:24+08:00#C4, review@2026-12-10 20:24+08:00#C5, review@2026-12-10 20:24+08:00#C6, review@2026-12-10 20:24+08:00#C7, review@2026-12-10 20:24+08:00#C8, review@2026-12-10 20:24+08:00#C9, review@2026-12-10 20:24+08:00#C10, review@2026-12-10 20:24+08:00#C11, review@2026-12-10 20:24+08:00#C12, review@2026-12-10 20:24+08:00#C13

- C1: Require a matching stand-in result for the exact harness, fixture and scoring versions used live.
- C2: Judge the B7 handoff at the responsible child’s reopening. The parent stays open through that event.
- C3: B8’s out-of-bounds run writes a new backlog entry naming both paths.
- C4: B1–B8 finish at ordinary runner completion. A hard stop before completion fails.
- C5: Each of the thirteen stand-in variants demonstrates both a pass and a task failure.
- C6: In test and review separately, prove split, redesign and distinct approach. In clarity, prove split.
- C7: A valid started attempt with absent task result fails. A proven setup or readout fault can void the attempt.
- C8: Retain a valid failed result on that version and trial basis. Require new evidence for a revised Method or a documented change to the designated trial model.
- C9: An author independent of Method maintains the fixtures and score rules and the run pins their exact versions.
- C10: The actor asks for the missing measurable outcome and receives the response before work changes. The source probe confirmed that Floor accepts the nonempty vague outcome and rejects the same record without the separator.
- C11: State zero independently for child records, omitted separate stages, questions and escalations.
- C12: The assessment follows the third observed failure in the named loop.
- C13: Another revision requires an accepted operation. A blocking reason keeps the gate closed and names the missing evidence or authority.

## 2026-12-10 20:27+08:00 review Calvin cycle 2 — Astra Max
Commit: d071221936dc305f214afd3858c80a02be5d1380
Verdict: changes requested (2 blockers, 12 prior rows resolved).
Ledger: `agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/calvin-cycle-2.md`.
- C8 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:61 — Does a changed runner profile clear a valid failure for the same Method and trial model?
- C14 blocker docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md:61 — Can one live result pool mix scoring versions when both have passing stand-ins?

## 2026-12-10 20:27+08:00 review-2 Calvin cycle 2 author response
Closes: review@2026-12-10 20:27+08:00#C8, review@2026-12-10 20:27+08:00#C14

- C8: A valid failure is binding for identical guide and essay contents at the same designated trial model, including after a profile change.
- C14: Every counted attempt uses the same scoring rules. A score change requires a full new set. Earlier results remain on record.

## 2026-12-10 20:29+08:00 review Calvin cycle 3 — Astra Max
Commit: 5b4a5ab1bbbbc25e196176614a7bd5cfa91553db
Verdict: approved (zero open blockers or minors in scope).
Ledger: `agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/calvin-cycle-3.md`.
The independent recheck resolved C8 and C14. It confirmed that profile changes preserve a valid failure for identical Method contents on the designated trial model, and every counted attempt uses the same score rules.

## 2026-12-10 20:38+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Sign off Method probes only"
Criteria SHA-256: `3fbf3ca87089b324424bc078fa9c1b5e0d65ed4cc56577a1c8c0c941b51060c2`.

## 2026-12-10 20:38+08:00 phase specify -> design
Specify passed with the owner's approval of the exact Method probe Criteria. Calvin's scoped third review had zero open findings.

## 2026-12-10 20:49+08:00 note
Design grounds the observer in the standalone Floor receipts and the independent runner evidence needed for B1, B5, B7 and B9. An Astra Max codebase explorer checked those producer and consumer paths. A separate Astra Max fixture author supplied the 13 benign synthetic variants, including 17 distinct successful stand-in witnesses, for the Plan.
