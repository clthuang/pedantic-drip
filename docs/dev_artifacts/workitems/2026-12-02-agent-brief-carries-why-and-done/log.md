<!-- Append-only history of 2026-12-02-agent-brief-carries-why-and-done. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-02 09:38+08:00 decision
Q: where should calvin run? (Calvin cycle 1, rows 11, 13 and 38. Options: every handed-over document; also every prompt a workflow builds at run time; the parts written during a run only.)
A (user, verbatim): "Every handed-over doc (Rec.)"

## 2026-12-02 09:38+08:00 review calvin cycle 1 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-agent-brief-carries-why-and-done/calvin-cycle-1.md (42 rows, 18 blockers).
- **To the owner:** rows 11, 13 and 38, answered by the decision above. Calvin runs on every document a brief points to, never on what a run writes. Calvin on the express mini-spec goes to small-problems-run-as-one-node.
- **Resolved by revision:**
  - **One label pair for every brief:** `Why:` and `Done when:` pointer lines in every prompt the two workflows build, and in every Agent dispatch. This settles rows 1, 2, 4, 17, 19, 29, 31 and 34.
  - **Terms defined:** `<shape>`, a work item's branch, points to, and a line with text (rows 18, 26, 28 and 32).
  - **The placeholder pinned** to `plugins/pd/templates/shape.md:9` (row 25).
  - **Express:** the why is a `Why:` line in `## Requirements`, which the fixer also points to (rows 21, 22 and 23).
  - **Plans:** every plan that lists the item, whatever its status (row 24).
  - **Smaller fixes:**
    - "reads" became "points to" (row 5);
    - committed files are cited at workflow-transitions:38 (row 6);
    - the actor is `phase-gate.sh` (rows 7 and 9);
    - the warning is shown to the conductor in the session (row 33);
    - the docs are named (row 35);
    - B8 applies from merge (row 36);
    - the overflow claim was dropped (row 39);
    - refusing an unrelated dispatch is stated as intended (rows 30 and 42).
- **Answered from evidence:**
  - Row 8: the definition-of-done half is already checked (`plugins/pd/scripts/phase-gate.sh:77`).
  - Row 10: the ancestors' definitions of done are the work item's expectations a task's cases cite (B1); a roadmap has only a Why (B4); principles go to default-constitution-and-goals-statement.
  - Row 12: workflows take no user input during a run, and the brief's author, the conductor, isn't in the run.
  - Row 14: brainstorm and rca items aren't work items.
  - Rows 20 and 37: `pd-lint` requires each case's `[B<n>]` tag and the cited id (`pd-lint:327`, `:879`), at every commit.
  - Row 27: no other work item is active (pd-status).
  - Row 40: the merger's proof re-run (`plugins/pd/workflows/implement-tasks.js:60`) and Verify.
  - Row 41: the conductor writes plan.md; split-status-for-oversized-tasks covers executor-proposed breakdowns.
- **Answered by the Why now line:** rows 3, 15 and 16. There is no recorded failure; the reasons are the owner's principle and the gap at `implement-tasks.js:45-47`.

