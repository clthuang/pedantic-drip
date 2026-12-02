# Shape: Every delegated agent gets the why and the definition of done

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

### Goals

- **Every brief names its purpose and its finish line.** Every agent pd dispatches gets a brief carrying two labelled lines:
  - agents dispatched by pd's four workflows;
  - agents the conductor dispatches through the Agent tool while a work item's branch is checked out.

  The two lines:
  - **`Why:`** points to the why. For a work item, that is its `### Goals` (or an express item's `Why:` line), plus the `## Why` of each roadmap plan that lists it. For a Clarify-stage workflow, it is the brainstorm or rca file the run serves. For a conductor dispatch that serves no work item, it is the conductor's own statement of why.
  - **`Done when:`** points to the definition of done: the expectations the agent's result is judged against, by id. An agent with no expectations of its own, such as a reviewer, a merger or a researcher, is instead told the result it must return. The wording comes from the workflow's brief template, or from the conductor for its own dispatches.

  Source: the owner's first principle, "every agent is clear on the why and the definition of done of the delegated task" (`docs/dev_artifacts/brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md`, decision@2026-12-02 00:28+08:00). `### Goals` is where Criteria writes the problem and the owner's goals for a work item.
- **No work item leaves Criteria without a stated why.** `phase-gate.sh` refuses a standard or small work item with no `### Goals`, and an express one with no `Why:` line.
  - **This is the why half of the rigor floor** (decision@2026-12-02 00:34+08:00).
  - **The definition-of-done half already has a check:** every expectation must be shaped `B<n>: <input or action> -> <observable outcome>` (`plugins/pd/scripts/phase-gate.sh:77`). Whether the outcome really is observable and measurable is a question for calvin and the sign-off.
- **Why now.** No failure on record traces back to an agent that lacked the why, and no log holds a `defect` entry that could show one either way. Two things drive this item:
  - **the owner's principle;**
  - **a verified gap:** an implementer in plan mode is never pointed at `## Requirements` (`plugins/pd/workflows/implement-tasks.js:45-47`).

  B1 to B13 show that the lines exist. Whether they change outcomes can't be measured on its own, because nothing records a baseline. The roadmap's `autonomy-trial-on-uncut-problem`, and the `defect` entries `decision-records-for-every-decision` traces back to decisions, will show whether delegation works as a whole, not this item's share of it.

### Non-goals

- **Principles and a default constitution:** the roadmap item `default-constitution-and-goals-statement`.
- **Decision records:** the roadmap item `decision-records-for-every-decision`.
- **The independent check against the definition of done:** it exists today. The merger re-runs each task's proof (`plugins/pd/workflows/implement-tasks.js:60`), and Verify reviews the whole branch. `small-problems-run-as-one-node` keeps it for work done as one node.
- **The task breakdown** is written by the conductor into `plan.md`, working from `shape.md`. `split-status-for-oversized-tasks` adds breakdowns that executors propose, and those executors get these briefs.
- **Judging what the conductor's own lines say.** B10 checks only that both lines exist, because a script can't judge their content. The conductor writes them under the workflow-transitions skill's dispatch rule.

### User stories

- As an implementer, my brief's `Why:` line points me to the goals, and its `Done when:` line to the expectations my test cases cite. I can check my choices against the goal, not only the test.
- As the verify-change fixer, my `Done when:` line names every expectation, so no fix trades one away for another.
- As the owner, I can trust that every agent pd's workflows start, and every agent the conductor dispatches on a work item's branch, was handed both lines, without my reading the prompt. B13's fail-open case is the one exception, and it is shown as a warning.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases.

Terms used below:
- **`<shape>`:** the work item's `shape.md`, by its path from the repository root, as the workflows already receive it (`args.shape`).
  - **Workflow arguments:** the conductor derives them from committed files (`plugins/pd/skills/workflow-transitions/SKILL.md:38`). For B5 it adds the paths of the plans that list the item.
  - **Conductor dispatches:** these point to the file in the checkout the agent works in.
- **A brief template:** the fixed wording of a prompt inside a workflow script, such as the string constants at `plugins/pd/workflows/implement-tasks.js:45-61`.
- **A work item's branch:** the branch checked out in the session's working directory is `workitem/<id>`, and `<pd_artifacts_root>/workitems/<id>/README.md` exists there.
- **Points to:** names the file's path. Where the target is part of the file, it also names that part's section heading, its labelled line's label, or both. It then gives the ids of any expectations. Beyond those names, it copies no text from the file.
- **A labelled line:** a line whose first non-space characters are the label (`Why:` or `Done when:`), with at least one more non-space character after the label on the same line.

B1: implement-tasks in plan mode, each agent it dispatches (implementer, fix, merger) -> the prompt has a `Why:` labelled line pointing to `<shape> ### Goals` and a `Done when:` labelled line; the implementer's and fix prompts' `Done when:` line points to `<shape> ## Requirements` with the ids of the expectations their task's test cases cite
B2: implement-tasks in express mode, each agent it dispatches (implementer, fix, merger) -> the prompt has a `Why:` labelled line pointing to `<shape> ## Requirements` `Why:` and a `Done when:` labelled line; the implementer's and fix prompts' `Done when:` line points to `<shape> ## Requirements` with the mini-spec's expectation ids
B3: verify-change, each agent it dispatches (reviewers, QA, fixer) -> the prompt has a `Why:` labelled line pointing to `<shape> ### Goals` (for express, to `<shape> ## Requirements` `Why:`) and a `Done when:` labelled line; the fixer's `Done when:` line points to `<shape> ## Requirements` with every expectation id `<shape>` defines
B4: research-fanout and rca-fanout, each agent they dispatch -> the prompt has a `Why:` labelled line pointing to the file the run serves (`args.source`) and a `Done when:` labelled line
B5: a work item listed on one or more roadmap plans' `workitem:` lines -> every `Why:` line in B1 to B3 also points to each such plan's `## Why`, whatever the plan's status
B6: a work item on no roadmap -> the `Why:` lines in B1 to B3 name no plan, and the run proceeds
B7: `phase-gate.sh specify` on an open work item (any status but done or abandoned) whose `shape.md` has no `### Goals`, or holds no list item before the next heading other than the template's own `- <what this work item achieves>` (`plugins/pd/templates/shape.md:9`) -> exit 1, and the message names `### Goals`
B8: `phase-gate.sh express` on an open express work item whose `## Requirements` has no `Why:` labelled line -> exit 1, and the message names `Why:`
B9: `pd-lint` over a done or abandoned work item that has no `### Goals` or no `Why:` line -> no error about either (as done items already skip the verify gate, `plugins/pd/scripts/pd-lint:371-372`)
B10: on a work item's branch, an Agent tool dispatch whose prompt lacks a `Why:` labelled line or a `Done when:` labelled line -> refused, and the message names each missing label
B11: on a work item's branch, an Agent tool dispatch whose prompt has both -> allowed
B12: the checked-out branch's name isn't `workitem/<id>`, or it is and no README for that id exists -> any Agent tool dispatch is allowed, with no message
B13: the check can't finish, because git can't report the branch, the README exists but can't be read, or the check errors -> the dispatch is allowed, and a warning naming the failure is shown to the conductor in the session

### Scope

- **In:**
  - every agent prompt pd's four workflows build (`implement-tasks.js`, `verify-change.js`, `research-fanout.js`, `rca-fanout.js`);
  - the `specify` and `express` checks in `phase-gate.sh`, and `pd-lint`'s exemption for done and abandoned items;
  - a `Why:` line in the express mini-spec's format;
  - a check on Agent tool dispatches made on a work item's branch;
  - the docs that state these: the specifying skill's express section, `templates/shape.md`, and the dispatch rules in the workflow-transitions skill;
  - **calvin, under the owner's ruling** (decision@2026-12-02 09:38+08:00) that it runs on every document a brief points to, and on the briefs' own fixed wording:
    - this item's brief templates: their wording is pinned in `## Design`, and calvin reads it there before the review call;
    - a roadmap plan's `## Why`: the brainstorming skill's promotion step gains a calvin pass on it, and this roadmap's `## Why` gets one then;
    - a brainstorm or rca file before a fanout reads it: the brainstorming and root-cause-analysis skills gain a calvin pass before launching their fanout.

    `shape.md` (at Criteria) and `plan.md` (before execution) are already covered.
- **Out:**
  - everything the Non-goals name;
  - calvin on the express mini-spec, which `small-problems-run-as-one-node` adds. Until then, an express item's `Why:` line gets no calvin;
  - calvin on what a workflow writes during a run, such as failure reports and findings (the owner's ruling);
  - migrating open work items. In this repository none is active besides this one (pd-status, 2026-12-02), and every existing `shape.md` has a real `### Goals` item. An active item in another project that lacks one fails B7 at its next check, and the fix is to add the goals.

### Edge cases and must-nots

- **A conductor dispatch for something outside the work item,** such as an unrelated exploration on its branch, still needs both lines. This is intended: the owner's principle covers every agent and "the delegated task".
- **Agents a workflow dispatches normally can't dispatch agents of their own.** `/pd:init` proposes a spawn depth of 1 (`plugins/pd/scripts/pd-init:47`). In a project that allows deeper spawning, a task-worktree agent's own dispatches run on a `pd/<id>/task-<n>` branch, so B12 lets them through unchecked. That is a known gap.
- **If workflow agents pass through Agent tool hooks,** B1 to B4 make sure B10 never refuses them.
- **B10 starts working in a session** once the installed pd is a release that includes this item. The installed copy is the GitHub release.
- **A test case citing no expectation can't happen.** `pd-lint` requires each case's `[B<n>]` tag (`plugins/pd/scripts/pd-lint:323-327`) and fails a cited id that `shape.md` doesn't define (`:361-362`). It runs at every commit, including `plan.md`'s before Execute.
- **A `### Goals` that only repeats the title** passes B7. Whether a why is clear is calvin's question at Criteria, not a script's.
- **Must not quote the goals or the expectations into a prompt.** Prompts point to them. Avoids: a restated copy that drifts from the file (project CLAUDE.md, "Author-restated literals drift across artifacts").
- **Must not refuse a dispatch outside a work item's branch** (B12). Avoids: pd's hooks run in every repository and session, so a refusal there would block unrelated work.
- **Must not let a failing check block work** (B13). Avoids: one broken hook stopping every dispatch in a session.
