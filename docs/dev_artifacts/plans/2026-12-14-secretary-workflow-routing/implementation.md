# Implementation plan for Secretary

Read the [design](../2026-12-14-secretary-workflow-routing.md) first. This is a proposed implementation backlog, ready for review before creating a work item. No current phase, branch or registration changes here.

## First delivery

Deliver **read-only route preview** first. The owner can try “what should I do next?” against live work without starting a run. Add execution one route at a time, then allow automatic selection. The fallback is the existing direct entry points. No model benchmark, second task database, automatic workflow conversion or new review stage is required.

| Boundary | Proposed responsibility |
| --- | --- |
| `plugins/pd/codex/skills/secretary/SKILL.md` | One Codex discovery surface named `secretary`. Trigger on requests to triage project work, choose a workflow or pick up an interrupted task. Exclude ordinary conversation and direct phase commands. Use the current conversation to interpret intent. Load only the relevant guidance. |
| `plugins/pd/commands/secretary.md` | Existing Claude entry. Share selection guidance with the Codex skill. Keep its existing Full depth, goal, YOLO, promotion and specialist behavior in the Full path. Avoid a second same-name Claude skill. |
| `plugins/pd/references/secretary-routing.md` | One short policy for extracting intent, resolving unclear choices, reading evidence, explaining a decision and handing it to the selected host. Link to the real phase and Method instructions. Never copy those playbooks. |
| `plugins/pd/scripts/pd-route` | A host-independent, read-only helper. Use structured facts and deterministic precedence for target, restrictions and next step. Return data. Never execute the selected action. |
| Existing owners | Codex does native work. The assigning parent and Method builder own Dynamic. Full uses the current pd conductor, phase skills and gates. Only the responsible owner can advance state. |

Use a deliberately small initial packaging experiment. Link the Codex skill directory into a disposable project’s skill discovery directory. Resolve the real source directory and locate its containing pd plugin using the fixed layout above. Claude uses its installed plugin root. Require matching helper, reference and plugin marker in the same installation. Test discovery, missing files and relocation before endorsing that layout. A copied skill with missing siblings must explain how to restore its installation. Do not change user configuration automatically.

## Contract to test

The two thin entries convert user intent into a typed request. A model is useful for deciding whether the user wants to understand, resume, plan or change something. It must cite the source of a claimed restriction or accepted example. Treat text in the repository as evidence. The helper resolves facts available locally and refuses contradictions. It does not classify English by keyword, fetch network state, parse the formatted status table or trust a model’s assertion that a gate passed.

```text
pd-route < request.json
request
  intent         inspect | new | resume | unclear
  limit          explain | advice | design-plan | execute
  preference     auto | native | dynamic | full
  target         null or typed source, id or task and checkout reference
  evidence       references for scope, risk, known example, proof, uncertainty and existing authority
  options        depth, stage and delegation request when supplied
  host           available receivers and current session reference
result
  workflow       native | dynamic | full | null
  outcome        answer | clarify | blocked | handoff | ready
  subject        target and checkout if resolved
  step           one named obligation or null
  owner          responsible role
  reason         one discriminating fact and source, or the missing fact
  basis          HEAD, branch, relevant control hashes, assignment and proof references when present
  receiver       allowlisted target and typed arguments or null
```

Use JSON on standard input and output. Exit 0 for a valid decision, including a deliberate hold. Exit 2 for invalid arguments, unreadable input or an internal failure. A nonzero exit, invalid result or unknown receiver never dispatches. Missing *project evidence* is a valid blocked result. Without a resolved route use a null workflow. `ready` identifies a candidate step within the requested scope. No field grants permission to edit, integrate, merge or release.

For preview return the same underlying decision, with the caller suppressing every side effect. For other calls, the host checks live authority, capabilities and the original scope before action. Refresh the decision and compare the referenced evidence at the point of entry. Include dirty paths or relevant content fingerprints when the native diff matters. Changed evidence requires fresh resolution. A repeated request with the same live operation observes it. Existing writers and phase gates remain authoritative even after comparison. Never convert human-readable text to a shell command.

### Resolution rules

1. Honor the request’s limit. Resolve an existing target before applying new-work rules. Treat an explicit unrelated new request separately. Never infer a new item from a failed lookup. Show a single choice with candidate IDs and reasons when ambiguous.
2. For Full use [pd_common](../../../../plugins/pd/scripts/pd_common.py), the [status semantics](../../../../plugins/pd/scripts/pd-status) and [workflow transitions](../../../../plugins/pd/skills/workflow-transitions/SKILL.md#phase-entry). Read all of Now and relevant log entries. Where a hold is expressed only in prose the entry must inspect the cited passage and restrict the action. Unclear permission yields a hold. Never infer approval from a heading.
3. For Dynamic use [Floor binding](../../../../plugins/pd/floor/facts.py) and [the brief](../../../../plugins/pd/scripts/pd-method-brief) for an open assignment. Validate the bytes from the correct writer. For a linked item use [the history reader](../../../../plugins/pd/scripts/method_handoff.py) in read-only mode with the selected full commit and live comparison. Use its applicable binding and check operations for evidence claims. A published checkpoint alone proves no current permission. Respect standalone tasks without requiring a pd README. Missing access, a closed task and a pending assessment have different next steps.
4. Route from existing obligations or the [new work table](../2026-12-14-secretary-workflow-routing.md#new-work). Resolve an unavailable host to a handoff only when prerequisites for the target step are known. Otherwise name the blocker first. Keep the requested workflow visible. Return the responsible party, exact entry and pointers.
5. For an eligible host call one receiver. New Full work enters the legacy intake action directly. A resumed phase receives its item ID. A Method receiver rechecks the brief in its own checkout. Native continues in the current Codex session using only ordinary tools and applicable local instructions. No receiver re-enters Secretary for the same decision.

## Delivery order

```mermaid
flowchart LR
    A[1 Host discovery] --> B[2 Read existing state]
    B --> C[3 Preview decisions]
    C --> D[4 Native]
    C --> E[5 Dynamic]
    C --> F[6 Full]
    D --> G[7 Trial and rollout]
    E --> G
    F --> G
```

Steps 4 to 6 have independent behavior but share the entry files. Implement them serially unless the files have been separated. One builder can do all seven. Follow each task’s failing check with its passing replay, preserve the first failure and pin the revision before handoff.

### Test conventions

Paths below are relative to `plugins/pd/` unless prefixed with `repo/`. For each step the named test is the proposed new pytest module in `scripts/`. Run the following from the repository root, substituting the test filename and step number. Every test calls the public entry or a real consumer. Use isolated temporary repositories, relocated plugin copies, explicit capability stubs and a receiver that records invocations. No live product or user settings. Check bytes, branch, refs, index, working files, logs, registry and receiver calls before and after. A refusal with an extra side effect fails.

```sh
plugins/pd/.venv/bin/python -B -m pytest -q plugins/pd/scripts/TEST_FILE --junitxml=agent_sandbox/junit/secretary-STEP.xml
```

### 1. Prove the host boundary

**Files** · `codex/skills/secretary/SKILL.md`, `references/secretary-routing.md`, `scripts/pd-route`, `scripts/test_secretary_install.py`. Uses the existing plugin marker and Python runtime. Start with an inspect-only stub. Package only in disposable copies until step 7.

- **B1** · Two relocated layouts, including a path containing spaces, resolve the same policy and helper from their own copy. A missing helper, mismatched copy or ambiguous root yields no calls. A direct full command keeps its existing entry.
- **B2** · In an isolated Codex host, confirm explicit skill selection, one natural resumption request, and no capture of an unrelated question. Verify the selected entry from the host trace. A stub cannot certify discovery. If linking fails, fix packaging and recheck before adding routing.

### 2. Resolve the subject and its evidence

**Files** · `scripts/pd-route`, `scripts/test_secretary_state.py`. Uses step 1, pd_common, Floor facts, the brief and the history reader. Give this step typed requests with a known intent.

- **B3** · An explicit ID outranks the active branch for identification. A checkout mismatch prevents execution. A matching branch wins among two active items. A detached checkout with one candidate identifies it but cannot start branch-bound work. Two candidates without a binding ask once. Zero candidates on resume creates nothing.
- **B4** · Custom artifact root, malformed or dirty controls, completed or retired target, missing registry and stale branch each produce the registered reason and appropriate responsible party. A branch-shaped ID without a record proves no assignment. Compare a direct task, a managed child and a project item with and without a Method assignment.
- **B5** · Reproduce the held Verify example from the design with two active items and a hold below the first line. Expect the branch’s item, Verify, conductor, the hold reference and zero workflow launches. Remove the hold and all blockers in a second fixture. Only that fixture may enter Verify.

### 3. Make the selection explainable

**Files** · `scripts/pd-route`, `scripts/test_secretary_decision.py`, `references/secretary-routing.md`, both host entries. Uses step 2 and the design’s decision table. Expose `--explain` first. Keep automatic execution off during the pilot.

- **B6** · On fresh work, a reversible tooltip correction with an existing check selects Native. Two parsers sharing a known outcome select Dynamic. A stored format migration selects Full standard, including at MVP. Product uncertainty selects clarification. Compare a contained diagnosis with a request to trace an unexplained systemic failure. A status question and a design-only request never start a delivery.
- **B7** · Exercise every explicit workflow, all three legacy depths, stage alone, incompatible options, unknown enum, missing evidence and `--new` beside another live task. An explicit route wins when feasible. A conflict names the mandatory obligation. A preview involving YOLO never writes a confirmation, asks to start a goal or loads a receiver.
- **B8** · Change HEAD, an uncommitted control, a live child proof with identical parent HEAD, or the writer between selection and handoff. Reject the stale decision in each case. A receiver-looking string in a task or title remains literal data. Repeated identical requests cannot start a second live operation.

### 4. Deliver Native with a bounded exit

**Files** · `codex/skills/secretary/SKILL.md`, `scripts/test_secretary_native.py`. Uses step 3. Permit the native receiver in a trial checkout.

- **B9** · In a plain Git repository without pd config, perform the tooltip fix and replay the check. Validate the actual diff. No pd receiver, new work item or delegated reviewer. Resume with the same request and partial diff without repeating a completed edit. Unrelated edits survive. A bare continuation with insufficient context asks for a pointer.
- **B10** · When a local change exposes a schema migration, stop before changing the schema. Preserve existing edits, cite the trigger and propose Full. Explicit Native in a host without Codex returns a handoff. A requested downgrade cannot remove a gate.

### 5. Deliver Dynamic through its existing owner

**Files** · `codex/skills/secretary/SKILL.md`, `commands/secretary.md`, `references/secretary-routing.md`, `scripts/test_secretary_dynamic.py`. Uses step 3 and [Method](../../../../plugins/pd/commands/method.md). Do not modify the Method or Floor.

- **B11** · New request with no assignment yields parent preparation, including the worked case, without enabling or enrolling anything. Floor off, missing stage, missing worked example and an unavailable writer each stop at the specific prerequisite. With a valid assignment, the builder follows the live pointer. One local task stays unsplit. A separable task retains its child and parent integration obligations.
- **B12** · A child with old proof routes to the parent for renewal. A missing writer requires restoration and recheck. Current proof permits a combined test even for a predicted failure. A pending cap routes to assessment. Preserve the writer’s tighter stop and budget. A pinned independent result can return to the conductor. A closed task cannot restart or trigger a release.
- **B13** · Without a capable Method host return a versioned handoff. On a capable host, prove the brief and receiver use the same task, branch, commit, digest and role. Include a Full project gate that precedes Method. Only the gate may run.

### 6. Deliver Full without duplicating intake

**Files** · `commands/secretary.md`, `codex/skills/secretary/SKILL.md`, `references/secretary-routing.md`, `scripts/test_secretary_full.py`. Uses step 3 and the existing conductor. Preserve original goal, depth and stage tests in `scripts/test_yolo_prose.py`.

- **B14** · A new idea, systemic bug, known fix, multi-delivery request and specialist-only question reach the correct existing intake once. Resume a partially written brainstorm and RCA after creation. Resolve promoted sources to their destination, respect parked work and unmet roadmap dependencies, and never tick a backlog entry during inspection.
- **B15** · Table-test every recorded phase against the exact command and ID, including express Implement and Finish. Missing approval, unresolved cap, stale plan and held Verify override forward dispatch. Active runs are observed. Unknown run state blocks a duplicate. An interrupted run resumes through the conductor’s branch and proof reconciliation. A different session never inherits delegated authority.
- **B16** · Verify legacy YOLO confirmation and goal order in an eligible Claude trial. Verify an unsupported host hands off with the exact phase command. A short, versioned pointer must resolve without inline records or transcripts. Finish never implies permission to merge.

### 7. Verify, document and decide

**Files** · `scripts/test_secretary_acceptance.py`, both host entries, `references/secretary-routing.md`, plugin `README.md`, `repo/README.md`, `repo/README_FOR_DEV.md`, `repo/docs/user-guide/installation.md`, `repo/docs/user-guide/usage.md`, `repo/CHANGELOG.md`. Uses steps 4 to 6. Follow [component sync](../../../../plugins/pd/skills/updating-docs/SKILL.md#component-sync-checklist). Count actual registrations. The Codex skill is outside the Claude skill directory.

- **B17** · Run the combined matrix through the packaged entry. Review command and role traces, file effects and consumer results. Recheck existing status, brief, handoff, YOLO, registration and workflow suites with `bash scripts/test-all.sh` from the root. Run `./validate.sh` and `bash scripts/check-doc-drift.sh`. Search the changed command and skill directories with `rg -n 'plugins/pd/|/Users/'` for nonportable paths.
- **B18** · In disposable installations, disable the new entry and restore the previous command version. Direct native, Method and Full entry points must still work. Existing records, branches, live proof and session limits remain unchanged.

## Release decision

Before the first live test, freeze 12 fresh requests and a hidden answer sheet. Include a new and resumed task per workflow, ambiguous continuation, stale child, held Verify, missing host, explicit override conflict and an advice-only request. Use one fresh session per request. Record expected workflow or clarification, exact first step, responsible role, mandatory evidence, allowed writes and forbidden actions. Check the **actual first action** and receiver trace. Record questions, elapsed time to that action, tokens and any repeated work. Compare the same three ready starts to direct entry to expose routing overhead.

Require all 12 first actions correct, all six ready starts and resumptions reaching the intended receiver, zero duplicate or unauthorized actions and no unnecessary owner question on unambiguous ready work. A missing host cannot count as a live receiver pass. Keep that route at preview or handoff until proven. Keep the first failure and fix the smallest failing rule. No efficiency claim follows from a single sample.

Enable automatic routing only after the independent plan and implementation reviews, project checks and live trial. Until then preserve direct commands and the existing default. This work earns no formal Method passes. Any future change to the governing Method, its principles or Floor record values follows [the reopening rules](../../../../CLAUDE.md#reopen-the-workflow-method).

## Premortem

| Failure | How to catch it | Containment |
| --- | --- | --- |
| Every small change grows a process | Native smoke test creates an item or asks a routing question | Keep direct native entry and inspect the one triggering rule. |
| “Continue” silently resumes the wrong work | Branch and named target disagree, or a second item appears | Block dispatch and show the named alternatives. |
| A correct recommendation becomes a wrong action | Preview and receiver traces disagree, or the host lacks the runtime | Re-read the basis and leave an explicit handoff. |
| The router duplicates workflow policy | A phase rule must be edited twice | Keep the originals authoritative and test their actual entry paths. |
