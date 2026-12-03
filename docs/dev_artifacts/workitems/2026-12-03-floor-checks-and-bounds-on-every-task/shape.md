# Shape: Floor checks and bounds on every task

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`:
  - Order item 1a-i;
  - the owner's rulings ("Rigor floor", "The floor stays mechanical", "Decision log", "Re-cut around principles");
  - the Definition of done's clean room;
- **capped loop:** decision@2026-12-03 00:55+08:00 in `workitems/2026-12-02-principles-method-for-every-task/log.md`;
- **essay:** `docs/workflow-principles.md`:
  - lines 394-400: bound autonomy mechanically; "a run that can end itself by saying the tests passed has a finish line it can talk itself past";
  - lines 416-421: the gates caught all seven, the prose stopped none;
- **today:** `plugins/pd/scripts/phase-gate.sh`, whose QA check refuses a result older than the last change (its `verify()`).

**This item's place in 1a.** The owner split 1a in three (decision@2026-12-03 04:15+08:00 and decision@2026-12-03 09:50+08:00 in 1a-ii's log):
- **1a-i, this item:** the floor checks, the bounds, and the task record's format.
- **1a-ii, the method:** uses this record's labels, stage names and entry kinds verbatim.
- **1a-iii, the probes:** read this record's fields.

This draft began as B1-B16 of commit adacccd5. 1a-ii's calvin cap showed criteria drifting into mechanics (note@2026-12-03 04:42+08:00 in 1a-ii's log). So each expectation here is a fixture in and a check's result out, and the mechanisms are Design's.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (1a-ii's log, note@2026-12-03 04:09+08:00).

The owner judges at the sign-off whether any expectation draws on it.

### Goals

- **One floor at every size.** Three mechanical checks hold every task to the rigor floor, whatever its size, and whether or not the method is loaded. The trial's two arms run on the same floor.
- **Checks that don't take the run's word for it.** What decides a check is what the checks observe or run themselves: who edited what, a check command's exit, token use and rounds. A field the run writes about itself never decides one.
- **Limits a run can't talk past.** A token budget and a depth cap on each task, and a stop after a check's third failed round.
- **One record per task** that the checks, the method and the trial all read.

### Non-goals

- **1a-ii's part:** the method, and what an agent does at a cap beyond being stopped.
- **1b's part:** full decision records, the owner's question format, one-way doors, and the constitution.
- **Retirement:** removing any phase, mode or gate. These checks run beside today's phase-exit checks. The retirement item decides which of today's gates enforce the floor, and removes the ones these replace (roadmap's "Left to each item's Criteria").

### User stories

- As the owner, I hand over a problem of any size, and the floor holds without my policing it.
- As the trial's conductor, I run the control arm with only the floor checks and the bounds installed.

### Expectations

**Terms.**
- **Task record:** one per task. Design fixes the format and where records live. It carries:
  - the why and the DoD lines;
  - the parent, if any, and a status: `open`, `done` or `reopened`;
  - a budget, if the task has one of its own;
  - the size judgment (`small`, `medium` or `large`), and the stages chosen (from `design`, `contracts`, `plan`, `implementation` and `review`), each with its objective and its check;
  - the checks, each with its kind (`test`, `review`, `qa`, `security` or `combined`) and, for a runnable check, its command;
  - check results;
  - a decision log, whose entries each carry one kind: `decision`, `split`, `escalation`, `combine` or `assessment`.
- **Observed by the checks:** facts the checks record themselves, outside any agent's write reach:
  - which agent edited which file;
  - which agent wrote each check result;
  - each run of a check's command, with its exit;
  - each task's token use.

  A record field never overrides them.
- **A task's executors:** every agent observed editing a file of the task, other than by merging a child's work.
- **Independent:** written or run by an agent that isn't one of the task's executors.
- **Active task:** the task a session works on. Design fixes how the checks find it.
- **Start:** the active task's first edit to a file that isn't a task record.
- **Done:** setting the record's status to `done`.
- **Merge:** merging a root task's branch into the base branch. A child's work landing on its parent is part of the parent's combine.
- **Fixtures:** each expectation runs on fixture records, fixture observations and a fixture configuration. Each has a case that must be refused.
- **Refusal:** a non-zero exit, with a message naming the task, the check, and the missing or failing part.
- **Fail closed:** a floor check, a bound or the loop stop that crashes, or can't read what it needs, refuses.

**The floor checks.**

B1: a task record with no why, or a why that is empty or only whitespace -> the start check refuses it, naming `why`. The same record with a why, DoD lines, and a budget of its own or a configured default passes (exit 0). (roadmap: no start without a why and a done)

B2: a task record with no DoD line, a DoD line with no `->`, or one with nothing after its `->` -> the start check refuses it, naming the line. (roadmap: the start check checks form)

B3: any edit to a file that isn't a task record, while the active task's record fails the start check or no task is active -> the edit is refused. The message names the task, or "no task", and the failing part. (roadmap: no start without a why and a done)

B4: setting a task's status to `done`, unless all of these hold -> refused, naming the first that fails (roadmap: no done without an independent check result; essay, lines 398-400; today's stale-QA rule):
- **Runnable checks:** every check with a command was run by the done check itself, and exited 0, after the task's last observed edit.
- **Passing result:** at least one passing check result, written independently after the task's last observed edit and after its last reopen.
- **Ignored results:** results that fail, are stale, or predate a reopen don't count.

B5: setting a task's status to `done` when every passing check result was written by one of the task's executors -> refused, naming independence. The record's own author fields don't change this. (roadmap: an independent check)

B6: setting a task's status to `done` while its decision log lacks one of these entries -> refused, naming what's missing (roadmap: the task's decision log, where every split, escalation and combine has an entry):
- **For each child record naming this task as parent:** a `split` entry naming that child.
- **For each escalation a bound wrote:** the `escalation` entry. A bound writes it itself, so this fails only if it was removed.
- **For a task with children:** a `combine` entry.

B7: setting a parent's status to `done` unless all of these hold -> refused (roadmap: the parent verifies its children's combined work and pushes back):
- **Every child is `done`.**
- **A `combined` check result passes,** written independently after the last child's done.

Setting a child back to `reopened` makes its parent not done.

B8: merging a root task with no passing `review`, `qa` or `security` check result, each written independently after the task's last observed edit -> refused, naming each one missing. With all three, it's allowed. (roadmap: no merge without review, QA and security)

B9: B1 to B7, run on a root task, on a child task two levels down, and on a task record with no phase, mode or stage field -> each gives the same result on all three. B8 runs on root tasks only. (roadmap: attached to a task at any size, not to a phase exit)

B10: B1 to B8, run with only the floor checks and the bounds installed (no other pd hook, skill or agent, and no user-level CLAUDE.md) -> each gives the same result as in B9's root-task run. The default budget and the depth cap are read from the checks' own configuration. (roadmap: the clean room; the control arm)

B11: B1 to B8, run in a project with the pd release that ships this item installed -> each holds. Today's phase-exit checks still run, and a work item that started before the release gets the floor checks from its next edit on. (roadmap: shipped in installed pd; "Re-cut around principles": nothing is removed before the trial)

**The bounds.**

B12: a task whose observed token use is at or above its budget -> any further tool call in that task is refused, except reading its record. The bound writes one `escalation` entry, at the first refusal. Below the budget, the call is allowed. Each task's use is its own, and a parent's doesn't include its children's. (roadmap: a token budget for each task; essay, lines 394-396)

B13: a change to a task's budget by one of its executors -> refused. A parent or the owner may change it. A task with no budget of its own and no configured default -> the start check refuses it, naming `budget`. (roadmap: a token budget for each task; essay: a limit the run can talk itself past is not a limit)

B14: creating a child task one level past the depth cap -> refused, naming the cap, and the bound writes an `escalation` entry. At the cap, it's allowed. With no depth cap configured, creating any child is refused, naming the missing cap. A root task is at depth 1. (roadmap: a cap on depth)

**The capped loop's stop.**

B15: a fourth run of a check's command, or a fourth result for a check without a command, on a task whose last three rounds of that check failed, with no `assessment` entry since the first of them -> refused, naming the cap. After an `assessment` entry, the count starts again. (capped loop: the assessment replaces a fourth round)

**The decision log's minimum.**

B16: a decision-log entry of any kind, in the format Design fixes -> the log check accepts it. An entry with no time, no kind, an unknown kind, or no text -> refused, naming the line. The log check runs on every write to a decision log and inside the done check. (roadmap: the decision log's minimum)

### Scope

- **In:**
  - the task record, its format and where it lives;
  - the facts the checks observe themselves;
  - the three floor checks and the two bounds, shipped in installed pd beside today's phase-exit checks;
  - the capped loop's stop;
  - the decision log's one-line minimum.
- **Out:**
  - the method (1a-ii) and the probes (1a-iii);
  - everything in 1b;
  - removing or changing any of today's phase-exit checks (the retirement item);
  - the YOLO guard's refusal after the owner says yes (1b's one-way doors).

### Edge cases and must-nots

**Edge cases.**
- **A child whose parent record is missing:** the start check refuses the child, naming the parent.
- **A check result from an agent the checks never observed:** it isn't independent (B5).
- **A task record with an empty executor field:** the observed executors decide (Terms).
- **A refusal storm:** one `escalation` entry per bound per task, not one per refused call (B12).

**Must-nots.**
- **No check keyed to a phase, mode or stage field.** That would rebuild the rigid workflow the roadmap removes (B9).
- **No floor check, phase, mode or gate removed.** The trial hasn't yet shown they can go (B11).
- **The floor checks don't depend on the method or any other pd part.** Otherwise the control arm can't run them (B10).
- **No check decides on a field the run writes about itself.** Otherwise the run can talk itself past the floor (Terms, B4, B5, B12, B13).
- **No expectation or fixture is drawn from the trial's problems,** or from the author's exposure to them.
