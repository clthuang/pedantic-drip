# Shape: Floor checks and bounds on every task

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-i, the owner's rulings ("Rigor floor", "The floor stays mechanical", "Decision log") and the Definition of done's clean room;
- **capped loop:** decision@2026-12-03 00:55+08:00 in `workitems/2026-12-02-principles-method-for-every-task/log.md`;
- **essay:** `docs/workflow-principles.md`, lines 394-395 (bound autonomy mechanically) and 416-421 (gates caught all seven, prose stopped none);
- **1a-ii and 1a-iii:** the method (`workitems/2026-12-02-principles-method-for-every-task/shape.md`, B3) uses this record's labels, stage names and entry kinds verbatim, and 1a-iii's probes read its fields.

The owner split 1a in three (decision@2026-12-03 04:15+08:00 and decision@2026-12-03 09:50+08:00 in 1a-ii's log). This item's draft began as B1-B16 of commit 2bd1a4a9. 1a-ii's calvin cap showed criteria drifting into mechanics (its note@2026-12-03 04:42+08:00), so every expectation here is stated as a fixture record in and a check's result out; how a check finds the active task, measures token use or counts rounds is Design's.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (1a-ii's log, note@2026-12-03 04:09+08:00).

No expectation below draws on the screenshot.

### Goals

- **One floor at every size.** Three mechanical checks hold every task to the rigor floor, whatever its size, and whether or not the method is loaded. The trial's two arms run on the same floor.
- **Limits a run can't talk past.** A token budget and a depth cap on each task, and a stop after a check's third failed round.
- **One record per task** that the checks, the method and the trial all read.

### Non-goals

- **1a-ii's part:** the method; what an agent does at a cap, beyond being stopped.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution.
- **Retirement:** removing any phase, mode or gate, beyond moving the floor's enforcement onto tasks (item 3).

### User stories

- As the owner, I hand over a problem of any size, and the floor holds without my policing it.
- As the trial's conductor, I run the control arm with only the floor checks and the bounds installed.

### Expectations

**Terms.**
- **Task record:** one per task. Design fixes the format. It carries:
  - the why and the DoD lines;
  - the parent, if any, and a status (open, done, reopened);
  - the executor, meaning the agent that changes the task's files;
  - a budget;
  - the size judgment (`small`, `medium` or `large`), and the stages chosen (from `design`, `contracts`, `plan`, `implementation` and `review`), each with its objective and its check;
  - check results, each with its round, the author of its cases, and the agent that recorded its verdict;
  - a decision log, whose entries each carry one kind: `decision`, `split`, `escalation`, `combine` or `assessment`.
- **Root task:** a task with no parent. A work item is one.
- **Active task:** the task a session is working on. Design fixes how the checks find it.
- **Start:** the active task's first edit to a file outside task records.
- **Done:** setting the record's status to done.
- **Merge:** merging a task's branch into the base branch.
- **Fixtures:** every expectation runs on fixture task records, and each has a case that must be refused.
- **Refusal:** a non-zero exit, with a message naming the task and the missing part.

**The floor checks.**

B1: a task record with no why, or a blank one -> the start check refuses it, naming `why`. The same record with a why and DoD lines passes (exit 0). (roadmap: no start without a why and a done)

B2: a task record with no DoD line, or a DoD line with nothing after its `->` -> the start check refuses it, naming the line. (roadmap: the start check checks form)

B3: an edit to a file outside task records while the active task's record fails the start check, or while no task is active -> the edit is refused, naming the task or "no task". (roadmap: no start without a why and a done)

B4: setting a task's status to done with no check result -> refused, naming the missing check. (roadmap: no done without an independent check result)

B5: setting a task's status to done when every check result's author, or its executor, is the task's executor -> refused, naming independence. (roadmap: independent check)

B6: setting a task's status to done while its decision log lacks an entry for one of its splits (each child record), escalations or its combine -> refused, naming the unlogged event. (roadmap: the task's decision log, where every split, escalation and combine has an entry)

B7: setting a parent's status to done with no check result over its children's combined work recorded after its last child's done -> refused. A reopened child makes the parent not done again. (roadmap: the parent verifies its children's combined work)

B8: a merge with no review, QA or security result for the task -> refused, naming each one missing. With all three, it's allowed. (roadmap: no merge without review, QA and security)

B9: B1 to B8, run on a root task, on a child task two levels down, and on a task record with no phase, mode or stage field -> each gives the same result on all three. (roadmap: attached to a task at any size, not to a phase exit)

B10: B1 to B8, run with only the floor checks and the bounds installed (no other pd hook, skill or agent, and no user-level CLAUDE.md) -> each gives the same result. (roadmap: the clean room; the control arm)

B11: B1 to B8, run in a project with the released pd installed -> each holds, and each floor violation draws exactly one refusal: the task check, not also a phase-exit check. (roadmap: they replace today's phase-exit checks, not run beside them)

**The bounds.**

B12: a fixture task record whose recorded token use is at or above its budget -> its next action is refused, and an escalation entry is written to its decision log. Below the budget, the action is allowed. (roadmap: a token budget for each task; essay, lines 394-395)

B13: a task with no budget of its own and no default budget configured -> the start check refuses it, naming `budget`. (roadmap: a token budget for each task)

B14: creating a child task one level past the depth cap -> refused, naming the cap, and an escalation entry is logged. At the cap, it's allowed. (roadmap: a cap on depth)

**The capped loop's stop.**

B15: recording a fourth round of a check on a fixture task record whose last three rounds of that check failed, with no assessment entry in its decision log since the first of them -> refused, naming the cap. After an assessment entry, a round is allowed again. (capped loop)

**The decision log's minimum.**

B16: a one-line decision entry in the format Design fixes -> the log check accepts it. An entry with no time, or no decision text -> refused, naming the line. (roadmap: the decision log's minimum)

### Scope

- **In:**
  - the task record and its format;
  - the three floor checks and the two bounds, shipped in installed pd, replacing the floor-enforcing parts of today's phase-exit checks;
  - the capped loop's stop;
  - the decision log's one-line minimum.
- **Out:**
  - the method (1a-ii);
  - everything in 1b;
  - removing any other part of today's phase-exit checks;
  - the YOLO guard's refusal after the owner says yes (1b's one-way doors).

### Edge cases and must-nots

**Edge cases.**
- **A child whose parent record is missing:** the start check refuses the child, naming the parent.
- **A check result from an unknown author:** counts as not independent (B5).
- **A floor check that crashes or can't read the record:** refuses (fails closed), as `phase-gate.sh` does when its log checks don't finish.
- **A thin-pd work item created before the release:** its floor is enforced by exactly one check after the release, not zero and not two (B11).

**Must-nots.**
- **No check keyed to a phase, mode or stage field.** That would rebuild the rigid workflow the roadmap removes (B9).
- **No floor check removed,** and no phase, mode or gate removed beyond moving the floor's enforcement. The trial hasn't yet shown they can go.
- **The floor checks don't depend on the method or any other pd part.** Otherwise the control arm can't run them (B10).
- **No expectation or fixture is drawn from the trial's problems,** or from the author's exposure to them.
