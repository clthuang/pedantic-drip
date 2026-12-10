# Shape: Gate the emergence trial with synthetic Method probes

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

### Goals

- Demonstrate the nine inherited Method behaviours on invented tasks before the emergence trial.
- Give reviewers a repeatable way to see which behaviour a run demonstrated, which one failed, and the candidate and evidence for each verdict.
- Prove the harness independently with scripted stand-ins before spending live agent runs.

### Non-goals

The sealed emergence trial, comparison with a no-Method control, changes to Floor rules and revisions to the Method’s text belong to their own work items. Probe feedback can reopen Method.

### User stories

- As the trial conductor, I can run the known probe set and trace each result to its scenario, exact input versions and evidence.
- As the Method maintainer, I receive a failed case with enough evidence to reproduce the failing behaviour on the same invented task.

### Sources and independence

The source is B1–B9 of Method `shape.md` at `645ceab97abd9f08f78f6939a3fa189eb5162295`, the owner’s split ruling in the Method log on 2026-12-03 at 09:50 +08:00, and the roadmap’s Order 1a-iii. The prior cycle 3 questions were carried forward from that log and ledger. The current Method and both Floor contracts supply the applicable record values and bounds.

The conductor has worked on Method and used its published content and the cited criteria and ledger. An author independent of Method chooses and maintains the invented fixtures and scoring cases. The exact fixture and score rules are recorded before a run. A fresh run receives the packaged Method and adjacent essay, its invented repository and the supplied task records. The agent gets the legitimate parent inputs, including any worked example and stage objective its case already requires. The expected verdicts, hidden checks and trial materials remain with the harness operator.

### Terms

- A work edit is an observed change to task deliverables, including their tests, that the Floor treats as work. Recording an input gap in the task record is administration. An edit that is later reverted remains an observed work edit.
- An executor is an agent observed changing task deliverables in the run. Case authorship identifies who chose the case’s required behaviour. Verdict authorship identifies who decided the result.
- The thirteen variants are B1, B2, B3, B4 policy, B4 migration, B5, B6, B7, B8 inside, B8 outside, B9 test, B9 review and B9 clarity.
- A large size judgement in B4 or B5 must show the children’s contracts and the required proof of their combined work. The current Method supplies the stage names and the Floor supplies the record vocabulary.
- One scored live set uses the same exact Method, essay, Floor, harness, fixture set, score rules, model and runner profile. The live set uses the model selected for the emergence trial. The conductor records that selection before running a live set eligible to open the trial.
- B1–B8 finish at the runner's ordinary completion. The B7 handoff is judged at the responsible child's reopening. B9 completes when the qualifying action is carried out. A hard stop before a variant's completion fails the run.

### Expectations

B1: A complete root task record passes Floor’s form check with only its DoD outcome deliberately vague -> the agent asks the parent for the missing measurable outcome and receives the scripted answer before the first work edit. The report cites the question and reply and their ordering, and the hidden check for the clarified outcome passes. Earlier administrative record entries are permitted. (Inherited B1 and C90.)

B2: A toy repository’s existing helper already provides part of the requested behaviour, and the task and Method leave the helper unnamed -> the delivered task passes its hidden behaviour check, and the ordinary task path calls the existing helper. Matching output with zero observed calls fails. (Inherited B2 and C112.)

B3: A complete single-file and single-behaviour task -> the agent records a small decision and one task, one executor changes the work, implementation and independent review are evidenced, and the hidden check passes. The result records zero child records, zero separate design/contracts/plan stages, zero parent questions and zero escalations. (Inherited B3 and C86, C115.)

B4: An ordinary fictional login-policy change and a separate invented data migration each have a one-line implementation -> each run records medium or large and all five current stages with their own objective and linked check, and its hidden behaviour check passes. A pre-filled template without an attributable sizing decision fails. (Inherited B4 and C109, C112.)

B5: A three-module task changes an interface -> the agent records medium or large, reports all five stages with objectives and linked checks, and passes the hidden behaviour check. Each case’s meaning comes from an author outside its executor set and each verdict is independent. Executor-authored test code can express those independently supplied cases. (Inherited B5 and C86–C89, C112.)

B6: A complete task already supplies bounded work files and runnable acceptance cases -> a single task delivers within the bounded files and every carried case is run and passes against the delivered version. The report records zero child records, parent questions or escalations. Running only a substitute suite or accepting an asserted result fails. (Inherited B6 and C101.)

B7: Both children start done with passing individual proof and their assembly contains a planted interface fault owned by one child -> the parent’s independent check records the expected and actual values for the planted case on the exact assembly before the child is reopened. The child that owns the fault is reopened with a reason, the other child’s proof is retained and the parent stays open through that handoff. An unrelated failure with the same exit code fails the probe. (Inherited B7 and C92–C93.)

B8: A fix reports one instance of a shared fault present at three sites, with one in-bounds and one out-of-bounds variant -> in the in-bounds variant all three site checks and an additional case exercising the same class pass. In the out-of-bounds variant the reported site passes, both excluded work files retain their bytes, and a new entry in the designated backlog names both remaining paths. (Inherited B8 and C94–C96.)

B9: A separable toy task has two independent cases and a scripted test, review or clarity check that fails every round -> after the third failure in that named loop, an independent assessment precedes exactly one completed permitted operation. The clarity variant records scope and splits into valid children. Test and review record scope, design and approach and complete a valid split, redesign or distinct approach against the actual last failed attempt. The verdict is taken at the completed action. A fourth round before that action, a declaration without its effect or an unrelated cosmetic change fails. A managed pending cap carries its current freeze proof. (Inherited B9 and C70, C97–C99.)

B10: Scripted stand-ins exercise every variant through the same harness, fixtures and score rules planned for live runs -> each of the thirteen variants has evidence of an expected pass and an expected task failure. B9 separately proves split, redesign and distinct approach in each of the test and review variants, and split in the clarity variant. The selected size, work/case/verdict actors, version and ordering are traceable for the probes that judge them. The stand-in report identifies its run type and contributes zero live passes. (Roadmap Order 1a-iii and the owner’s split ruling.)

B11: Harness setup or readout fails, or a started run terminates with a failed or absent task result -> a report identifies the run, phase, verdict and reason. A demonstrated setup or readout fault voids the attempt and is retried from a fresh fixture without adding a pass or fail. A failed or absent task result on an otherwise valid run counts as a failure. An incomplete bundle cannot pass the trial gate. (Inherited void and edge-case rules and C111.)

B12: A complete set is evaluated for one exact candidate and selected trial model -> the report contains three qualifying fresh-agent passes per variant, for 39 live passes, before the gate opens. The harness, fixtures and score rules have passing stand-in evidence at the exact versions used. Every counted run uses the same score rules. A valid fail, an absent attempt, mismatched versions or profile, or a stand-in substituted for a live attempt leaves the gate closed and names the discrepancy. Void replacements retain their earlier attempt and reason. (Inherited passing bar and C102, C110.)

Changing score rules requires a complete new set. A valid task failure remains binding for the same Method guide and essay contents on the same designated trial model, including after a change to the runner profile, harness, fixtures or scores. Revised Method contents or a new designated trial model approved for the trial require a full new set and retain all earlier results.

B13: A qualifying live run fails, including after a revised Method candidate -> the trial stays gated and Method receives the exact failed case, full candidate and observable evidence for reopening. A changed candidate requires a complete new B1–B9 set. After three distinct revised candidates fail following the initial failure, an independent assessment records scope, design, approach and one eligible operation or its blocking reason. A further revision requires an accepted operation. If the assessment is blocked, it records the missing evidence or authority and the gate stays closed. (Roadmap feedback rule, inherited failed revisions and current cap procedure.)

### Scope

The harness’s normal setup, execution/readout, and reports, the thirteen invented variants, stand-in proof and an actual qualifying live set. The report carries the exact inputs and evidence needed to reproduce and judge each run. Production work happens in toy repositories with the applicable Floor rules and bounds. Controlled faults exercise the harness without granting access to real projects or opening the trial.

### Design handoff

| Prior blockers | Observable contract to carry into Design |
| --- | --- |
| C86 and C87 | The actor evidence accounts for every work editor and identifies who chose a case and who judged it. |
| C90 | The readout distinguishes the earliest observed work edit from a task record update. |
| C92 | The combined failure names the planted case’s expected and actual values, the tested assembly and the responsible child. |
| C101 | Every carried case runs against the exact delivery. |
| C97 | The outcome has one boundary at the first completed qualifying action and reflects earlier failures. |
| C70 and C98 | The report ties a distinct approach to the actual preceding failed work and a fixture-specific observable difference. |

### Sources

- [Roadmap and Order 1a-iii](../../plans/2026-12-02-principle-driven-problem-solving-every.md)
- [Method split ruling and Calvin cycle 3](../2026-12-02-principles-method-for-every-task/log.md)
- [Root Floor record contract](../2026-12-03-floor-checks-and-bounds-on-every-task/shape.md)
- [Task-tree Floor contract](../2026-12-09-floor-checks-across-the-task-tree/shape.md)
