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
    reason: emergence-trial-on-past-problems tests it and retire-machinery-the-trial-makes-redundant delivers it (decision@2026-12-02 12:36+08:00)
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

**Definition of done for the roadmap.**
- **Structure emerges.** The trial runs three past problems, each with a recorded run, under these conditions:
  - each runs in an isolated clone cut at the commit before its change;
  - pd's phase skills, gates and hooks are off, and agents get only the method;
  - each agent records which stages it chose and why;
  - each stage's objective and check are written before the stage runs.

  Pass means:
  - **small:** the small problem is done with implement and verify alone, with no separate design or plan document;
  - **pd-sized:** the pd-sized problem produces design, contracts, plan, implementation and review, each stage with its own objective and check;
  - **large:** the large problem is split into child tasks, each with its own why and measurable DoD.

  The large problem is either item 114 ("Do them all in one go", the one large request handed over uncut, `docs/dev_artifacts/workitems/114-pd-data-model-hardening/retro.md:43`), or a past roadmap the owner cut into work items, handed over as its original request. The trial's Criteria picks one.
- **No task lacks a why or a measurable DoD.** After the trial, calvin is run once over the briefs it produced and finds none. This only measures the trial. Calvin on text written during a run stays out (the scope ruling above).
- **Cheaper than before.** Each trial run costs less, in tokens and review rounds, than the recorded baseline:
  - the small and pd-sized problems: their own historical runs;
  - item 114: its run;
  - a past roadmap: the summed cost of its work items.
- **pd gets simpler.** After the retirement item, pd's skills, workflows and gate scripts hold fewer lines than at v8.2.0.

**Order.**
1. **principles-method-for-every-task** writes the method as an extension of `docs/workflow-principles.md`. Its Design decides where the method lives so that installed pd ships it. It covers:
   - the contract every task carries: the why, the measurable DoD, the principles and examples it works from, and clarifying upward when any is missing;
   - each stage's objective and check;
   - when a task stops splitting;
   - decision records, so the next agent sees why and how (from `decision-records-for-every-decision`);
   - the default constitution, and the goals-and-appetite statement agents decide against (from `default-constitution-and-goals-statement`). This statement narrows the secretary's root questions to objectives and constraints;
   - the delta beyond the 15 principles `docs/workflow-principles.md` already states, without restating them.

   Calvin reads it before the trial.
2. **emergence-trial-on-past-problems** runs the method on the three problems and measures it against the definition of done above.
3. **retire-machinery-the-trial-makes-redundant** removes the phases, modes and gates the trial shows the method reproduces without them.
4. **autonomy-trial-on-uncut-problem** is the vision's first full test. The owner gives the secretary one problem they would normally cut down, uncut. The secretary asks only about objectives and constraints, and the rest runs with YOLO on. Success means no further question reaches the owner except one-way doors, and the owner reads the decision log afterwards.

## Log

## 2026-12-02 00:58+08:00 note
Added `planned: default-constitution-and-goals-statement`, with no dependency. The owner asked for a default constitution (PRD goal 5, decision@2026-12-01 21:15+08:00), and the first five-item roadmap left it out by mistake. The first work item's shape.md names it as the home for principles.

## 2026-12-02 00:59+08:00 decision
Q: (unprompted, during the first work item's Criteria) what is the long-term aim?
A (user, verbatim): "The long term vision is that I can just speak to the secretary and the secretary will ask me some clarification questions on the objectives and constraints and then just figure out the rest"

## 2026-12-02 12:36+08:00 decision
Q: what should happen to work item 2026-12-02-agent-brief-carries-why-and-done and this six-item roadmap, given the owner's principles (decision@2026-12-02 12:34+08:00 in that work item's log)? The options were "Re-cut around principles", which drops the five unstarted or abandoned items, then writes the method, runs the emergence trial on three past problems and retires the machinery the trial makes redundant; "Reframe work item 1 only"; and "Reopen the brainstorm".
A (user, verbatim): "Re-cut around principles (Recommended)"
