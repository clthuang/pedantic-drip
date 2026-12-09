# Shape: Apply Floor checks across the task tree

## Requirements

### Goals

- Apply start and done checks to the task doing the work, and make root merge eligibility depend on current proof for its task tree.
- Keep lineage, structural changes, cap responses and token totals observable in the task records.

### Non-goals

- The Method's rules for selecting agents and assessments, the fresh-agent probe harness, and retirement of existing workflow stages belong to their roadmap items.

### User stories

- As an executor, I can identify the child task whose definition of done governs my edit and find its parent after a split.
- As a parent, I can judge the combined work and reopen a child whose work needs revision.
- As the owner, I can see where the work split, why it stopped at a bound, and how much usage each task and its descendants incurred.

### Expectations

The [root Floor contract](../2026-12-03-floor-checks-and-bounds-on-every-task/shape.md) defines the existing start, done, merge, result and event terms. A child is a task linked to one parent in its tree. The affected ancestor chain consists of the child's parent and each parent above it, through the root.

B1: Split a task down into two children and reload the task store -> both children name that parent, the parent names both children, and the decision log identifies them in the split.

B2: Apply a valid change of each permitted kind -> revise and narrow update the named task's contract at its existing position, split down creates children, split sideways creates siblings under the parent, redesign updates the named ancestor, and supersede links the replacement to the work it replaces. Prior records and the reason for the operation remain traceable.

B3: Request an unknown operation or an operation that would create a missing parent, a second parent, or a cycle -> Floor refuses it with the reason and reports the last complete tree.

B4: Two writes target the same starting tree, or one writer is interrupted during a structural change -> a later read reports one consistent set of links and entries. Interrupted changes are either complete or absent, and a competing request based on stale state gets a refusal.

B5: The third failed round reaches a cap -> capture the task and its current tree state in a commit before cap response. A requested cap operation without that freeze is refused. Once frozen, a response that passes the tree invariants applies one permitted operation with a decision entry.

B6: A split would extend a task at the configured depth cap -> Floor stops the split and records the escalation. A corresponding valid split below the cap succeeds.

B7: Edit a file attributed to a child whose record lacks a required start field, with a valid root record in the same tree -> installed Floor refuses the edit and identifies the child's missing field. A comparable edit attributed to a sibling with a valid contract passes.

B8: A child seeks `done` using only its executor's passing result for a check without a command -> installed Floor refuses completion for lack of independence. A passing independent result after the child's last edit allows completion when the other checks pass.

B9: Children pass their own checks but the parent's combined-work check fails -> the parent's check records a failure and its completion is refused. A passing combined-work check for the current child revisions permits completion when the other checks pass. A successful combine identifies the children whose work was checked.

B10: A descendant is edited or reopened after its ancestors passed their combined-work checks -> Floor reopens the affected completed ancestors and refuses a root merge until the root is done on current proof. A sibling outside that ancestor chain retains its own completion.

B11: The root, child and grandchild have 10, 7 and 5 measured tokens of their own -> the root reports 22 and the child 12. Repeating the read leaves the totals equal. An incomplete descendant makes the affected totals visibly incomplete, with the known counts still reported.

B12: Run the start, independent done and root merge cases through installed pd and the Floor-only setup, with the same task records -> both configurations give the same decisions. Include a valid root-only record as a passing control.

### Scope

- **In:** task lineage, the single store and writer, the six operations, caps and freeze, parent integration and reopen behavior, measured usage roll-up, and the installed entry points. The [roadmap's task-tree item](../../plans/2026-12-02-principle-driven-problem-solving-every.md#order) sets this boundary.
- **Out:** per-task token budgets and the Method's selection of who assesses a cap. The [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision) assign those separately.

### Edge cases and must-nots

- An unreadable or inconsistent active task reference cannot grant a descendant the authority of its root.
- The parent's combined-work check covers the exact current child work. A historical passing result cannot make a changed tree eligible to merge.
- The checks report known token usage and gaps even when usage is incomplete.
