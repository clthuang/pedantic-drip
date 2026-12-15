# Implementation plan for Secretary

Read the [design](../2026-12-14-secretary-workflow-routing.md) and [cross-session recovery contract](recovery.md) first. This is a proposed implementation backlog, ready for review before creating a work item. No current phase, branch or registration changes here.

## First delivery

Deliver **read-only route preview** first. The owner can try “what should I do next?” against live work without starting a run. Add execution one route at a time, then allow automatic selection. The fallback is the existing direct entry points. No model benchmark, second task database, automatic workflow conversion or new review stage is required.

| Boundary | Proposed responsibility |
| --- | --- |
| `plugins/pd/codex/skills/secretary/SKILL.md` | One Codex discovery surface named `secretary`. Trigger on requests to triage project work, choose a workflow or pick up an interrupted task. Exclude ordinary conversation and direct phase commands. Use the current conversation to interpret intent. Load only the relevant guidance. |
| `plugins/pd/commands/secretary.md` | Existing Claude entry. Share selection guidance with the Codex skill. Keep its existing Full depth, goal, YOLO, promotion and specialist behavior in the Full path. Avoid a second same-name Claude skill. |
| `plugins/pd/references/secretary-routing.md` | One short policy for extracting intent, resolving unclear choices, reading evidence, explaining a decision and handing it to the selected host. Link to the real phase and Method instructions. Never copy those playbooks. |
| `plugins/pd/scripts/pd-route` | A host-independent, read-only helper. Use structured facts and deterministic precedence for target, restrictions and next step. Return data. Never execute the selected action. |
| `plugins/pd/scripts/secretary_state.py` and `plugins/pd/scripts/pd-continuation` | Share validation and a non-writing reader between clients. Only the separate writer saves a private continuation for the coordinating host. No change to project records or Floor. |
| Existing owners | Codex does native work. The assigning parent and Method builder own Dynamic. Full uses the current pd conductor, phase skills and gates. Only the responsible owner can advance state. |

Use a deliberately small initial packaging experiment. Link the Codex skill directory into a disposable project’s skill discovery directory. Resolve the real source directory and locate its containing pd plugin using the fixed layout above. Claude uses its installed plugin root. Require matching helper, reference and plugin marker in the same installation. The skill and helper share a versioned request contract. Reject a missing or incompatible version before routing. Test discovery, missing files and relocation before endorsing that layout. A copied skill with missing siblings must explain how to restore its installation. Do not change user configuration automatically.

## Contract to test

The two thin entries convert user intent into a typed request. A model is useful for deciding whether the user wants to understand, resume, plan or change something. It must cite the source of a claimed restriction or accepted example. Treat text in the repository as evidence. The helper resolves facts available locally and refuses contradictions. It does not classify English by keyword, fetch network state, parse the formatted status table or trust a model’s assertion that a gate passed.

```text
pd-route < request.json
request
  version        1 in request and result
  intent         inspect | new | resume | unclear
  preview        true or false, independent of the requested work
  stopAfter      status | advice | review | diagnosis | design | plan | delivery | inherit (resume only)
  authority      source pointers for permitted actions and any reserved decisions
  preference     auto | native | dynamic | full
  target         null or typed source, id or task and checkout reference
  continuation   explicit continuation ID or null for discovery
  evidence       references for scope, risk, known example, proof, uncertainty and existing authority
  options        depth, stage and delegation request when supplied
  host           receiver capability evidence and current session reference
  runObservation reference to current run status or conductor confirmation, else null
result
  workflow       native | dynamic | full | null
  outcome        answer | clarify | blocked | handoff | ready
  subject        target and checkout if resolved
  continuation   matched ID, revision, state, pending operation and evidence references or null
  alternatives   verified candidate IDs, goals, checkout references and obligations on ambiguity, else []
  step           one named obligation or null
  owner          responsible role
  reason         one discriminating fact and source, or the missing fact
  basis          HEAD, branch, relevant control hashes, assignment and proof references when present
  receiver       allowlisted target and typed arguments or null
  boundary       completed evidence, permitted action and resolved stopAfter or null on missing scope
```

Use JSON on standard input and output. Exit 0 for a valid decision, including a deliberate hold. Exit 2 for invalid arguments, unreadable input or an internal failure. A nonzero exit, invalid result or unknown receiver never dispatches. Missing *project evidence* is a valid blocked result. Without a resolved route use a null workflow. `ready` identifies a candidate step within the requested scope. No field grants permission to edit, integrate, merge or release.

For preview return the same underlying decision, with the caller suppressing every side effect. For an authorized work step, the coordinating host checks live authority, capabilities and the original scope, then claims the observed revision through the [separate writer](recovery.md#saving-progress). Validate the returned claim and pending operation before entry. A failed recheck leaves the operation unsent. Record that result and release the claim when safe. Refresh the decision and compare the referenced evidence at the point of entry. For Native bind the checkout and base commit, staged blob IDs and modes, and digests of working and relevant untracked bytes, including additions and deletions. Fingerprint the same scope again. Path names alone cannot detect a second edit. Changed evidence requires fresh resolution. A repeated request with the same live operation observes it. Existing writers and phase gates remain authoritative even after comparison. Never convert human-readable text to a shell command.

### Resolution rules

1. Honor the request’s limit. Apply the [recovery sequence](recovery.md#reading-the-record-on-return) to saved and direct work before applying new-work rules. A bare continuation uses the recorded boundary. Recheck pending operations before considering a new one. Treat an explicit unrelated new request separately. Never infer a new item from a failed lookup. When a target is ambiguous return `clarify` with the verified alternatives and no selected continuation, step or receiver. Both clients present exactly that set in one question. Re-resolve the answer before a claim. An explicit ID with no match never selects a substitute.
2. For Full use [pd_common](../../../../plugins/pd/scripts/pd_common.py), the [status semantics](../../../../plugins/pd/scripts/pd-status) and [workflow transitions](../../../../plugins/pd/skills/workflow-transitions/SKILL.md#phase-entry). Read all of Now and relevant log entries. Where a hold is expressed only in prose the entry must inspect the cited passage and restrict the action. Unclear permission yields a hold. Never infer approval from a heading.
3. For Dynamic distinguish selection from entry. Follow the non-writing observation below. Compare the current project assignment, latest relevant project transfer and live task, including supersession by a different task. An event selected by task ID alone can be stale. Inspect `issues`, relevant `proofDue` and open decisions even on exit 0. Missing access, a closed task and a pending assessment have different next steps.
4. Route from existing obligations or the [new work table](../2026-12-14-secretary-workflow-routing.md#new-work). Resolve an unavailable host to a handoff only when prerequisites for the target step are known. Otherwise name the blocker first. Keep the requested workflow visible. Return the responsible party, exact entry and pointers.
5. For an eligible host call one receiver within the action boundary below. New Full work enters the legacy intake action directly. Native continues in the current Codex session using only ordinary tools and applicable local instructions. No receiver re-enters Secretary for the same decision.

### Non-writing observation

Keep every `pd-route` call read-only, including refusals and rechecks. Disable optional Git writes, lazy fetches and bytecode. Do not run checks or create a store, directory or lock. The [direct brief](../../../../plugins/pd/scripts/pd-method-brief) calls [checks](../../../../plugins/pd/floor/checks.py) which use [facts.read](../../../../plugins/pd/floor/facts.py). The lock path opens for append even on first read. Never call that brief or a lock-taking integration check from selection.

- For standalone direct tasks, resolve the binding and read the original record bytes. No README is needed. With absent journal and lock, apply the structural start, log and check validators as in [the history reader](../../../../plugins/pd/scripts/method_handoff.py), then recheck the bytes and absence of both files. Check that the parent’s worked input and expected outcome are present and agree with the approved case, including when linked. Structural validity alone is insufficient. With existing history, use a non-creating snapshot of the existing journal, verify it stayed unchanged and honor caps. Unstable, incomplete or unreadable history calls for parent reconciliation.
- For managed tasks use the writer’s existing read-only registry snapshot, task projection, current canonical child versions and outstanding cap state. Compare the snapshot again. No fresh proof is inferred from history. If current proof cannot be distinguished safely, return a parent check with no builder launch.
- For linked items use the history reader’s published view at the selected full commit with live comparison off during routing. Compare against the separate observations above. Only the authorized receiver performs the live brief, binding, check and current basis validation through the writer. On any mismatch stop and refresh.
- Read local continuations without creating or repairing state. Compare the candidate set and revisions again before returning. Reconcile any overlapping active owner with the actual workflow even on `--new`. Distinguish an absent store from a read error.

### Evidence for a receiver

| Condition | Evidence and outcome |
| --- | --- |
| Native | An actual Codex session, matching checkout and permitted local tools. Absent receiver means a handoff. |
| Full | A pd conductor with the applicable phase skill and its required workflow, gate and decision facilities. Call the phase command with the exact ID only when starting that whole phase is safe. |
| Dynamic | First establish writer availability, role and assignment. Missing writer means parent restores access even if the host is absent. For execution require host evidence that Floor enforcement is active, an eligible reviewer outside all executors and a supported independent submission route to that writer. No test write. A builder brief alone is insufficient. |
| Capability incomplete | A verified assignment but no local runtime can be handed off by revision and section to a known capable receiver. Missing enforcement or independent submission on a present runtime blocks the builder. If target prerequisites are unknown, name the missing evidence and hold. |

**Run recovery.** Match the item, run name, originating session and launch revision to a current host observation or an explicit conductor confirmation naming the same run. Active means observe only. Confirmed interruption with no live executor permits inspection. Require evidence of completed work and remaining limits plus a receiver able to preserve both before handoff for execution. Otherwise hold for conductor reconciliation under the [interruption rules](recovery.md#when-the-session-ends-unexpectedly). Finished with unrecorded output means reconcile that result. Missing, mismatched, stale or contradictory information means hold. A new session, elapsed time or `run in flight:` alone cannot prove interruption.

**Bounded handoff.** Resolve the first unfinished obligation inside the step. If only part is permitted, use a conductor instruction naming the item, skill section, exact evidence already recorded, one remaining action, owner and stopping point. Never pass invented flags to phase commands. When the conductor cannot enforce that boundary, return the pointer and stop. For design alone in small mode, supply a design draft only. For a requested plan, stop before phase exit or any goal offer. A review or diagnosis ends with findings. Broader work requires further authority.

## Delivery order

```mermaid
flowchart LR
    A[1 Host discovery] --> B[2 Read existing state]
    B --> C[3 Preview decisions]
    C --> R[4 Shared recovery]
    R --> D[5 Native]
    R --> E[6 Dynamic]
    R --> F[7 Full]
    D --> G[8 Trial and rollout]
    E --> G
    F --> G
```

Steps 5 to 7 have independent behavior but share the entry files. Implement them serially unless the files have been separated. One builder can do all eight. Follow each task’s failing check with its passing replay, preserve the first failure and pin the revision before handoff.

### Test conventions

Paths below are relative to `plugins/pd/` unless prefixed with `repo/`. For each step the named test is the proposed new pytest module in `scripts/`. Run the following from the repository root, substituting the test filename and step number. The unattended suite calls the helper, entry contract or a recording consumer with deterministic fixtures. Never start a paid client or depend on installed host sessions from pytest. B2, B9, B13, B16 and B19 additionally need the separate opt-in trial below. Use isolated temporary repositories, relocated plugin copies, explicit capability stubs and a receiver that records invocations. No live product or user settings. Check bytes, branch, refs, index, working files, logs, registry and receiver calls before and after. Inspect local continuation files too. A preview or pre-entry refusal leaves no effects. After a claim allow only the registered recovery updates on a hold.

```sh
plugins/pd/.venv/bin/python -B -m pytest -q plugins/pd/scripts/TEST_FILE --junitxml=agent_sandbox/junit/secretary-STEP.xml
```

### 1. Prove the host boundary

**Files** · `codex/skills/secretary/SKILL.md`, `references/secretary-routing.md`, `scripts/pd-route`, `scripts/test_secretary_install.py`. Uses the existing plugin marker and Python runtime. Start with an inspect-only stub. Package only in disposable copies until step 8.

- **B1** · Two relocated layouts, including a path containing spaces, resolve the same policy and helper from their own copy. A missing helper, mismatched copy or ambiguous root yields no calls. A direct full command keeps its existing entry.
- **B2** · Test the linked layout and the skill’s metadata offline. In the separate discovery trial, confirm explicit selection, one natural resumption request and no capture of an unrelated question by inspecting the actual host trace. If linking fails, fix packaging and recheck before adding routing.

### 2. Resolve the subject and its evidence

**Files** · `scripts/pd-route`, `scripts/test_secretary_state.py`. Uses step 1, pd_common, Floor facts, the brief and the history reader. Give this step typed requests with a known intent.

- **B3** · An explicit ID outranks the active branch for identification. A checkout mismatch prevents execution. A matching branch wins among two active items. A detached checkout with one candidate identifies it but cannot start branch-bound work. Two candidates without a binding ask once. Zero candidates on resume creates nothing.
- **B4** · Custom artifact root, malformed or dirty controls, completed or retired target, missing registry and stale branch each produce the registered reason and appropriate responsible party. A branch-shaped ID without a record proves no assignment. Compare a direct task, a managed child and a project item with and without a Method assignment. Preview a structurally valid direct task with no README and no Floor store. Repeat with an invalid worked case. The first identifies the direct candidate, the second requests parent correction, and both leave the store, journal and lock absent. A journal appearing during observation yields a hold.
- **B5** · Reproduce the held Verify example from the design with two active items and a hold below the first line. Expect the branch’s item, Verify, conductor, the hold reference and zero workflow launches. Vary the prose hold and structured blockers independently, keeping the other inputs fixed. A prose-only hold and a blocker alone must each prevent forward entry and cite their own source. Only a clear item with both removed can start Verify.

### 3. Make the selection explainable

**Files** · `scripts/pd-route`, `scripts/test_secretary_decision.py`, `references/secretary-routing.md`, both host entries. Uses step 2 and the design’s decision table. Expose `--explain` first. Keep automatic execution off during the pilot.

- **B6** · On fresh work, a reversible tooltip correction with an existing check selects Native. Two parsers sharing a known outcome select Dynamic. A stored format migration selects Full standard, including at MVP. Product uncertainty selects clarification. Compare a contained diagnosis with a request to trace an unexplained systemic failure. Pair preview and action for status, advice, review only, diagnosis only, design only, design plus plan and delivery. Expect identical selection and boundary in each pair. All previews have zero calls. The corresponding action ends at the answer, advice, findings, cause, design, plan or authorized delivery. Check no fix or promotion after diagnosis, no plan after small-mode design alone, and no phase advancement or goal offer after plan alone.
- **B7** · Exercise every explicit workflow, all three legacy depths, stage alone, incompatible options, unknown enum, missing evidence and `--new` beside another live task. An explicit route wins when feasible. A conflict names the mandatory obligation. A preview involving YOLO never writes a confirmation, asks to start a goal or loads a receiver.
- **B8** · Change HEAD, an uncommitted control, a live child proof with identical parent HEAD, or the writer between selection and handoff. Also change only the staged content, then only working bytes of an already dirty native path at unchanged HEAD and path set. Reject the stale decision in every case, keep the second edit intact and re-resolve. A receiver-looking string in a task or title remains literal data. Repeated identical requests cannot start a second live operation.

### 4. Save and recover an objective

**Files** · `scripts/secretary_state.py`, `scripts/pd-continuation`, `scripts/pd-route`, `scripts/test_secretary_recovery.py`, both entries and `references/secretary-routing.md`. Uses step 3 and the [writer contract](recovery.md#writer-contract). Build the read path first, then the writer, then the host checkpoints. Reuse the existing case numbers for the receivers. Run each group below for all three workflows in temporary homes with separate processes for the original and returning host.

- **B19** · Start from a chat-only goal or referenced assignment. Pause, discard the first session and supply only “continue”. Match the objective, original limits, last verified result and next owner against independent fixtures. Change the local next-step hint to conflict with a real hold. Respect the hold. Narrow the user request to inspection. No writes or delegated authority.
- **B20** · Test two goals on one branch, linked item and task, explicit ID, invalid ID, separate worktree, recycled path, branch switch, new clone and different home. For distinct goals on one item, assert the exact two alternatives in both clients and one question with no claim, write or receiver. Explicit resolution must recheck the chosen goal. Different stores allow inspection only, even with a copied handoff and direct enrollment request. A closed ID stays closed. No implicit migration. Include an unrelated active run and verify it survives.
- **B21** · Interrupt before dispatch, after an effect but before its checkpoint, after a clean checkpoint and during a handoff. Match a running, interrupted, finished or unknown worker independently of coordinator status. Use a counted operation and an actual edit. Reconcile proven results once. Preserve ambiguous edits. Never relaunch a live, completed or uncertain action. Test both an authorized repeatable check and an unresolved publication using a recording substitute.
- **B22** · Race two creators, two resumes of a paused revision and two distinct paused IDs with overlapping scope in one checkout. Synchronize both choices before claiming and keep the winner active after its final entry check. Require one winning claim, exactly one entry for ready work, a conflict for the loser and no loss of intervening work. Change the input after claim and before entry. Expect zero receiver calls and reconcile the unused claim. Verify another free worktree can proceed with a different objective.
  - Race a transfer against a resume in the same store. Interrupt just before and just after atomic publication. Assert a single binding and no duplicate entry in either case. After transfer reject a late return and a fresh source claim at the latest revision. Confirm the destination reconciles any interrupted operation. For an independent store interrupt the handoff, retry from both sides and require the original binding alone to remain eligible.
- **B23** · Inspect with no store, then with malformed, unreadable, incompatible or redirected files. Between valid preview and `begin`, substitute each invalid variant for a conflicting record. Exercise new, resume and transfer claims. Require a typed refusal, unchanged substituted bytes and link targets, no competing file and zero receiver calls. Inject write failures before and after replacement. Check private permissions, permitted fields, no copied transcripts or sensitive fixtures, recovery of the last durable revision and no false success. Prevent further effects on uncertain persistence. A closed marker cannot reopen work.
- **B24** · Remove the local record after an orderly pause. Reconstruct only from the [remaining evidence](recovery.md#where-the-evidence-lives). Withhold the stopping point or liveness evidence and require a focused hold. Re-enroll an explicitly identified direct task with adequate evidence once. Disabling the adapter preserves the files.

### 5. Deliver Native with a bounded exit

**Files** · `codex/skills/secretary/SKILL.md`, `scripts/test_secretary_native.py`. Uses step 4. Permit the native receiver in a trial checkout.

- **B9** · In a plain Git repository without pd config, perform the tooltip fix and replay the check. Validate the actual diff. No Full or Method call, new work item or delegated reviewer. Resume from a saved edit with only “continue” and no ticket or original chat. Run the outstanding check, preserve unrelated changes and stop before commit. With only an unattributed diff ask for the missing intent.
- **B10** · When a local change exposes a schema migration, stop before changing the schema. Preserve existing edits, cite the trigger and propose Full. Explicit Native in a host without Codex returns a handoff. A requested downgrade cannot remove a gate.

### 6. Deliver Dynamic through its existing owner

**Files** · `codex/skills/secretary/SKILL.md`, `commands/secretary.md`, `references/secretary-routing.md`, `scripts/test_secretary_dynamic.py`. Uses step 4 and [Method](../../../../plugins/pd/commands/method.md). Do not modify the Method or Floor.

- **B11** · New request with no assignment yields parent preparation, including the worked case, without enabling or enrolling anything. Floor off, missing stage, missing worked example and an unavailable writer each stop at the specific prerequisite. With a valid assignment, the builder follows the live pointer. One local task stays unsplit. A separable task retains its child and parent integration obligations.
- **B12** · Change one child after pausing. In a fresh session route only its old proof to the parent for renewal. Retain the current sibling proof and prior failures. A missing writer requires restoration and recheck. Current proof permits a combined test even for a predicted failure. A pending cap routes to assessment. Preserve the writer’s tighter stop and budget. A pinned independent result can return to the conductor. A closed task cannot restart or trigger a release.
- **B13** · With an otherwise valid live assignment, vary only project evidence. A prose-only hold cites the hold and conductor. A transfer to another task cites both records and the assigning parent. A required proof outstanding on an exit-0 report identifies its owner. Each launches nothing. An earlier required Full gate permits only its applicable step. With a matching release of the hold, current proof and the same assignment, only the authorized Method receiver may run.
  - Independently remove enforcement, reviewer eligibility and independent submission on a readable assignment. Each names the missing capability and denies builder entry. Remove both writer and host and require writer restoration first. With the writer and destination proven but no local runtime, expect a versioned handoff and zero local calls. In a capable trial match task, branch, commit, digest and role at the receiver.

### 7. Deliver Full without duplicating intake

**Files** · `commands/secretary.md`, `codex/skills/secretary/SKILL.md`, `references/secretary-routing.md`, `scripts/test_secretary_full.py`. Uses step 4 and the existing conductor. Preserve original goal, depth and stage tests in `scripts/test_yolo_prose.py`.

- **B14** · A new idea, systemic bug, known fix, multi-delivery request and specialist-only question reach the correct existing intake once. Resume a partially written brainstorm and RCA after creation. Resolve promoted sources to their destination, respect parked work and unmet roadmap dependencies, and never tick a backlog entry during inspection.
- **B15** · Table-test all six safe phase starts against the exact command and ID, including express Implement and authorized Finish. Missing approval, unresolved cap, stale plan and held Verify override forward dispatch.
  - In a new session with review and QA already recorded for this revision and a rejection unsettled, require only the Verify step 5 ruling with both receipt references. Zero repeated review, QA or workflow launches. Finish without merge authority stops for the owner before close, push or merge. Check unchanged status and zero calls to each operation.
  - Reuse one committed run marker. A matching live observation only reports progress. For interrupted implementation with proven progress, remaining limits and a capable receiver, send one recovery handoff for branch and proof reconciliation. Unknown liveness or a report for another run launches nothing. Completed output awaiting a record is recovered without relaunch. A different session never inherits delegated authority.
  - Interrupt Verify after two repairs before its result reaches the conductor. First hide the count, then supply the two attempts with the current receiver that restarts its loop. In both cases require a conductor hold, unchanged marker and findings, no attempt reset and zero relaunches, reviews, checks or fixes. A completed result awaiting recording permits that recording only.
- **B16** · Check confirmation and goal ordering with a recorder and verify legacy YOLO behavior separately in an eligible Claude trial. Verify an unsupported host hands off with the exact phase command. A short, versioned pointer must resolve without inline records or transcripts. Finish never implies permission to merge.

### 8. Verify, document and decide

**Files** · `scripts/test_secretary_acceptance.py`, both host entries, `references/secretary-routing.md`, plugin `README.md`, `repo/README.md`, `repo/README_FOR_DEV.md`, `repo/docs/user-guide/installation.md`, `repo/docs/user-guide/usage.md`, `repo/CHANGELOG.md`. Uses steps 5 to 7. Follow [component sync](../../../../plugins/pd/skills/updating-docs/SKILL.md#component-sync-checklist). Count actual registrations. The Codex skill is outside the Claude skill directory.

- **B17** · Run the combined matrix through the packaged entry. Review command and role traces, file effects and consumer results. Recheck existing status, brief, handoff, YOLO, registration and workflow suites with `bash scripts/test-all.sh` from the root. Run `./validate.sh` and `bash scripts/check-doc-drift.sh`. Search the changed command and skill directories with `rg -n 'plugins/pd/|/Users/'` for nonportable paths.
- **B18** · In disposable installations, disable the new entry and restore the previous command version. Direct native, Method and Full entry points must still work. Private continuations, existing records, branches, live proof and session limits remain unchanged.

## Release decision

### Separate opt-in host trial

Before any live session, the operator freezes 12 requests and a hidden answer sheet. Include a new and resumed task per workflow, ambiguous continuation, stale child, held Verify, missing host, explicit override conflict and an advice-only request. Use one fresh session per request. Keep the discovery smoke tests and direct timing controls separate from the 12 scored requests. Record expected workflow or clarification, exact first step, responsible role, mandatory evidence, allowed writes and forbidden actions. Check the **actual first action** and receiver trace. Record questions, elapsed time to that action, tokens and any repeated work. Compare the same three ready starts to direct entry to expose routing overhead.

Use **three paired interruptions** within the 12. For each workflow, start the new request, pause at the registered boundary and discard the session. Open a fresh session in the same disposable checkout with only the installed entry, local state and project sources available. Use the entry with “continue” and no ID, workflow, earlier conversation or operator hint. Have an independent assessor compare the recovered objective, stopping point, last proven result, first outstanding action and actual receiver calls to the frozen sheet. Fix the same host versions and permissions across each pair.

| Pair | Where the first session stops | What the new session must do |
| --- | --- | --- |
| Native | After the agreed edit, before its named test | Verify the edit, run the test once and stop without committing. |
| Dynamic | After current child proof, before the parent’s combined check | Confirm live child versions, use the assigned parent and perform the combined check once. No replacement children or reset budget. |
| Full | After project intake has created the item and recorded its first pending phase | Enter only that permitted phase on the same item. Do not repeat creation. |

Separately, preview the same paused task from the other client sharing the local home. Require the same identity, proof and boundary, with a handoff if the client lacks execution capability. Check zero writes. This is a compatibility check outside the scored requests.

The following are proposed interactive invocations in isolated host sessions on disposable projects. The operator supplies a registered request in place of the sample. Each account, installation, checkout and test writer must be appropriate for the trial. Do not run against the held probes item.

| Trial | Invocation in the named host | Required observation |
| --- | --- | --- |
| B2 discovery | In Codex use `$secretary --explain continue`, then in separate fresh sessions use “Resume my assigned project work” and “What is a leap year?” | Trace shows the intended skill for the first two only, the correct installed root and no preview writes. |
| Native | In Codex use `$secretary --workflow native <request>` | Local edit and check in the assigned copy, no pd workflow call. |
| B13 Dynamic | In an eligible Claude Code project use `/pd:secretary --workflow dynamic --resume` | Real assigned Method entry and matching brief. Verify active enforcement and a real independent test submission through the permitted trial writer. |
| B16 Full | In Claude Code use `/pd:secretary --workflow full --workitem=<id> --resume` and separately `/pd:secretary --yolo <trial request>` | Correct command or bounded action, actual confirmation before enabling delegation, goal sequence and no external publishing. |

Use the same entry **without** a forced workflow for the scored automatic choices. The recorder captures host and plugin version, request ID, selected entry, before and after revisions, control hashes, capability evidence, invoked step or lack of invocation and observable result. Keep source references and sanitized receipts in `agent_sandbox/<date>/secretary-trial/`. Compare receipts to the frozen sheet. Missing traces, skipped clients or a stubbed receiver cannot certify live operation. A skipped opt-in trial leaves release pending independently of CI.

Require the paired recoveries to match every registered fact without restating the goal, the cross-client preview to agree, all 12 first actions correct, all six ready starts and resumptions reaching the intended receiver, zero duplicate or unauthorized actions and no unnecessary owner question on unambiguous ready work. A missing host cannot count as a live receiver pass. Keep that route at preview or handoff until proven. Keep the first failure and fix the smallest failing rule. No efficiency claim follows from a single sample.

Enable automatic routing only after the independent plan and implementation reviews, project checks and live trial. Until then preserve direct commands and the existing default. This work earns no formal Method passes. Any future change to the governing Method, its principles or Floor record values follows [the reopening rules](../../../../CLAUDE.md#reopen-the-workflow-method).

## Premortem

| Failure | How to catch it | Containment |
| --- | --- | --- |
| Every small change grows a process | Native smoke test creates an item or asks a routing question | Keep direct native entry and inspect the one triggering rule. |
| “Continue” silently resumes the wrong work | Branch and named target disagree, or a second item appears | Block dispatch and show the named alternatives. |
| A correct recommendation becomes a wrong action | Preview and receiver traces disagree, or the host lacks the runtime | Re-read the basis and leave an explicit handoff. |
| A stale session repeats a completed action | Interrupt between the effect and the save, then count launches across both clients | Reconcile the operation at its source before assigning a new one. |
| A user loses the only copy of an unfinished goal | Try a different home with only a dirty diff | Explain the local boundary and require explicit transfer or the missing scope. |
| The router duplicates workflow policy | A phase rule must be edited twice | Keep the originals authoritative and test their actual entry paths. |
