# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-ii, the owner's rulings and the Definition of done;
- **audit:** the blind audit's two principles, in the roadmap's note@2026-12-02 22:29+08:00;
- **capped loop:** principles 11 and 13 of `docs/workflow-principles.md`;
- **essay:** `docs/workflow-principles.md`, including the amendments merged in PR #54;
- **secretary:** today's depth rules, `plugins/pd/commands/secretary.md:21`.

**This item's place in 1a.** The owner's scope decisions are recorded in log.md at 2026-12-03 04:15, 09:50 and 10:25 +08:00.
- **1a-i, `floor-checks-and-bounds-on-every-task`:** the root Floor checks and task record format, merged in PR #53. The record format names the sizes, stages and decision log entry kinds.
- **`amend-essay-for-one-agent-tasks-and-capped-loops`:** the essay's hand-off and capped-loop rules, merged in PR #54.
- **1a-ii, this item:** the method's text extends the published essay. Its expectations check that agents can use the text to act.
- **1a-tree, `floor-checks-across-the-task-tree`:** the mechanical Floor for children, combined work, the depth cap and the freeze before an assessment.
- **1a-iii, `method-probes-gate-the-trial`:** checks that agents following the method do what it says. A probe failure reopens this item.

Whether the method works is for 1a-iii and the trial to show. The trial's own tests stay in the roadmap's Definition of done.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

The owner judges this exposure at sign-off and again at merge review, when the method's examples are visible.

### Goals

The method covers the clauses listed under B1, and this document fixes two of them so that the method can't set its own bar:
- **Minimum depth for security and data-migration work.** The minimum is `medium`, with all five stages. Principle 2 also calls for full depth for schema migrations, changes across many files, unfamiliar domains and tasks whose success criteria cannot be stated as observable outcomes.
- **The depth cap:** when 1a-tree refuses a split at its cap, the method calls for stopping that split and recording an escalation.

### Non-goals

- **Root and task-tree Floor:** checks, mechanical stops and bounds, and task record formats.
- **Essay amendments:** the approved rules are inputs to the method.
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
- **The method:** the files named in Design that installed pd ships beside the essay.
- **The version under check:** one commit containing the method, the essay it extends and its applicable Floor record format. B1 to B3 must pass on that same version.
- **Independent reviewer:** an agent who did not author any part of the method under check.

**The clauses the method covers.**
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
  - K9: after a failure, apply the sizing rules to the scope the failure exposed. Split within the permitted bounds when that scope exceeds the chosen size;
  - K10: apply principle 1's hand-off for the actual planner and executor roles. One agent uses the task contract with parent-authored cases. Different agents use a separate plan hand-off.
- **K11-K15, splitting and combining:**
  - K11: when a task stops splitting;
  - K12: stop the refused split and record an escalation at the depth cap;
  - K13: each split gets its own record;
  - K14: the parent verifies and runs QA on the children's combined work against the parent's definition of done;
  - K15: the parent pushes back when a child's work needs changes.
- **K16-K17, the capped-loop rule:**
  - K16: a third clarity-check cycle with a blocker stops the loop for an independent assessment of scope and one permitted breakdown when responsibilities can separate;
  - K17: a pre-code review or post-code fix cap stops work for an independent assessment of scope, design and approach. Follow the essay's limits on the resulting operation and repeat-cap escalation.
- **K18-K19, the audit:**
  - K18: non-convergence is a split signal (audit principle 1);
  - K19: root cause before instance, so a fix covers the class or backlogs it (audit principle 2).

B1: an independent review of the version under check -> a review entry in log.md identifies the commit and confirms usable instructions for each of K1 to K19. Across the entire method, all guidance agrees with the essay, adds to it, is usable without pd and uses record values from the Floor format. Each example has a stated synthetic source drawn from an ordinary fixture or invented task, with no named project or trial material. Any missing clause or violation leaves B1 open. (roadmap: the 1a-ii list and delta; essay, principle 5; audit; capped loop)

B2: a search of the method's files at the version under check for the pattern `/pd:|pd:[a-z]|plugins/pd` -> 0 matches in each file. The search can be repeated independently of the reviewer. B1 also checks for steps that depend on pd without a literal reference. (roadmap: the trial's method arm runs without pd loaded)

B3: calvin, run in report mode on the version under check -> its latest cycle read that commit and found no blocker-severity row, within 3 cycles. (roadmap: calvin reads the method before the trial; capped loop)
- **Blocker:** a question an agent following the method would have to guess the answer to.
- **The count:** the first Calvin report on the method's text starts the count for B3. Criteria reviews have their own count (decision@2026-12-03 09:50+08:00).
- **A revision after a clean cycle:** it needs a further review scoped to the change within the same count. If all three cycles are spent, the new revision stays unapproved and the log records the spent count.
- **At the cap:** record the independent assessment and its outcome under principle 11. The version remains unapproved. A permitted operation with passing invariants can proceed under principles 11 and 13.

B4: a change after this item closes as done to a method file, an essay rule it relies on or a Floor record value it uses -> the item that makes the change reopens Method with a backward `phase` entry in Method's log.md. B1 to B3 run again on the new version, and B3 starts a new count of three scoped to the change. (roadmap: a failed trial test sends the work back to 1a)

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it beside the essay. The trial's method arm copies both into the clean room.
- **Out:**
  - the essay and the root and task-tree Floor mechanics;
  - 1a-iii's harness and probes. No task in this item's plan touches their files;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **The author revises the text after a Calvin cycle:** the revision becomes the version under check for B1 to B3.
- **B1's review reaches its cap:** the independent assessment covers the item's scope, design and approach under principle 11.
- **Floor renames a record value the method uses after this item closed:** B4 applies as soon as the value changes.

**Must-nots.**
- **The method adds guidance for applying the essay.** Cite an existing rule where agents need it (B1).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B1, B2). Calvin isn't a pd component.
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven (B1, K6).
- **Use synthetic examples with stated provenance.** Build criteria and examples from the listed sources and toy tasks. The owner reviews the disclosed exposure at sign-off and, with the examples present, at merge review.
