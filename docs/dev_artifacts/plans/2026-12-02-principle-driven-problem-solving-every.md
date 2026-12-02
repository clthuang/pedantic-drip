---
id: 2026-12-02-principle-driven-problem-solving-every
type: plan
title: Principle-driven problem solving at every size
status: active
origin: brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md
roadmap:
  - workitem: workitems/2026-12-02-agent-brief-carries-why-and-done
  - planned: decision-records-for-every-decision
  - planned: default-constitution-and-goals-statement
  - planned: small-problems-run-as-one-node
    after: [agent-brief-carries-why-and-done]
  - planned: split-status-for-oversized-tasks
    after: [agent-brief-carries-why-and-done]
  - planned: autonomy-trial-on-uncut-problem
    after: [decision-records-for-every-decision, small-problems-run-as-one-node, split-status-for-oversized-tasks]
---
# Principle-driven problem solving at every size

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

Next: Criteria for the first work item, agent-brief-carries-why-and-done. decision-records-for-every-decision has no dependency and can start beside it.

## Links

- The PRD, its merit study and the owner's rulings: `docs/dev_artifacts/brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md`



## Why

**The long-term vision** (decision@2026-12-02 00:59+08:00): "The long term vision is that I can just speak to the secretary and the secretary will ask me some clarification questions on the objectives and constraints and then just figure out the rest". Each item below moves toward it. The owner answers questions about objectives and constraints once, at the root, and agents work out everything else against the principles, logging every decision.

**What the owner wants.** The owner asked for four things (decision@2026-12-02 00:28+08:00 in the PRD's log):
1. **Small problems shouldn't run the whole workflow.**
2. **The same principles and rigor at every size,** starting with "every agent is clear on the why and the definition of done of the delegated task".
3. **Principles and metrics specified well enough** that decisions can be delegated.
4. **More and more autonomy.**

**What the merit study found.** The study, re-scored after the owner pointed out that pd's logs only hold work already cut to fit pd, supports the following:
- **Small items run the full chain.** The two small items ran 12 and 21 review rounds on 5.2M and 8.4M tokens.
- **An executor in plan mode is never pointed at the why** (`plugins/pd/workflows/implement-tasks.js:45-47`).
- **Recursion's depth is unproven.** Usage logs can't show it, and prior art shows no measured gain on software work.

**The owner's rulings.**
- **Rigor floor** (decision@2026-12-02 00:34+08:00). Every node, at any size, keeps:
  - a clear why and a measurable definition of done, checked before work starts;
  - an independent check against that definition;
  - every decision logged;
  - full review, QA and security at merge.
- **Calvin** runs on every cross-context handoff. It sits apart from the workflow's ceremony.
- **The roadmap** is the five work items below (decision-2@2026-12-02 00:34+08:00).

**Order.**
- **First, in parallel:**
  - agent-brief-carries-why-and-done (problem 2): every delegated agent's brief points to the why (the work item's goals and its roadmaps' Why) and its definition of done (the expectations it serves). The principles come from default-constitution-and-goals-statement;
  - decision-records-for-every-decision (problem 3);
  - default-constitution-and-goals-statement: the default constitution the owner asked for (PRD goal 5), plus the goals-and-appetite statement agents decide against (problem 3).
- **Then, both after the brief:**
  - small-problems-run-as-one-node (problem 1);
  - split-status-for-oversized-tasks.
- **Last,** autonomy-trial-on-uncut-problem (problem 4, and the vision's first full test): the owner gives the secretary one problem they would normally cut down, uncut. The secretary asks only about objectives and constraints, then the rest runs with YOLO on. Success means no further question reaches the owner except one-way doors, and the owner reads the decision log afterwards. Nested depth and a combine check at each node get built only if this trial needs them.

## Log

## 2026-12-02 00:58+08:00 note
Added `planned: default-constitution-and-goals-statement`, with no dependency. The owner asked for a default constitution (PRD goal 5, decision@2026-12-01 21:15+08:00), and the first five-item roadmap left it out by mistake. The first work item's shape.md names it as the home for principles.

## 2026-12-02 00:59+08:00 decision
Q: (unprompted, during the first work item's Criteria) what is the long-term aim?
A (user, verbatim): "The long term vision is that I can just speak to the secretary and the secretary will ask me some clarification questions on the objectives and constraints and then just figure out the rest"
