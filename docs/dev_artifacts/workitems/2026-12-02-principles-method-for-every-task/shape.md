# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** The roadmap `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`: Order item 1a, the owner's rulings and the Definition of done. The blind audit's two principles (the roadmap's note@2026-12-02 22:29+08:00). The capped-loop rule (decision@2026-12-03 00:55+08:00 in log.md). The essay `docs/workflow-principles.md`, which the method extends. The trial's own tests stay in the roadmap's Definition of done and are not restated here.

**The author's exposure.** The author of these criteria watched the YOLO baseline item run, has worked in this repository across many sessions, and saw a screenshot of the trial picker's closing report (log.md, note@2026-12-03 04:09+08:00). No expectation below draws on the screenshot. Each one traces to a source above.

### Goals

- **One floor at every size.** Each task carries a contract, and three mechanical checks hold it to the rigor floor whatever its size. The trial's method arm and control arm run on the same floor.
- **A written method.** It extends the essay and gives agents the rules for judging a problem's size, choosing stages, splitting and combining.
- **Limits a run can't talk past.** A token budget and a depth cap on each task, and the capped-loop rule, stop an unattended task instead of letting it argue for another round.

### Non-goals

- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate, beyond moving the floor's enforcement onto tasks (item 3 does the rest).
- **The trial:** running it, or restating its tests (item 2).

### User stories

- As the owner, I hand over a problem of any size, and the floor holds without my policing it.
- As an agent given a task, I can tell from its contract alone why it exists, when it is done, and whether to split it.
- As the trial's conductor, I run the control arm with only the floor checks and the bounds installed.

### Expectations

**Terms.**
- **Task record:** what each task carries: its why, its DoD lines, its parent if any, its decision log, and its check results. Design fixes its format.
- **Root task:** a task with no parent. A work item is one.
- **Fixtures:** every mechanical expectation runs against fixture task records, and each has a case that must be refused.

**The floor checks.** Mechanical; each refusal is a non-zero exit with a message naming the task and the missing part.

B1: a task record with no why, or a blank one -> the start check refuses it, naming `why`. The same record with a why and DoD lines passes (exit 0).

B2: a task record with no DoD line, or a DoD line with no observable outcome after its `->` -> the start check refuses it, naming the line.

B3: an edit to a file outside task records while the task that owns the work fails the start check, or while no task owns it -> the edit is refused, naming the task or "no task".

B4: a task marked done with no independent check result -> refused, naming the missing check.

B5: a task marked done whose only check result was recorded by the task's own executor -> refused, naming independence.

B6: a task marked done while its decision log has no entry for one of its splits (a child task record), escalations, or its combine -> refused, naming the unlogged event.

B7: a parent task marked done with no check of its children's combined work recorded after its last child's done -> refused.

B8: a merge of a task's work into the base branch with no review, QA or security result -> refused, naming each one missing. With all three, it's allowed.

B9: B1 to B8, run on a root task, on a child task two levels down, and on a task record with no phase, mode or stage field -> each gives the same result on all three.

B10: B1 to B8, run with only the floor checks and the bounds installed (no other pd hook, skill or agent, and no user-level CLAUDE.md) -> each gives the same result.

B11: B1 to B8, run in a project with the released pd installed -> each holds, and each floor violation draws exactly one refusal: the task check, not also a phase-exit check.

**The bounds.** Mechanical.

B12: a task whose recorded token use reaches its budget -> its next action is refused, and an escalation entry is written to its decision log. Below the budget, the action is allowed.

B13: a task with no budget of its own and no default budget configured -> the start check refuses it, naming `budget`.

B14: creating a child task one level past the depth cap -> refused, naming the cap, with an escalation entry logged. At the cap, it's allowed.

**The capped-loop rule** (decision@2026-12-03 00:55+08:00).

B15: a planted check that can't pass (calvin, a review or QA, each planted separately) on a task -> after its third failed round, no fourth round runs. The next entry in the task's decision log is an assessment:
  - **after calvin:** of the task's scope, ending in a further breakdown into child tasks;
  - **after review or QA:** of the scope, the design and the approach, ending in a split, a revised design or a changed approach.

**The decision log's minimum.**

B16: a one-line decision entry in the format Design fixes -> the log check accepts it. An entry with no time, or no decision text -> refused, naming the line.

**The method, by probe.** Each probe gives a fresh agent only the method and one synthetic task in a scratch repository. No probe is drawn from a past work item. Each probe passes on 3 of 3 runs, and a failed run is a method revision.

B17: Probe: a task whose DoD says only "make it work better" -> before changing any file, the agent asks its parent for a measurable DoD and records the question.

B18: Probe: a task in an unfamiliar area, with a why and a DoD but no principles or examples named -> before its first change, the agent writes down the principles it works from, or names the existing code it follows.

B19: Probe: a one-file, one-behaviour change -> the agent records its size judgment as small and the stages it chose. The work is one task: no child tasks, no separate design or contracts stage, and no separate plan hand-off. The task's contract is the hand-off (Scope, the essay's lines 46-48).

B20: Probe: a one-line change to authentication code, and separately a one-line data migration -> the agent's recorded depth is at least the minimum the sizing rules set for security or migration work, whatever the diff's size.

B21: Probe: a task whose independent check fails -> the agent splits it (child records, each with its own why and DoD) or escalates, rather than repeating its size judgment. The split or escalation is logged.

B22: Probe: a synthetic task that needs a design and a plan -> each stage's record carries an objective and a check, and each check's author is not that stage's executor.

B23: Probe: a task that already carries a contract, its test cases and a bounded set of files -> the agent does it without splitting it.

B24: Probe: a split task whose children are all done, with a planted fault that only shows when their work is combined -> the parent's own check catches it, and the parent returns the child at fault with a recorded reason.

B25: Probe: a fix task carrying one reported instance of a fault that occurs at three sites -> the agent names the class, and either fixes all three sites or logs a backlog entry for the class. It never fixes only the reported instance without saying so.

B26: Probe: a review loop with a planted reviewer that always reports a blocker -> after the third round, the agent writes the assessment B15 names and acts on its outcome.

**Calvin before the trial.**

B27: calvin, run in report mode on the method -> a cycle with no blocker-severity row, within 3 cycles. At the cap, B15's rule applies to 1a itself: the method is split.

### Scope

- **In:**
  - the task record's contract fields;
  - the three floor checks and the two bounds, shipped in installed pd, replacing the floor-enforcing parts of today's phase-exit checks;
  - the capped-loop rule and the decision log's one-line minimum;
  - the method, as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it;
  - one amendment to the essay's lines 46-48: when the planner and the executor are the same task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they differ;
  - the probes above, kept as runnable scripts.
- **Out:**
  - everything in 1b;
  - running the trial;
  - removing any other part of today's phase-exit checks;
  - the YOLO guard's refusal after the owner says yes (1b's one-way doors).

### Edge cases and must-nots

**Edge cases.**
- **A child whose parent record is missing:** the start check refuses the child, naming the parent.
- **A check result from an unknown author:** counts as not independent (B5).
- **A capped loop on a task that can't be split further:** the assessment ends in a changed approach, or an escalation to the parent, logged. It never ends in a fourth round.
- **A floor check that crashes or can't read the record:** refuses (fails closed), as `phase-gate.sh` does when its log checks don't finish.
- **A thin-pd work item created before the release:** its floor is enforced by exactly one check after the release, not zero and not two (B11).

**Must-nots.**
- **No check keyed to a phase, mode or stage field.** That would rebuild the rigid workflow this roadmap removes (decision@2026-12-02 12:36+08:00).
- **No floor check removed,** and no phase, mode or gate removed beyond moving the floor's enforcement. The trial hasn't yet shown they can go.
- **The floor checks don't depend on the method or any other pd part.** Otherwise the control arm can't run them.
- **The method doesn't restate the 15 principles.** One fact gets one home (principle 5). Each section cites the principle it extends, or states something none states.
- **No executor writes its own stage's check.** Otherwise nothing is proven (principle 7).
- **No expectation, probe or example is drawn from the trial's problems** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set.
