---
id: 2026-12-02-principle-driven-problem-solving-every
type: plan
title: Principle-driven problem solving at every size
status: active
origin: brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md
roadmap:
  - dropped: agent-brief-carries-why-and-done
    reason: its criteria checked only that brief lines exist in today's scripts and branches; superseded by principles-method-for-every-task (decision-2@2026-12-02 12:34+08:00)
  - dropped: decision-records-for-every-decision
    reason: folded into principles-method-for-every-task (decision@2026-12-02 12:36+08:00)
  - dropped: default-constitution-and-goals-statement
    reason: folded into principles-method-for-every-task (decision@2026-12-02 12:36+08:00)
  - dropped: small-problems-run-as-one-node
    reason: the small-problem path (one task: clarity check, the work, an independent check, review at merge) moves into principles-method-for-every-task, emergence-trial-on-past-problems tests it, and retire-machinery-the-trial-makes-redundant removes the stages it skips (decision@2026-12-02 12:36+08:00)
  - dropped: split-status-for-oversized-tasks
    reason: the method's recursion covers splitting, and emergence-trial-on-past-problems tests it (decision@2026-12-02 12:36+08:00)
  - planned: principles-method-for-every-task
  - planned: emergence-trial-on-past-problems
    after: [principles-method-for-every-task]
  - planned: retire-machinery-the-trial-makes-redundant
    after: [emergence-trial-on-past-problems]
  - planned: autonomy-trial-on-uncut-problem
    after: [retire-machinery-the-trial-makes-redundant]
---
# Principle-driven problem solving at every size

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

Next: land this re-cut on main, then create `principles-method-for-every-task` and run its Criteria.

## Links

- The PRD, its merit study and the owner's rulings: `docs/dev_artifacts/brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md`



## Why

**The long-term vision** (decision@2026-12-02 00:59+08:00): "The long term vision is that I can just speak to the secretary and the secretary will ask me some clarification questions on the objectives and constraints and then just figure out the rest". Each item below moves toward it. The owner answers questions about objectives and constraints once, at the root. Agents work out everything else against the principles, logging every decision.

**What the owner wants.** The owner asked for four things (decision@2026-12-02 00:28+08:00 in the PRD's log):
1. **Small problems shouldn't run the whole workflow.**
2. **The same principles and rigor at every size,** starting with "every agent is clear on the why and the definition of done of the delegated task".
3. **Principles and metrics specified well enough** that decisions can be delegated.
4. **More and more autonomy.**

**The owner's principles** (decision@2026-12-02 12:34+08:00 in `workitems/2026-12-02-agent-brief-carries-why-and-done/log.md`, verbatim there). The aim is to "simplify the current rigid workflow into something principle based so that agents will automatically discover the same workflow structure when the problem size is right and then scale the workflow appropriate when the problem sizes change":
1. **Every task has a clear why and measurable DoDs.** The DoDs are observable and quantifiable, and qualitative properties are approximated by metrics. A delegated task that lacks either is clarified before work starts.
2. **The breakdown is fractal.** Design, contracts, plan, implementation, then review and validate. Each stage starts with its own objective and DoD, aligned to the high-level goal (for design: separation of concerns, a clear responsibility for each module). The agent is then free to find the solution.
3. **Principles and examples come first.** Agents work from existing principles, from existing code, or from principles they write down before executing. The next agent can then see both why and how.

**What the merit study found.** The study was re-scored after the owner pointed out that pd's logs hold only work already cut to fit pd. These figures are the trial's baselines:
- **Small items run the full chain.** The two small items ran 12 and 21 review rounds, on 5.2M and 8.4M tokens.
- **Recursion's depth is unproven.** Usage logs can't show it, and prior art shows no measured gain on software work.

**The owner's rulings.**
- **Rigor floor** (decision@2026-12-02 00:34+08:00). Every task, at any size, keeps:
  - a clear why and a measurable definition of done, checked before work starts;
  - an independent check against that definition;
  - every decision logged;
  - full review, QA and security at merge.
- **Calvin** runs on every cross-context handoff. It sits apart from the workflow's ceremony.
- **Calvin's scope** (decision@2026-12-02 09:38+08:00 in `workitems/2026-12-02-agent-brief-carries-why-and-done/log.md`): "Every handed-over doc (Rec.)". Calvin runs on every document a brief points to, and on the briefs' fixed wording. It doesn't run on text written during a run.
- **Re-cut around principles** (decision@2026-12-02 12:36+08:00):
  - the first roadmap is replaced by the four items below;
  - no item adds machinery keyed to today's phases, modes or scripts;
  - the principles are tried on real work before any phase, mode or gate is removed.

**Definition of done for the roadmap.** Each test below can fail. The detailed setup belongs to the Criteria of the item that owns it, and the questions it must answer are listed at the end.

*Before retirement: the trial (item 2).*
- **Structure emerges.** The trial runs three past problems, each with recorded expectations:
  - **small:** one the owner ran in express or small mode;
  - **pd-sized:** one the owner ran in standard mode;
  - **large:** a past roadmap the owner cut into several work items, handed over as its original request.

  Every run is held to these conditions:
  - **Isolation:** the run is cut at the commit before the change, and nothing of the solution reaches the agents. That means none of its later commits, its records, or answers taken from them.
  - **Method only:** pd is not loaded, and the agents get the method.
  - **Rigor floor:** every run keeps all four parts of the rigor floor above.
  - **Questions:** a question that reaches the root is answered only from the problem's original inputs (its request, PRD or RCA). Every such question is counted.
  - **Size is judged:** agents aren't told the size. Each agent records its own judgment of the size, and the stages it chose because of it.

  A run passes when:
  - **Size matches:** the recorded size judgment matches the problem's label.
  - **Shape matches:**
    - **small:** one task, with no child tasks and no separate design or contracts stage;
    - **pd-sized:** design, contracts, plan, implementation and review, each with its objective and check written before it runs;
    - **large:** child tasks, each with its own why, measurable DoD and record. The parent's check of their combined work passes, and every split, escalation and combine is logged.
  - **Quality holds** (decision@2026-12-01 21:15+08:00 in the PRD's log): an independent reviewer finds every one of the original change's expectations met by the result.

  After any change to the method, all three problems re-run. The small and pd-sized problems run twice each, and every run must pass.
- **No task lacks a why or a measurable DoD.** After the trial, the conductor checks every brief the trial produced against the method's task contract. Calvin's questions on those briefs are input to that check. The test passes when no brief fails. This only measures the trial: calvin on text written during a run stays out (the scope ruling above).
- **Cost is reported, not tested** (decision@2026-12-02 13:41+08:00). Each run's tokens and review rounds are reported beside the original run's recorded figures, where those exist.

*After retirement: items 3 and 4.*
- **pd gets simpler** (decision@2026-12-02 13:41+08:00). The non-test files under `plugins/pd/` hold at least 25% fewer lines than at v8.2.0. That count was 20,706 lines on 2026-12-02, for `skills`, `workflows`, `commands`, `hooks`, `scripts`, `agents`, `references` and `templates`, excluding test directories.
- **Installed pd runs the method.** Installed pd reruns the trial's small and pd-sized problems under every trial condition except "pd is not loaded", and passes the same tests.
- **Autonomy** (item 4). After the secretary's opening questions on objectives and constraints, no question reaches the owner except one-way doors. Every question that does reach the owner uses the owner's question format.

**If a test fails:**
- **A trial test:** the work goes back to item 1. The method is revised and all three problems re-run. Nothing is retired until every trial test passes. After the third failure of the same test, the owner decides.
- **A post-retirement test:** the work goes back to item 3. Each removal lands as its own revertible commit, and a removal a failing test traces back to is reverted or replaced by the method.

**Order.**
1. **principles-method-for-every-task** writes the method as an extension of `docs/workflow-principles.md`. Its Design decides where the method lives so that installed pd ships it. It covers:
   - the contract every task carries: the why, the measurable DoD, the principles and examples it works from, and clarifying upward when any is missing;
   - each stage's objective and check;
   - how an agent judges a problem's size, and which stages that judgment calls for. Whether the essay's "the plan still reaches the executor as its own hand-off" (`docs/workflow-principles.md:46-48`) still holds for a small change is part of item 1's delta, and the small test above passes either way;
   - when a task stops splitting. Each split gets its own record (the owner's "ticket", decision@2026-12-01 21:19+08:00). The parent verifies and QAs its children's combined work, and pushes back when changes are needed (same decision);
   - decision records, so the next agent sees why and how (from `decision-records-for-every-decision`, PRD lines 394-399). These cover:
     - what counts as a decision, and where an agent inside a run logs it (PRD open question 2);
     - every split, escalation and combine logged (decision@2026-12-01 21:12+08:00);
     - Context and Recommendation;
     - `Supersedes:`;
     - a decision trace on `defect`;
     - a "needed more" marker;
   - the owner's question format: clear context, implications, a premortem summary and a recommendation, checked on every question (decision@2026-12-01 21:15+08:00);
   - what counts as a one-way door, and who decides that during a run (PRD open question 5);
   - the default constitution, and the goals-and-appetite statement agents decide against (from `default-constitution-and-goals-statement`). This statement narrows the secretary's root questions to objectives and constraints;
   - the delta beyond the 15 principles `docs/workflow-principles.md` already states, without restating them.

   Calvin reads it before the trial.
2. **emergence-trial-on-past-problems** runs the method on the three problems and measures the trial tests above.
3. **retire-machinery-the-trial-makes-redundant.** The trial runs without any pd piece, so a pass licenses removing every phase, mode, gate and skill that carries no part of the rigor floor. A piece that carries part of the floor stays, unless the method takes that part over. The item's Criteria lists each piece with its evidence.
4. **autonomy-trial-on-uncut-problem** is the vision's first full test. The owner gives the secretary one problem they would normally cut down, uncut. The secretary asks only about objectives and constraints, and the rest runs with YOLO on. The owner reads the decision log afterwards.

**Left to each item's Criteria:**
- **emergence-trial-on-past-problems:**
  - **Which problems run.** pd's own work items edit pd itself, so a clone of this repository holds pd's skills and phase documents within the agents' reach. Prefer problems from the owner's other projects that use pd. A problem from this repository qualifies only if the clone can hold back pd's workflow documents without holding back the files the problem changes.
  - **What the clone leaves out,** and how the trial checks that nothing else reached the agents.
  - **What happens to a question the original inputs can't answer.**
  - **What counts as a review round** with pd off, so cost compares with the original runs.
- **retire-machinery-the-trial-makes-redundant:** which part of the rigor floor each remaining piece carries.

## Log

## 2026-12-02 00:58+08:00 note
Added `planned: default-constitution-and-goals-statement`, with no dependency. The owner asked for a default constitution (PRD goal 5, decision@2026-12-01 21:15+08:00), and the first five-item roadmap left it out by mistake. The first work item's shape.md names it as the home for principles.

## 2026-12-02 00:59+08:00 decision
Q: (unprompted, during the first work item's Criteria) what is the long-term aim?
A (user, verbatim): "The long term vision is that I can just speak to the secretary and the secretary will ask me some clarification questions on the objectives and constraints and then just figure out the rest"

## 2026-12-02 12:36+08:00 decision
Q: what should happen to work item 2026-12-02-agent-brief-carries-why-and-done and this six-item roadmap, given the owner's principles (decision@2026-12-02 12:34+08:00 in that work item's log)? The options were "Re-cut around principles", which drops the five unstarted or abandoned items, then writes the method, runs the emergence trial on three past problems and retires the machinery the trial makes redundant; "Reframe work item 1 only"; and "Reopen the brainstorm".
A (user, verbatim): "Re-cut around principles (Recommended)"

## 2026-12-02 12:46+08:00 review calvin cycle 1 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-principle-driven-problem-solving-every/calvin-cycle-1.md (66 rows, 30 blockers), on lines 1–105.
- **Resolved by revision:**
  - Tests that couldn't fail:
    - rows 22 and 25: quality is now the original change's expectations and tests;
    - row 26: emergence is read from the contrast across sizes;
    - row 29: the large problem must be finished and pass its combine check;
    - row 32: the conductor checks briefs against the task contract, with calvin's questions as input.
  - Trial setup:
    - rows 14 and 15: selection by recorded token figure, size labels from pd's mode, kept from the agents;
    - row 16: the small and pd-sized problems run twice;
    - row 19: the method's own stages carry the rigor floor;
    - row 45: root questions are answered from the original work item's decisions, and counted;
    - row 37: only problems with a recorded figure are eligible.
  - Missing asks:
    - row 48: decision records' parts are listed under item 1;
    - row 59: the question format;
    - row 60: the parent's verify, QA and push-back;
    - row 61: each split gets a record, and every split, escalation and combine is logged.
  - The rest:
    - row 23: the essay's small-change line is part of item 1's delta;
    - row 2: the small-problem path moves into item 1;
    - rows 4 and 5: what counts as a decision is item 1's (PRD question 2);
    - row 41: the line count's directories are named;
    - row 51: the removal rule;
    - rows 54 and 55: autonomy joins the definition of done, and one-way doors are item 1's (PRD question 5);
    - row 64: installed pd reruns the trial after retirement;
    - row 65: a failure path with a cap of three.
- **Deferred to the trial's Criteria, and listed in the plan:**
  - rows 17 and 18: what the clone leaves out, and the leak check;
  - row 36: what counts as a review round.
- **Went to the owner:** rows 35 and 40, the cost and line-count margins (marked *proposed*).
- **Minor rows:** not answered one by one. Cycle 2 is scoped to the revision.

## 2026-12-02 13:41+08:00 decision
Q: which cost margin must the trial beat (calvin cycle 1, row 35)? The options were "Small ≤ 50%, others ≤ 100%", "Every size ≤ 75%" and "No cost bar, report only".
A (user, verbatim): "No cost bar, report only"

## 2026-12-02 13:41+08:00 decision-2
Q: how much smaller must pd end up (calvin cycle 1, row 40)? The v8.2.0 count is 20,706 non-test lines under plugins/pd/. The options were "at least 25%", "at least 10%" and "fewer lines, no fixed margin".
A (user, verbatim): "At least 25% fewer lines (Recommended)"

## 2026-12-02 13:41+08:00 decision-3
Q: once calvin cycle 2's blockers are fixed or capped, open and merge the docs PR that lands the re-cut on main?
A (user, verbatim): "PR after calvin (Recommended)"

## 2026-12-02 13:41+08:00 review calvin cycle 2 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-principle-driven-problem-solving-every/calvin-cycle-2.md (27 rows, 14 blockers). The owner got no row: the margins were already asked.
- **Resolved by revision:**
  - row 1: trial runs keep all four parts of the rigor floor, security included;
  - row 3: root questions are answered only from the problem's original inputs, never its solution;
  - row 5: quality is judged by an independent reviewer against the original expectations, not by the original tests;
  - rows 6 and 7: item 114 is no longer named;
  - row 9: large is defined as a past roadmap handed over as its original request;
  - row 10: the small test no longer depends on how the plan is handed over;
  - row 11: agents judge the size, recorded and scored against the label;
  - row 12: any method change re-runs all three problems;
  - row 13: the tests are split into before and after retirement, with a failure path for each;
  - row 14: the installed-pd rerun keeps every trial condition but one;
  - row 15: the secretary's opening questions on objectives and constraints are exempt;
  - row 18: the removal rule follows from the trial running without any pd piece.
- **Deferred to the trial's Criteria, with the constraint stated:** row 24. Problems from the owner's other projects are preferred, because a clone of this repository keeps pd's documents within reach.
- **Minor rows:** not answered one by one. Calvin is not run a third time: the owner chose to land the re-cut once cycle 2's blockers were fixed, and the next item's calvin re-reads this Why.
