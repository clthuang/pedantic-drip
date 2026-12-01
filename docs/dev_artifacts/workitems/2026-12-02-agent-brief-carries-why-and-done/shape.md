# Shape: Every delegated agent gets the why and the definition of done

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

### Goals

- **Every brief states its purpose and its finish line.** Every agent that pd hands part of a work item to is told two things:
  - **the why:** the work item's `### Goals`, plus the plan's `## Why` when the item sits on a roadmap;
  - **the definition of done:** the expectations its work is judged against.

  The agent reads both as written in the committed files. Source: the owner's first principle, "every agent is clear on the why and the definition of done of the delegated task" (`docs/dev_artifacts/brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md`, decision@2026-12-02 00:28+08:00).
- **No work starts without a stated why.** Criteria and the express mini-spec refuse a work item that has none. This is the rigor floor's "a clear why and a measurable definition of done, checked before work starts" (decision@2026-12-02 00:34+08:00).

### Non-goals

- **Principles and a default constitution** have their own roadmap item, `default-constitution-and-goals-statement`.
- **Decision records** have their own roadmap item, `decision-records-for-every-decision`.
- **Calvin on each prompt a workflow builds at run time** is not part of this item. A workflow run can't stop for the brief's author to answer questions. Calvin covers the committed files a brief points to (`shape.md` at Criteria, `plan.md` before execution) and this item's own brief changes.
- **The Clarify-stage fanouts,** `research-fanout` and `rca-fanout`, are left alone. No work item exists when they run, and each already passes its source file (`plugins/pd/workflows/research-fanout.js:29`, `plugins/pd/workflows/rca-fanout.js:30`).

### User stories

- As an implementer agent, I read why my task exists and which expectations it serves, so the choices I make inside the contract serve the goal and not only the test.
- As a fixer, I know which expectations a fix must keep true, so I don't trade one for another.
- As the owner, I can trust that every agent pd starts was told the why and the definition of done, without reading its prompt.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases.

B1: implement-tasks in plan mode -> each implementer prompt names `<shape> ### Goals` as the why, and tells the agent to read, in `<shape> ## Requirements`, each expectation its task's test cases cite
B2: implement-tasks, a fix cycle in plan mode -> the fix prompt carries the same why and expectation lines as B1
B3: implement-tasks in express mode -> the implementer prompt and the fix prompt both name the mini-spec's `Why:` line and its expectation lines
B4: verify-change, the fixer -> its prompt names `<shape> ### Goals` as the why, and `<shape> ## Requirements`' expectations as what every fix must keep true
B5: a work item named on a roadmap plan's `workitem:` line -> the prompts in B1 to B4 also name that plan's `## Why`
B6: a work item on no roadmap -> the prompts in B1 to B4 carry no plan line, and the run proceeds
B7: `phase-gate.sh specify` on a `shape.md` whose `### Goals` is missing, empty or still the template's placeholder line -> exit 1, and the message names `### Goals`
B8: `phase-gate.sh express` on a mini-spec with no non-empty `Why:` line -> exit 1, and the message names `Why:`
B9: on a pd work item's branch, an Agent tool dispatch whose prompt has no non-empty `Why:` line or no non-empty `Done when:` line -> refused, and the message names each missing label
B10: on a pd work item's branch, an Agent tool dispatch whose prompt has both lines -> allowed
B11: on a branch that is not a pd work item's branch, any Agent tool dispatch -> allowed, with no message
B12: the dispatch check itself fails, for example it can't read the work item -> the dispatch is allowed, and a warning names the failure

### Scope

- **In:**
  - the agent prompts `implement-tasks.js` and `verify-change.js` build;
  - the `specify` and `express` checks in `phase-gate.sh`;
  - a `Why:` line in the express mini-spec's format;
  - a check on Agent tool dispatches made on a work item's branch;
  - the docs that state the mini-spec format and the dispatch rules.
- **Out:**
  - everything the Non-goals name;
  - prompts that workflow scripts send through `agent()` other than those in B1 to B4;
  - work items already past `specify`: B7 applies at a work item's next `specify` exit, and nothing is migrated.

### Edge cases and must-nots

- **A test case citing an expectation that no longer exists** is already a `pd-lint` error (`plugins/pd/scripts/pd-lint:879`), so B1 adds no handling of its own.
- **A `### Goals` that only repeats the title** passes B7. Whether a why is clear is calvin's question at Criteria, not a script's.
- **Must not paste the goals or the expectations into a prompt.** Prompts point to the committed file and name the ids. Avoids: a restated copy that drifts from the file (project CLAUDE.md, "Author-restated literals drift across artifacts"), and briefs that overflow an agent's context.
- **Must not refuse an Agent dispatch outside a pd work item's branch.** Avoids: pd's hooks run in every repository and session, so a refusal there would block unrelated work (B11).
- **Must not let a failing dispatch check block work.** Avoids: one broken hook stopping every dispatch in a session (B12).
