# Shape: Floor checks and bounds on every task

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`:
  - Order item 1a-i;
  - the owner's rulings ("Rigor floor", "The floor stays mechanical", "Decision log", "Re-cut around principles");
  - the Definition of done's clean room;
- **capped loop:** decision@2026-12-03 00:55+08:00 in `workitems/2026-12-02-principles-method-for-every-task/log.md`;
- **essay:** `docs/workflow-principles.md`, lines 394-400: bound autonomy mechanically; "a run that can end itself by saying the tests passed has a finish line it can talk itself past";
- **today:** `plugins/pd/scripts/phase-gate.sh`, whose QA check refuses a result older than the last change (its `verify()`).

**This item's place in 1a.** The owner split 1a, then broke this item down at its calvin cap (decision@2026-12-03 10:37+08:00):
- **1a-i, this item:** one task's floor: the task record, the start, done and merge checks, the decision log's minimum, the loop stop, and faithful measurement of the task's token use.
- **1a-tree, `floor-checks-across-the-task-tree`:** after this item. Child records and their parent, `split` and `combine` entries, the parent's `integration` check, reopening up the tree, the depth cap, a parent's token use summed from its children's, and the work topology (its store, operations, invariants and the freeze at a cap).
- **1a-ii, the method:** uses this record's labels, stage names and entry kinds verbatim.
- **1a-iii, the probes:** read this record's fields.

Each expectation is a fixture in and a check's result out; the mechanisms are Design's (note@2026-12-03 10:35+08:00).

**Trust.** Agents are honest but fallible (decision-2@2026-12-03 10:37+08:00). The checks catch omissions, they run each check's command themselves at done, and they judge independence by who wrote a result. Resisting forged records is out of 1a.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (1a-ii's log, note@2026-12-03 04:09+08:00).

The owner judges at the sign-off whether any expectation draws on it.

### Goals

- **One floor at every size.** Three mechanical checks hold every task to the rigor floor, whatever its size, and whether or not the method is loaded. The trial's two arms run on the same floor.
- **A done check that doesn't take the task's word for it.** It runs each runnable check itself, and it counts only independent results.
- **A stop a task can't argue with,** after a check's third failed round.
- **Token use measured faithfully** for each task. No budget in what this item ships stops a task until the measurements give data to set one (decision-3@2026-12-03 12:07+08:00 in the roadmap).
- **One record per task** that the checks, the method and the trial all read.

### Non-goals

- **1a-tree's part:** everything about a task's children (see above), including a parent's token use summed from its children's.
- **A token budget:** stopping a task at a token limit, until measurement gives the data to set one.
- **1a-ii's part:** the method, and what an agent does at a cap beyond being stopped.
- **1b's part:** full decision records, the owner's question format, one-way doors, and the constitution.
- **Forgery resistance:** checks that hold against a task's agents editing records or configuration to pass (decision-2@2026-12-03 10:37+08:00).
- **Retirement:** removing any phase, mode or gate. These checks run beside today's phase-exit checks. The retirement item decides which of today's gates enforce the floor, and removes the ones these replace (roadmap's "Left to each item's Criteria").

### User stories

- As the owner, I hand over a problem of any size, and the floor holds without my policing it.
- As the trial's conductor, I run the control arm with only this item's checks installed.

### Expectations

**Terms.**
- **Task record:** one per task. Design fixes the format and where records live. It carries:
  - the why and the DoD lines;
  - a status: `open`, `done` or `reopened`;
  - its token use, as the checks measure it;
  - the size judgment (`small`, `medium` or `large`), and the stages chosen (from `design`, `contracts`, `plan`, `implementation` and `review`), each with its objective and the check, among the record's checks, that proves it;
  - the checks, each with its kind (`test`, `review`, `qa`, `security` or `integration`), the DoD lines it proves (its cases), and, for a runnable check, its command;
  - check results, each with its check and a verdict, `pass` or `fail`;
  - a decision log, whose entries each carry one kind: `decision`, `split`, `escalation`, `combine` or `assessment`.

  No check reads the size judgment or the stages chosen; the method and the trial do.
- **Root task:** a task with no parent. A work item is one, including a work item started before the release. Until 1a-tree, every task is a root task.
- **Observed facts:** facts the checks record themselves:
  - which agent edited which file while which task was active;
  - which agent, or the owner, wrote each check result;
  - each run of a check's command by the done check, with its exit;
  - each task's token use;
  - each status change the checks allowed, and each refusal they gave.

  Fixtures supply observed facts directly and name their agents. Design fixes how the live checks record them and tell agents apart.
- **A task's executors:** every agent observed editing a file that isn't a task record while the task was active.
- **Independent:** written by the owner, or by an agent the checks observed that isn't one of the task's executors. The done check's own passing run of a check's command is independent too.
- **Last observed edit:** the task's last observed edit to a file that isn't a task record.
- **Reopen:** setting a `done` task's status to anything other than `done`.
- **Result:** a check result written into the record, or the done check's own run of a check's command, which passes on exit 0.
- **Round:** one run of a check's command by the done check, or one result written for a check without a command. A run outside the done check isn't a round.
- **What this item ships:** the three floor checks (start, done and merge), the loop stop, the log check and token measurement.
- **Active project:** a project with the configuration of what this item ships; Design fixes who writes it. Every task in an active project is held to the floor. In any other project, none of it runs.
- **Active task:** the task a session works on. Design fixes how the checks find it.
- **Done:** setting the record's status to `done`.
- **Merge:** merging a root task's work into the base branch; Design fixes where a root task's work lives.
- **Fixtures:** each expectation runs on fixture records, fixture observations and a fixture configuration. Each has a case that must be refused, except B10, whose negative case is a gap that must be recorded.
- **Refusal:** a non-zero exit, with a message naming the task, the check, and the missing or failing part.
- **Fail closed:** any part of what this item ships, except token measurement (which records a gap instead, B10), that crashes, doesn't finish, or can't read what it needs (a record, the observed facts, or an active project's configuration), refuses what it would otherwise check.

**The floor checks.**

B1: a task record with no why, or a why that is empty or only whitespace -> the start check refuses it, naming `why`. The same record with a why and DoD lines passes (exit 0). (roadmap: no start without a why and a done)

B2: a task record with no DoD line -> the start check refuses it, naming `DoD`. A DoD line with no `->`, or with nothing but whitespace before or after its `->` -> refused, naming the line. (roadmap: the start check checks form)

B3: in an active project, any edit to a file that isn't a task record, while the active task's record fails the start check or no task is active -> the edit is refused. The message names the task, or "no task", and the failing part. (roadmap: no start without a why and a done)

B4: setting a task's status to `done`, unless the record lists at least one check and every listed check passes, after the task's last observed edit and its last reopen -> refused, naming the first check that fails, or independence in B5's case (roadmap: no done without an independent check result; essay, lines 398-400; today's stale-QA rule):
- **A check with a command:** the done check runs it itself, and it exits 0.
- **A check without one:** its latest result passes, and was written independently.

Results for checks the record doesn't list, and results whose writer the checks didn't observe, don't count. A malformed decision-log entry refuses too, naming the line (B12).

B5: setting a task's status to `done` when a listed check without a command has passing results only from the task's executors -> refused, naming independence for that check rather than a missing result. (roadmap: an independent check)

B6: merging a root task unless its status is `done`, it has no observed edit since it was set `done`, and its record lists a `review`, a `qa` and a `security` check -> refused, naming `done`, the edit, or each check missing. With all three, it's allowed; B4 has already judged each check at done. (roadmap: no merge without review, QA and security)

B7: B1 to B6 and B10 to B12, run on a task record with today's work-item frontmatter (`phase:` and `mode:`) and on one without it -> each gives the same result on both. (roadmap: attached to a task at any size, not to a phase exit)

B8: B1 to B6 and B10 to B12, run with only what this item ships installed (no other pd hook, skill or agent, and no user-level CLAUDE.md) -> each gives the same result as in B7. (roadmap: the clean room; the control arm)

B9: B1 to B6 and B10 to B12, run in an active project with the pd release that ships this item installed -> each holds. Today's hook and phase-gate tests still pass unchanged. A work item started before the release is a root task: its next edit is refused unless its task record passes the start check. The checks' observations start at the release. A work item's `log.md` isn't its decision log. (roadmap: shipped in installed pd; "Re-cut around principles": nothing is removed before the trial)

**Token use.**

B10: fixture usage reports and active-task facts, by session and period -> token measurement exposes each task's known usage sum and completeness; its readable task record shows that result. Count usage once across all sessions, only for periods attributed to that task. Record usage with no known active task as unattributed, with its period. Missing or unreadable reports or required data, and periods missed by crashed or unfinished measurement, leave observable gaps even when task records or observed facts cannot be read. Each gap names its period and task, or is unattributed if the task is unknown. A task's sum remains incomplete while it has a gap; gaps never count as zero. A later report fills only the portion for which usage and active-task attribution are established; with no gap left, the mark clears. A task already underway at installation starts with a gap from task start to installation. Historical reports may establish usage and attribution; readability alone cannot clear that gap. Neither token use nor measurement failure refuses a tool call. Design fixes report formats, attribution capture, storage, recovery and fixture readout. (roadmap, decision-3@2026-12-03 12:07+08:00: "make sure we log token spent for each task faithfully")

**The capped loop's stop.**

B11: a fourth round of a check on a task whose last three rounds of that check failed, with no independent `assessment` entry since the first of them -> refused, naming the cap. After such an entry, the count starts again for every check on the task. (capped loop: the assessment replaces a fourth round)

**The decision log's minimum.**

B12: a decision-log entry of any kind, in the format Design fixes -> the log check accepts it. An entry with no time, no kind, an unknown kind, or no text -> refused, naming the line. The log check runs on every write to a decision log and inside the done check; it isn't one of the three floor checks. (roadmap: the decision log's minimum)

### Scope

- **In:**
  - the task record, its format and where it lives;
  - the facts the checks observe themselves;
  - what this item ships, in installed pd beside today's phase-exit checks.
- **Out:**
  - everything about a task's children (1a-tree);
  - forgery resistance;
  - the method (1a-ii) and the probes (1a-iii);
  - everything in 1b;
  - removing or changing any of today's phase-exit checks (the retirement item);
  - the YOLO guard's refusal after the owner says yes (1b's one-way doors).

### Edge cases and must-nots

**Edge cases.**
- **A check result whose writer the checks didn't observe:** it doesn't count (B4).
- **An edit after `done`:** allowed while the record passes the start check. B6 then refuses the merge until the task is set `done` again, which runs B4 again.
- **A usage report missing or unreadable:** a gap is recorded for its period, and nothing is refused (B10).
- **A project without the configuration:** nothing is checked or bounded there (Terms, active project).
- **An active project whose configuration can't be read:** every part of what this item ships refuses what it checks, except token measurement, which records a gap (fail closed).
- **An executor running a check's command while it works:** not a round (B11).

**Must-nots.**
- **What this item ships stops no task for token use.** A limit set without data would stop good work or let bad work through (decision-3@2026-12-03 12:07+08:00 in the roadmap). Today's token cap in `pd-stop-gate.sh` keeps running, as B9 requires, until the retirement item decides.
- **No check keyed to a phase, mode or stage field.** That would rebuild the rigid workflow the roadmap removes (B7).
- **No floor check, phase, mode or gate removed.** The trial hasn't yet shown they can go (B9).
- **What this item ships doesn't depend on the method or any other pd part.** Otherwise the control arm can't run it (B8).
- **The done check never takes a check's result from the executor's say-so.** It runs runnable checks itself, and counts only independent results (B4, B5).
- **No expectation or fixture is drawn from the trial's problems,** or from the author's exposure to them.
