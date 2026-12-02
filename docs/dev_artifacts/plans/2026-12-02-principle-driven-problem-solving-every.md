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

**Definition of done for the roadmap.** Each test below can fail. Margins marked *(proposed)* await the owner's ruling. Setup details are left to the Criteria of the item that owns them (listed at the end).
- **Structure emerges.** The trial runs three past problems, chosen as follows:
  - **Selection:** the trial's Criteria picks past work items that have a recorded token figure.
  - **Size labels:** each label comes from the mode pd ran the problem in (express or small means small, standard means pd-sized). The labels are used only for scoring, and agents are never told them.
  - **Runs:** the small and pd-sized problems run twice each, the large one once, and every run must pass.

  Each run is held to these conditions:
  - **Isolation:** an isolated clone, cut at the commit before the change, with pd not loaded as a plugin, and without the change's later commits or its records.
  - **The rigor floor stays:** the method's own stages carry it (an independent check against the DoD, then review and QA at the end), and a run that skips them fails.
  - **Recorded stages:** each agent records which stages it chose and why.
  - **Objectives first:** each stage's objective and check are written before the stage runs.
  - **Questions:** a question that reaches the root is answered by the trial conductor from the original work item's recorded decisions, and counted.

  A run passes when:
  - **Quality holds** (decision@2026-12-01 21:15+08:00 in the PRD's log): the result meets the original change's expectations and passes its tests.
  - **small:** the problem runs as one task: clarity check, the work, an independent check against its DoD, then review. There is no separate design or plan stage.
  - **pd-sized:** the problem produces design, contracts, plan, implementation and review, each with its own objective and check.
  - **large:** the problem is split into child tasks, each with its own why, measurable DoD and record. The parent's check of the children's combined work passes, and every split, escalation and combine is logged.

  The method names the stages, so emergence shows in the contrast. The same method, unchanged, gives three different shapes, and each agent's recorded reasons cite the problem's size.
- **No task lacks a why or a measurable DoD.** After the trial, the conductor checks every brief the trial produced against the method's task contract. Calvin's questions on those briefs are input to that check. The test passes when no brief fails. This only measures the trial: calvin on text written during a run stays out (the scope ruling above).
- **Cheaper than before** *(proposed margins)*:
  - a small run uses at most half its baseline's tokens;
  - a pd-sized or large run uses no more than its baseline's.

  The baselines:
  - the small and pd-sized problems: their own recorded runs;
  - item 114: its run;
  - a past roadmap: the summed figures of its work items.
- **pd gets simpler** *(proposed margin)*. After the retirement item, the non-test files under `plugins/pd/` hold at least 25% fewer lines than at v8.2.0. That count was 20,706 lines on 2026-12-02, for `skills`, `workflows`, `commands`, `hooks`, `scripts`, `agents`, `references` and `templates`, excluding test directories.
- **Installed pd runs the method.** After retirement, installed pd reruns the small and pd-sized trial problems and passes the same tests.
- **Autonomy** (item 4): no question reaches the owner except one-way doors, and every question that does uses the owner's question format.

**If the trial fails a test,** the work goes back to item 1. The method is revised and the failing problem re-run. Nothing is retired until every test passes. After the third failure of the same test, the owner decides.

**Order.**
1. **principles-method-for-every-task** writes the method as an extension of `docs/workflow-principles.md`. Its Design decides where the method lives so that installed pd ships it. It covers:
   - the contract every task carries: the why, the measurable DoD, the principles and examples it works from, and clarifying upward when any is missing;
   - each stage's objective and check, and the small-problem path above. Whether the essay's "the plan still reaches the executor as its own hand-off" (`docs/workflow-principles.md:46-48`) still holds for a small change is part of item 1's delta;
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
2. **emergence-trial-on-past-problems** runs the method on the three problems and measures it against the definition of done above.
3. **retire-machinery-the-trial-makes-redundant** removes phases, modes, gates and skills. A piece goes when the trial passed without it and it carries no part of the rigor floor. The item's Criteria lists each piece with that evidence.
4. **autonomy-trial-on-uncut-problem** is the vision's first full test. The owner gives the secretary one problem they would normally cut down, uncut. The secretary asks only about objectives and constraints, and the rest runs with YOLO on. The owner reads the decision log afterwards.

**Left to each item's Criteria:**
- **emergence-trial-on-past-problems:**
  - which problems run;
  - the exact list of what the clone leaves out, and how the trial checks that nothing else reached the agents;
  - what counts as a review round with pd's gates off, so it compares with the baselines.
- **retire-machinery-the-trial-makes-redundant:** which piece each trial result licenses removing.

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
