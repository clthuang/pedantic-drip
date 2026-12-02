# Shape: Every delegated agent gets the why and the definition of done

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

### Goals

- **Every brief names its purpose and its finish line.** Every agent pd dispatches while a work item's branch is checked out gets a brief carrying two labelled lines. That covers the conductor's dispatches through the Agent tool and those the `implement-tasks` and `verify-change` workflows make.
  - **`Why:`** points to the why: the work item's `### Goals`, or an express item's `Why:` line in `## Requirements`. It also points to the `## Why` of each roadmap plan that lists the work item.
  - **`Done when:`** points to the definition of done: the expectations the agent's result is judged against, by id. A dispatch with no expectations of its own, such as an exploration or a review, states the result the conductor asks for in the conductor's own words.

  Source: the owner's first principle, "every agent is clear on the why and the definition of done of the delegated task" (`docs/dev_artifacts/brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md`, decision@2026-12-02 00:28+08:00). `### Goals` is where Criteria writes the problem and the owner's goals for a work item.
- **No work item leaves Criteria without a stated why.** `phase-gate.sh` refuses a standard or small work item with no `### Goals`, and an express one with no `Why:` line.
  - **This is the why half of the rigor floor** (decision@2026-12-02 00:34+08:00).
  - **The other half is already checked:** every expectation must name an observable outcome (`plugins/pd/scripts/phase-gate.sh:77`).
- **Why now.** No failure on record traces back to an agent that lacked the why, but pd's logs only hold work already cut down to fit pd. Two things drive this item:
  - **the owner's principle;**
  - **a verified gap:** an implementer in plan mode is never pointed at `## Requirements` (`plugins/pd/workflows/implement-tasks.js:45-47`).

### Non-goals

- **Principles and a default constitution:** the roadmap item `default-constitution-and-goals-statement`.
- **Decision records:** the roadmap item `decision-records-for-every-decision`.
- **The independent check against the definition of done:** it exists today. The merger re-runs each task's proof (`plugins/pd/workflows/implement-tasks.js:60`), and Verify reviews the whole branch. `small-problems-run-as-one-node` keeps it for work done as one node.
- **Calvin's scope, as the owner ruled** (decision@2026-12-02 09:38+08:00). Calvin runs on every document a brief points to:
  - `shape.md` at Criteria;
  - `plan.md` before execution;
  - the express mini-spec, which `small-problems-run-as-one-node` adds;
  - the brief templates whenever they change. This item's templates get calvin at its own Plan stage.

  It doesn't run on what a workflow writes during a run, such as failure reports and findings.
- **The task breakdown** is written by the conductor into `plan.md`, working from `shape.md`. `split-status-for-oversized-tasks` adds breakdowns that executors propose, and those executors get these briefs.
- **The Clarify-stage fanouts,** `research-fanout` and `rca-fanout`. They serve brainstorm and rca items, which aren't work items, and each already passes its source file (`plugins/pd/workflows/research-fanout.js:29`, `plugins/pd/workflows/rca-fanout.js:30`).

### User stories

- As an implementer, my brief's `Why:` line points me to the goals, and its `Done when:` line to the expectations my test cases cite. I can check my choices against the goal, not only the test.
- As a fixer, my `Done when:` line names every expectation, so no fix trades one away for another.
- As the owner, I can trust that every agent pd starts on a work item got a brief with both lines, without reading the prompt. Whether the lines are any good is for calvin (on the templates) and Verify to judge.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases.

Terms used below:
- **`<shape>`:** the work item's `shape.md`, by its path from the repository root, as the workflows already receive it (`args.shape`). The workflows derive their arguments from committed files (`plugins/pd/skills/workflow-transitions/SKILL.md:38`).
- **A work item's branch:** the branch checked out in the session's working directory is `workitem/<id>`, and `<pd_artifacts_root>/workitems/<id>/README.md` exists there.
- **Points to:** names the file's path and the section heading, and for expectations, their ids. It quotes no text from the file.
- **A line with text:** the label, then at least one non-space character on the same line.

B1: implement-tasks in plan mode, each agent it dispatches (implementer, fix, merger) -> the prompt has a `Why:` line with text that points to `<shape> ### Goals`, and a `Done when:` line with text; the implementer's and fix prompts' `Done when:` line names the ids of the expectations their task's test cases cite
B2: implement-tasks in express mode, the implementer and fix prompts -> a `Why:` line pointing to the `Why:` line in `<shape> ## Requirements`, and a `Done when:` line naming the mini-spec's expectation ids
B3: verify-change, each agent it dispatches (reviewers, QA, fixer) -> the prompt has a `Why:` line pointing to `<shape> ### Goals` (for express, to the `Why:` line), and a `Done when:` line with text; the fixer's `Done when:` line names every expectation id in `<shape> ## Requirements` as what each fix must keep true
B4: a work item listed on one or more roadmap plans' `workitem:` lines -> every `Why:` line in B1 to B3 also points to each such plan's `## Why`, whatever the plan's status
B5: a work item on no roadmap -> the `Why:` lines in B1 to B3 name no plan, and the run proceeds
B6: `phase-gate.sh specify` on a `shape.md` whose `### Goals` is missing, or holds no list item before the next heading other than the template's own `- <what this work item achieves>` (`plugins/pd/templates/shape.md:9`) -> exit 1, and the message names `### Goals`
B7: `phase-gate.sh express` on a mini-spec whose `## Requirements` has no `Why:` line with text -> exit 1, and the message names `Why:`
B8: on a work item's branch, an Agent tool dispatch whose prompt lacks a `Why:` line with text or a `Done when:` line with text -> refused, and the message names each missing label
B9: on a work item's branch, an Agent tool dispatch whose prompt has both -> allowed
B10: on any other branch, including `workitem/<id>` with no README for that id -> any Agent tool dispatch is allowed, with no message
B11: on a work item's branch, the check can't finish (git fails, a file can't be read, the check errors) -> the dispatch is allowed, and a warning naming the failure is shown to the conductor in the session

### Scope

- **In:**
  - every agent prompt `implement-tasks.js` and `verify-change.js` build;
  - the `specify` and `express` checks in `phase-gate.sh`;
  - a `Why:` line in the express mini-spec's format;
  - a check on Agent tool dispatches made on a work item's branch;
  - the docs that state these: the specifying skill's express section, `templates/shape.md`, and the dispatch rules in the workflow-transitions skill.
- **Out:**
  - everything the Non-goals name;
  - migrating work items already past `specify`. None is active besides this one (pd-status, 2026-12-02). B6 applies to every work item at its `specify` exit, and B8 applies from this item's merge.

### Edge cases and must-nots

- **A dispatch for something outside the work item,** such as an unrelated exploration made on its branch, still needs both lines. This is intended: the owner's principle covers every agent and "the delegated task".
- **A test case citing no expectation can't happen.** `pd-lint` requires each case's `[B<n>]` tag and that the cited id exists (`plugins/pd/scripts/pd-lint:327`, `:879`). It runs at every commit, including `plan.md`'s before Execute.
- **A `### Goals` that only repeats the title** passes B6. Whether a why is clear is calvin's question at Criteria, not a script's.
- **Must not refuse an agent a workflow dispatches.** Avoids: a workflow run dying partway. Whether workflow agents pass through Agent tool hooks at all is a question for the design to probe.
- **Must not quote the goals or the expectations into a prompt.** Prompts point to them. Avoids: a restated copy that drifts from the file (project CLAUDE.md, "Author-restated literals drift across artifacts").
- **Must not refuse a dispatch outside a work item's branch** (B10). Avoids: pd's hooks run in every repository and session, so a refusal there would block unrelated work.
- **Must not let a failing check block work** (B11). Avoids: one broken hook stopping every dispatch in a session.
