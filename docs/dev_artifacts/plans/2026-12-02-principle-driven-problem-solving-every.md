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
  - workitem: workitems/2026-12-02-yolo-baseline-on-a-real-item
  - workitem: workitems/2026-12-03-floor-checks-and-bounds-on-every-task
    after: [yolo-baseline-on-a-real-item]
  - workitem: workitems/2026-12-09-amend-essay-for-one-agent-tasks-and-capped-loops
    after: [yolo-baseline-on-a-real-item]
  - workitem: workitems/2026-12-02-principles-method-for-every-task
    after: [floor-checks-and-bounds-on-every-task, amend-essay-for-one-agent-tasks-and-capped-loops]
  - planned: method-probes-gate-the-trial
    after: [floor-checks-and-bounds-on-every-task, principles-method-for-every-task, floor-checks-across-the-task-tree]
  - workitem: workitems/2026-12-09-floor-checks-across-the-task-tree
    after: [floor-checks-and-bounds-on-every-task]
  - planned: emergence-trial-on-past-problems
    after: [method-probes-gate-the-trial]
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

Root Floor (1a-i) merged in PR #53 as `577de737`. The essay amendment merged in PR #54 as `be55fb4d`. The task-tree Floor merged in PR #55 as `bd5647ae`. Method (1a-ii) passed Verify and Finish after the PR #56 reopening repair. It is ready for owner review of the Criteria author’s exposure and the guide’s examples. Method takes backlog 2026-12-05-capped-loop-rule-proposals-principles and 2026-12-06-pd-verifying-hard-stop-questions as input. Method and task-tree Floor precede the Method probe gate, which comes before the sealed emergence trial.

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
  - no "done" without an independent check result, or without the task's decision log, where every split, escalation and combine has an entry;
  - no merge without review, QA and security.

  A script can see splits, escalations and combines, but not every other decision. The owner's blind audit samples for decisions that went unlogged.

  Only the ceremony moves into the method as prose: which stages run, in what order, and which documents get written. This rests on the essay's best evidence: one defect class turned up seven times, "the gates caught all seven, and the written rule against it stopped none of them." [Principle 14](../../workflow-principles.md#14-lessons-become-checks-not-prose)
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

*First: `yolo-baseline-on-a-real-item`.*
- **Baseline recorded.** The owner names one real work item, which runs under today's pd with YOLO on. Reported:
  - tokens and review rounds;
  - every question that reached the owner;
  - the owner's blind audit of a sample of the decisions YOLO made on their behalf.

  It passes or fails nothing. It gives the trial and the autonomy trial something to beat.

*Before retirement: `emergence-trial-on-past-problems`.*
- **Problems.** Three past problems, each with recorded expectations and a recorded token figure. The owner or a separate agent picks them before 1a starts, and they are kept from 1a's author:
  - **small:** one the owner ran in express or small mode;
  - **pd-sized:** one the owner ran in standard mode;
  - **large:** a past roadmap the owner cut into several work items, handed over as its original request.

  A held-out problem is added. It is the next real work item the owner starts after the last method revision that also meets the clean-room rule. The method is never revised on its result. If the method changes after it ran, a new held-out problem replaces it. Because it is new work, it differs from the past problems:
  - **Acceptance checks:** written from its signed-off expectations before any run.
  - **Size label:** given by today's triage rules and kept from the agents.
  - **Questions:** the owner answers root questions live. There is no solution yet to leak, and every question is counted.
  - **Cost:** reported only.

  Whoever revises the method after a failure sees that run's output. That is why only the held-out problem licenses retirement.
- **Arms.** Each problem runs in both arms, the held-out problem included:
  - **the method arm:** agents get the method;
  - **the control arm:** the same agents get no method, only the floor checks.
- **Clean room, for every run.** Nothing of the solution reaches the agents:
  - **No solution history:** a history-free export of the commit before the change, with no git remote, no later commits and none of the change's records.
  - **A clean profile:** no user-level CLAUDE.md, no hooks other than the floor checks, the bounds and token measurement, and no cross-session memory.
  - **An unbiased author:** whoever writes the method hasn't read the trial problems' solutions.
  - **Root questions:** a question that reaches the root is answered only from the problem's original inputs (its request, PRD or RCA). Every such question is counted.
- **Agents judge size by the method's sizing rules.** Agents aren't told the size. Each agent applies the rules, and records its size judgment and the stages it chose. A split after a failed independent check is allowed, and it is recorded and reported.
- **Every run is held to the floor:** its floor checks must pass.
- **Quality holds** (decision@2026-12-01 21:15+08:00 in the PRD's log). Acceptance checks are written from the original change's expectations before any run and hidden from the agents. The test passes when every check runs and passes. The owner also does a merge review of each result without knowing which arm produced it, and a result the owner wouldn't merge fails.
- **The method beats the control.** The shape, quality and small-cost tests are scored in both arms. The method passes this test when two things hold:
  - on at least one problem, the control fails a test the method passes;
  - the method fails no test the control passes.
- **Shape matches size,** scored in both arms:
  - **small:** one task, with no child tasks and no separate design or contracts stage;
  - **pd-sized:** design, contracts, plan, implementation and review, each with an objective and a check, and the check written by someone other than the stage's executor;
  - **large:** child tasks, each with its own why, measurable DoD and record. The parent's check of their combined work passes, and every split, escalation and combine is logged.
- **Small problems cost less** (decision-2@2026-12-02 15:00+08:00). A small method-arm run uses at most 50% of its original run's recorded tokens. The other sizes are reported only (decision@2026-12-02 13:41+08:00).
- **No task lacks a why or a measurable DoD.**
  - **What the script checks:** the floor's start check can only check form: a why, and each DoD line naming an observable outcome.
  - **What decides measurability:** after the trial, calvin is run once over the briefs as a measurement only. A brief whose DoD calvin questions as not measurable, and the conductor confirms, fails the test.
  - **The scope ruling still holds:** calvin on text written during a run stays out.
- **The held-out problem passes** every test above. Only its result licenses retirement.

*After retirement: `retire-machinery-the-trial-makes-redundant` and `autonomy-trial-on-uncut-problem`.*
- **pd gets simpler** (decision-2@2026-12-02 13:41+08:00; the base was re-scoped by decision@2026-12-02 15:14+08:00). pd's workflow files hold at least 25% fewer lines than at v8.2.0, which means at most 10,553. The count covers the non-test files under `plugins/pd/` `skills`, `workflows`, `commands`, `hooks`, `scripts`, `agents`, `references` and `templates`. It excludes test files wherever they sit and the data-science components. That count was 130 files and 14,071 lines at v8.2.0, on 2026-12-02.
- **Installed pd runs the method.** Installed pd reruns all three trial problems and the held-out problem in the method arm. The rerun keeps every clean-room condition, except that pd is installed, with its own hooks. It must pass the same tests except "beats the control", the small-cost test included.
- **Real work is watched.** The next five real work items after retirement each get a review aimed at the defects the retired pieces were planted with (see retirement in Order). The test fails on any such defect. Each one is logged as a `defect` entry and traced to its removal.
- **Autonomy** (`autonomy-trial-on-uncut-problem`):
  - after the secretary's opening questions on objectives and constraints, no question reaches the owner except one-way doors and the agents' flags;
  - every question that does reach the owner uses the owner's question format;
  - the owner's blind audit: at least 7 of 10 sampled decisions match the owner's blind answer (decision@2026-12-02 22:29+08:00). The YOLO baseline matched 0 of 10. The question count is reported, not targeted.

**Failure results, fixed before the trial runs:**
- **Rethink the direction** if the control arm passes every test the method arm passes, or if the held-out problem fails. This result takes precedence over "a trial test fails". The owner then decides. One live option is to keep the floor checks, drop the ceremony, and drop the method.
- **A trial test fails:** the work goes back to item 1a. The method is revised and all problems except the held-out one re-run. Nothing is retired until every trial test passes. After three failed revisions in total, whichever tests failed, the owner decides.
- **A post-retirement test fails:**
  - **Line count:** the work goes back to the retirement item to remove more ceremony.
  - **Installed pd or real work:** each removal lands as its own revertible commit, and a removal a failing test traces back to is reverted.
  - **Autonomy:** the work goes back to 1b.

**Order.**
0. **yolo-baseline-on-a-real-item** runs one real work item, named by the owner, under today's pd with YOLO on, and records the baseline above.
1. **1a, in several work items** (the owner's split, decision@2026-12-03 04:15+08:00, and the breakdown at 1a-ii's calvin cap, decision@2026-12-03 09:50+08:00, both in `principles-method-for-every-task`'s log; the breakdown at 1a-i's calvin cap, decision@2026-12-03 10:37+08:00 in 1a-i's log). Together they write what the trial needs, as an extension of `docs/workflow-principles.md`, and installed pd ships both. Each one's Design decides where its part lives.
   - **1a-i, floor-checks-and-bounds-on-every-task,** builds what a script can check. Its expectations run on fixture task records, each with a case that must be refused:
     - **The task record:** the fields every task carries, which the checks, the method's probes and the trial read. They are listed once, in 1a-i's Terms (`workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md`).
     - **The floor checks, attached to tasks:** 1a builds the three mechanical checks in the floor ruling above, firing on any task instead of a phase exit, and ships them in installed pd. They run beside today's phase-exit checks until the retirement item classifies today's gates and removes the ones these replace, because nothing is removed before the trial (decision@2026-12-03 10:15+08:00 in 1a-i's log). The trial's control arm runs them too. Bash enforcement has the explicit Read, Refused and Left-out boundary in 1a-i's CommandReading contract. Inferring general Bash execution semantics is outside 1a-i: its directory classification uses one static physical walk, not a simulation of control flow or shell state. This narrowing follows the repeated caps, including capped@2026-12-04 17:32+08:00; it preserves the mechanical floor and makes its command-reading limitations explicit. The owner's plain-text choice at decision@2026-12-05 10:45+08:00 narrows Bash exemptions to CommandReading's fixed predicate on the entire original command. The owner's resolution of the subsequent calvin cap (decision@2026-12-05 11:53+08:00 in the item's log) signs off B3/B6's bounded promise: every recognised task-changing call requires plain text, even alone; putting a rich task change into a separate call is insufficient. CommandReading and D6 hold the definitions once, and B3/B6 incorporate the accepted boundary. For this recovery, the independent cap assessment and the owner's exact sign-off settle the document handoff; Task 16's executable proof and review, then fresh whole-branch Verify, judge implementation. This does not waive retained requirements, weaken the Verify blocker bar or change the general capped-loop rule. Richer exemptions remain outside this item.
     - **The decision log's minimum,** for the trial: where a task's decision log lives, and its one-line entry. 1b adds the full record.
     - **Token use measured for each task,** faithfully, by the checks themselves. No budget stops a task until there is data to set one (decision-3@2026-12-03 12:07+08:00). The clean room allows the floor checks, the bounds (the loop's stop, and the depth cap in 1a-tree) and token measurement, and no other hooks. Following capped@2026-12-04 21:22+08:00 in 1a-i's log, automatic recovery of failed report discovery is outside 1a-i. A discovery outage leaves a permanent observable gap while usable reports continue adding known usage. Later directory readability, absence or recreation does not establish historical completeness. Report-byte recovery remains supported. This roadmap-level narrowing preserves B1-B12 and is implemented through a new task's proof and review, followed by fresh whole-diff Verify; it does not waive the other modules' checks or close backlogged limitations.
     - **The capped loop's stop** (decision@2026-12-03 00:55+08:00 in 1a's log): after a check's third failed round, no fourth round runs before an assessment.
   - **1a-tree, floor-checks-across-the-task-tree,** after 1a-i, carries the floor across a task's children: child records and their parent, `split` and `combine` entries, the parent's check of its children's combined work, reopening up the tree, the cap on depth, and a parent's token use as the sum of its own and its children's (decision-3@2026-12-03 12:07+08:00). The cap on depth is a mechanical bound: a task that reaches it stops and escalates. It also takes the work topology (decision-4@2026-12-03 12:07+08:00): one store with one writer; a closed set of operations (revise, narrow, split down, split sideways under the parent, redesign an ancestor, supersede with the work kept); their invariants; and the freeze, a commit before anyone reacts to a cap.
   - **1a-ii, principles-method-for-every-task,** writes the method. Its expectations are an independent section-by-section review, a search for pd references, and calvin. The method covers:
     - **The task contract:** the why, the measurable DoD, the principles and examples the task works from, and clarifying upward when any is missing.
     - **Each stage's objective and check.** The stage's executor uses acceptance cases chosen independently. [Principle 7](../../workflow-principles.md#7-a-task-is-dispatchable-only-when-it-is-objectively-verifiable)
     - **Explicit sizing rules,** including a minimum depth for security and data-migration work (today's list: the secretary's depth rules). A task that fails is split, rather than its size being trusted to the agent's self-judgment. The task contract carries the small-task hand-off when one agent plans and executes. When different agents fill those roles, the plan reaches the executor as a separate hand-off. [Principle 1](../../workflow-principles.md#1-every-stage-kills-a-named-class-of-unknown)
     - **When a task stops splitting,** and a cap on depth. Each split gets its own record (the owner's "ticket", decision@2026-12-01 21:19+08:00). The parent verifies and QAs its children's combined work, and pushes back when changes are needed (same decision).
     - **When a capped loop doesn't pass** (decision@2026-12-03 00:55+08:00 in 1a's log). Calvin not passing after 3 rounds triggers a holistic review of the task's scope and a further breakdown. A review or QA agent not passing after 3 rounds triggers a holistic assessment of the scope, the design and the approach. Either replaces a fourth round or a sign-off past the cap. The assessor isn't the task's author, and it proposes one operation, which is applied without the owner: each resulting task's DoD proof and review cycle are the control (decision@2026-12-03 12:07+08:00). A second cap on the same task sends the assessment one level up, and each level may escalate one more, up to a full redesign (decision-2@2026-12-03 12:07+08:00). Which role runs at which event is the method's prose (decision-4@2026-12-03 12:07+08:00).
     - **The delta** beyond the 15 principles `docs/workflow-principles.md` already states, without restating them.
   - **1a-iii, method-probes-gate-the-trial,** builds a probe harness and runs its probes before the trial. Each probe gives a fresh agent only the method and a synthetic task in a toy repository, and a script reads the outcome. Its Criteria state what a probe run reports, and its Design fixes how a run is observed. Scripted stand-in runs prove the harness without a live agent. A probe failure sends the method back to 1a-ii. Its starting point is B1-B9 of commit 645ceab9 and calvin cycle 3's ledger on them.

   Calvin reads the method before the trial.
2. **emergence-trial-on-past-problems** runs the trial above.
3. **retire-machinery-the-trial-makes-redundant** removes ceremony: fixed phase order, modes and per-stage document gates. It never removes a floor check.
   - **One at a time:** each piece is removed in its own commit, after the defect it catches has been planted and something else is confirmed to still catch it: a remaining mechanical check, or the trial's acceptance checks. A piece whose defect nothing else catches stays.
   - **Unexercised pieces:** the trial never exercises Clarify, retros, resume, budget caps or the tests-first proof, so each of those needs its own evidence before it goes.
   - **Criteria:** the item's Criteria lists each piece with its evidence.
4. **1b, decisions-questions-and-constitution,** runs beside items 2 and 3, after 1a, as the roadmap's `after:` says. It writes what the autonomy trial needs, from `decision-records-for-every-decision` and `default-constitution-and-goals-statement`. It covers:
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
- **emergence-trial-on-past-problems,** continued: how acceptance checks test behaviour, so that a solution naming its interfaces differently can still be checked.
- **retire-machinery-the-trial-makes-redundant:** which of today's gates are floor checks and which are ceremony, and the seeded defect for each piece.
- **decisions-questions-and-constitution:** how a flag is told apart from a question (each flag names the one-way door or goal conflict it hits).
- **autonomy-trial-on-uncut-problem:** the audit sample's size, and what counts as a wrong decision, compared as a rate with the YOLO baseline.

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
- the essay's seven-for-seven line. [Principle 14](../../workflow-principles.md#14-lessons-become-checks-not-prose)
- the executor never chooses its own proof. [Principle 7](../../workflow-principles.md#7-a-task-is-dispatchable-only-when-it-is-objectively-verifiable)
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
  - a budget for each task (superseded: token use is measured, not budgeted, decision-3@2026-12-03 12:07+08:00);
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

## 2026-12-02 15:14+08:00 decision
Q: which count should the 25% size bar apply to (calvin cycle 3, row 30)? The original ruling was 25% of 20,706 lines. The review found that bar could be met by deleting test files and data-science components, so it was re-scoped to 14,071 workflow-only lines.
A (user, verbatim): "25% of workflow-only (Recommended)"

## 2026-12-02 15:14+08:00 review calvin cycle 3 — calvin-runner
Ledger: agent_sandbox/2026-12-02/2026-12-02-principle-driven-problem-solving-every/calvin-cycle-3.md (46 rows, 31 blockers), on lines 1–175.
- **To the owner:** row 30, the base for the size bar (answered above).
- **Resolved by revision:**
  - Order and numbering:
    - row 1: 1b runs beside items 2 and 3, after 1a, matching the frontmatter;
    - row 8: the definition of done names items by slug.
  - Decision logging:
    - row 3: the done check covers the decision log and every split, escalation and combine, and the blind audit samples for the rest;
    - row 20: 1a writes the decision log's minimum for the trial.
  - Trial setup:
    - rows 9 and 16: problems carry a token figure and are picked before 1a, then kept from its author;
    - rows 11 to 15: the held-out problem is defined (when it runs, both arms, its checks, size label, live questions, cost reported only, replaced if the method changes);
    - row 17: the reviser's bias is why only the held-out problem licenses retirement;
    - rows 18 and 19: agents apply the method's sizing rules, and a split after a failed check is recorded;
    - row 22: the merge review is blind to the arm, and an unmergeable result fails.
  - Tests:
    - row 23: "beats the control" is defined by test outcomes in both arms;
    - rows 27 and 28: the script checks form, and calvin plus the conductor decide measurability, a confirmed flag failing the test;
    - row 33: the installed rerun's conditions are listed;
    - row 34: the five-item watch reviews for the planted defects.
  - Failure results:
    - row 38: rethink takes precedence;
    - row 39: each post-retirement failure has its own path.
  - Build and retirement:
    - row 40: 1a builds and ships the floor checks, replacing the phase-exit ones (row 45);
    - row 42: the budget and depth cap are mechanical bounds;
    - row 43: "something else" is defined, and a piece whose defect nothing else catches stays.
- **Deferred to the owning item's Criteria, and listed in the plan:**
  - row 21: behaviour-level acceptance checks;
  - row 35: flags versus questions;
  - row 36: what counts as a wrong decision, compared as a rate;
  - row 44: classifying gates as floor or ceremony.
- **Minor rows:** not answered one by one.

## 2026-12-02 15:14+08:00 capped calvin
Deferred:
- row 21 (behaviour-level acceptance checks), to emergence-trial-on-past-problems' Criteria
- row 35 (flags versus questions), to decisions-questions-and-constitution's Criteria
- row 36 (what counts as a wrong decision), to autonomy-trial-on-uncut-problem's Criteria
- row 44 (classifying gates as floor or ceremony), to retire-machinery-the-trial-makes-redundant's Criteria
Follow-ups: none
Decisions:
- Cycle 3 was the last calvin cycle. Its blockers were fixed by revision or deferred, but no fourth cycle confirms the fixes. The owner chose to land once cycle 3's blockers were fixed or capped (decision-2@2026-12-02 15:09+08:00), and each item's own calvin re-reads this Why.
Assumptions: none

## 2026-12-02 20:14+08:00 note
YOLO baseline recorded: workitems/2026-12-02-yolo-baseline-on-a-real-item (backlog 2026-11-27-pd-proof-empty-junit-first), standard depth, stage production, one session (9f1ff135-1b72-46be-8b73-3b9bfc3013b6), 15:55 to about 20:30.
- Tokens: 4922857 by the Stop gate (~/.claude/pd/gate/35d90c4f9cf7bb47/2026-12-02-yolo-baseline-on-a-real-item.json); the two workflow runs' subagents add 203269 (implement-tasks) and 392130 (verify-change), from the harness's usage lines. Codex and calvin agents outside the workflows are not summed.
- Review rounds (the item's log.md review entries, 14): Criteria calvin 3, capped; Contracts Codex 4 (3 fix cycles); Plan test-case Codex 2 (1 fix cycle) and Plan calvin 3; Execute 0 fix cycles on 2 tasks; Verify Codex 1 with 2 fixer cycles (5 blockers fixed); security 1, approved.
- Questions that reached the owner (7): turn YOLO on (15:57); the Criteria calvin cap (18:02); the Stop gate's "no progress" during a background Codex review (not logged as a decision; the owner said continue); the verify gate failing on the owner's untracked files (20:11; the owner said such a case should be handled without a hard stop); the YOLO guard's refused `git worktree remove` (20:11); a second no-progress stop while the QA battery re-ran (20:15); ready to merge (at the PR).
- On-behalf decisions for the blind audit (all 6, in the item's log.md): 15:58 depth and risk; 16:10 what makes the fix observable; 16:16 which shell defines a proving command; 18:02 decision-2 the criteria sign-off; 18:06 the pd-lint backtick rule; 20:08 QA's notes deferred to backlog.
- Friction seen: the YOLO guard refused parsable compound commands and every `git worktree remove`, so the mergers left four proof worktrees; the Stop gate's no-progress check fired while a background agent ran; the verify gate counts untracked files because pedantic-drip sets no source_paths (backlog 2026-12-02-verify-gate-pd-lint-isolation); the item's own bug recurred live in Execute (the installed merger's zsh variable, then stale reports).

## 2026-12-02 22:29+08:00 note
YOLO baseline, final figures and the blind audit. This corrects note@2026-12-02 20:14+08:00, which the baseline session wrote before its PR stage.
- End: PR #51 merged at 21:25 (Commit: 903cc386), so the run took 15:55 to 21:25, with about 98 minutes waiting on the owner at the calvin cap.
- Tokens: 7077678 by the Stop gate (~/.claude/pd/gate/35d90c4f9cf7bb47/2026-12-02-yolo-baseline-on-a-real-item.json). The 20:14 metrics entry read 4922857, so the 3 PR fix cycles and their QA re-runs cost about 2.15M.
- Review rounds: the 14 in the item's log, plus 4 automated PR reviews: 3 had a finding, each fixed in a PR fix cycle, and the 4th was clean.
- Owner involvement: 7 questions, as the 20:14 note lists. Twice the owner said yes and still had to run the command by hand, because the YOLO guard refuses the agent even after a yes: the 4 proof worktrees, which the conductor session removed on the owner's yes, and the merge, which the owner ran with `!`.
- On-behalf decisions: 9, not 6. The 3 PR fix cycles (20:49, 21:00, 21:16) were also decided on the owner's behalf.
- Blind audit: every on-behalf decision, plus the Verify fixer's unlogged removal of `pd-proof first|head` (commit 94331b2a), was put to the owner as a neutral question with no recommendation and shuffled options. 0 of 10 matched. The owner chose: (1) small, where YOLO chose standard; (2) a rule in merger.md, where YOLO chose a new proving-step script; (3) the login shell, where YOLO chose /bin/bash; (5) change pd-lint, where YOLO amended the signed-off definition; for (4), (6) and (7)-(10), the principles below.
- Caveats: the owner's questions carried a paragraph of context each, while the conductor had the calvin rows, transcripts and code. The question author knew YOLO's choices.
- Principle 1, non-convergence is a split signal. At the calvin cap the owner said: "This is actually where a task breakdown should happen. The ask is too long to specify and it cannot be well referenced within three Calvin runs." On QA's leftover notes: "no pass after three QA run likely means the initial task is too big, not well specified, then we should revisit the see if it can broken down post-hoc and fix the review separately."
- Principle 2, root cause before instance. On each PR finding: "How can we prevent this in the future rather than just fixing it for this run. If we can fix from the root cause, then fix it now. Else , create a backlog." The owner gave (8) to (10) as "See previous question".
- For 1a: a hit cap is the measurable split trigger its sizing rules need, and "class before instance" is the fix stage's objective. Full audit table: agent_sandbox/2026-12-02/yolo-baseline-blind-audit/audit.md (gitignored).

## 2026-12-02 22:29+08:00 decision
Q: the YOLO baseline's blind audit matched 0 of 10, so item 4's bar ("finds no more wrong than in the YOLO baseline") can't fail; what should item 4 have to beat?
A (user, verbatim): "At least 7 of 10 match (Recommended)"
Supersedes: the Why's autonomy line "finds no more wrong than in the YOLO baseline" (decision-3@2026-12-02 15:00+08:00).

## 2026-12-03 12:07+08:00 decision
Q: when a task's calvin, review or QA loop caps, an assessor proposes one change to the work topology. Who approves it before it's applied? (design draft, agent_sandbox/2026-12-03/work-topology-and-agent-deployment/design-draft.md)
A (user, verbatim): "it shiould be autonomous. The control mechanism is the DoD proof and review cycle, so I sholdn't need to get involved."
There's no approval step: a proposed operation is applied once the topology's invariants pass. 1b no longer decides at a cap; its one-way doors still go to the owner.

## 2026-12-03 12:07+08:00 decision-2
Q: what bounds a task that caps again after its breakdown? Both 1a items capped twice on 2026-12-03.
A (user, verbatim): "as long as each level is free to escate one level, we have a route to total redesign when new evidence surfaced, then we can use escalate one level up."

## 2026-12-03 12:07+08:00 decision-3
Q: how should token limits relate when a task splits or a cap calls in an assessor?
A (user, verbatim): "measure for now don't budget. we don't have enough data to set good budget, so make sure we log token spent for each task faithfully. and yes, you will need to add up child task token spend to the parent."
Supersedes: "a budget for each task" under "Adopted without an owner question", and the token-budget bound in 1a-i (its signed-off B10 and B11 reopen).

## 2026-12-03 12:07+08:00 decision-4
Q: where does the topology-and-deployment design go?
A (user, verbatim): "Into two existing items (Recommended)"
The mechanical part (the store, the operations, the invariants, the freeze, and token roll-up) goes to `floor-checks-across-the-task-tree`. The agent part (which role runs at which event, the assessor's independence, escalating one level) goes to `principles-method-for-every-task` as method prose.


## 2026-12-03 13:01+08:00 decision
Q: today's pd has a token cap (`pd-stop-gate.sh` asks continue-or-stop past `workitem_token_budget`). Does "measure for now, don't budget" (decision-3@2026-12-03 12:07+08:00) mean turning it off?
A (user, verbatim): "keep it but make it loose, something like 1/2 week of the corresponding Claude Code subscription weekly total allowance"
The plan is Max 20x, whose weekly allowance isn't published in tokens. The proxy: this session counted 25.4M tokens by the gate's own formula (input, output and cache creation, over 45 transcripts, 2026-12-01 12:43Z to 2026-12-03 05:01Z). So `workitem_token_budget: 50000000` in `.claude/pd.local.md`, about two such sessions. It's recalibrated when /usage's weekly share for a measured window is known: the cap is then half the implied weekly total. Nothing was configured before, so the cap was off in this project.
