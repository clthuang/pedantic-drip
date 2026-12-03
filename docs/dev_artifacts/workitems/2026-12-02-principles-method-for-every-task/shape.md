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
- **1a-i, `floor-checks-and-bounds-on-every-task`:** the floor checks, the bounds, and the task record's format. The format includes the size labels (`small`, `medium`, `large`), the stage names and the decision-log entry kinds (its draft, commit adacccd5).
- **1a-ii, this item:** the method's text, and three essay amendments. Its expectations check that the text is well formed and complete.
- **1a-iii, `method-probes-gate-the-trial`:** checks that agents following the method do what it says. A probe failure reopens this item.

Whether the method works is for 1a-iii and the trial to show. The trial's own tests stay in the roadmap's Definition of done.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

A trace shows where an expectation could come from, not that the screenshot didn't shape it. The owner judges that at the sign-off, and again at the merge review, where the method's examples are visible too.

### Goals

The method covers the clauses listed under B1, and this document fixes two of them so that the method can't set its own bar:
- **The minimum depth for security and data-migration work:** `medium`, with all five stages. `medium` is the size for which today's `standard` depth runs; the secretary makes standard mandatory for both kinds. The method may add other kinds, as the essay's principle 2 does.
- **The depth cap:** the method says what an agent does when 1a-i's depth cap stops a split. The cap's mechanism is 1a-i's.

### Non-goals

- **1a-i's part:** the floor checks, the bounds' mechanism, the capped loop's mechanical stop, the decision log's minimum, and the task record's format.
- **1a-iii's part:** the probe harness and the probes.
- **1b's part:**
  - full decision records, the owner's question format and one-way doors;
  - who decides at a cap during a run;
  - the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, restating its tests, and whether calvin is in its clean room.

### User stories

- As an agent given a task, I can tell from the essay, the method and my task record alone why the task exists, when it is done, how big it is, and whether to split it. 1a-iii's probes test this.
- As 1a-iii's probe writer, I can read from the method which behaviour each rule asks for, in the task record's own terms.

### Expectations

**Terms.**
- **The method:** the files Design names, which installed pd ships beside the essay. The essay amendments in Scope aren't part of the method, but they are part of the version under check.
- **A section:** a heading of the method and its text up to the next heading. Text above the first heading is a section of its own.
- **The version under check:** one commit. The method's files and the amended essay sections at that commit are what B1 to B3 read, and all three must pass on it.
- **A writer:** an agent that made a commit changing the method's files. The commit's `Claude-Session:` line or author tells writers apart. The reviewer in B1 is none of them.
- **Repeats:** a method sentence repeats an essay sentence when it states the same rule without citing it and adds nothing. A sentence that cites a principle by number and says how it applies to tasks or stages doesn't repeat it.
- **A project:** a repository other than pedantic-drip.

**The clauses the method covers.** Each gets a coverage row in B1.
- **K1-K4, the task contract:**
  - K1: the why;
  - K2: the measurable DoD;
  - K3: the principles and examples the task works from;
  - K4: clarifying upward when any of these is missing.
- **K5-K6, stages:**
  - K5: each stage's objective;
  - K6: each stage's check, whose cases its executor never writes.
- **K7-K10, sizing:**
  - K7: explicit sizing rules;
  - K8: the minimum depth for security and data-migration work, as fixed in Goals;
  - K9: a task that fails is split, rather than trusting its own size judgment;
  - K10: whether the plan reaches the executor as its own hand-off on a small change. The principle 1 amendment covers it.
- **K11-K15, splitting and combining:**
  - K11: when a task stops splitting;
  - K12: what an agent does at the depth cap;
  - K13: each split gets its own record;
  - K14: the parent verifies its children's combined work;
  - K15: the parent pushes back when a child's work needs changes.
- **K16-K17, the capped-loop rule:**
  - K16: calvin not passing after 3 rounds leads to a review of the task's scope and a further breakdown;
  - K17: a review or QA agent not passing after 3 rounds leads to an assessment of the scope, the design and the approach.
- **K18-K19, the audit:**
  - K18: non-convergence is a split signal (principle 1);
  - K19: root cause before instance, so a fix covers the class or backlogs it (principle 2).

The roadmap's last 1a-ii bullet, the delta, is B1's sections table rather than a clause.

B1: the version under check, reviewed by a reviewer who isn't a writer -> the review entry in log.md carries the two tables below and the amendments' quotes. (roadmap: the 1a-ii list, the delta; essay, principle 5; audit; capped loop)

**The sections table,** one row per section. Its columns:
- the essay principle the section extends, or "new" when none fits;
- each sentence that repeats an essay sentence, with that essay line;
- each step the section sends to a pd skill, command or agent, meaning anything under `plugins/pd/` or named `pd:`;
- each example that names a project;
- each size label, stage name or entry kind written as a record value that isn't in backticks, or isn't spelled as in 1a-i's merged format.

**The coverage table,** one row per clause K1 to K19:
- the method sentence, or for K10 the amendment sentence, that says what an agent does for the clause;
- the reviewer's yes or no: does that sentence tell an agent what to do for the whole clause?

**The amendments,** quoted, each with the reviewer's yes or no on whether it says what Scope says.

The item passes B1 when all of these hold:
- **Sections table:** every column after the first is empty in every row.
- **Coverage table:** every row quotes a sentence and has a yes.
- **The amendments:** each has a yes.

B2: the method's files at the version under check, searched with `grep -cE '/pd:|pd:[a-z]|plugins/pd'` -> 0 matches in each file. The search doesn't depend on the reviewer's reading, and B1's pd-step column catches what it misses. (roadmap: the trial's method arm runs without pd loaded)

B3: calvin, run in report mode on the version under check -> its latest cycle read that commit and found no blocker-severity row, within 3 cycles. (roadmap: calvin reads the method before the trial; capped loop)
- **Blocker:** a question an agent following the method would have to guess the answer to.
- **The count:** it starts at the first calvin cycle on the method's text, not on these criteria, and earlier caps don't count (decision@2026-12-03 09:50+08:00).
- **A revision after a clean cycle:** it makes a new version under check, which needs one more cycle scoped to the change, within the same count.
- **At the cap:** the capped-loop rule applies: a holistic review of this item's scope, then a breakdown into smaller work items, by topic, each with its own criteria. This item then closes as abandoned, with a `decision` entry naming the items that replace it.

B4: a change to the method's files or the amended essay sections after this item closed as done, whatever its cause (a probe failure, a trial failure, or 1a-i renaming a label) -> the item that makes the change reopens this one, with a backward `phase` entry in its log.md. B1 to B3 then run again on the new version, and B3 starts a new count of 3, scoped to the change. (roadmap: a failed trial test sends the work back to 1a)

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it beside the essay. The trial's method arm copies both into the clean room.
  - **Essay amendments, in their principles' own sections:**
    - **Principle 1:** when one agent both plans and executes a task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they're different agents.
    - **Principles 11 and 13:** after a check's third failed cycle, an assessment runs first, as the capped-loop rule sets out. What reaches a human is the assessment and its outcome. Who decides on it during a run is 1b's.
- **Out:**
  - 1a-i's checks, bounds and record format. B1's spelling column reads 1a-i's format once it is merged on main;
  - 1a-iii's harness and probes. No task in this item's plan touches their files;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A calvin cycle that revises the text:** the revision becomes the version under check, and B1 and B2 read it.
- **B1's review failing three times:** the capped-loop rule's review branch. The assessment of this item's scope, design and approach ends in a split (B3's closing), a revised design, or a changed approach.
- **1a-i renaming a label after this item closed:** B4.

**Must-nots.**
- **The method repeats no essay sentence.** One fact gets one home (B1).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B1, B2). Calvin isn't a pd component.
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven (B1, K6).
- **No expectation or example is drawn from the trial's problems,** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set. B1 flags examples that name a project, item 2's transcript grep backs the ids, and the owner judges the rest at the sign-off and the merge review.
