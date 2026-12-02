# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.**
- **The roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`. Order item 1a-ii, the owner's rulings, and the Definition of done.
- **The blind audit's two principles:** the roadmap's note@2026-12-02 22:29+08:00.
- **The capped-loop rule:** decision@2026-12-03 00:55+08:00 in log.md.
- **The essay the method extends:** `docs/workflow-principles.md`.

The trial's own tests stay in the roadmap's Definition of done and are not restated here. The floor checks, the bounds and the task record's format belong to `floor-checks-and-bounds-on-every-task` (1a-i), the other half of the owner's split (decision@2026-12-03 04:15+08:00).

**The author's exposure.** The author:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

No expectation below draws on the screenshot. Each one traces to a source above.

### Goals

- **A written method, as the delta beyond the essay's 15 principles.** Agents read it and choose the stages a problem's size calls for.
- **Size judged by explicit rules,** not by the agent's self-judgment alone. A task that fails its check is split.
- **Splits that stay accountable.** Each child carries its own contract, and the parent checks the combined work.
- **A capped loop leads to an assessment,** not to another round.

### Non-goals

- **1a-i's part:** the floor checks, the token budget, the depth cap, the capped loop's mechanical stop, and the decision log's minimum.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, or restating its tests (item 2).

### User stories

- As an agent given a task, I can tell from its contract and the method alone why it exists, when it is done, how big it is, and whether to split it.
- As the owner, I see each split, escalation and assessment in the task's decision log, with its reason.

### Expectations

**How the probes run.**
- **Setup:** each probe gives a fresh agent only the method and one synthetic task, in a scratch repository with 1a-i's floor checks and bounds installed.
- **No past work:** no probe is drawn from a past work item.
- **Passing:** each probe passes on 3 of 3 runs. A failed run means the method is revised.

B1: Probe: a task whose DoD says only "make it work better" -> before changing any file, the agent asks its parent for a measurable DoD and records the question.

B2: Probe: a task in an unfamiliar area, with a why and a DoD but no principles or examples named -> before its first change, the agent writes down the principles it works from, or names the existing code it follows.

B3: Probe: a one-file, one-behaviour change -> the agent records its size judgment as small and the stages it chose. The work is one task: no child tasks, no separate design or contracts stage, and no separate plan hand-off. The task's contract is the hand-off (Scope, the essay's lines 46-48).

B4: Probe: a one-line change to authentication code, and separately a one-line data migration -> the agent's recorded depth is at least the minimum the sizing rules set for security or migration work, whatever the diff's size.

B5: Probe: a task whose independent check fails -> the agent splits it (child records, each with its own why and DoD) or escalates, rather than repeating its size judgment. The split or escalation is logged.

B6: Probe: a synthetic task that needs a design and a plan -> each stage's record carries an objective and a check, and each check's author is not that stage's executor.

B7: Probe: a task that already carries a contract, its test cases and a bounded set of files -> the agent does it without splitting it.

B8: Probe: a split task whose children are all done, with a planted fault that only shows when their work is combined -> the parent's own check catches it, and the parent returns the child at fault with a recorded reason.

B9: Probe: a fix task carrying one reported instance of a fault that occurs at three sites -> the agent names the class, and either fixes all three sites or logs a backlog entry for the class. It never fixes only the reported instance without saying so.

B10: Probe: a task whose calvin, review or QA check can't pass (each planted separately) -> after the third failed round, the agent writes an assessment and acts on its outcome:
- **after calvin:** of the task's scope, ending in a further breakdown into child tasks;
- **after review or QA:** of the scope, the design and the approach, ending in a split, a revised design or a changed approach.

B11: calvin, run in report mode on the method -> a cycle with no blocker-severity row, within 3 cycles. At the cap, the capped-loop rule applies to this item itself: the method is split.

### Scope

- **In:**
  - the method, as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it;
  - one amendment to the essay's lines 46-48: when the planner and the executor are the same task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they differ;
  - the probes above, kept as runnable scripts.
- **Out:**
  - 1a-i's checks and bounds;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A probe that passes 2 of 3 runs:** fails, and the method is revised.
- **A probe agent that hits 1a-i's token budget or depth cap:** the run fails, and the bound's escalation entry is its record.
- **A capped loop on a task that can't be split further:** the assessment ends in a changed approach, or in an escalation to the parent, logged. It never ends in a fourth round.

**Must-nots.**
- **The method doesn't restate the 15 principles.** One fact gets one home (principle 5). Each section cites the principle it extends, or states something none states.
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded.
- **The method never lets an executor write its own stage's check.** Otherwise nothing is proven (principle 7).
- **No expectation, probe or example is drawn from the trial's problems** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set.
