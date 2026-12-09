---
from_shape: c9d8767438818f6af8134257c815fd053727d3c3
---
# Plan: Apply Floor checks across the task tree

## Plan

Use disposable `repo`, `home`, `make_record` and registered hook fixtures from `plugins/pd/floor/tests/conftest.py`. Use separate Git worktrees for the root and children. Read accepted state with `pd-floor tree show`. Observe agent results through the native hook and route owner results through the existing owner command. Use the local fake GitHub CLI for merge checks.

Keep managed done, parent integration and merge closed until the wave that supplies their proof. Enrollment cannot reuse singleton completion evidence.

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
- files: plugins/pd/floor/tree.py, plugins/pd/floor/facts.py, plugins/pd/floor/guard.py, plugins/pd/floor/checks.py, plugins/pd/floor/shell.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_store.py
- uses: plugins/pd/floor/facts.py, plugins/pd/floor/record.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_store.py --junitxml=agent_sandbox/junit/tree-store.xml`
- junit: agent_sandbox/junit/tree-store.xml
- test cases:
  - C1 [B4, B7, B12] (fixture: repo and a linked pd task alias): refuse enrollment from the agent CLI and leave the shared key and registry absent. Enroll once through the owner CLI and initialize the canonical root through the registered Bash hook with no root record. Both worktrees read the same exact snapshot and maximum depth. A duplicate init preserves the snapshot.
  - C2 [B3, B7, B12] (fixture: enrolled repo and unenrolled singleton): after init, make the managed registry absent or unreadable. A native write and reinitialization refuse with the state error. A valid unenrolled singleton starts and completes.
  - C3 [B3, B4] (fixture: readable enrolled repo): refuse invalid root, negative depth and unreadable record with the named problem. Re-read to confirm no new root or partial entry.
  - C26 [B8, B10] (fixture: an unenrolled root with a passing independent result and valid singleton completion): enroll and initialize its equivalent managed open record without managed result evidence. Refuse managed done and both the old branch and full-OID local merge requests. A readable singleton proof cannot satisfy the managed check. Confirm the managed root still reads open.
  - C29 [B4, B7] (fake: canonical checkout identity observed again under the writer lock): if the selected binding changes before initialization publishes, refuse with the binding error and leave the accepted registry unchanged.
  - C30 [B7, B10, B12] (fixture: two disposable repositories and a linked checkout of one): check local merge admission only. A candidate in a different repository cannot use the caller's singleton decision, even when both base names differ and the caller's start contract passes. A valid singleton candidate within the same repository uses its existing proof, including across linked worktrees.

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
  - C6 [B3] (fixture: root and children): refuse an unknown operation, root sideways split, a split asking for an absent parent, and allocating an existing child to a second parent or an ancestor below its descendant. Name the operation or parent-link problem and compare the accepted records and decisions across each refusal.
  - C7 [B4] (fixture: concurrent CLI callers): submit two different splits at one revision. Exactly one succeeds. The other names stale state. A fresh read shows the winning children and matching split.
  - C8 [B4] (fake: process interruption before or after registry replacement): interrupt a real writer attempting a split. Reload and expect the complete old registry before replacement or the complete new registry and corresponding decision after it.
  - C9 [B6] (fixture: depth limit one): a split from depth zero succeeds. A split from its child refuses, retains the topology and publishes the child's escalation.
  - C28 [B9, B10] (fixture: parent with passing own checks and newly linked open children): refuse parent done and leave its status open while any live child lacks completion.

### Wave 3

#### Task 3: Bind installed child edits and publish current record projections
- contract: shape.md ## Design, Task binding, Managed checks and Edit observation
- files: plugins/pd/floor/facts.py, plugins/pd/floor/guard.py, plugins/pd/floor/checks.py, plugins/pd/floor/tree.py, plugins/pd/floor/pd-floor, plugins/pd/floor/floor-guard.sh, plugins/pd/floor/tests/test_floor_tree_bindings.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_bindings.py --junitxml=agent_sandbox/junit/tree-bindings.xml`
- junit: agent_sandbox/junit/tree-bindings.xml
- test cases:
  - C10 [B7, B12] (fixture: valid root, child missing why, valid sibling): registered Write, Edit and NotebookEdit of non-record files refuse in the child and name its missing why. The valid sibling passes with its own ID. Unknown, malformed and retired child bindings also refuse.
  - C11 [B7, B8, B10] (fixture: versioned projections on two valid child bindings): export one record, accept a second edit and try to change the old projection. Refuse its stale bytes. Repeat with a change between Pre and Post and preserve the intervening result or decision and writer. Switch bindings between Pre and Post with matching record versions. Verify a record proposal credits neither task. In a non-record edit observed across the same switch, assign the work change to the Pre-bound child and preserve the sibling. Refresh and accept a current record edit.
  - C12 [B8] (fixture: bound child and native hook identities): omit successful Post observation or report a tool failure. Neither credits a result. A good observation records the exact task, check and actor.
  - C31 [B8, B10] (fake: observation retention and registry publication failures): a cached claim cannot publish after terminal retirement, an unreadable pending record gives a diagnostic, and a retry after publication failure records one observation and then retires.
  - C32 [B7, B10, B12] (fixture: admitted Bash observation and repository without a current Floor marker): route the known pending observation when the repository's Floor config file or key disappears before Post. Observe the changed file on the Pre-selected task. Keep the early exit for an unenrolled repository without a pending observation.

### Wave 4

#### Task 4: Require current independent child completion
- contract: shape.md ## Design, Managed checks and Integration
- files: plugins/pd/floor/checks.py, plugins/pd/floor/tree.py, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_done.py
- uses: plugins/pd/floor/guard.py, plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_done.py --junitxml=agent_sandbox/junit/tree-done.xml`
- junit: agent_sandbox/junit/tree-done.xml
- test cases:
  - C13 [B8, B12] (fixture: child with an independent check without a command): after observed work and a clean commit, refuse done with the executor's pass. A different actor's observed pass permits done. Read the exact child OID and completion version, with the root still open.
  - C14 [B8, B10] (fixture: child with valid completion): after another observed edit, refuse the earlier result. With all checks met and independent proof issued after the edit, refuse done specifically for dirty non-record source. Commit that work and provide a current independent pass. That clean checkout can complete with an unstaged record projection. A direct status edit cannot publish completion.
  - C33 [B8, B10] (fixture: pending native result on dirty source, then a clean checkout at the same OID): a result admitted on dirty work cannot certify the clean commit after Post or a publication retry. A new result admitted and published on clean source can certify it.
  - C34 [B8, B10] (fixture: leaf with current independent completion): an observed failure superseding a required commandless pass archives its completion and shows the leaf open. A fresh independent pass and checked done restore completion.
  - C35 [B8] (fixture: clean leaf with a failing command followed by a missing recorded result): execute the first command and report its name and exit code. Keep completion open when the first check fails.

### Wave 5

#### Task 5: Require one issued freeze before a capped task changes
- contract: shape.md ## Design, Freeze, Failed check rounds and Tree CLI
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_freeze.py, plugins/pd/floor/tests/test_floor_tree_done.py
- uses: plugins/pd/floor/facts.py, plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `FLOOR_REGISTRATION=pd uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_freeze.py plugins/pd/floor/tests/test_floor_tree_done.py::test_c35_clean_leaf_executes_first_check_before_later_missing_result --junitxml=agent_sandbox/junit/tree-freeze.xml`
- junit: agent_sandbox/junit/tree-freeze.xml
- test cases:
  - C15 [B5] (fixture: failing command and independently observed commandless failures): in both variants check public state after two failed rounds and again immediately after the third, before any fourth attempt. The cap first appears on the third failure. A fourth attempt cannot execute the check or publish another result. Refuse ordinary changes and unregistered commits with the cap pending. A free-form assessment entry has no release effect. Re-run C35 with the same first failure and verify its new audit records only the first command failure and leaves completion open.
  - C16 [B5] (fixture: clean managed branch, fake: assessor callback recording its input): read the pending cap, commit the exact empty freeze, register it, then give the receipt to the fake assessor. Apply the single proposed allowed operation and check the receipt's task, check, round and revision and matching entry. Retry at the newly read tree revision with the consumed receipt. Require a receipt-specific refusal and unchanged accepted state.
  - C17 [B3, B5] (fixture: capped task and valid sibling): refuse a normal commit, a wrong check or revision, and a receipt whose bound head or tree revision changed. A request affecting a capped node from a different source cannot consume its cap. Preserve topology and the pending cap.
  - C36 [B5, B12] (fixture: two capped siblings at the same check, OID and tree revision, staged and unstaged source on the intended sibling, and a registry writer that can fail once): confirm the registered Bash hook refuses ordinary commits and admits the self-checking CLI. From the other sibling, supply the first task's ID. A wrong task, head or revision changes neither ref nor registry. A current request advances only the intended ref to a commit whose sole parent is the expected head and whose tree matches that parent. The CLI issues its receipt and preserves staged and unstaged bytes and the sibling's full registry node. If publication fails after Git advances, the cap remains pending until the exact empty commit is registered using the existing form. Run the same C36 cases in the installed pd receipt and in a required separate JUnit replay from a pinned copy containing only the Floor directory, registered through its own settings.
  - C37 [B5] (fixture: two admitted failures and a command with a local file handshake): overlap two managed done calls on the same task. Exactly one starts the check. The stored third failure publishes the cap. Any subsequent call refuses before the command starts.
  - C38 [B5, B7] (fixture: two observed independent failures and a proposed native result append that would cross the cap): the registered Pre hook refuses the complete batch before writing the projection. The accepted registry and projection stay byte-for-byte unchanged. A new append ending at the third independent failure publishes that failure and the cap together.
  - C39 [B8, B10] (fixture: a completed clean leaf and a required command with an external fixture toggle): run the now-failing required check on the same clean commit. Done refuses, records the actual failed round, archives the old proof and exposes the leaf as open. A fresh successful check can complete it again.

### Wave 6

#### Task 6: Prove that independent integration checked the assembled child commits
- contract: shape.md ## Design, Integration and Tree CLI
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/facts.py, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_integration.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/facts.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_integration.py --junitxml=agent_sandbox/junit/tree-integration.xml`
- junit: agent_sandbox/junit/tree-integration.xml
- test cases:
  - C18 [B9] (fixture: two done children and an unassembled parent): refuse a parent lacking an integration check or running a would-pass check before assembly. With both child commits assembled, the executed check reads both child contributions and reports their combined value and the parent's exact OID. The basis reports the fixture's full check definition (name, kind, cases and command). A failed result names the check, exact child IDs and versions and refuses completion. A passing run records the matching completion and combine together.
  - C19 [B9, B10] (fixture: old and new assembled work, two observed child executors, an observed parent executor, and the explicit owner route): after changed child work and a new assembly, refuse an earlier integration basis submitted through either native or owner result. Refuse a pass from each of the three executors. A current independent basis permits completion. In the combine, each child ID is paired with its exact commit and completion version. Use differing child versions so swapped pairs fail the case.
  - C20 [B9, B10] (fixture: integration command paused by a local file handshake): change a checked child while the command runs, then let it exit successfully. The process exit cannot publish a stale completion or combine.
  - C27 [B9, B10] (fixture: two assembled parent commits): accept a current independent recorded result without completing the parent. Change a child, complete it again and assemble its new work. Parent done refuses the stored result. It succeeds and records the new basis after a fresh independent pass.
  - C40 [B9, B10] (fixture: an assembled parent with a native independent result admitted at Pre): advance a checked child's exact canonical ref before Post while the parent record and work versions stay unchanged. Post refuses the stale basis and publishes neither the result nor completion or combine.
  - C41 [B9] (fixture: a successful integration check and an observation of each canonical registry publication): capture every candidate snapshot during parent done. Any first appearance of the new completion also carries its matching combine, and any first appearance of that combine carries the completion. An audit may publish separately. Require one publication that introduces both together.
  - C42 [B9] (fixture: a clean parent containing both children's file changes but only one of their commits as an ancestor): in each variant, prove one current child commit is absent using Git. Done names the absent child and refuses before starting the would-pass integration command.
  - C43 [B8, B9] (fixture: an assembled parent requires a parent-only recorded QA result and an integration result): an observed child executor who did no parent work can provide the independent parent-only result. A different reviewer supplies the current integration result. Done credits both results under their respective scopes and completes the parent.
  - C44 [B9, B10] (fixture: a completed tree and a previously stored child record with a malformed check declaration): in the completed tree, observe a malformed Checks edit. Archive and reopen that child and its parent, and preserve the untouched sibling's completion. For the previously stored record, refuse to build a parent basis from the invalid child even if its old completion metadata remains present.
  - C45 [B9] (fixture: an ordinary assembled checkout and an observer of Git status calls and the integration process environment): verify managed cleanliness reads original objects at admission and revalidation. The real integration command uses the same Git object view and reads the exact OID recorded in the basis. The fixture needs no replacement refs.
  - C46 [B9, B10] (fixture: a benign child or parent ref advance after the passing run's audit): change the basis before final completion. The child variant invalidates the current child's proof. The clean parent variant keeps the child ancestry and changes the expected parent OID. Done refuses to publish completion or combine and names the captured integration check, digest and its checked children in both variants.

### Wave 7

#### Task 7: Reopen affected ancestors and check the actual merge commit
- contract: shape.md ## Design, Tree operation, Edit observation, Merge and Named merge candidate
- files: plugins/pd/floor/tree.py, plugins/pd/floor/checks.py, plugins/pd/floor/guard.py, plugins/pd/floor/shell.py, plugins/pd/floor/tests/test_floor_tree_merge.py
- uses: plugins/pd/floor/record.py, plugins/pd/floor/tree.py, plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_merge.py --junitxml=agent_sandbox/junit/tree-merge.xml`
- junit: agent_sandbox/junit/tree-merge.xml
- test cases:
  - C21 [B2, B10] (fixture: root, child, grandchild and passing sibling): after a successful combine, separately observe a source edit, explicit reopen, ancestor redesign, replacement and added live sibling. The affected ancestor chain reopens, prior combines remain readable, and an unchanged sibling retains done proof.
  - C22 [B10, B12] (fixture: current and stale root commits in real Git): refuse the proved root OID after a child changes. Refresh independent proof and admit the new exact OID using the original-object Git global. Refuse a mutable name, a tag name, an unproven OID and a child or task alias. With two currently proved roots at one commit, refuse ambiguity and leave the base unchanged. Advance the unique root branch between Pre and execution. Observe that Git receives the approved OID and global option and that only the originally approved commit enters the base.
  - C23 [B10, B12] (fake: GitHub CLI, fixture: root with passing merge checks): allow the named root and proved expected head. An absent or wrong expected head, stale root proof or missing merge check refuses before the fake CLI is called.
  - C47 [B10, B12] (fixture: an enrolled repository with a currently proved root): check one exact proved OID and the original-object global on the same merge invocation. Refuse a missing or misplaced global and additional source operands at admission. A valid invocation admits the committed proof. Use ordinary Git objects.
  - C48 [B7, B10] (fixture: linked worktrees in one enrolled repository with different configured base names): a merge aimed at the destination's configured base requires current exact proof. Refuse an unproved OID and admit the current proof at that base. Admit ordinary same-repository non-base assembly. Keep destination refs fixed during these admission checks.
  - C49 [B7, B10] (fixture: an active task, linked destinations and ordinary Bash directory dispatch): require a separate call when the preceding change leaves the relative destination unresolved. Cover direct and explicit builtin dispatch. A known directory, a provable no-op or an explicit absolute destination preserves the valid route. A proved, active singleton can use a relative destination after a no-op. Observe admission only.
  - C50 [B7, B10] (fixture: a base caller without an active task, a proved base merge and a separate non-base assembly): the proved base merge with a read-only companion admits. The ordinary assembly requires start both alone and alongside a proved merge. Observe each admission without running Git merge.
  - C51 [B7] (fixture: an active task and a same-repository non-base assembly): the destination is identifiable with Git pagination and the active task can start the assembly. A caller without a valid task still needs start. Observe admission only.
  - C52 [B10] (fake: GitHub CLI, fixture: a proved root and expected head): allow the named root as the sole operand after the option terminator. Treat every token after the terminator as positional and refuse more than one before invoking the fake.

### Wave 8

#### Task 8: Verify descendant usage and both distribution entry points
- contract: shape.md ## Design, Usage projection and Test strategy
- files: plugins/pd/floor/facts.py, plugins/pd/floor/tokens.py, plugins/pd/floor/tree.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_tree_usage.py, plugins/pd/floor/tests/test_floor_installed_pd.py
- uses: plugins/pd/floor/guard.py, plugins/pd/floor/tests/conftest.py, plugins/pd/floor/tests/test_floor_standalone.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/floor/tests/test_floor_tree_usage.py plugins/pd/floor/tests/test_floor_installed_pd.py -k 'c24 or c25 or c53 or c54 or c55' --junitxml=agent_sandbox/junit/tree-installation.xml`
- junit: agent_sandbox/junit/tree-installation.xml
- test cases:
  - C24 [B11] (fixture: local transcripts for root, child and grandchild): supply own measured usage 10, 7 and 5. Report root 22 and child 12. Supply distinct cache reads and total them separately. Reread and duplicate transcript response leave the counts unchanged. A gap in the grandchild keeps the known counts and marks both sums incomplete. Superseding the grandchild preserves its usage once in the ancestor spent totals and excludes it from live totals. The new task reports zero live usage, and its spent total includes the predecessor's usage and gap.
  - C25 [B7, B8, B9, B10, B12] (fixture: installed pd and copied standalone Floor): use named child start, independent done, parent integration and root merge cases from C10, C13, C18 and C22. Compare their named JUnit results and require both wrappers to admit the current proved root OID and refuse the stale one, with the same task IDs. Run C2's passing singleton control in both setups. Verify retains the full wrapper suites.
  - C53 [B3, B5, B11] (fixture: synthetic usage, an exact native projection, and a child cap with an issued freeze): publish a measured section, export the accepted record, and use that exact version for a native decision. The protected Token use section refuses a user edit. With the freeze issued, leave a local draft and add a measurement. Tokens reports fresh counts and an explicit publication deferral. The local draft and accepted registry stay byte-for-byte intact, and the original receipt still permits its one operation. After the cap is consumed, persist the fresh section through the normal command. A repeated read of the same figures publishes nothing and preserves existing completion for unchanged work.
  - C54 [B3, B11] (fixture: an accepted projection and an imported record with duplicate Token use sections): a native edit adding an empty duplicate refuses before writing. Publish measured usage for the imported record and read one exact fresh Token use section. Preserve surrounding record sections.
  - C55 [B11] (fixture: an initialized managed root and a child before the installation inventory exists): a managed report marks own, live and spent counts incomplete. After the first registered SessionStart inventories the existing branches, the same known counts remain incomplete with their before-installation gap.

### Verify

Run the proving commands at the integrated head and the repository QA battery. Verify the case map against B1–B12 and exercise both distribution paths with identical task records.

Verify cycle 1 corrects diagnostic propagation, current recorded proof, unique managed check names, effective merge destinations, and managed status fields. The existing guard and task-tree fixtures cover a readable diagnostic at lookup failure, repeated current independent proof, reopening after an ineligible result, independent sibling proof, distinct check identities, linked-worktree admission, and unambiguous status publication and repair. Managed status validation uses `record.py`. Singleton records retain their existing parser behavior.
