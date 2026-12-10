# Shape: Apply Floor checks across the task tree

## Requirements

### Goals

- Apply start and done checks to the task doing the work, and make root merge eligibility depend on current proof for its task tree.
- Let a caller inspect lineage, structural changes, cap responses and token totals in the task records and check results.

### Non-goals

- Method owns agent and assessment roles. The [roadmap](../../plans/2026-12-02-principle-driven-problem-solving-every.md) assigns fresh-agent probes and workflow retirement to later work items.

### User stories

- As an executor, I can identify the child task whose definition of done governs my edit and find its parent after a split.
- As the agent acting for the parent task, I can judge the combined work and reopen a child whose work needs revision.
- As the project owner, I can read the decision log to see each split or escalation and the usage report to see measured tokens for each task and tree.

### Expectations

The [root Floor contract](../2026-12-03-floor-checks-and-bounds-on-every-task/shape.md#expectations) defines start, done, merge and failed check rounds. At done, Floor executes each listed command check and uses its exit code. For a check without a command, the observation hook must have recorded the identity of the result writer. That writer counts as independent when it is the project owner or an observed agent outside the recorded executors of the work checked. A result without an observed writer does not count.

- **Task context.** For a guarded file action on a non-task-record file, the Floor start hook resolves the active task bound to the target worktree. Design pins how that binding names a task. A child has one existing parent in its tree. The affected chain for a child begins at its parent and includes each ancestor through the root.
- **Tree invariants.** Every child has a reachable root and exactly one parent. Parent links have no cycles. The single writer checks the requested operation, affected records, preserved history and depth before accepting changes. For a cap response it also checks the freeze. Several callers may submit requests to that writer.
- **Current proof.** The parent's agent sets the integration check over the combined child work. Its result follows the same independence rule: when the check names a command, Floor executes it. Otherwise its recorded writer must be independent of the work checked. The result identifies the child records and observed work it checked. A later Floor-observed edit to a non-task-record file attributed to a child, a reopening or a replacement in the checked subtree invalidates the corresponding ancestor completions. Floor reopens those completions and retains the prior proof as history.
- **Freeze.** Before assessment the cap caller records a Git freeze commit identifying the capped task, failed round and tree state. The request supplies that commit. Floor refuses the operation when any of the three differs from the state under assessment.
- **Usage.** Own measured tokens, descendant totals and measurement gaps use the root Floor usage evidence. A reported gap means an incomplete total even when part of the token count is known.

B1: Split a task down into two children and reload the task store -> both children name that parent, the parent names both children, and the decision log identifies them in the split.

B2: Apply a change of each permitted kind that passes the tree invariants -> revise records a new approach for the same task, narrow records the reduced contract and what was deferred, split down creates children, split sideways creates siblings under the existing parent, redesign records the new contract for the named ancestor and reopens that task and its completed ancestors, and supersede links the live replacement to the retained historical record. The decision log identifies the affected tasks and the old records remain readable.

B3: Request an unknown operation, a sideways split at the root, or an operation that would link a child to an absent parent, give it a second parent, or create a cycle -> Floor returns a refusal with the reason and a read returns the last accepted records and entries.

B4: Two requests rely on the same starting state for records that the first accepted request changes, or the single writer is interrupted during a structural change -> the stale request is refused after the first change and a later read returns the tree and log together. The interrupted change is observable either in full, with its required entry, or absent from both.

B5: The third failed Floor check round reaches a cap -> the caller records the freeze before assessment. Floor refuses a cap operation with missing or stale freeze evidence. A response with a current freeze that passes the tree invariants applies one permitted operation with an entry in the affected task's decision log.

B6: A task at the configured maximum depth attempts to split down -> Floor stops the split and records an escalation. Depth is the number of parent links to the root. A valid split one level below the maximum succeeds.

B7: Edit a file attributed to a child whose record lacks a required start field, with a valid root record in the same tree -> installed Floor refuses the edit and identifies the child's missing field. A comparable edit attributed to a sibling with a valid contract passes.

B8: A child seeks `done` using only its executor's passing result for a check without a command -> installed Floor refuses completion for lack of independence. A passing independent result after the child's last edit allows completion when the other checks pass.

B9: Children pass their own checks but the parent's integration check over their combined work fails -> the parent's failed result identifies the check and the child work judged, and Floor refuses parent completion. Passing independent integration proof for the current child work permits completion when the other checks pass. The parent's decision log records the successful combine and the children whose work was checked.

B10: Floor observes a child edit to a non-task-record file, a reopening or a replacement after ancestors passed their combined-work checks -> Floor reopens the completed ancestors in that chain and refuses a root merge until the root is done on current proof. A sibling outside that chain retains its own completion.

B11: The root, child and grandchild have 10, 7 and 5 measured tokens of their own -> the root reports 22 and the child 12. Repeating the read gives the same totals. A usage measurement gap in the grandchild marks its parent's and root's totals incomplete and reports their known counts.

B12: Run the start, independent done and root merge cases through installed pd and the Floor-only setup, with the same task records -> both configurations give the same decisions. Include a valid root-only record as a passing control.

### Scope

- **In:** task lineage, the single store and writer, the six operations, caps and freeze, parent integration and reopen behavior, measured usage roll-up, and the installed entry points. The [roadmap's task-tree item](../../plans/2026-12-02-principle-driven-problem-solving-every.md#order) sets this boundary.
- **Out:** per-task token budgets and the Method's selection of who assesses a cap. The [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision) assign those separately.

### Edge cases and must-nots

- An unreadable or inconsistent active task reference makes the start hook refuse a guarded Write, Edit or NotebookEdit of a non-task-record file and identify the lookup problem.
- The parent's integration result is tied to the exact child work the check observed.
- The checks report known token usage and gaps even when usage is incomplete.

## Design

### Architecture

```mermaid
flowchart LR
    Hook[Floor tool hooks] -->|Task binding| FactStore[Repository facts]
    CLI[pd-floor] -->|Task binding| FactStore
    Hook -->|Named merge candidate| Reader[Existing shell command reader]
    FactStore -->|Tree transaction| Tree[Managed task tree]
    Hook -->|Managed checks| Checks[Floor checks]
    CLI -->|Managed checks| Checks
    Checks -->|Tree transaction| Tree
    CLI -->|Tree operation| Tree
    CLI -->|Usage projection| Tokens[Token measurements]
    Tokens -->|Tree transaction| Tree
```

### Contracts

```text
modules: plugins/pd/floor/facts.py
Task binding: resolve the facts directory and lock using the target repository's Git common directory. The existing floor_checks setting still controls hook activation. The shared local Git key pd.floorTaskTree is unset or on. On requires a readable registry, shared by linked checkouts. Other values or lookup failures refuse the managed lookup. A registered root or any floor/ binding selects managed lookup even with the key unset. A valid workitem/<id> with no entry in a readable enabled registry is an eligible initializer; ordinary managed start still refuses until its root exists. An ordinary unregistered root in an unenrolled repository uses the existing singleton path.
A managed root uses workitem/<id>, including its existing pd/<id>/task-N aliases for start and edit observation. Only the workitem branch identifies a root commit for done and merge. A child uses floor/<root-id>/<node-slug> and immutable ID root-id/node-slug. Use the existing date-prefixed root ID and slug pattern; unknown, retired and malformed managed bindings are unreadable. Resolve task.md in the existing workitems/<task-id>/ location, including both ID components for a child.
```

```text
modules: plugins/pd/floor/tree.py
Tree transaction: task-trees.json in the existing repository fact-store directory is a document with format (1) and roots (map of root task IDs). A root has revision, max_depth and nodes. A node has parent (null at the root), replaced_by (null while live), canonical Markdown record, record_version, work_version, completion, prior records, observed evidence and check rounds. Derive children from parent edges. Read, validate, compare the expected revision, and publish the next document once under the existing repository lock. Each publish advances the affected root revision. Preserve every allocated ID and the historical record, proof and usage. Refuse an unknown node, invalid scope, nonexistent parent, cycle, duplicate ID, invalid freeze, or revision mismatch without publishing. The managed topology, decision log and proof use this snapshot together.
Enrollment: under the same lock, create an empty registry if the shared key is unset and the registry is absent, then set the shared key on. Reuse an existing valid registry on retry. With the shared key already on, an absent or unreadable registry refuses enrollment and ordinary operations. Initialization adds one previously absent root to a readable enabled registry, with an explicit maximum depth and parseable open record. Only that command may create the root. Check completeness when starting work.
Tree operation: revise or narrow the source, split down from it, split sideways under its parent, redesign the source or its ancestor, or supersede a non-root source under the same parent. A split allocates new immutable IDs. Narrow keeps the deferred scope in the entry. Supersede moves live children to the replacement and keeps the old node readable. The caller's active task is the request source. When a split exceeds the maximum number of parent links, publish one escalation with the refusal and keep the topology. In the same publication for any accepted change, invalidate completion wherever the work, contract or set of live children changed, and reopen those nodes and their ancestors. An unchanged sibling keeps its completion.
The request object has revision (integer), operation (revise, narrow, split-down, split-sideways, redesign or supersede), source and target (full task IDs), and reason (nonempty text). Revise, narrow and redesign add record (Markdown), and narrow adds deferred (nonempty text). Splits add children (two or more {id, record} objects) with target equal to the source for a down split or its parent for a sideways split. Supersede adds replacement ({id, record}), with target equal to the source. Import only new open contracts and retain the writer-owned history. Refuse fields outside the operation's schema.
Freeze: completing three failed rounds publishes a pending cap for the task and check. The workflow reads that pending cap and current revision, creates an empty Git commit on the capped task's canonical branch with one Floor-Tree-Freeze trailer (JSON containing task, check, round and revision), and registers that commit before dispatching the assessor. Validate its full OID against the current bound head, its one-parent unchanged tree, and its exact trailer. Publish the receipt with the new revision and retain the issued OID. Check the pending caps of the source and every node whose own contract, parent or live child set would change. An affected cap must be consumed in the same publication as its single accepted operation. The request must name that capped task as its source and supply its issued freeze_commit, still bound to the current revision and head. Refuse competing caps, stale or already consumed evidence, and release by an ordinary assessment or result write. A stale freeze requires taking the current state through the same pre-assessment step.
The self-checking creation command validates the supplied task ID, head and tree revision against the bound task under the registry lock before writing. It takes the tree of the expected commit and advances only the bound canonical ref using the expected old OID. The staged and unstaged source stay as they were. If publication fails after Git advances, the cap stays pending. The existing registration command can issue the exact commit while its pre-publication revision remains current.
```

```text
modules: plugins/pd/floor/guard.py, plugins/pd/floor/checks.py
Managed checks: read the canonical record for start and proof. An exported checkout task.md has a reserved floor_record_version field. For a native change, compare its before bytes to the current projection and keep the observed tool call's node, repository, version and predicted after bytes. At post, require the same binding, exact after bytes and unchanged canonical version. Publish the permitted record change and writer together. A full Write of the current projection may refresh a missing or stale copy without recording a result. The snapshot writer owns done, structural and cap entries. Results and decision history are append-only. A missing or failed observation cannot create a result. The owner CLI uses the same writer and existing owner-only boundary.
Edit observation: retain the selected node from PreToolUse for native file and Bash actions. Publish an observed edit, work version change and ancestor invalidation together. An explicit reopen or a change to the start or check contract invalidates that task and its completed ancestors. Preserve historical proof and an unrelated sibling's completion.
Failed check rounds: serialize managed done admission and publication for the same task with a task-specific lock. Keep the registry writer available for other task work while the check command runs. Check the full proposed native result batch before the file tool writes and recheck it under the writer lock before publication. A batch may end at the third admitted failure. A batch with later results refuses as a whole. A current failed required command archives any current completion and reopens the affected chain in the same snapshot as its failed-round audit.
Integration: each managed completion identifies a clean canonical branch commit and its work version. The checkout may contain its unstaged record projection. A node with live children needs an integration check and each child's current completed commit. Verify each is an ancestor of the clean parent commit under test. Git cleanliness, ancestry and CLI integration checks use the original object view so the checked source matches the recorded OID. A basis contains the exact check definition, parent commit and work version, and each live child's ID, completed commit and completion version. For a command check, capture that basis before running in the parent checkout and revalidate under the lock before recording the outcome. For a recorded integration result, the reviewer obtains the basis before review and includes its digest in the result note as basis=<digest>. Verify that same basis under the lock at publication and again at done. Apply the existing writer independence rule across the checked subtree, including the parent's own work. Failure names the check and basis. Publish successful completion and combine in one transaction. An absent assembled revision, stale result, or changed work refuses completion.
Merge: require the managed root to have current completion, the same committed Git head and current checked descendants, plus the existing review, QA and security checks. A managed local base merge supplies one full proved Git commit OID and uses the original Git object view during execution. At admission, resolve the OID to exactly one registered root's current workitem branch and verify its proof. An unknown or ambiguous OID, mutable branch operand, child or alias refuses. Preserve the exact OID and original-object option in the command that executes. A plain GitHub merge names the root branch and passes its full proved OID with --match-head-commit.
```

```text
modules: plugins/pd/floor/shell.py
Named merge candidate: retain the current plain-text command grammar. Pass the local invocation's source operands and Git globals to the guard. A managed local base merge requires the --no-replace-objects global before merge. Identify the effective destination worktree and read its configured base before granting the same-repository non-base assembly exemption. Keep the candidate's Git or GitHub origin and the GitHub --match-head-commit value. Require that value for a managed GitHub merge. Keep the existing pd-floor self-checking admission: enrollment runs in owner setup, and tree init and tree apply validate the target, registry and write themselves. An unregistered managed root with a readable registry can run tree init without a start record; missing enabled state is a context refusal.
Admission context: refuse a managed merge that depends on a relative destination after an earlier directory change leaves its effective directory unresolved. Diagnose that it needs a separate call. Grant the no-task exemption only when each merge in the call passes its own merge check and any companion calls are read-only. Ordinary non-base assembly relies on the caller's normal start check. An active task may use destination-neutral pagination for that assembly. The GitHub option terminator leaves all following arguments positional.
```

```text
modules: plugins/pd/floor/pd-floor, plugins/pd/floor/tokens.py
Tree CLI: pd-floor tree enable enrolls the repository once via the explicit owner CLI. pd-floor tree init --max-depth N --record FILE initializes the bound root. pd-floor tree show returns the bound tree as JSON, or its current task.md projection with --record. pd-floor tree basis CHECK emits the current integration basis and its digest for independent review. pd-floor tree freeze CHECK --create --task TASK --head OID --revision N creates and registers the empty commit for the expected bound task, head and tree revision. pd-floor tree freeze CHECK COMMIT registers an already-created commit. pd-floor tree apply FILE takes a revision, one named operation, source, target, reason and that operation's record or child inputs, plus freeze_commit when the writer requires it. Keep existing CLI exit 0 on success and 1 on refusal, naming the task and reason; the hook uses its current exit 2. A depth refusal reports its published escalation. Keep task-specific done and owner result/log routes.
Usage projection: pd-floor tokens reads one captured lineage and one transcript catch-up, reusing existing response deduplication. It reports own, live-subtree and spent totals (known and cached counts, gap flag), and writes their managed Token use projection. Recognize managed branches in the initial branch inventory and transcript branch decoder. Aggregate an ID once per reported total. Spent includes the retained historical work in the captured lineage. A gap in any contributor makes the affected total incomplete.
A replacement's spent total includes its retained predecessors. Ancestor totals count each task ID once. Managed measurement publication uses the existing tree writer and repository lock. Only changed Token use text advances the accepted record and root versions. Usage does not change work version or completion. If any node in the queried root has a pending cap, return the fresh measured section with a projection-deferred diagnostic for a changed section and preserve the accepted snapshot and freeze receipt. An unchanged section succeeds without a write. Export the accepted version through tree show --record and preserve local checkout drafts.
The managed writer produces one Token use section and consolidates duplicate headings from an older accepted record. Compare the protected heading count and contents in native edits. Before the installation inventory exists, the report preserves known counts and marks them incomplete. The first registered SessionStart establishes the normal inventory.
```

### Decisions and risks

- Keep managed structural writes and proof in one publish point. `facts.append_to` is a separate file append and `write_text_atomically` replaces one path (`facts.py:190–217`). A multi-file write sequence would leave a child without its linked decision on interruption.
- Use a disjoint branch namespace for children. Today's `facts.branch_task_id` deliberately collapses internal executor branches to the root (`facts.py:14–17,62–76`). Reinterpreting that namespace would change both active-task and historical transcript attribution.
- Observe results and work through the current hook, then write them to the managed snapshot. `post_file` currently resolves the task after execution while Bash carries the PreToolUse selection (`guard.py:297–315,362–378,411–429`). Carry that identity through the managed file path too.
- Keep proof membership live and usage membership historical. Superseding a node invalidates combined proof for its former position. It does not erase its spent usage or permit the replacement to reuse its branch identity.
- Use committed Git ancestry to establish which completed child work entered a parent checkout. Check IDs and counters without an assembled commit could accompany a command that saw none of that work. Use the current GitHub expected-head flag to pin the merge candidate; its contract is shown by `gh pr merge --help`.

| Risk | Evidence | Check |
|---|---|---|
| A partial or stale tree write publishes half a split. | B1, B3 and B4. | Reader sees the old or new snapshot, including the matching decision entry. |
| A cap is released independently of the topology operation. | Current assessment-round handling at `checks.py:61–72`. | B5 checks the ordered freeze hand-off, rejects unissued and stale receipts, and verifies one consumption. |
| Registry loss is treated as first enrollment or a singleton task. | Current target-context refusal at `guard.py:213–217`. | B7 and B12 prove first initialization and distinguish an enrolled repository with missing state from an unenrolled singleton. |
| An installed child decision uses a valid root record. | Existing root-only resolver at `facts.py:62–76`. | B7/B8 assert the named child and a valid sibling through real wrappers. |
| A stale record export overwrites concurrent proof. | Current native-write snapshot at `guard.py:304–315`. | B7/B8 refuse a stale projection at admission and publication and preserve the accepted record and writer. |
| Passing integration covers absent or changed child work. | B9 and B10 and current command execution at `checks.py:119–120`. | Refuse an unassembled parent and a stale reviewer basis. Recheck a completed parent after an added sibling or grandchild edit. |
| Git executes a changed root branch after approving its old proof. | Current checks run before the original command at `guard.py:282–290`. | Advance the source branch between admission and the local merge. Git still merges only the proved OID. |
| Usage drops a retired or unreadable descendant. | B11 and branch attribution at `tokens.py:146–151`. | Check exact repeated totals and an incomplete descendant. Include the retained prior task in spent usage. |

### Test strategy

- Use pytest with `--junitxml`; use disposable repository fixtures with benign task records and proof commands. Exercise the public transaction, one-writer interruption and stale-state cases, and the real installed and standalone wrapper entry points.
- Register the new scenarios in the installed replay list and use the existing standalone suite. Test independent child completion and positive and negative parent integration through real wrappers. Include the unassembled checkout, a stale review submitted through native and owner routes, an added sibling after combine, a retained sibling completion, and a valid singleton root.
- Use the repository's disposable Git and home fixtures. Under Git 2.54.0, the proof fixtures cover a clean followed by a dirty checkout, present and absent local child ancestry, exact branch refs including a same-named tag, linked worktrees, and a correctly attributed freeze versus an ordinary commit. Verify the local merge with the full OID and a source branch that advances after admission. Use the existing fake GitHub CLI pattern for the expected-head case. Exercise process interruption before and after snapshot replacement. Observe red and green for each task at its authored check.
