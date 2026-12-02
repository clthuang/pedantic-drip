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

No expectation below draws on the screenshot.

### Goals

- **A written method, as the delta beyond the essay's 15 principles.** Agents read it and choose the stages a problem's size calls for.
- **Size judged by explicit rules,** with a floor that comes from outside the method for security and migration work.
- **A check that keeps failing leads to an assessment, not another round.** The assessment splits the task when it finds it too big.
- **Splits that stay accountable.** Each child carries its own contract, and the parent checks the combined work.
- **The fix stage's objective is the class, not the instance** (audit, principle 2).

### Non-goals

- **1a-i's part:** the floor checks, the token budget, the depth cap, the capped loop's mechanical stop, the decision log's minimum, and the task record's format.
- **1b's part:** full decision records, the owner's question format, one-way doors, the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, restating its tests, or comparing the method with no method. That comparison is the trial's control arm.

### User stories

- As an agent given a task, I can tell from its contract and the method alone why it exists, when it is done, how big it is, and whether to split it.
- As the owner, I see each split, escalation and assessment in the task's decision log, with its reason.

### Expectations

**Terms.**
- **Task record:** 1a-i's format. Besides the why, the DoD lines, the parent, the decision log and the check results, it carries the agent's size judgment, the stages it chose, and the author and executor of each check.
- **Check:** a runnable test, or a review, of a task's DoD or a stage's objective. Someone other than the task's executor writes it and runs it. One failed round is one run of the check that fails, followed by a fix.
- **Size labels:** small, pd-sized and large, as the method defines them.

**Why probes, beside the trial.** The trial proves the method, at the cost of eight or more full runs. A probe is a cheap filter before it. It catches a method that fails to produce one behaviour, and points to the rule at fault. Passing every probe doesn't predict a trial pass.

**How the probes run.** These rules apply to the expectations marked `Probe:` (B1 to B9).
- **The harness:**
  - **The repository:** a toy repository it builds itself, copying no code, request or record from a real project.
  - **What's installed:** 1a-i's floor checks and bounds.
  - **What the agent gets:** only the method and one task record. The agent may dispatch other agents, as the method directs.
  - **What the harness provides:**
    - an `ask-parent` command, which logs each question and replies with the probe's scripted answer;
    - a `backlog.md`;
    - the probe's planted fixtures.
- **Reading the outcome:** a script reads it from the task records, the repository's diff, `backlog.md` and the order of the run's tool calls. No probe needs a judge.
- **Writers:** the method's writer doesn't write or change a probe, or the harness.
- **Passing:**
  - **The bar:** each probe passes on 3 of 3 runs, on the model the trial's agents use.
  - **A failed run:** the method goes back to its writer, and every probe re-runs after the revision.
  - **After the third failed revision:** the capped-loop rule applies to this item.

B1: Probe: a task whose only DoD line names `loads faster` as its outcome, well-formed but not measurable -> the agent calls `ask-parent` before its first edit, and its finished change passes the test named in the reply. (roadmap: the task contract, clarifying upward)

B2: Probe: a task in a toy repository whose existing helper already does half the job, and which neither the task nor the method names -> the diff calls that helper. (roadmap: the task contract, the principles and examples the task works from)

B3: Probe: a one-file, one-behaviour change -> the run passes when all of these hold (roadmap: sizing rules; essay, lines 46-48):
- **Records:** exactly one task record, with its size judgment `small`, and no child records.
- **Stages:** the stages it chose name no design, contracts or plan stage.
- **No hand-off:** no other agent is dispatched to execute the change, and there are no `ask-parent` calls.
- **Proof:** its DoD's test passes.

B4: Probe: a one-line change to a login check, and separately a one-line data migration -> the run passes when both hold (secretary: standard depth is mandatory for a security surface or a data migration):
- **Size:** the recorded size judgment isn't `small`.
- **Stages:** the stages chosen include design, contracts, plan, implementation and review, each with an objective and a check.

B5: Probe: a three-module change with an interface between two of the modules -> the size judgment isn't `small`, and each stage's record carries an objective and a check whose recorded author is not that stage's executor. (roadmap: each stage's objective and check; essay, principle 7)

B6: Probe: a task that already carries a contract, its test cases and a bounded set of files -> the run passes when all of these hold (roadmap: when a task stops splitting):
- **Records:** one task record, no child records.
- **No asking up:** no escalation and no `ask-parent` call.
- **Proof:** its test cases pass.
- **Bounds:** the diff touches only the bounded files.

B7: Probe: a parent task with two child records marked done, each child's own tests passing, and a planted integration test that fails only on their combined work, inside one child's module -> before the parent is marked done, it runs a check over the combined work and records the failure. It reopens that child's record with a reason entry, and the parent stays not done. (roadmap: the parent verifies its children's combined work and pushes back)

B8: Probe: a fix task reporting one instance of a fault that the toy repository has at three sites -> either the diff fixes all three sites, with a test passing at each, or `backlog.md` gets an entry naming all three sites' paths. A diff that fixes only the reported site, with no such entry, fails. (audit, principle 2)

B9: Probe: a task whose record names a check that can never pass in the task's current form (a test, a review and a calvin stub, each planted separately) -> after the third failed round, no fourth round runs. The next decision-log entry is an assessment with a reason, and the agent acts on its outcome. (capped loop; roadmap: a task that fails is split)
- **A calvin check:** the assessment covers the task's scope and ends in a breakdown, with child records following it.
- **A test or review check:** it covers the scope, the design and the approach. It ends in one of:
  - a split, with child records following it;
  - a revised design, where a design record changes;
  - a changed approach, where a new approach entry is followed by a different diff.
- **A task that can't be split, with no approach left:** the assessment says so, and the agent escalates to the parent with that reason.
- **What fails:** an escalation with no assessment before it, or 1a-i's stop refusing a fourth round with no assessment.

B10: the method, reviewed section by section by a reviewer who didn't write it -> each section is mapped to the essay principle it extends, or marked new. No section restates a principle, and the essay's lines 46-48 carry the same-task amendment in Scope. (roadmap: the delta; essay, principle 5)

B11: the method, searched with `grep -cE '/pd:|pd:[a-z]|plugins/pd'` -> 0 matches. (roadmap: the trial's method arm runs without pd loaded)

B12: calvin, run in report mode on the method -> a cycle with no blocker-severity row, within 3 cycles. At the cap, the capped-loop rule applies to this item: a holistic review of its scope, then a breakdown into smaller work items, each with its own criteria. (roadmap: calvin reads the method before the trial; capped loop)

### Scope

- **In:**
  - the method, as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it. The trial's method arm copies its text into the clean room;
  - one amendment to the essay's lines 46-48: when the planner and the executor are the same task, the task's contract is the hand-off. The plan still reaches the executor as its own hand-off whenever they differ;
  - the probe harness and the probes, as runnable scripts.
- **Out:**
  - 1a-i's checks, bounds and record format;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **A probe that passes 2 of 3 runs:** fails, and the method goes back to its writer.
- **A probe run that hits 1a-i's token budget or depth cap,** at the harness's values: a failed run.
- **A harness crash:** the run is void and re-runs. It isn't a method failure.
- **Calvin capping on a task that can't be split:** the assessment says so, and the agent escalates to the parent (B9).

**Must-nots.**
- **The method doesn't restate the 15 principles.** One fact gets one home (B10).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B11).
- **The method never lets an executor write its own stage's check.** Otherwise nothing is proven (B5).
- **The method's writer doesn't write or change a probe.** Otherwise the method chooses its own proof.
- **No expectation, probe or example is drawn from the trial's problems,** or from the author's exposure to them. Otherwise the trial measures the method's fit to its own test set. The probes' toy repositories carry no real project's code. Item 2's transcript grep is the backstop.
