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

The [root Floor contract](../2026-12-03-floor-checks-and-bounds-on-every-task/shape.md#expectations) defines start, done, merge, independent results and failed check rounds. A check without a command is judged by its observed result in the task record. Its result is independent when written by the owner or an observed agent outside the task's executors. A check with a command can pass through Floor's own successful execution.

- **Task context.** For an edit, installed Floor resolves the active task in the target project's task context and judges that record. Design pins the representation and lookup. A child has one existing parent in the same tree. A change to a child affects its parent and each ancestor through the root.
- **Tree invariants.** Every child has a reachable root and exactly one parent. Parent links have no cycles. A structural change uses one of the listed operations, identifies its affected records, preserves prior history and respects the depth and freeze rules. Check these before the single writer accepts the change.
- **Current proof.** A parent sets the integration check and records its result against the combined current child revisions. An edit or reopening in that subtree invalidates the earlier completion proof. Reopening changes a task's completion state while preserving its record.
- **Usage.** Own measured tokens, descendant totals and measurement gaps use the root Floor usage evidence. A reported gap means an incomplete total even when part of the token count is known.

B1: Split a task down into two children and reload the task store -> both children name that parent, the parent names both children, and the decision log identifies them in the split.

B2: Apply a change of each permitted kind that passes the tree invariants -> revise records a new approach for the same task, narrow records the reduced contract and what was deferred, split down creates children, split sideways creates siblings under the existing parent, redesign records the new contract for the named ancestor and reopens the affected completion, and supersede links the live replacement to the retained historical record. The decision log identifies the affected tasks and the old records remain readable.

B3: Request an unknown operation, a sideways split at the root, or an operation that would create a missing parent, a second parent, or a cycle -> the operation returns a refusal with the reason and a read of the tree returns the last accepted records and entries.

B4: Two requests rely on the same starting state for records that the first accepted request changes, or the single writer is interrupted during a structural change -> the stale request is refused after the first change and a later read returns the tree and log together. The interrupted change is observable either in full, with its required entry, or absent from both.

B5: The third failed Floor check round reaches a cap -> the task controller records a Git freeze commit identifying the failed round, task and current tree before assessment. Floor refuses a cap operation with missing or stale freeze evidence. A response with a current freeze that passes the tree invariants applies one permitted operation with a decision entry.

B6: A task at the configured maximum depth attempts to split down -> Floor stops the split and records an escalation. Depth is the number of parent links to the root. A valid split one level below the maximum succeeds.

B7: Edit a file attributed to a child whose record lacks a required start field, with a valid root record in the same tree -> installed Floor refuses the edit and identifies the child's missing field. A comparable edit attributed to a sibling with a valid contract passes.

B8: A child seeks `done` using only its executor's passing result for a check without a command -> installed Floor refuses completion for lack of independence. A passing independent result after the child's last edit allows completion when the other checks pass.

B9: Children pass their own checks but the parent's integration check over their combined work fails -> the parent's failed result names the check and the child revisions judged, and Floor refuses parent completion. A passing integration check for the current child revisions permits completion when the other checks pass. A successful combine entry names the children whose work was checked.

B10: A descendant is edited or reopened after its ancestors passed their combined-work checks -> Floor reopens the affected completed ancestors and refuses a root merge until the root is done on current proof. A sibling outside that ancestor chain retains its own completion.

B11: The root, child and grandchild have 10, 7 and 5 measured tokens of their own -> the root reports 22 and the child 12. Repeating the read gives the same totals. A usage measurement gap in the grandchild marks its parent's and root's totals incomplete and reports their known counts.

B12: Run the start, independent done and root merge cases through installed pd and the Floor-only setup, with the same task records -> both configurations give the same decisions. Include a valid root-only record as a passing control.

### Scope

- **In:** task lineage, the single store and writer, the six operations, caps and freeze, parent integration and reopen behavior, measured usage roll-up, and the installed entry points. The [roadmap's task-tree item](../../plans/2026-12-02-principle-driven-problem-solving-every.md#order) sets this boundary.
- **Out:** per-task token budgets and the Method's selection of who assesses a cap. The [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision) assign those separately.

### Edge cases and must-nots

- An unreadable or inconsistent active task reference produces a refusal for an edit that needs an active task. The refusal identifies the lookup problem.
- The parent's combined-work check covers the exact current child work. A historical passing result cannot make a changed tree eligible to merge.
- The checks report known token usage and gaps even when usage is incomplete.
