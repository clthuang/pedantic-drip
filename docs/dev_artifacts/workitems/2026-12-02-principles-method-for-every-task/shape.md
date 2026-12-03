# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-ii, the owner's rulings and the Definition of done;
- **audit:** the blind audit's two principles, in the roadmap's note@2026-12-02 22:29+08:00;
- **capped loop:** decision@2026-12-03 00:55+08:00 in log.md;
- **essay:** `docs/workflow-principles.md`, which the method extends.

**This item's place in 1a.** The owner split 1a in three (decision@2026-12-03 04:15+08:00 and decision@2026-12-03 09:50+08:00):
- **1a-i, `floor-checks-and-bounds-on-every-task`:** the floor checks, the bounds, and the task record's format, including its size labels, stage names and decision-log entry kinds.
- **1a-ii, this item:** the method's text.
- **1a-iii, `method-probes-gate-the-trial`:** shows, before the trial, that agents following the method behave as it says. A probe failure sends the method back here.

The trial's own tests stay in the roadmap's Definition of done.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

No mechanism backs this. The trace at the end of each expectation, read at the sign-off, is the check that none draws on the screenshot.

### Goals

What the method teaches an agent. 1a-iii's probes test the behaviour, and the expectations below test the text.
- **The task contract:** the why, the measurable DoD, the principles and examples the task works from, and clarifying upward when any is missing.
- **Size judged by explicit rules,** with a minimum depth for security and data-migration work that comes from outside the method.
- **Each stage's objective and check,** with the check's cases never written by the stage's executor.
- **When a task stops splitting,** and how a parent checks its children's combined work and pushes back.
- **A check that keeps failing leads to an assessment, not another round:**
  - **after calvin:** a review of the task's scope and a breakdown;
  - **after review or QA:** a review of the scope, the design and the approach.
- **The fix stage's objective is the class, not the instance** (audit, principle 2).

### Non-goals

- **1a-i's part:** the floor checks, the bounds, the capped loop's mechanical stop, the decision log's minimum, and the task record's format.
- **1a-iii's part:** the probe harness and the probes.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, restating its tests, and whether calvin is in its clean room.

### User stories

- As an agent given a task, I can tell from its contract and the method alone why it exists, when it is done, how big it is, and whether to split it.
- As 1a-iii's probe writer, I can read from the method which behaviour each rule asks for, in the task record's own terms.

### Expectations

B1: the method's final version, reviewed section by section by a reviewer who didn't write it -> the review entry in log.md carries a table, one row per section of the method. Each row has three columns: the essay principle the section extends (or "new"), "restates" when the section adds nothing to that principle, and "pd step" when the section sends a step to a pd skill, command or agent. The item passes when all of these hold (roadmap: the delta; essay, principle 5):
- **No row** is marked "restates" or "pd step".
- **Coverage:** every bullet of the roadmap's 1a-ii list, and both audit principles, maps to at least one row.
- **The amendment:** the essay's principle 1 section (`### 1.`) carries the same-task amendment in Scope, and the reviewer quotes it.

B2: the method, searched with `grep -cE '/pd:|pd:[a-z]|plugins/pd'` -> 0 matches. B1's "pd step" column catches any step the search misses. (roadmap: the trial's method arm runs without pd loaded)

B3: the method, searched for each size label, stage name and decision-log entry kind in 1a-i's task record format -> each one appears, spelled as 1a-i spells it, and the method names no other size label or stage name. (roadmap: 1a-i's task record is the one the checks, the probes and the trial read)

B4: calvin, run in report mode on the method's final version -> a cycle with no blocker-severity row, within 3 cycles. A severity is calvin's call, and the roadmap names calvin as the method's reader. (roadmap: calvin reads the method before the trial; capped loop)
- **At the cap:** the capped-loop rule applies to this item: a holistic review of its scope, then a breakdown into smaller work items, each with its own criteria.
- **This item, after a breakdown:** it closes with a `decision` entry naming the items that replace it.

B5: a revision of the method after 1a-iii reports a probe failure -> B1 to B4 run again on the revised version. A pass on an earlier version doesn't count. (roadmap: a failed trial test sends the work back to 1a)

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it. The trial's method arm copies its text into the clean room.
  - **One amendment to the essay's principle 1:** when the planner and the executor are the same task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they differ.
- **Out:**
  - 1a-i's checks, bounds and record format;
  - 1a-iii's harness and probes. The method's executor never edits them;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A method section that both extends a principle and adds a new rule:** its row names the principle, and it isn't marked "restates".
- **1a-i's format renames a label after the method is written:** B3 fails until the method follows.

**Must-nots.**
- **The method doesn't restate the 15 principles.** One fact gets one home (B1).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B1, B2).
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven. 1a-iii's probes test it.
- **No expectation or example is drawn from the trial's problems,** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set. Item 2's transcript grep backs the ids, and the traces back the rest.
