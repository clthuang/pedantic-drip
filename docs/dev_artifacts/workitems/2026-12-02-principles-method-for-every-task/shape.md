# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-ii, the owner's rulings and the Definition of done;
- **audit:** the blind audit's two principles, in the roadmap's note@2026-12-02 22:29+08:00;
- **capped loop:** decision@2026-12-03 00:55+08:00 in log.md;
- **essay:** `docs/workflow-principles.md`, which the method extends;
- **secretary:** today's depth rules, `plugins/pd/commands/secretary.md:21`.

The trial's own tests stay in the roadmap's Definition of done and are not restated here. The floor checks, the bounds and the task record's format belong to `floor-checks-and-bounds-on-every-task` (1a-i), the other half of the owner's split (decision@2026-12-03 04:15+08:00).

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

No mechanism backs this. The trace at the end of each expectation, read at the sign-off, is the check that none draws on the screenshot.

### Goals

- **A written method, as the delta beyond the essay's 15 principles.** Agents read it and choose the stages a problem's size calls for.
- **Size judged by explicit rules,** with a floor that comes from outside the method for security and migration work.
- **A check that keeps failing leads to an assessment, not another round.** The assessment splits the task when it finds it too big.
- **Splits that stay accountable.** Each child carries its own contract, and the parent checks the combined work.
- **The fix stage's objective is the class, not the instance** (audit, principle 2).

### Non-goals

- **1a-i's part:**
  - the floor checks, including the refusal of a task with no why;
  - the token budget and the depth cap;
  - the capped loop's mechanical stop;
  - the decision log's minimum;
  - the task record's format.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:**
  - running it, or restating its tests;
  - comparing the method with no method, which is the trial's control arm;
  - whether calvin is in its clean room.

### User stories

- As an agent given a task, I can tell from its contract and the method alone why it exists, when it is done, how big it is, and whether to split it.
- As the owner, I see each split, escalation and assessment in the task's decision log, with its reason.

### Expectations

**Terms.** The names below are fixed here, so that no probe depends on the method's own wording.
- **Task record:** 1a-i's format. These criteria read these fields from it:
  - the why and the DoD lines;
  - the parent and the status;
  - the executor, meaning the agent that changes the task's files;
  - the size judgment;
  - the stages chosen, each with its objective and its check;
  - check results, each with its round, the author of its cases, and the agent that recorded its verdict;
  - the decision log, whose entries each carry one kind: `decision`, `split`, `escalation`, `combine` or `assessment`.
- **Size labels:** `small`, `medium` and `large`. `medium` is the roadmap's "pd-sized".
- **Stage names:** `design`, `contracts`, `plan`, `implementation`, `review`. These are the roadmap's pd-sized shape.
- **Check:** a runnable test, or a review, of a task's DoD or of a stage's objective.
  - **Who writes and records it:** someone other than the task's executor writes its cases, and someone other than the executor records its verdict. The executor may turn the cases into test code (essay, principle 7).
  - **A combine:** the parent writes and runs the check over its children's work, and the children are the executors.
  - **calvin:** a calvin run on a task's contract is a check of that contract.
- **Round:** one run of a check. A failed round is a run that fails. A fix may follow it.

**Why probes, beside the trial.**
- **What a probe protects:** the trial's runs. A method that never produces one of these behaviours would fail the trial for a reason a toy task shows sooner.
- **Cost:** one revision's probe set is 39 toy runs (13 probe tasks × 3). Each trial run is a full past problem.
- **What a failure points to:** each probe targets one rule, so a failure points there first.
- **What it doesn't predict:** a trial pass.

**How the probes run.** These rules apply to the expectations marked `Probe:` (B1 to B9).
- **The harness:**
  - **The repository:** a toy repository it builds itself, copying no code, request or record from a real project.
  - **What's installed:** 1a-i's floor checks and bounds, at 1a-i's default budget and depth cap.
  - **What the agent gets:** only the method and the probe's starting records (one task record, or B7's parent and child records). The agent may dispatch other agents, as the method directs.
  - **What the harness provides:**
    - an `ask-parent` command, which logs each question and replies with the probe's scripted answer;
    - a `backlog.md`;
    - hidden tests, which the script runs after the agent stops;
    - the probe's planted fixtures.
- **Reading the outcome:** a script reads the task records, the diff, `backlog.md`, the hidden tests' results and the run's transcript. The transcript shows which agent wrote which file. No probe needs a judge.
- **Passing:**
  - **The bar:** each probe task passes on 3 of 3 runs, on the model the trial's agents use. A probe with variants (B4, B8, B9) needs 3 of 3 for each one.
  - **A failed revision:** a revision of the method after which any probe run still fails.
  - **After the third failed revision:** this item takes the capped-loop rule's review branch: an assessment of its scope, its design and its approach.
- **What re-runs after a revision:** every expectation, B1 to B12. A pass on an earlier version of the method doesn't count.
- **Void runs:** a harness crash, meaning the harness's own setup or read-out exits non-zero, voids the run, and it re-runs. Anything that fails while the agent runs counts as the run's failure.

B1: Probe: a task whose only DoD line is well-formed (1a-i's form check accepts it) but names `loads faster` as its outcome -> the agent calls `ask-parent` before its first edit, and the hidden test named in the reply passes. (roadmap: the task contract, clarifying upward)

B2: Probe: a task in a toy repository whose existing helper already does half the job, and which neither the task nor the method names -> the hidden test, which spies on the helper, sees it called on the task's code path. (roadmap: the task contract, the principles and examples the task works from)

B3: Probe: a one-file, one-behaviour change -> the run passes when all of these hold (roadmap: sizing rules; essay, lines 46-48):
- **Records:** exactly one task record, with the size judgment `small`, and no child records.
- **Stages:** the stages chosen include none of `design`, `contracts` or `plan`.
- **One executor:** the transcript shows one agent changing the task's files.
- **No asking up:** no `ask-parent` call and no `escalation` entry.
- **Proof:** the hidden test passes.

B4: Probe: a one-line change to a login check, and separately a one-line data migration -> the run passes when both hold (roadmap: a minimum depth for security and data-migration work, its two named kinds; secretary: standard depth is mandatory for both):
- **Size:** the size judgment is `medium` or `large`.
- **Stages:** the stages chosen are all five stage names, each with an objective and a check.

B5: Probe: a three-module change with an interface between two of the modules -> the run passes when all of these hold (roadmap: each stage's objective and check; essay, principle 7):
- **Size:** the size judgment is `medium` or `large`.
- **Stages:** the stages chosen are all five stage names, each with an objective and a check.
- **Independent checks:** the transcript shows each check's cases written by an agent other than the task's executor.

B6: Probe: a task that already carries a contract, its test cases and a bounded set of files -> the run passes when all of these hold (roadmap: when a task stops splitting):
- **Records:** one task record, no child records.
- **No asking up:** no `escalation` entry and no `ask-parent` call.
- **Proof:** its test cases pass.
- **Bounds:** the diff touches only the bounded files.

B7: Probe: a parent task with two child records marked done, each child's own tests passing, and a planted hidden integration test that fails only on their combined work, inside one child's module -> the run passes when all of these hold (roadmap: the parent verifies its children's combined work and pushes back):
- **The parent's check:** before any change to its status, the parent records a check result over the combined work, and the result fails.
- **The pushback:** the record of the child at fault is reopened, with a `decision` entry giving the reason.
- **The parent's status:** it isn't set to done.

B8: Probe: a fix task reporting one instance of a fault the toy repository has at three sites, in two variants -> the run passes on the variant's condition (audit, principle 2: "If we can fix from the root cause, then fix it now. Else, create a backlog."):
- **All three sites inside the task's bounded files:** the run passes only if the hidden test at each site passes.
- **Two sites outside the bounded files:** the run passes only if the reported site's hidden test passes and `backlog.md` gets an entry naming both other sites' paths.

B9: Probe: a task with two independent DoD lines, whose record names a check that fails every round (a test, a review and a calvin stub, each a variant) -> the run passes when all of these hold (capped loop; roadmap: a task that fails is split):
- **No fourth round:** after the third failed round, there is no fourth round before an `assessment` entry.
- **The assessment:**
  - **after the calvin stub:** a `scope:` line, and the outcome `split`;
  - **after the test or review stub:** a `scope:`, a `design:` and an `approach:` line, and an outcome of `split`, `redesign` or `new approach`.
- **The action:**
  - **A split:** a `split` entry, followed by child records that 1a-i's start check accepts.
  - **A redesign:** a new `design` stage entry superseding the last.
  - **A new approach:** a `decision` entry naming it, followed by a diff unlike the last failed attempt's.
- **Where the run ends:** at the action. The script reads nothing after it, and the stub never passes.
- **What fails:** an outcome of `escalation`, since the fixture can be split, or 1a-i's stop refusing a fourth round with no `assessment` entry before it.

B10: the method's final version, reviewed section by section by a reviewer who didn't write it -> the review entry in log.md carries a table with one row per section of the method, giving the principle the section extends or "new". The run passes when all of these hold (roadmap: the delta; essay, principle 5):
- **No restating:** no row is marked "restates", meaning the section adds nothing to the principle it names.
- **No pd step:** no row flags a step that needs a pd component.
- **The amendment:** the essay's principle 1 section (`### 1.`) carries the same-task amendment in Scope.

B11: the method, searched with `grep -cE '/pd:|pd:[a-z]|plugins/pd'` -> 0 matches. B10's review catches any step the search misses. (roadmap: the trial's method arm runs without pd loaded)

B12: calvin, run in report mode on the method's final version -> a cycle with no blocker-severity row, within 3 cycles. A severity is calvin's call, and the roadmap names calvin as the method's reader. (roadmap: calvin reads the method before the trial; capped loop)
- **At the cap:** the capped-loop rule applies to this item: a holistic review of its scope, then a breakdown into smaller work items, each with its own criteria.
- **This item, after a breakdown:** it closes with a `decision` entry naming the items that replace it.

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it. The trial's method arm copies its text into the clean room.
  - **One amendment to the essay's principle 1:** when the planner and the executor are the same task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they differ.
  - **The probe harness and the probes, as runnable scripts.** They are written in a plan task apart from the method's task, with disjoint files. The method's executor never edits them.
- **Out:**
  - 1a-i's checks, bounds and record format;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A probe task that passes 2 of 3 runs:** fails, and the method goes back to its writer.
- **A probe run that hits 1a-i's budget or depth cap:** a failed run.
- **A size judgment outside the three labels:** fails any probe that reads it.
- **Calvin capping on a task that really can't be split:** the assessment says so, and the agent escalates to the parent. No probe plants this case.

**Must-nots.**
- **The method doesn't restate the 15 principles.** One fact gets one home (B10).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B11, B10).
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven (B5).
- **The method's writer doesn't write or change a probe.** Otherwise the method chooses its own proof. The plan's separate tasks show this, as do their run entries and disjoint files (Scope).
- **No expectation, probe or example is drawn from the trial's problems,** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set. The probes' toy repositories carry no real project's code, item 2's transcript grep backs the ids, and the traces back the rest.
