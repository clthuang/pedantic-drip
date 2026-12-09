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
