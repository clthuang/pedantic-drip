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

## 2026-12-02 09:47+08:00 review calvin cycle 2 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-agent-brief-carries-why-and-done/calvin-cycle-2.md (26 rows, 4 blockers). No row went to the owner. Each one is wording or consistency, or is answered from code.
- **Blockers resolved by revision:**
  - Row 1: B2 now covers the express merger.
  - Row 2: a labelled line is defined as the label first on its line.
  - Row 3: B4 adds both lines to the research-fanout and rca-fanout prompts. Every workflow agent then carries them, so B10 can't refuse one even if workflow agents pass through Agent tool hooks.
  - Row 4: `pd-lint` re-runs earlier gates on every item it lints (`plugins/pd/scripts/pd-lint:366-386`). B7 and B8 now apply to active items only, and B9 exempts done and abandoned items, as the verify gate already is (`:371-372`). Every existing `shape.md` has a real `### Goals` item, and no express item exists (checked 2026-12-02).
- **Minor rows resolved by revision:**
  - Row 6: workflow wording comes from the template.
  - Rows 7 and 8: "points to" is defined, including for a labelled line.
  - Row 9: the fixer story names the verify-change fixer.
  - Rows 10 to 13: calvin's scope moved from Non-goals to Scope. The templates get calvin on their wording pinned in `## Design`. A roadmap plan's `## Why` gets calvin at promotion.
  - Row 14: the Non-goal now says the conductor's lines are checked only for presence.
  - Rows 15 and 16: calvin on the express mini-spec is Out until small-problems-run-as-one-node, and the gap is stated.
  - Row 17: the shape check is told apart from observability.
  - Row 18: B10 starts with the first release that includes it.
  - Row 19: the count is scoped to this repository, and other projects are covered.
  - Row 20: the conductor derives the plan paths into the arguments.
  - Rows 21 and 23: the fanouts are covered, and a conductor dispatch points to the file in the agent's checkout.
  - Rows 25 and 26: the Why now line is rewritten, with where success shows.
- **Answered from evidence:**
  - Row 5: a conductor dispatch's `Why:` line points to the same why, and B10 checks presence only.
  - Row 22: spawn depth 1 (`plugins/pd/scripts/pd-init:47`).
  - Row 24: the citation is now `pd-lint:323-327` and `:361-362`.

## 2026-12-02 09:53+08:00 review calvin cycle 3 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-agent-brief-carries-why-and-done/calvin-cycle-3.md (16 rows, 1 blocker). No row went to the owner.
- **The blocker, resolved by revision:** row 1. B12 now keys on the branch name alone. B13 covers git failing to report the branch, a README that exists but can't be read, and the check itself erroring: all fail open, with a warning.
- **Minor rows resolved by revision:**
  - Row 2: B7 and B8 cover open items, meaning any status but done or abandoned.
  - Row 3: the brainstorming and root-cause-analysis skills gain a calvin pass before their fanout.
  - Row 4: calvin's scope names the briefs' own fixed wording.
  - Rows 5 to 7: "points to" is defined for a whole file, a section, a labelled line, or a section and label together.
  - Row 8: "brief template" is defined.
  - Row 9: a conductor dispatch that serves no work item states its own why.
  - Row 10: the owner story is narrowed to what B1 to B13 cover.
  - Row 11: the plan paths are an addition to the workflow arguments.
  - Row 12: the spawn-depth gap is stated.
  - Row 13: the probe line is dropped.
  - Row 14: "it" is now `<shape>`.
  - Row 15: the defect wording is fixed.
  - Row 16: the item's effect can't be separated from the rest without a baseline, and the shape now says so.

## 2026-12-02 09:53+08:00 capped specify
Deferred: none
Follow-ups: none
Decisions:
- The cycle 3 blocker (row 1) was fixed by revision, but no fourth calvin cycle confirms the fix. Calvin's cap is three cycles, so the owner decides at sign-off.
Assumptions: none


## 2026-12-02 12:34+08:00 decision
Q: criteria signed off?
A (user, verbatim): "no, not quite. Don't get stuck with the current structure. I am trying to simplify the current rigid workflow into something principle based so that agents will automatically discover the same workflow structure when the problem size is right and then scale the workflow appropriate when the problem sizes change. Here are the principles:
- each task should have a clear why and set of measureable, observable and quantifiable DoDs. Qualitative properties should be approximated by some metrics. If the delegated task doesn't have them, then clarify. This is to ensure every task is aligned towards the same goal and at the same is clear of what needs to be delivered at its locality.
- Once there is a clear why and measurables, then the agents needs way to breakdown the problem systematically. Going through design, forming contracts, plan for implementation, impelmentation and then review and validate. Here is where the fractal-like work starts. At each stage, for example, the design stage we need to have an objective such as separation of concerns and still align to the high level goal, clear responsibility of each module, etc., then we execute the design. And so on, the idea that at each stage, we still need to have a clear objective and a way to verify the execution is done as expected. And so on, so that each stage of the probem solving always starts with clearly define the objectives and DoDs and then let agent freely to find the solution. The added constraint is the agents should always operate with principles and example based on either existing principles, existing code or start with the principles before executing. Then this allows the next agent working on the same code base to understand both why and how it was done.

Does this make sense?"

## 2026-12-02 12:34+08:00 decision-2
Q: abandon 2026-12-02-agent-brief-carries-why-and-done? Asked as: what should happen to this work item and the six-item roadmap, given that B1 to B13 check only that `Why:` and `Done when:` lines exist in today's four workflow scripts, plus a dispatch check keyed to `workitem/<id>` branches, which hardens the fixed structure? The options were "Re-cut around principles", "Reframe work item 1 only" and "Reopen the brainstorm".
A (user, verbatim): "Re-cut around principles (Recommended)"
