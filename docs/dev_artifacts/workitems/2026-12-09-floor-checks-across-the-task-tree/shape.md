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
Task binding: extend the current target checkout resolver. The managed flag is a repository setting visible to each participating target checkout; malformed values are unreadable. The existing floor_checks flag still controls whether Floor runs. floor_task_tree: on requires a readable managed tree. A recognized child branch or existing registered root also selects the managed path, including in a linked checkout without the opt-in setting. A lookup error never selects the singleton path. The root has its existing workitem/<id> branch and internal pd/<id>/task-N aliases. A managed child binds through floor/<root-id>/<node-slug>; its immutable task ID is root-id/node-slug. Validate both components, and resolve a live task before granting access. A malformed, unknown or retired child binding is unreadable and cannot fall through to the root. An unregistered root without the managed setting retains the existing singleton record and branch contract.
Resolve the facts directory and lock with the target repository's Git common directory. Calls already operating in the target repository may keep the cwd default.
```

```text
modules: plugins/pd/floor/tree.py
Tree transaction: task-trees.json in the existing repository fact-store directory. The file has format (1) and roots (map of root task IDs). A root has revision, max_depth and nodes. A node has parent (null at the root), replaced_by (null while live), record (canonical Markdown), record_version, work_version, retained prior records and observed events. Each successful publish advances the root revision. Use the same repository lock; read and validate the entire document, build the next value, and publish it once with the existing atomic replace helper. Missing or malformed managed state is unreadable. A root entry contains its depth limit, tree revision, immutable node IDs, one parent edge per node, the live/retired distinction, canonical Markdown record text, accepted decision history, and observed work/check revisions used by managed Floor. Derive children from parent edges. Keep historical node IDs and evidence. No task record or log in a checkout is a second authoritative copy.
For a change requiring a matching revision, compare inside the lock before applying it. Reject an unknown root or node, a revision conflict, absent parent, cycle, invalid scope, reuse of an ID, or an invalid cap receipt with the reason and no published partial change. Process concurrently submitted structural requests serially. An observed edit is attached to the node selected before dispatch and invalidates the current affected chain, including when a different task changed during the call.
Tree operation: initialize one root at depth zero with an explicit maximum depth and a starting Markdown record. Apply one of revise, narrow, split down, split sideways, redesign, supersede. The request names the source, affected task and expected tree revision. Revise and narrow keep identity; narrow records what was deferred. Split down uses the selected task as parent; split sideways uses its existing parent. Redesign replaces the source task or selected ancestor contract and reopens that task and completed ancestors relying on its proof. Supersede retains a non-root source and links the live successor under the same parent, with a new immutable ID. Move its live children with the replacement in the same transaction. The root identity is fixed to its existing work-item branch; a root change uses redesign. Prior proof and usage stay attributed to the historical node. The owner’s scope choice is an input; the writer validates structural invariants. When a split exceeds the configured depth, publish the escalation entry without creating the child.
For cap response, a Git commit reachable from the initiating branch carries one Floor-Tree-Freeze trailer containing the JSON object task, check, round and revision. The identifiers come from the canonical failed record and current tree. A commit message carries the receipt without a source edit changing the frozen work. Compare that proof against the frozen task and current tree under the lock. Apply one permitted operation and record the cap release in the same transaction. A free-form decision/assessment entry cannot release a managed cap. The trusted workflow collects a new freeze before commissioning another assessment. No per-task token budget.
```

```text
modules: plugins/pd/floor/guard.py, plugins/pd/floor/checks.py
Managed checks: select and read the canonical record through the task binding. Use existing start and independent completion rules for that task. Only the checked completion operation can publish done proof. A parent's completion also requires current completions for its live children. A task.md in its checkout is an editable proposal. Native record writes are observed against the PreToolUse node identity and record version; accept their permitted record changes and observed writer in one transaction. A stale projection or changed binding cannot overwrite accepted state. A missing-observation or failed write cannot create an independent result. Existing decision entry kinds remain parseable; structural and cap events in the managed history are authored by the tree writer.
Edit observation: retain the node selected at PreToolUse for file and Bash actions. Store the edit with that task and reopen the completed ancestor chain in the same publication. Preserve old proof and the state of unrelated siblings. An explicit reopen or structural replacement triggers the same ancestor invalidation.
Integration and merge: the parent sets an integration check over the exact current live child work. Store the check identity, child IDs and work/completion versions and the combined parent work observed. For an observed result, apply the existing independent-writer policy to the union of executors whose work was judged. If a command is specified, capture the basis before execution and revalidate it under the lock when accepting the result. The failed result carries the checked IDs and versions. Parent completion and the combine event publish together only on current independent proof. Root merge requires current completion and existing review, QA and security checks for the named root. If the binding or basis cannot be established, refuse that candidate. Existing GitHub merge grammar stays bounded by its current evidence.
```

```text
modules: plugins/pd/floor/pd-floor, plugins/pd/floor/tokens.py
Tree operation entry: pd-floor tree init --max-depth N --record FILE initializes the bound root. pd-floor tree show returns the tree snapshot as JSON; --record returns the bound task's Markdown. The caller can put that record in its checkout for a guarded edit. pd-floor tree apply FILE takes JSON with revision, operation, source, target and the operation's record or children inputs, plus freeze_commit for a cap response. Exit 0 means the published operation succeeded. Exit 2 names the refusal, including a depth refusal whose committed outcome is the escalation entry. Use the same binding and error contract as the installed hooks. Keep the existing explicit owner result/log path and attribute its managed write in the same transaction. The existing done and refusal routes remain task-specific.
Usage projection: reuse transcript catch-up and response deduplication once, and aggregate the own measurement for each ID in the captured lineage once. Recognize managed branches in the initial branch inventory and transcript branch decoder. Preserve known counts, cached counts and gap flags. Include retained historical work in attributable spent usage and distinguish it from the live subtree. A gap in any contributor makes the affected total incomplete.
```

### Decisions and risks

- Keep managed structural writes and proof in one publish point. `facts.append_to` is a separate file append and `write_text_atomically` replaces one path (`facts.py:190–217`). A multi-file write sequence would leave a child without its linked decision on interruption.
- Use a disjoint branch namespace for children. Today's `facts.branch_task_id` deliberately collapses internal executor branches to the root (`facts.py:14–17,62–76`). Reinterpreting that namespace would change both active-task and historical transcript attribution.
- Observe results and work through the current hook, then write them to the managed snapshot. `post_file` currently resolves the task after execution while Bash carries the PreToolUse selection (`guard.py:297–315,362–378,411–429`). Carry that identity through the managed file path too.
- Keep proof membership live and usage membership historical. Superseding a node invalidates combined proof for its former position. It does not erase its spent usage or permit the replacement to reuse its branch identity.

| Risk | Evidence | Check |
|---|---|---|
| A partial or stale tree write publishes half a split. | B1, B3 and B4. | Reader sees the old or new snapshot, including the matching decision entry. |
| A cap is released independently of the topology operation. | Current assessment-round handling at `checks.py:61–72`. | B5 checks the exact freeze and refuses free-form cap release. |
| An installed child decision uses a valid root record. | Existing root-only resolver at `facts.py:62–76`. | B7/B8 assert the named child and a valid sibling through real wrappers. |
| Old integration proof survives changed work. | B9 and B10 and the current merge entry at `checks.py:206`. | Require exact child revisions. Refuse stale root merge after a grandchild edit and preserve sibling completion. |
| Usage drops a retired or unreadable descendant. | B11 and branch attribution at `tokens.py:146–151`. | Check exact repeated totals and an incomplete descendant. Include the retained prior task in spent usage. |

### Test strategy

- Use pytest with `--junitxml`; use disposable repository fixtures with benign task records and proof commands. Exercise the public transaction, one-writer interruption and stale-state cases, and the real installed and standalone wrapper entry points.
- Register the new scenario in the installed replay list and use the existing standalone suite. Exercise the same installed decisions for an invalid child contract, independent child result, failed integration and stale ancestor completion. Keep a passing sibling and a valid singleton root as controls.
- Avoid external services in tests. Only real Git fixture repositories and localized file writes are needed. Observe red and green per case before marking the relevant task complete.
