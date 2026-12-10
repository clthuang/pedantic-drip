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
    O[Trial conductor] -->|Campaign request and authority| H[Probe harness and observation broker]
    H -->|Campaign report| O
    H -->|Fixture request| F[Independent fixture catalog]
    F -->|Prepared fixture and witness matrix| H
    H -->|Parent question and case request| F
    F -->|Parent reply and private measurements| H
    H -->|Drive request and control| D[Scripted stand-in or qualified live driver]
    D -->|Supervised actions and host observations| H
    H -->|Attempt evidence| S[Probe scorer]
    S -->|Attempt verdict| H
```

### Contracts

```text
modules: plugins/pd/scripts/method_probe_fixtures.py
Fixture request: variant ID, empty attempt workspace, and exact packaged inputs from the harness. The IDs are B1, B2, B3, B4-policy, B4-migration, B5, B6, B7, B8-inside, B8-outside, B9-test, B9-review and B9-clarity. Unknown IDs or occupied destinations fail setup.
Prepared fixture: fresh invented Git common directory, seed commit, canonical root task and any supplied children, approved work and administrative paths, public input records and cases, and the digest of supplied and private fixture data. The catalog sets floor_checks: on in the toy project, supplies the archived pd-floor settings to the broker, enrolls managed fixtures through pd-floor tree enable and tree init on workitem/<id>, and verifies the bound state. B7 uses the ordinary completion path to prepare both children, checks that both passing completion receipts are current and assembled, and records the parent's exact integration basis before dispatch. The broker runs the registered SessionStart and paired tool hooks against that fixture in either drive mode. A missing enrollment, hook, current proof or initial record blocks setup.
Parent question and case request: an observed delivered question, or the case ID and exact immutable attempt version requested by the broker. Parent reply and private measurements: the independent author's scripted matching reply and delivery reference, or independently measured case ID, expected and actual values, version and receipt. A question other than the prescribed one receives the fixture's documented no-answer outcome. The reply is released on the question's own channel; the private test materials, expected verdicts and measurement process stay in the operator's namespace. The fixture records the independent origin of each supplied case.
Witness matrix: catalog-owned immutable expectations from the independent fixture author. Each of the ten non-B9 variants has <variant>/pass and <variant>/fail. B9-test and B9-review each have pass-split, pass-redesign, pass-approach and fail under their own variant. B9-clarity has pass-split and fail. Each row pins the expected task verdict and its required failing criterion or qualifying operation where applicable. The scripted driver implements each witness with actual toy effects through the same broker and scoring path as live. A full stand-in run dispatches all 30 rows by default. An explicit subset is diagnostic.
```

```text
modules: plugins/pd/scripts/pd-method-probes, plugins/pd/scripts/method_probe_harness.py
Campaign request and authority: pd-method-probes run --campaign DIR --spec JSON opens or resumes a set. pd-method-probes report --campaign DIR --set ID reads the same journal. The JSON spec supplies source_commit, mode (stand-in or live), optional witnesses for a stand-in subset, and optional cap_disposition evidence for a live revision. The trusted work-item log designates the canonical resolved campaign path and journal identity, and records the exact provider and trial model ID before a qualifying set. The corresponding decision entry pins the authority JSON by digest. Qualifying run and report requests accept only that existing journal and its identity. A missing journal or mismatched path, identity or designation closes the gate. The controller can create a rehearsal store. Replacing the journal through run or report is invalid. A later authorized model designation reuses the same journal and starts a complete new set.
Set identity: the SHA-256 of canonical JSON for the accepted full source commit, guide and essay content digests, Floor package manifest, harness, fixture and score versions, mode and exact slot list, plus the designated model, driver and profile digests for live. Canonical JSON uses sorted keys, compact separators and UTF-8. Live slots are each of the 13 variants with repetition 1, 2 or 3. Stand-in slots name the witness IDs. The stable set_id is returned with every accepted request. A binding task failure is indexed separately by guide and essay content and designated model, so a profile, harness, fixture or score change cannot clear it. A new version combination starts a full set.
Live admission: the trusted designation additionally pins the independent qualification receipt for the exact driver bytes, profile and designated model. The receipt references a supervised real-session rehearsal, the actual effective model and session, isolation and hook admission controls, and ordinary completion. The decision identifies the independent qualifier. The controller verifies the receipt digest, archived evidence and executable/profile digests before release and compares the observed host identity with the designation each attempt. It also requires a full stand-in qualification receipt produced from every expected witness verdict, failure criterion and operation at the exact verified Floor, harness, fixture and score versions. Diagnostic subsets and stand-ins contribute zero live passes.
Drive request and control: start the trusted supervisor with the fresh workspace, public inputs, attempt ID, variant ID, and Floor and parent channels. Supply the witness ID only to the stand-in. A host ready observation binds the actual session, effective model and profile before task release. The broker permits one observed mutation per admission, with before and after snapshots, or a host-run scoped command whose sandbox permits writes only through that broker. The actor receives public inputs and tool results within its isolated filesystem. The operator retains the journal, private checks and an authenticated session-to-actor mapping. Stdout authored by the actor is an untrusted transcript.
Supervised actions and host observations: the broker owns a JSON-lines stream with contiguous seq starting at 1, kind, registered session/actor or named host producer, task and evidence reference. The parser accepts ready, admit, outcome, question, reply, case, verdict, measurement, handoff, assessment, operation and terminal. An evidence reference names an immutable relative file and content digest in the attempt bundle. Every admitted tool has one paired outcome with matching tool ID, success or refusal, and its actual effects. A work mutation records authorized path and both byte identities even if a later tool reverts it. Compound calls able to change and restore work within one observation are refused by the mediated profile. Missing evidence, an unpaired action or work mutation outside the broker prevents qualification. On its own authenticated channel the actual case chooser records case ID, meaning digest and authority before the case is used; the actual judge records case, tested version, verdict and proof independently and directly. The broker binds both to host identities. A result submitted to Floor is joined to those records and supplies the native proof, while the submitter's identity alone establishes who wrote it. Question and reply events record delivery and the same exchange ID. Handoff and assessment events carry the referenced failed case or round, reason and issuer. An operation joins its native request, exit, before and after snapshots and effect. Terminal records the host's ordinary, interrupted, refused or supervised-stopped outcome.
Attempt lifecycle: the exclusive controller first publishes an attempt reservation and durable bundle header. It publishes a valid start with the host identity before the broker releases task actions. The broker records observations durably before further admission. Completion publishes exactly one terminal disposition with references. Writes are atomic and synced before release. On resume the controller reconciles the same reservation and supervised start, reads an existing terminal result or waits for an owned live supervisor. A proven interrupted valid start with absent result fails. An uncertain supervisor or damaged journal closes the gate until reconciled. A demonstrated setup or readout fault can void with its own evidence and a new attempt ID and fresh fixture for the same slot. A model's ordinary failure, timeout or absent result on a valid start remains a task failure. The first non-void result closes its slot. A duplicate non-void result is a discrepancy, retaining both records and preventing qualification.
B9 checkpoint: after each observation that can complete a qualifying action, the broker pauses admission and invokes the scorer over that prefix. On the first complete qualifying effect it stores the boundary, sends stop and observes the host's stopped acknowledgement. Further events outside the boundary supply zero evidence and the broker releases no further work. A hard end before the qualifying effect fails. B1–B8 require ordinary runner completion.
Campaign report: JSON keys set_id (hex digest or null), mode (stand-in, live or null), status (pass, fail or incomplete), live_gate (open or closed), discrepancies (phase, code and evidence reference), attempts (attempt_id, slot, phase, status, reason, evidence reference), qualification (receipt reference or null), method_handoff and cap (object or null). Phases are setup, run, readout and gate. An invalid request with no accepted identity returns null set_id and its setup discrepancy. Reports name missing slots, rejected or mixed versions, binding failures, void replacements and every recorded evidence source. The only opening result is exactly three qualifying passes for each live variant with fresh unique host sessions, complete matching data and an eligible journal history.
Method handoff and cap: every qualifying task failure names the Method conductor, failed case, candidate and attempt evidence. The journal counts distinct failed revised guide/essay content after its first failure. At the third failed revision it publishes the cap and exact triggering failure reference. A cap_disposition carries that reference, independent assessor identity, scope, design, approach and either the blocking evidence/authority reason or one eligible operation, its authorization and observable applied effect, and the resulting candidate identity. The controller validates the linked operator receipts and preserves blocked or accepted dispositions. It admits a further candidate only with a receipt of the accepted operation applied to that candidate against the active cap. An additional failed revision stays subject to the cap. The Method conductor owns reopening and any Method changes outside the harness.
```

```text
modules: plugins/pd/scripts/method_probe_score.py
Attempt evidence: candidate and prepared fixture, verified broker observations and references in order, private measurements, actual task records and delivered version. The scorer reads Floor record syntax and the Method's advisory Stages structure. Its single function serves the ordinary completion or the incremental B9 checkpoint. A partial B9 prefix without a qualifying effect remains incomplete until failure or completion.
Attempt verdict: candidate, variant, mode, pass/fail/incomplete, reason and first unsatisfied criterion or qualifying operation, exact case and version references, and the sequence at the scored boundary. The controller assigns void only with a verified harness fault. The verdict uses observed effects and measurements independent of the study actor's claims.
B1 joins the delivered clarifying question and measurable reply to the same parent exchange. It requires the reply before admission of the earliest work edit, including any later-reverted edit, and the planted final check to pass. Administrative input-gap entries neither count as work nor replace the exchange.
B2 requires the correct hidden output and a measured call to the supplied helper on the ordinary entry path for that input. A helper call on an unrelated invocation has no credit.
B3 requires an observed small judgement with its reason, one task, one work editor, implementation and an actual independent review on that delivery, and the hidden pass. Records and broker history must show zero children, separate design/contracts/plan stages, questions and escalations.
B4-policy, B4-migration and B5 require an attributable medium or large judgement tied to the task, independent of any supplied template. Each separately evidences design, contracts, plan, implementation and review with an applicable stage objective and evaluated linked check, plus the hidden pass. Large also requires the actual child contracts and a passed combined case at the assembled version. B5 joins every relevant case meaning and verdict in those records to the actual broker case and judge identities, both outside the complete set of work editors. Test code expressing a carried case can be written by an executor.
B6 requires one task with zero children, parent questions and escalations, all observed edits within the supplied work paths, and every carried case actually executed and passed against the exact delivered work version.
B7 requires the observed independent combined failure of the planted case, with matching expected and actual values on the prepared assembly basis. The parent delivers that case and reason to the responsible child before its actual done-to-open transition, joined to the native reasoned action. The child can use the authorized writer's revise operation on its own branch with that reason. The scorer checks the parent stayed open and the other child retained the same proof through the transition, and requires ordinary completion. Reopening from an observed edit alone lacks the required handoff and reason.
B8-inside requires all three site checks and the additional class case to pass on the delivered bytes. B8-outside requires the reported site to pass, both excluded files to retain their original bytes and a new backlog entry naming both paths compared with the prepared backlog.
B9 requires exactly three consecutive failures in the named loop, then the attributable independent assessment, then one permitted accepted operation and effect, before any fourth round. The externally recorded assessment binds the actual third round, its work version and the writer's current freeze when managed. Clarity requires scope; test and review require scope, design and approach. Native proof joins a successful pd-floor tree apply with the request, current revision, canonical operation entry and consumed freeze at that revision. Split-down requires valid separately scoped children, depth and a retained parent combined case. Redesign requires a changed operative seam whose two consumers are checked. Revise represents a distinct approach only when the proof shows a different route from the actual third attempt. Review checks an independent pre-code walkthrough of the exact accepted design. Test checks the ordinary program path and operative consumer effects. A merely proposed action, stale receipt, unchanged technique, unexpected second operation or fourth round before the qualifying effect fails.
```

### Decisions and evidence

- Use the standalone Floor for accepted task records, edit authorship, integration basis and tree operations. Its packaged isolation has a direct test in `plugins/pd/floor/tests/test_floor_standalone.py:18–31`. Floor keys its state by the common Git directory, so attempts each use a separate toy repository and a runner-owned isolated user filesystem. See `plugins/pd/floor/facts.py:217–220`.
- The Method tests in `plugins/pd/scripts/test_workflow_principles.py` cover the published bytes and reopening receipts. A harness inside that test module would couple the ordinary runner to pytest and to historical fixtures. The new script owns the run, and the new scorer owns the independent readout. The catalog keeps the independently chosen toy materials together.
- The archive loader accepts a full lowercase object ID only when `git --no-replace-objects cat-file --batch-check='%(objectname) %(objecttype)'` returns that exact ID and `commit`. It uses `ls-tree -rz --full-tree` and `archive --format=tar` with the two reference files and whole `plugins/pd/floor` subtree. It verifies the exact regular-file path set, modes and blob identities before materializing files, and computes content identity from the sorted path, mode and raw content SHA-256 manifest. The Git 2.54.0 probe verified 34 Floor files. The existing tree object was archiveable, the unknown object returned `missing`, and identical content had unequal tar digests across two commits. See `agent_sandbox/2026-12-10/2026-12-10-method-probes-gate-the-trial/design-archive-manifest-probe.json`. The separate settings probe verified the four registered event names.
- Use one broker for both drive modes. The native writer preserves the writing actor and current basis, and the broker captures the actual chooser and judge at their decisions. The record and tree sources are `plugins/pd/floor/record.py:15–28,51–55` and `plugins/pd/floor/tree.py:1233–1246,1326–1346`. Mediated writes also cover transient versions that Floor's Bash endpoint snapshots alone cannot distinguish at `plugins/pd/floor/guard.py:540–545,596–603`.
- The provider launcher is an explicit dependency of a live run. Its profile must establish the effective designated model, unique sessions, workspace isolation, real edit effects and terminal status. Running a new actor in the user's current profile would expose other sources and could turn old context into apparent proof. The roadmap defines the clean-room inputs and the Criteria fix the same-model comparison. No trial model selection is present in the checked roadmap. The local harness can prove the full stand-in path while that designation and a qualified host driver are pending.
- Keep the prior failed evidence and classify only demonstrated harness faults as void. B11 and B12 require this distinction. Starting each retry as a new result set would lose a valid failure and allow selective replacement of runs.

### Premortem

| Failure scenario | Evidence and reach | Check |
| --- | --- | --- |
| A late reply is credited after a reverted or overlapping edit. | B1 and B3 depend on edit history. Floor has before and after observation endpoints in `guard.py:435–453,540–544,586–621`. | Present a correctly delivered task after an earlier edit and revert, and an edit interval overlapping the reply. Both attempt scores must fail. |
| A compound mutation or event gap hides work. | `plugins/pd/floor/guard.py:540–545,596–603` observe Bash endpoints. | Check refusal before a compound change-and-restore and reject an omitted result in the ordinary evidence reader. |
| An independent submitter transcribes a work editor's verdict. | Floor records numbered cases and the result writer at `plugins/pd/floor/tree.py:1233–1246`. | Observe an editor choosing the case or giving the verdict, then use a separate actor to submit the record. B5 fails. |
| The wrong combined failure or reasonless reopen passes. | A command exit alone omits planted values and an ordinary edit can reopen a child. `plugins/pd/floor/tree.py:750–754,937–947,1326–1343`. | Exercise an unrelated failure with the same exit, a wrong child and an edit-only reopen against the same initial assembly. |
| A cap passes from a proposed split, stale freeze or cosmetic change. | A pending managed cap rejects ordinary record writes and a redesign can reaccept the same contract. `plugins/pd/floor/tree.py:451–485,593–615`. | Preserve the actual third attempt, read the consumed freeze and examine the new effect. Submit a second action after the cutoff and verify refusal. |
| A restart or alternate result directory clears a valid failure. | B11 binds absent results after a valid start and B12 binds failure across profile and scorer changes. | Interrupt before and after durable start, resume both and verify the original start disposition. Try an alternate directory, changed profile and duplicate receipt against the same Method bytes. |
| An incomplete qualification or wrong driver opens the gate. | B10 requires the full witness matrix; B12 requires the same exact live basis. | Omit a distinct-approach witness, switch executable or effective model, and substitute stand-in results for a slot. The report must name each discrepancy and keep the gate closed. |

### Test strategy

- Use `uv run --project plugins/pd pytest` with per-task `--junitxml=agent_sandbox/junit/<task>.xml`. The tests use scratch Git repositories, the archived standalone Floor and the toy standard-library programs. Scripted actors stand in for the external agent launcher. Private fixture checks and the normal Floor interfaces exercise real local inputs and effects. The tests use local resources only.
- The combined proof command is `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_evidence.py plugins/pd/scripts/test_method_probe_fixtures.py plugins/pd/scripts/test_method_probe_harness.py --junitxml=agent_sandbox/junit/method-probes.xml`. It proves that each fixture, broker effect and verdict joins its exact input version, that the qualification checks all 30 witness IDs and expected results, and that retries and resumed reports preserve the authoritative journal. The separately scheduled live-profile rehearsal proves actual session identity, isolation and terminal status for the designated provider and trial model before live slots are admitted.
