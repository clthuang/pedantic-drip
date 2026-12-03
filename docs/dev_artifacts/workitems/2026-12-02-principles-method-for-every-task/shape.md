# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-ii, the owner's rulings and the Definition of done;
- **audit:** the blind audit's two principles, in the roadmap's note@2026-12-02 22:29+08:00;
- **capped loop:** decision@2026-12-03 00:55+08:00 in log.md;
- **essay:** `docs/workflow-principles.md`, which the method extends;
- **secretary:** today's depth rules, `plugins/pd/commands/secretary.md:21`.

**This item's place in 1a.** The owner split 1a in three (decision@2026-12-03 04:15+08:00 and decision@2026-12-03 09:50+08:00):
- **1a-i, `floor-checks-and-bounds-on-every-task`:** the floor checks, the bounds, and the task record's format, including its size labels, stage names and decision-log entry kinds.
- **1a-ii, this item:** the method's text. Its expectations check that the text is well formed and complete.
- **1a-iii, `method-probes-gate-the-trial`:** checks that agents following the method do what it says. A probe failure reopens this item.

Whether the method works is for 1a-iii and the trial to show. The trial's own tests stay in the roadmap's Definition of done.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

A trace shows where an expectation could come from, not that the screenshot didn't shape it. The owner judges that at the sign-off.

### Goals

The method answers to three lists, and this document doesn't restate them:
- the roadmap's 1a-ii list;
- the audit's two principles;
- the capped-loop rule.

Two points are fixed here, so that the method can't set its own bar:
- **The minimum depth for security and data-migration work:** at least `medium`, with all five stage names. That is today's secretary rule, and the method states it in its own words.
- **The depth cap:** the method says what an agent does when 1a-i's depth cap stops a split. The cap's mechanism is 1a-i's.

### Non-goals

- **1a-i's part:** the floor checks, the bounds' mechanism, the capped loop's mechanical stop, the decision log's minimum, and the task record's format.
- **1a-iii's part:** the probe harness and the probes.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, restating its tests, and whether calvin is in its clean room.

### User stories

- As an agent given a task, I can tell from the essay, the method and my task record alone why the task exists, when it is done, how big it is, and whether to split it. 1a-iii's probes test this.
- As 1a-iii's probe writer, I can read from the method which behaviour each rule asks for, in the task record's own terms.

### Expectations

**Terms.**
- **The method:** the text Design places so that installed pd ships it. The essay amendment in Scope isn't part of it. B1 checks the amendment, and B4's calvin run reads it.
- **A section:** a heading of the method and the text up to the next heading.
- **The version under check:** the commit of the method that B1 to B4 read. Every one of them must pass on the same commit.
- **A writer:** an agent whose commit changes the method (`git log` on its file). The reviewer in B1 is none of them.

B1: the version under check, reviewed by a reviewer who isn't a writer -> the review entry in log.md carries two tables (roadmap: the delta, the 1a-ii list; essay, principle 5; audit; capped loop):
- **The sections table,** one row per section. Its columns:
  - the essay principle the section extends, or "new";
  - each sentence that repeats an essay sentence, with that essay line;
  - each step the section sends to a pd skill, command or agent;
  - each example that names a project other than pedantic-drip.
- **The coverage table,** one row per clause of the roadmap's 1a-ii list, per audit principle, and for the capped-loop rule and the two fixed points in Goals. Each row quotes the method sentence that says what an agent does for it.

The item passes B1 when all of these hold:
- **The sections table's last three columns are empty** in every row.
- **Every coverage row quotes a sentence.**
- **The amendment:** the essay's principle 1 section (`### 1.`) holds the amendment in Scope. The reviewer quotes it and says whether it says what Scope says.

B2: the version under check, searched with `grep -cE '/pd:|pd:[a-z]|plugins/pd'` -> 0 matches. B1's pd-step column catches any step the search misses. (roadmap: the trial's method arm runs without pd loaded)

B3: the version under check, beside 1a-i's task record format as merged on main -> the run passes when all of these hold (roadmap: 1a-i's task record is the one the checks, the probes and the trial read; essay, principle 5):
- **One home:** the method names 1a-i's format as the home of the size labels, stage names and decision-log entry kinds, and lists none of them itself.
- **Backticks:** it writes each one it uses in backticks.
- **No other labels:** every backticked word that isn't a file path or a command is in 1a-i's lists.

B4: calvin, run in report mode on the version under check and the amended essay section -> a cycle with no blocker-severity row, within 3 cycles. (roadmap: calvin reads the method before the trial; capped loop)
- **Blocker:** a question an agent following the method would have to guess the answer to.
- **The count:** it starts at this re-scope's first cycle; earlier caps don't count (decision@2026-12-03 09:50+08:00).
- **At the cap:** the capped-loop rule applies: a holistic review of this item's scope, then a breakdown into smaller work items, by topic, each with its own criteria. This item then closes with a `decision` entry naming them.

B5: any change to the method's text after B1 to B4 have passed, whatever its cause (a probe failure, a trial failure, or 1a-i renaming a label) -> this item reopens, and B1 to B4 run again on the new version. Calvin starts a new count of 3, scoped to the change. (roadmap: a failed trial test sends the work back to 1a)

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it beside the essay. The trial's method arm copies both into the clean room.
  - **One amendment to the essay's principle 1:** when one agent both plans and executes a task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they're different agents.
- **Out:**
  - 1a-i's checks, bounds and record format. B3 runs once 1a-i's format is merged on main;
  - 1a-iii's harness and probes. No task in this item's plan touches their files;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A calvin cycle that revises the text:** that revision becomes the version under check, and B1 to B3 read it.
- **B1's review failing three times:** the capped-loop rule's review branch: an assessment of this item's scope, design and approach.
- **1a-i renaming a label after this item closed:** B5.

**Must-nots.**
- **The method repeats no essay sentence.** One fact gets one home (B1).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B1, B2). Calvin isn't a pd component.
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven (B1's coverage of the roadmap's stage bullet).
- **No expectation or example is drawn from the trial's problems,** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set. B1 flags examples that name another project, item 2's transcript grep backs the ids, and the owner judges the rest at the sign-off.
