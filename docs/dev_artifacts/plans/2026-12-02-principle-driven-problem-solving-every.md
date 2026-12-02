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
    reason: folded into decisions-questions-and-constitution (decision@2026-12-02 12:36+08:00; decision-3@2026-12-02 15:00+08:00)
  - dropped: default-constitution-and-goals-statement
    reason: folded into decisions-questions-and-constitution (decision@2026-12-02 12:36+08:00; decision-3@2026-12-02 15:00+08:00)
  - dropped: small-problems-run-as-one-node
    reason: the small-problem path (one task: clarity check, the work, an independent check, review at merge) moves into principles-method-for-every-task, emergence-trial-on-past-problems tests it, and retire-machinery-the-trial-makes-redundant removes the stages it skips (decision@2026-12-02 12:36+08:00)
  - dropped: split-status-for-oversized-tasks
    reason: the method's recursion covers splitting, and emergence-trial-on-past-problems tests it (decision@2026-12-02 12:36+08:00)
  - planned: yolo-baseline-on-a-real-item
  - workitem: workitems/2026-12-02-principles-method-for-every-task
    after: [yolo-baseline-on-a-real-item]
  - planned: emergence-trial-on-past-problems
    after: [principles-method-for-every-task]
  - planned: retire-machinery-the-trial-makes-redundant
    after: [emergence-trial-on-past-problems]
  - planned: decisions-questions-and-constitution
    after: [principles-method-for-every-task]
  - planned: autonomy-trial-on-uncut-problem
    after: [retire-machinery-the-trial-makes-redundant, decisions-questions-and-constitution]
---
# Principle-driven problem solving at every size

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

Next: the owner names the real work item for `yolo-baseline-on-a-real-item`. `principles-method-for-every-task` (1a) waits for it.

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
- **The floor stays mechanical** (decision@2026-12-02 15:00+08:00). Each part of the floor stays a script or hook check that blocks the work. Each check is attached to a task, at any size, not to a phase exit:
  - no start without a why and a done;
  - no "done" without an independent check result;
  - no merge without review, QA and security.

  Only the ceremony moves into the method as prose: which stages run, in what order, and which documents get written. This rests on the essay's best evidence: one defect class turned up seven times, "the gates caught all seven, and the written rule against it stopped none of them" (`docs/workflow-principles.md:416-421`).
- **Decision log** (decision-4@2026-12-02 15:00+08:00): every decision gets a one-line entry. A decision that changes structure, interfaces or dependencies gets a full record, with context, recommendation and what it supersedes.
- **Calvin** runs on every cross-context handoff. It sits apart from the workflow's ceremony.
- **Calvin's scope** (decision@2026-12-02 09:38+08:00 in `workitems/2026-12-02-agent-brief-carries-why-and-done/log.md`): "Every handed-over doc (Rec.)". Calvin runs on every document a brief points to, and on the briefs' fixed wording. It doesn't run on text written during a run.
- **Re-cut around principles** (decision@2026-12-02 12:36+08:00), revised after an independent review (decision-3@2026-12-02 15:00+08:00):
  - no item adds machinery keyed to today's phases, modes or scripts;
  - the principles are tried on real work before any phase, mode or gate is removed;
  - a YOLO baseline on today's pd runs first;
  - the method is split into the part the trial needs (item 1a) and the part the autonomy trial needs (item 1b).
- **The independent review.** A Fable-model reviewer read the plan, the PRD and the essay without the conductor's conclusions. Its report is `agent_sandbox/2026-12-02/fable-review-principle-driven/review.md`. Its verdict was "proceed with changes", and the trial design below adopts its changes.

**Definition of done for the roadmap.** Each test below can fail, and the failure results are fixed before anything runs. The detailed setup belongs to the Criteria of the item that owns it, and the questions it must answer are listed at the end.

*First: the YOLO baseline (item 0).*
- **Baseline recorded.** The owner names one real work item, which runs under today's pd with YOLO on. Reported:
  - tokens and review rounds;
  - every question that reached the owner;
  - the owner's blind audit of a sample of the decisions YOLO made on their behalf.

  It passes or fails nothing. It gives items 2 and 4 something to beat.

*Before retirement: the trial (item 2).*
- **Problems.** Three past problems, each with recorded expectations:
  - **small:** one the owner ran in express or small mode;
  - **pd-sized:** one the owner ran in standard mode;
  - **large:** a past roadmap the owner cut into several work items, handed over as its original request.

  A held-out problem is added: the next real work item after item 1a, run on the method alone. The method is never revised on the held-out problem's result.
- **Arms.** Each problem runs twice:
  - **the method arm:** agents get the method;
  - **the control arm:** the same agents get no method, only the floor checks.
- **Clean room, for every run.** Nothing of the solution reaches the agents:
  - **No solution history:** a history-free export of the commit before the change, with no git remote, no later commits and none of the change's records.
  - **A clean profile:** no user-level CLAUDE.md, no hooks other than the floor checks, and no cross-session memory.
  - **An unbiased author:** whoever writes the method hasn't read the trial problems' solutions.
  - **Root questions:** a question that reaches the root is answered only from the problem's original inputs (its request, PRD or RCA). Every such question is counted.
- **Agents judge size.** Agents aren't told the size. Each agent records its judgment of the size and the stages it chose.
- **Every run is held to the floor:** its floor checks must pass.
- **Quality holds** (decision@2026-12-01 21:15+08:00 in the PRD's log). Acceptance checks are written from the original change's expectations before any run and hidden from the agents. The test passes when every check runs and passes. The owner also does a blind merge review of each method-arm result.
- **The method beats the control.** It must win on at least one of quality, small-problem cost or shape-for-size, and lose on none.
- **Shape matches size** in the method arm:
  - **small:** one task, with no child tasks and no separate design or contracts stage;
  - **pd-sized:** design, contracts, plan, implementation and review, each with an objective and a check, and the check written by someone other than the stage's executor;
  - **large:** child tasks, each with its own why, measurable DoD and record. The parent's check of their combined work passes, and every split, escalation and combine is logged.
- **Small problems cost less** (decision-2@2026-12-02 15:00+08:00). A small method-arm run uses at most 50% of its original run's recorded tokens. The other sizes are reported only (decision@2026-12-02 13:41+08:00).
- **No task lacks a why or a measurable DoD.** The floor's start check covers every brief. After the trial, calvin is run once over the briefs as a measurement only. Calvin on text written during a run stays out (the scope ruling above).
- **The held-out problem passes** every test above. Only its result licenses retirement.

*After retirement: items 3 and 4.*
- **pd gets simpler** (decision-2@2026-12-02 13:41+08:00). pd's workflow files hold at least 25% fewer lines than at v8.2.0, which means at most 10,553. The count covers the non-test files under `plugins/pd/` `skills`, `workflows`, `commands`, `hooks`, `scripts`, `agents`, `references` and `templates`. It excludes test files wherever they sit and the data-science components. That count was 130 files and 14,071 lines at v8.2.0, on 2026-12-02.
- **Installed pd runs the method.** Installed pd reruns all three trial problems and the held-out problem under every clean-room condition except "pd is not loaded", and passes the same tests.
- **Real work is watched.** The next five real work items after retirement are reviewed for defects the retired pieces would have caught. Each such defect is logged as a `defect` entry and traced to its removal.
- **Autonomy** (item 4):
  - after the secretary's opening questions on objectives and constraints, no question reaches the owner except one-way doors and the agents' flags;
  - every question that does reach the owner uses the owner's question format;
  - the owner's blind audit of sampled decisions finds no more wrong than in the YOLO baseline. The question count is reported, not targeted.

**Failure results, fixed before the trial runs:**
- **Rethink the direction** if the control arm matches the method arm on quality, small-problem cost and shape, or if the held-out problem fails after the method was tuned. The owner then decides. One live option is to keep the floor checks, drop the ceremony, and drop the method.
- **A trial test fails:** the work goes back to item 1a. The method is revised and all problems except the held-out one re-run. Nothing is retired until every trial test passes. After three failed revisions in total, whichever tests failed, the owner decides.
- **A post-retirement test fails:** the work goes back to item 3. Each removal lands as its own revertible commit. A removal a failing test traces back to is reverted.

**Order.**
0. **yolo-baseline-on-a-real-item** runs one real work item, named by the owner, under today's pd with YOLO on, and records the baseline above.
1. **1a, principles-method-for-every-task,** writes what the trial needs, as an extension of `docs/workflow-principles.md`. Its Design decides where the method lives so that installed pd ships it. It covers:
   - **The task contract:** the why, the measurable DoD, the principles and examples the task works from, and clarifying upward when any is missing.
   - **The floor checks, attached to tasks:** the three mechanical checks in the floor ruling above, designed to fire on any task instead of a phase exit.
   - **Each stage's objective and check,** where the check is never written by the stage's executor (`docs/workflow-principles.md:197-199`).
   - **Explicit sizing rules,** including a minimum depth for security and data-migration work (today's list: the secretary's depth rules). A task that fails is split, rather than its size being trusted to the agent's self-judgment. Whether the essay's "the plan still reaches the executor as its own hand-off" (`docs/workflow-principles.md:46-48`) still holds for a small change is part of 1a's delta, and the small test above passes either way.
   - **When a task stops splitting,** and a cap on depth. Each split gets its own record (the owner's "ticket", decision@2026-12-01 21:19+08:00). The parent verifies and QAs its children's combined work, and pushes back when changes are needed (same decision).
   - **A token budget for each task.**
   - **The delta** beyond the 15 principles `docs/workflow-principles.md` already states, without restating them.

   Calvin reads it before the trial.
2. **emergence-trial-on-past-problems** runs the trial above.
3. **retire-machinery-the-trial-makes-redundant** removes ceremony: fixed phase order, modes and per-stage document gates. It never removes a floor check.
   - **One at a time:** each piece is removed in its own commit, after the defect it catches has been planted and something else is confirmed to still catch it.
   - **Unexercised pieces:** the trial never exercises Clarify, retros, resume, budget caps or the tests-first proof, so each of those needs its own evidence before it goes.
   - **Criteria:** the item's Criteria lists each piece with its evidence.
4. **1b, decisions-questions-and-constitution,** writes what the autonomy trial needs, from `decision-records-for-every-decision` and `default-constitution-and-goals-statement`. It covers:
   - **Decision records,** per the decision-log ruling (PRD lines 394-399). These cover:
     - what counts as structural, interface or dependency;
     - where an agent inside a run logs its decisions (PRD open question 2);
     - every split, escalation and combine logged (decision@2026-12-01 21:12+08:00);
     - `Supersedes:`;
     - a decision trace on `defect`;
     - a "needed more" marker.
   - **The owner's question format:** clear context, implications, a premortem summary and a recommendation, checked on every question (decision@2026-12-01 21:15+08:00).
   - **One-way doors:** what counts as one, who decides during a run (PRD open question 5), and a channel for agents to flag something to the owner.
   - **The default constitution, and the goals-and-appetite statement** agents decide against. This statement narrows the secretary's root questions to objectives and constraints.
5. **autonomy-trial-on-uncut-problem** is the vision's first full test. The owner gives the secretary one problem they would normally cut down, uncut. The secretary asks only about objectives and constraints, and the rest runs with YOLO on. The owner reads the decision log afterwards.

**Left to each item's Criteria:**
- **yolo-baseline-on-a-real-item:** the audit sample's size. The item is backlog 2026-11-27-pd-proof-empty-junit-first (decision@2026-12-02 15:09+08:00).
- **emergence-trial-on-past-problems:**
  - **Which problems run.** pd's own work items edit pd itself, so a clone of this repository holds pd's documents within the agents' reach. Prefer problems from the owner's other projects that use pd. A problem from this repository qualifies only if the clone can hold back pd's workflow documents without holding back the files the problem changes.
  - **How the trial checks that nothing else reached the agents.**
  - **What happens to a question the original inputs can't answer.**
  - **What counts as a review round** with pd off, so cost compares with the original runs.
- **retire-machinery-the-trial-makes-redundant:** the seeded defect for each piece.
- **autonomy-trial-on-uncut-problem:** the audit sample's size.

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

## 2026-12-02 15:00+08:00 decision
Q: should each part of the rigor floor stay a mechanical check (a script or hook that blocks), attached to any task rather than to phase exits, with only the ceremony moving into the method as prose? (Fable review, its improvement 3. The owner first asked: "expand on this. What do: floor, mechanical mean?" The question was then re-asked with both terms explained.)
A (user, verbatim): "Floor stays mechanical (Recommended)"

## 2026-12-02 15:00+08:00 decision-2
Q: should a cost test apply to small problems only, at most 50% of the original run's tokens? (The Fable review argued that cost is the only test that can fail for "small problems shouldn't run the whole workflow". This reopens decision@2026-12-02 13:41+08:00 for small problems only.)
A (user, verbatim): "Small only: ≤ 50% (Recommended)"

## 2026-12-02 15:00+08:00 decision-3
Q: (A) run a YOLO baseline on today's pd before building anything; (B) split item 1 into 1a, for the trial, and 1b, for the autonomy trial. Which do you want?
A (user, verbatim): "A: YOLO baseline first (Recommended), B: Split item 1 (Recommended)"

## 2026-12-02 15:00+08:00 decision-4
Q: how should "every decision logged" work?
A (user, verbatim): "One line each, full record if significant (Recommended)"

## 2026-12-02 15:00+08:00 review fable — independent reviewer
Report: agent_sandbox/2026-12-02/fable-review-principle-driven/review.md (verdict: proceed with changes). The conductor checked its pd claims at file:line:
- 13 of 16 backward moves were real defects (PRD:353);
- the essay's seven-for-seven line (`docs/workflow-principles.md:416-421`);
- the executor never chooses its own proof (`docs/workflow-principles.md:197-199`);
- no README carries `mode: express`, and two carry `mode: small`;
- the 25% bar could be met by removing about 3,484 lines of test files outside tests/ plus about 3,151 data-science lines, with no structure touched. The count is re-scoped to 14,071 workflow-only lines.

Its cited research was not re-fetched by the conductor.
- **Adopted without an owner question:**
  - a control arm and a held-out problem;
  - acceptance checks written before the run and hidden, plus a blind merge review;
  - a clean room;
  - a stage's check written by someone other than its executor;
  - explicit sizing rules, with splitting on failure;
  - a minimum depth for security and migration;
  - a budget for each task;
  - a depth cap;
  - retirement one piece at a time, with seeded defects;
  - evidence required for each unexercised piece;
  - a rethink result fixed in advance;
  - a total revision cap;
  - all problems re-run after retirement;
  - five real items watched afterwards;
  - a blind autonomy audit with a flag channel.
- **To the owner:** the floor stays mechanical, the small-problem cost test, the order (YOLO baseline, split item 1), and the decision log. All four answers are above.

## 2026-12-02 15:09+08:00 decision
Q: which real work item should yolo-baseline-on-a-real-item run under today's pd with YOLO on?
A (user, verbatim): "pd-proof empty JUnit (Recommended)"
That is backlog item 2026-11-27-pd-proof-empty-junit-first.

## 2026-12-02 15:09+08:00 decision-2
Q: once calvin cycle 3 returns and its blockers are fixed or capped, open and merge the docs PR that lands this revision on main?
A (user, verbatim): "PR after calvin (Recommended)"
