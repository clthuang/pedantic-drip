---
from_shape: c97408c212864627f04c62a24ff03463d5da4f2f
---
# Plan: Apply Floor checks across the task tree

## Plan

Use disposable `repo`, `home`, `make_record` and registered hook fixtures from `plugins/pd/floor/tests/conftest.py`. Use separate Git worktrees for the root and children. Read accepted state with `pd-floor tree show`. Observe agent results through the native hook and route owner results through the existing owner command. Use the local fake GitHub CLI for merge checks.

```mermaid
flowchart LR
    Store[Enroll and initialize] --> Structure[Apply tree operations]
    Structure --> Binding[Bind child edits]
    Binding --> ChildDone[Prove child completion]
    ChildDone --> Freeze[Require a freeze at cap]
    Freeze --> Combine[Prove assembled parent work]
    Combine --> Merge[Reopen ancestors and check merge]
    Merge --> Replay[Verify usage and both installations]
```

### Wave 1

#### Task 1: Enroll a repository and initialize its root
- contract: shape.md ## Design, Task binding, Tree transaction, Enrollment and Tree CLI
- files: plugins/pd/floor/tree.py, plugins/pd/floor/facts.py, plugins/pd/floor/guard.py, plugins/pd/floor/checks.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_store.py
- uses: plugins/pd/floor/facts.py, plugins/pd/floor/record.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_store.py --junitxml=agent_sandbox/junit/tree-store.xml`
- junit: agent_sandbox/junit/tree-store.xml
- test cases:
  - C1 [B4, B7, B12] (fixture: repo and a linked pd task alias): enroll once and initialize the canonical root through the registered Bash hook with no root record. Both worktrees read the same exact snapshot and maximum depth. A duplicate init preserves the snapshot.
  - C2 [B3, B7, B12] (fixture: enrolled repo and unenrolled singleton): after init, make the managed registry absent or unreadable. A native write and reinitialization refuse with the state error. A valid unenrolled singleton starts and completes.
  - C3 [B3, B4] (fixture: readable enrolled repo): refuse invalid root, negative depth and unreadable record with the named problem. Re-read to confirm no new root or partial entry.

### Wave 2

#### Task 2: Apply structural operations and record depth refusals
- contract: shape.md ## Design, Tree transaction and Tree operation
- files: plugins/pd/floor/tree.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_structure.py
- uses: plugins/pd/floor/tree.py, plugins/pd/floor/facts.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_structure.py --junitxml=agent_sandbox/junit/tree-structure.xml`
- junit: agent_sandbox/junit/tree-structure.xml
- test cases:
  - C4 [B1, B2] (fixture: initialized root): split down into two children. A separate read returns both parent links and both IDs in the parent's split.
  - C5 [B2] (fixture: root, parent and live descendants): exercise revise, narrow, sideways split, ancestor redesign and supersede. Assert exact affected IDs and resulting contract, the deferred scope for narrow, common parent for a sideways split, and retained former node, prior records and moved live children for supersede.
  - C6 [B3] (fixture: root and children): refuse an unknown operation, root sideways split, absent target, and allocating an existing child to a second parent or an ancestor below its descendant. Name the issue and compare the last accepted snapshot across each refusal.
  - C7 [B4] (fixture: concurrent CLI callers): submit two different splits at one revision. Exactly one succeeds. The other names stale state. A fresh read shows the winning children and matching split.
  - C8 [B4] (fake: process interruption before or after registry replacement): interrupt a real writer attempting a split. Reload and expect the complete old registry before replacement or the complete new registry and corresponding decision after it.
  - C9 [B6] (fixture: depth limit one): a split from depth zero succeeds. A split from its child refuses, retains the topology and publishes the child's escalation.

### Wave 3

#### Task 3: Bind installed child edits and publish current record projections
- contract: shape.md ## Design, Task binding, Managed checks and Edit observation
- files: plugins/pd/floor/facts.py, plugins/pd/floor/guard.py, plugins/pd/floor/checks.py, plugins/pd/floor/tree.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_bindings.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_bindings.py --junitxml=agent_sandbox/junit/tree-bindings.xml`
- junit: agent_sandbox/junit/tree-bindings.xml
- test cases:
  - C10 [B7, B12] (fixture: valid root, child missing why, valid sibling): registered Write, Edit and NotebookEdit of non-record files refuse in the child and name its missing why. The valid sibling passes with its own ID. Unknown, malformed and retired child bindings also refuse.
  - C11 [B7, B8] (fixture: versioned projections): export a record, accept a second edit and try to change the old projection. Refuse its stale bytes. Repeat with a change between Pre and Post. Preserve the intervening result or decision and its writer. Refresh and accept a current edit.
  - C12 [B8] (fixture: bound child and native hook identities): omit successful Post observation or report a tool failure. Neither credits a result. A good observation records the exact task, check and actor.

### Wave 4

#### Task 4: Require current independent child completion
- contract: shape.md ## Design, Managed checks and Integration
- files: plugins/pd/floor/checks.py, plugins/pd/floor/tree.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_done.py
- uses: plugins/pd/floor/guard.py, plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_done.py --junitxml=agent_sandbox/junit/tree-done.xml`
- junit: agent_sandbox/junit/tree-done.xml
- test cases:
  - C13 [B8, B12] (fixture: child with an independent check without a command): after observed work and a clean commit, refuse done with the executor's pass. A different actor's observed pass permits done. Read the exact child OID and completion version, with the root still open.
  - C14 [B8, B10] (fixture: child with valid completion): after another observed edit, refuse its earlier result for both dirty and new committed work. A fresh independent result permits done. A direct status edit cannot publish completion.

### Wave 5

#### Task 5: Require one issued freeze before a capped task changes
- contract: shape.md ## Design, Freeze and Tree CLI
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_freeze.py
- uses: plugins/pd/floor/guard.py, plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_freeze.py --junitxml=agent_sandbox/junit/tree-freeze.xml`
- junit: agent_sandbox/junit/tree-freeze.xml
- test cases:
  - C15 [B5] (fixture: managed task whose local check fails): after three failed rounds, the fourth stops before executing the check. An ordinary change and one with an unregistered commit both refuse with the cap pending. A free-form assessment entry has no release effect.
  - C16 [B5] (fixture: clean managed branch, fake: assessor callback recording its input): read the pending cap, commit the exact empty freeze, register it, then give the receipt to the fake assessor. Apply the single proposed allowed operation and check the receipt's task, check, round and revision and the matching entry. A second operation with that receipt refuses.
  - C17 [B3, B5] (fixture: capped task and valid sibling): refuse a normal commit, a wrong check or revision, and a receipt whose bound head or tree revision changed. A request affecting a capped node from a different source cannot consume its cap. Preserve topology and the pending cap.

### Wave 6

#### Task 6: Prove that independent integration checked the assembled child commits
- contract: shape.md ## Design, Integration and Tree CLI
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_integration.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/facts.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_integration.py --junitxml=agent_sandbox/junit/tree-integration.xml`
- junit: agent_sandbox/junit/tree-integration.xml
- test cases:
  - C18 [B9] (fixture: two done children and an unassembled parent): refuse a parent lacking an integration check or running a would-pass check before assembly. With both child commits assembled, a failed check records the exact checked IDs and versions and still refuses. A passing check of combined behavior records the matching completion and combine together.
  - C19 [B9, B10] (fixture: old and new assembled work, observed agents and explicit owner route): after changed child work and a new assembly, refuse an earlier integration basis submitted through either native or owner result. Refuse a pass from an executor of the checked subtree. A current independent basis permits completion and appears in the combine.
  - C20 [B9, B10] (fixture: integration command paused by a local file handshake): change a checked child while the command runs, then let it exit successfully. The process exit cannot publish a stale completion or combine.

### Wave 7

#### Task 7: Reopen affected ancestors and check the actual merge commit
- contract: shape.md ## Design, Tree operation, Edit observation, Merge and Named merge candidate
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/guard.py, plugins/pd/floor/shell.py, plugins/pd/floor/tests/test_floor_tree_merge.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_merge.py --junitxml=agent_sandbox/junit/tree-merge.xml`
- junit: agent_sandbox/junit/tree-merge.xml
- test cases:
  - C21 [B2, B10] (fixture: root, child, grandchild and passing sibling): after a successful combine, separately observe a source edit, explicit reopen, ancestor redesign, replacement and added live sibling. The affected ancestor chain reopens, prior combines remain readable, and an unchanged sibling retains done proof.
  - C22 [B10, B12] (fixture: current and stale root commits in real Git): refuse the proved root OID after a child changes. Refresh independent proof and admit the new exact OID. Refuse a mutable name, a tag name, an unproven OID and a child or task alias as managed merge candidates. Advance the root branch between Pre and execution and assert only the originally approved OID enters the base.
  - C23 [B10, B12] (fake: GitHub CLI, fixture: root with passing merge checks): allow the named root and proved expected head. An absent or wrong expected head, stale root proof or missing merge check refuses before the fake CLI is called.

### Wave 8

#### Task 8: Verify descendant usage and both distribution entry points
- contract: shape.md ## Design, Usage projection and Test strategy
- files: plugins/pd/floor/facts.py, plugins/pd/floor/tokens.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_usage.py, plugins/pd/floor/tests/test_floor_installed_pd.py
- uses: plugins/pd/floor/tree.py, plugins/pd/floor/guard.py, plugins/pd/floor/tests/conftest.py, plugins/pd/floor/tests/test_floor_standalone.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_usage.py plugins/pd/floor/tests/test_floor_installed_pd.py plugins/pd/floor/tests/test_floor_standalone.py --junitxml=agent_sandbox/junit/tree-installation.xml`
- junit: agent_sandbox/junit/tree-installation.xml
- test cases:
  - C24 [B11] (fixture: local transcripts for root, child and grandchild): supply own measured usage 10, 7 and 5. Report root 22 and child 12. Reread and duplicate transcript response leave the counts unchanged. A gap in the grandchild keeps the known counts and marks both sums incomplete. Superseding a descendant preserves its spent usage exactly once and excludes it from the live total.
  - C25 [B7, B8, B9, B10, B12] (fixture: registered installed pd and copied standalone Floor): replay the same child start, independent done, combined proof and stale merge cases through both wrappers. Check the installed replay includes the named tree scenarios. Assert matching allow and refuse decisions, their task IDs and one passing singleton root in each setup.

### Verify

Run the proving commands at the integrated head and the repository QA battery. Verify the case map against B1–B12 and exercise both distribution paths with identical task records.
