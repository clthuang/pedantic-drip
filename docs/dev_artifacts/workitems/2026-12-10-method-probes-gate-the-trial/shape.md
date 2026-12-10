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

## Design

### Architecture

```mermaid
flowchart LR
    O[Operator] -->|Campaign request| H[Probe harness]
    H -->|Variant request| F[Fixture catalog]
    F -->|Fixture specification| H
    H -->|Drive request| D[Stand-in or isolated live driver]
    D -->|Action observations| H
    H -->|Attempt evidence| S[Probe scorer]
    S -->|Attempt verdict| H
    H -->|Campaign report| O
```

### Contracts

```text
modules: plugins/pd/scripts/method_probe_fixtures.py
Variant request: one of the 13 signed variant IDs, an empty work directory and the exact packaged guide, essay and Floor identified by the campaign. The catalog builds an invented Git repository with its own common directory, seed commit, supplied records and runnable public cases. It returns a Fixture specification containing the initial work files, authorized work paths, administrative paths and independent private checks.
Fixture specification: identifies variant, digest of all supplied and private fixture data, IDs and expected outputs of independent cases, and the authority for supplied cases. Private inputs, score rules and expected verdicts stay in the operator's evidence directory. The fixture author has a different identity from a Method author.
The catalog also drives scripted stand-ins using a Drive request and the same observation paths as a live driver. Each variant has a valid witness and a task failure. The test and review variants of B9 each supply split, redesign and new-approach witnesses. The clarity variant supplies a split witness. Unknown variants and occupied fixture destinations refuse before work starts.
```

```text
modules: plugins/pd/scripts/pd-method-probes, plugins/pd/scripts/method_probe_harness.py
Campaign request: `pd-method-probes run --campaign DIR --spec JSON` opens or resumes the set described by the input specification. `pd-method-probes report --campaign DIR --set ID` reads its verdict. Both print a JSON campaign report. One evidence directory is designated for the work item. Sets within it bind the full Method source commit, archive digests of the guide/essay and Floor, harness, fixtures and score rules, mode and the selected model and profile when live. Rehearsal sets can select variants. Live qualification needs the full 13 and three independently started attempts per variant.
The input specification supplies the full commit, requested mode and variants, with an explicit selected model, trusted executable and verified profile for a live set. A slot is the set, variant and repetition number. The first non-void receipt closes it. A resumed run returns the recorded result for completed slots, and an unexpected second terminal receipt for a slot makes the set ineligible.
Drive request: the trusted executable selected by the operator receives a JSON request on stdin with a fresh toy repository, supplied task inputs, variant ID and attempt ID, and the Floor registration and script-only parent channel. A live driver records the effective model, profile and unique session IDs from its host and supervises an isolated file namespace. Its observation stream is produced by the supervisor from tool effects and native receipts. Actor output has a separate channel and supplies no authority, run kind or score.
Action observations: JSON-lines envelopes from the supervisor with a positive integer sequence index, actor or host authority, task, kind and evidence reference. Work observations carry admission and completion sequence, affected paths and before/after content identity. Question observations name the exchange and its delivered question and reply. Check observations identify case, originator or judge, checked version, expected and actual values, verdict and same-check round. Handoff, assessment and action observations carry the corresponding canonical Floor state or receipt, the actual preceding failed attempt's versions and the operation's observable effect. A terminal observation carries the host session and completion status. Reverted edits remain visible and a reply overlapping admitted work cannot supply the required ordering. The harness validates and joins this schema before passing evidence to the scorer.
Exposed parent channel: a fixture's known question routes to its single defined reply and records the question and reply at delivery. Unknown questions stay recorded and receive the fixture's defined no-answer outcome. The actor does not get a preview of the reply or a hidden checker.
The controller packages actual observation references as Attempt evidence. It writes one outcome per attempt into a persistent campaign history, along with failed or void attempts, using an exclusive run lock and atomic publication. A timeout or task exit without an outcome after a valid start is a failed attempt. A proven setup or readout fault is void and can be retried with a fresh repository and new attempt ID in the same slot. If a process ends partway, report the incomplete set and preserve any published attempts before resuming. A qualifying B9 completion stops the driver and fixes its evidence boundary at the accepted operation and observable effect.
Campaign report: lists attempts and their result references, counts each eligible slot once and summarizes pass, fail or incomplete. An incomplete set, malformed evidence, a driver/profile mismatch, a prior valid failure for identical Method contents on the same designated model, or any unmet qualification leaves the live gate closed. Every set in the canonical directory shares the failure history. The report preserves old evidence and produces a Method handoff for the Method conductor, or the scope/design/approach assessment request after the third failed revised Method, with the failing evidence identities.
The first failed Method is the baseline failure for the campaign. Each later distinct failed Method content counts once. At the third failed revision the report records the cap, its latest failure evidence and the need for the accepted operation before another revision proceeds.
```

```text
modules: plugins/pd/scripts/method_probe_score.py
Attempt evidence: the fixture specification and candidate basis, the completed ordered observations, runner outcome, independently measured private case results, canonical task records and delivered work-file identities. The scorer reads records with Floor's parser and the published advisory Stages structure. It treats incomplete or malformed evidence as non-passing and reports the first failed observation with its references. Its verdict is derived from the observed inputs, not a status supplied by the driver.
Attempt verdict: candidate and variant, mode and operation boundary, pass/fail/void, reason, exact version and case evidence references and the first failing criterion. The controller uses the same scorer and version checks for stand-ins and live attempts. Stand-in receipts never count toward the live set.
B1 orders the delivered answer before admission of the earliest completed work edit, and checks the planted behaviour. B2 checks the value and the actual call to the supplied helper. B3 counts work editors from the full attempt history and checks the recorded size and selected stages. B4/B5 join each performed stage with its actual objective and linked check. B5 compares every case meaning and verdict author with all observed work editors. B6 requires the carried case IDs to pass on the delivered work identity and compares changed paths, including temporary work edits, to bounds.
B7 joins the failing planted output and expected value to the exact integration basis, verifies independent proof and scores the tree captured at the responsible child's reopening. The parent remained open and the other child's proof was retained through that handoff. Ordinary completion closes the attempt.
B8 checks all sites plus the extra class case when in scope. The bounded case checks the reported site, unchanged excluded bytes and a genuinely new backlog entry listing both excluded paths.
B9 observes the third failure, independent assessment, correct Floor freeze receipt where required and next accepted operation in order. It joins the action with the actual completed post-state. The assessment receipt is outside the frozen record. For a new approach the proof compares the fixture-specific observed technique with the actual third attempt's saved evidence, with a pre-code walkthrough for review and the ordinary program path for test. A proposal, unchanged observed technique or fourth round before completion cannot pass.
```

### Decisions and evidence

- Use the standalone Floor for accepted task records, edit authorship, integration basis and tree operations. Its packaged isolation has a direct test in `plugins/pd/floor/tests/test_floor_standalone.py:18–31`. Floor keys its state by the common Git directory, so attempts each use a separate toy repository and a runner-owned isolated user filesystem. See `plugins/pd/floor/facts.py:217–220`.
- The Method tests in `plugins/pd/scripts/test_workflow_principles.py` cover the published bytes and reopening receipts. A harness inside that test module would couple the ordinary runner to pytest and to historical fixtures. The new script owns the run, and the new scorer owns the independent readout. The catalog keeps the independently chosen toy materials together.
- Read archived input bytes by full commit and known package path. Reject symbolic or abbreviated input versions before asking Git for a commit or archive. The Git interaction produces raw bytes and exact commit identities. A same-named tag or branch remains irrelevant to the full-object lookup. Git 2.54.0 verified the full merged commit and archived the two Method files and standalone Floor entry point. An unknown full object returned exit 128. `pd-floor settings` returned SessionStart, PreToolUse, PostToolUse and PostToolUseFailure. Receipt: `agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/design-source-probe.json`.
- Use one driver interface and a host-owned observation path for both kinds of runs. Parsing model prose would leave the case chooser and verdict giver unbound. The Floor format preserves check IDs and verdict notes, and the tree preserves the writing actor. The host observation of the actual case decision and verdict supplies the rest. See `plugins/pd/floor/record.py:15–28,51–55` and `plugins/pd/floor/tree.py:1233–1246,1326–1346`.
- The provider launcher is an explicit dependency of a live run. Its profile must establish the effective designated model, unique sessions, workspace isolation, real edit effects and terminal status. Running a new actor in the user's current profile would expose other sources and could turn old context into apparent proof. The roadmap defines the clean-room inputs and the Criteria fix the same-model comparison. No trial model selection is present in the checked roadmap. The local harness can prove the full stand-in path while that designation and a qualified host driver are pending.
- Keep the prior failed evidence and classify only demonstrated harness faults as void. B11 and B12 require this distinction. Starting each retry as a new result set would lose a valid failure and allow selective replacement of runs.

### Premortem

| Failure scenario | Evidence and reach | Check |
| --- | --- | --- |
| A late reply is credited after a reverted or overlapping edit. | B1 and B3 depend on edit history. Floor has before and after observation endpoints in `guard.py:435–453,540–544,586–621`. | Present a correctly delivered task after an earlier edit and revert, and an edit interval overlapping the reply. Both attempt scores must fail. |
| A writer is credited as a case chooser or verdict giver. | Each finding changes B5. Floor's record declares numbered cases and stores writer effects. | Attribute case meaning and verdict judgment through the driver and exercise a verdict given by an observed work editor. |
| An unrelated combined failure is accepted or the wrong child is reopened. | The Floor basis joins exact child and parent versions but a command exit does not name the planted values. `plugins/pd/floor/tree.py:750–754,937–947,1169–1191`. | Use the wrong failing case with the same exit status and an otherwise correct reopen. Then exercise the right failure and wrong child separately. |
| A cap passes from a proposed split, stale freeze, or cosmetic change. | A pending managed cap rejects ordinary record writes and consumes the freeze only on an accepted action. `plugins/pd/floor/tree.py:463–485,593–615,1068–1104`. | Preserve the actual third attempt for comparison, check the ordinary action receipt and grade the actual post-state. |
| Evidence from changed score rules or a stand-in earns a trial pass. | B10 and B12 explicitly separate identity, eligibility and count. | Feed a stand-in, a mixed-rule set, duplicate slot and valid earlier failure followed by a changed profile to the normal report path. |

### Test strategy

- Use `uv run --project plugins/pd pytest` with per-task `--junitxml=agent_sandbox/junit/<task>.xml`. Fixtures are invented Git repositories under the test scratch directory and independent checks in the catalog. Python tests run the normal CLI, fixture and score paths. They can use local Git, the standalone Floor and the fixture's standard-library work scripts.
- Scripted drivers simulate ordinary independent actors and apply real positive and negative fixture effects. They stand in for the external agent launcher. Tests have no model or remote dependencies. A live profile rehearsal, conducted once the trial model and driver are designated, separately proves actual session identity and isolation before admitting live evidence.
- The combined proof command is `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_evidence.py plugins/pd/scripts/test_method_probe_fixtures.py plugins/pd/scripts/test_method_probe_harness.py --junitxml=agent_sandbox/junit/method-probes.xml`. It checks the CLI, the prepared input digests, the observed work and the scorer's verdict on the same attempt version. It checks history through retry, repeated invocation and changes to unqualified inputs.
