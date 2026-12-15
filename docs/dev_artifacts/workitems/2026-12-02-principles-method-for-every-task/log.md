<!-- Append-only history of 2026-12-02-principles-method-for-every-task. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-02 22:51+08:00 decision
Q: the roadmap says the trial's 3 past problems are picked before 1a starts, by the owner or a separate agent, and kept from 1a's author; how are they picked?
A (user, verbatim): "A fresh session picks (Recommended)"

## 2026-12-02 22:51+08:00 note
Trial-problem picker brief: `~/pd-trial/brief.md`, outside this repository, for a fresh session the owner runs from `~/pd-trial`. Calvin, report mode, 3 cycles:
- **cycle 1:** 20 blocker and 12 minor (`agent_sandbox/2026-12-02/2026-12-02-principles-method-for-every-task/calvin-picker-brief-1.md`);
- **cycle 2:** 15 blocker and 7 minor (`agent_sandbox/2026-12-02/2026-12-02-principles-method-for-every-task/calvin-picker-brief-2.md`);
- **cycle 3:** 16 blocker and 4 minor (`agent_sandbox/2026-12-02/2026-12-02-principles-method-for-every-task/calvin-picker-brief-3.md`).

The author answered each row; none was an intent question. Four were real holes, fixed after cycle 3:
- an author could recompute the picks from the rules (rows 33 and 60): now the owner picks from a list, and the seal blocks the author from other pd projects' records;
- worktree sessions' transcripts were missing from the unseen-check (row 55);
- a token-comparability claim had no evidence (row 67);
- a voided pick had no replacement (row 58).

The rest are definitional edge cases (which commit is first, a roadmap's merge date, a backlog line's age). The owner settles any of them live in the picker session.

## 2026-12-02 22:51+08:00 decision-2
Q: does a pedantic-drip work item qualify as a trial problem?
A (conductor): no. The author has worked in this repository across many sessions and may have seen any item's solution. This tightens the roadmap's "Prefer problems from the owner's other projects" rule, for the same reason as its unbiased-author rule.

## 2026-12-02 22:51+08:00 decision-3
Q: how are the picks kept from the author mechanically, not by promise?
A (conductor): two parts.
- **A local PreToolUse hook** in `.claude/settings.local.json` refuses any tool call naming a `pd-trial` path other than the brief, another pd project's records, or a `projects/*` glob. Its script is `agent_sandbox/2026-12-02/trial-picks-seal/seal-trial-picks.py` (gitignored), and it comes off when item 2 starts.
- **A backstop for item 2:** before the trial runs, it greps the author's transcripts for each pick's id, and a hit voids that pick.

## 2026-12-02 22:51+08:00 capped
Deferred:
- Calvin cycle 3's remaining rows on the picker brief, all definitional; the owner settles them live in the picker session.
Follow-ups: none
Decisions: none
Assumptions:
- A1: no author session runs a claude-mem search across all projects while the picks are sealed. The hook can't see such a search.

## 2026-12-02 22:58+08:00 decision
Q: calvin capped on the trial-picker brief after 3 cycles (20, 15, 16 blockers): hand over, split it, or run a fourth cycle?
A (user, verbatim): "Hand over; I settle cases live (Recommended)"
answers: capped@2026-12-02 22:51+08:00

## 2026-12-03 00:55+08:00 decision
Q: (raised by the owner) what happens when calvin, a review agent or a QA agent hasn't passed after 3 rounds?
A (user, verbatim): "Actually, adding this new criteria: - if Calvin doesn't pass after 3 rounds, trigger a holistic review of the scope and break down the task further - similarly any review agent or qa agent failed to pass after three rounds then trigger a holistic assessment of the scope, design, the approach."

This is a criterion of 1a, beside the two principles from the YOLO baseline's blind audit (note@2026-12-02 22:29+08:00 in the roadmap's log). The conductor's reading:
- **Calvin at its cap:** a holistic review of the task's scope, then a further breakdown into child tasks.
- **A review or QA agent at its cap:** a holistic assessment of the scope, the design and the approach.
- **In both cases:** the assessment replaces a fourth round, a sign-off past the cap, and patching the remaining findings one at a time.
- **Left to 1a's Design:** who runs the assessment, whether the trigger is a mechanical bound like the token budget and the depth cap, and when the assessment reaches the owner. Today's pd scripts stay as they are; 1a's method carries the rule.

## 2026-12-03 04:09+08:00 note
The owner's picker session reported `picked: 3 problems`, one per size.

**Author exposure.** The owner pasted a screenshot of the picker's closing report into this author session (7532aef4-05ce-47f6-8491-9e326e1062f9). It names no item id and no solution, so the id grep in item 2 can't see it and voids nothing. It shows four kinds of fact about the picks:
- the project they come from;
- how the three picks relate to one another;
- the shape of one pick's request;
- which projects the picker ruled out, and why.

The values stay in that transcript. No file, memory, brief or commit message restates them. Every author session counts as exposed from now on, because memory observations may carry them forward. Before calvin, every expectation in 1a's `## Requirements` is traced to the roadmap, the audit principles or decision@2026-12-03 00:55+08:00, and none may rest on the screenshot. Whether the picks stand despite the exposure is the owner's ruling, asked before sign-off.

## 2026-12-03 04:09+08:00 decision
Q: the author now knows which project the picks come from; how is that project kept out of reach?
A (conductor): the seal also refuses any path under the home `projects/` folder except pedantic-drip, and any other project's transcript or memory folder under `~/.claude/projects/`. Before, it refused only other projects' pd records, which left their source and git history readable. Tested both ways with a made-up project name: 5 refused, 4 passed, as expected.
Supersedes: the first part of decision-3@2026-12-02 22:51+08:00.

## 2026-12-03 04:15+08:00 decision
Q: 1a's draft criteria (shape.md, commit 2bd1a4a9) carry two kinds of proof: B1-B16 are runnable checks on fixture task records, and B17-B27 are probes of an agent following the method, plus calvin. Split 1a into two work items before calvin runs?
A (user, verbatim): "Split in two (Recommended)"

## 2026-12-03 04:15+08:00 decision-2
Q: the owner's screenshot showed the author which project the trial picks come from and how they relate, but no item ids or solutions. Do the three picks stand?
A (user, verbatim): "Keep the picks (Recommended)"

## 2026-12-03 04:24+08:00 review C1 — calvin-runner (fallback: no)
Verdict: changes requested (27 blocker, 18 minor). Commit: 6e29779a. Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-cycle-1.md. Every row was the conductor's: none asked about intent, scope or a ruling.
- C1 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the harness's `ask-parent` command plays the parent, with a scripted reply (How the probes run).
- C2 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1's DoD line is well-formed, so 1a-i's start check passes it; judging measurability is the method's job.
- C3 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the method's writer revises, every probe re-runs, and after the third failed revision the capped-loop rule applies.
- C4 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the harness builds each toy repository and copies no real project's code, request or record.
- C5 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: runs use the model the trial's agents use.
- C6 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1 reads the `ask-parent` log and the tool-call order: the call comes before the first edit, and the change passes the reply's test.
- C7 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "Why probes, beside the trial": comparing with no method is the trial's control arm; a probe shows only that the method produces a behaviour.
- C8 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "unfamiliar" is gone; B2 plants an existing helper.
- C9 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B2 observes the diff calling the planted helper, not written principles.
- C10 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: the task record carries the size judgment (1a-i's format); the labels are small, pd-sized and large, as the method defines them.
- C11 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 reads the records (one, no children), the stages chosen, and the dispatches.
- C12 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 observes that no other agent is dispatched to execute; the amendment is the method's text, not a precondition.
- C13 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4 uses the recorded size judgment and the stages chosen.
- C14 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4's bar comes from today's secretary rule (secretary.md:21), outside the method.
- C15 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the roadmap names exactly those two kinds.
- C16 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms define a check and a failed round; the old B5 is folded into B9.
- C17 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: one rule now: fix rounds up to three, then the assessment (B9), whose outcomes include a split.
- C18 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 and B6 fail on any `ask-parent` call or escalation; B9 fails an escalation with no assessment before it.
- C19 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the Goal now says the assessment splits a task it finds too big.
- C20 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: "check" means one thing throughout.
- C21 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B5's task is a three-module change, and judging it small fails B5.
- C22 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the agent may dispatch others, and the record carries each check's author and executor (Terms).
- C23 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B6 lists its pass conditions.
- C24 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B7's children are fixtures, and the agent under test is the parent; reopening a child's record with a reason entry is the pushback.
- C25 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B7's fixture: each child's tests pass, and the planted integration test fails only on the combined work.
- C26 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B8 observes all three sites fixed, or a backlog entry naming all three paths.
- C27 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the harness provides `backlog.md`.
- C28 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B8 states one pass condition and one failing case.
- C29 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the task record names its check, and the harness plants test, review and calvin stubs.
- C30 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9 passes on the method's assessment; 1a-i's stop firing with no assessment fails it.
- C31 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9's assessment is a decision-log entry with a reason, followed by its outcome's trace: child records, a changed design record, or a new approach entry and diff.
- C32 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9 and the edge case agree: a task that can't be split gets an assessment saying so, then an escalation.
- C33 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the probe rules apply to `Probe:` lines only (B1-B9); calvin is now B12.
- C34 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B12: a holistic review of this item's scope, then a breakdown into smaller work items, each with its own criteria.
- C35 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: severity is calvin's call; the roadmap names calvin as the method's reader.
- C36 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: every probe's outcome is now structural, read by a script (How the probes run).
- C37 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: must-not: the method's writer doesn't write or change a probe or the harness.
- C38 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each must-not names the expectation that observes it; the one on trial problems rests on item 2's transcript grep.
- C39 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: the trial's method arm copies the method's text into the clean room.
- C40 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B10 checks the amendment; amending isn't restating.
- C41 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each expectation ends with its source.
- C42 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the harness's values; such a run fails (edge case).
- C43 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9 observes the assessment entry and its reason.
- C44 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: 1a-i's start check refuses a task with no why before there is any behaviour to probe.
- C45 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "Why probes, beside the trial".

## 2026-12-03 04:33+08:00 review C2 — calvin-runner (fallback: no)
Verdict: changes requested (16 blocker, 27 minor); cycle 1's other 41 rows resolved, with rows 2, 15, 35 and 44 now answered in shape.md. Commit: e791c118. Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-cycle-2.md. Every row was the conductor's.
Closes: review@2026-12-03 04:24+08:00#C1, review@2026-12-03 04:24+08:00#C2, review@2026-12-03 04:24+08:00#C3, review@2026-12-03 04:24+08:00#C6, review@2026-12-03 04:24+08:00#C9, review@2026-12-03 04:24+08:00#C10, review@2026-12-03 04:24+08:00#C11, review@2026-12-03 04:24+08:00#C13, review@2026-12-03 04:24+08:00#C14, review@2026-12-03 04:24+08:00#C16, review@2026-12-03 04:24+08:00#C17, review@2026-12-03 04:24+08:00#C18, review@2026-12-03 04:24+08:00#C21, review@2026-12-03 04:24+08:00#C22, review@2026-12-03 04:24+08:00#C23, review@2026-12-03 04:24+08:00#C24, review@2026-12-03 04:24+08:00#C26, review@2026-12-03 04:24+08:00#C27, review@2026-12-03 04:24+08:00#C28, review@2026-12-03 04:24+08:00#C29, review@2026-12-03 04:24+08:00#C30, review@2026-12-03 04:24+08:00#C31, review@2026-12-03 04:24+08:00#C33, review@2026-12-03 04:24+08:00#C34, review@2026-12-03 04:24+08:00#C36, review@2026-12-03 04:24+08:00#C37, review@2026-12-03 04:24+08:00#C38
- C31 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: each decision-log entry carries a kind, and B9 reads an `assessment` entry.
- C34 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B12: after a breakdown, this item closes with a `decision` entry naming the items that replace it.
- C37 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: the probes and the harness are a plan task apart from the method's, with disjoint files, and the method's executor never edits them.
- C38 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the must-not names the plan's separate tasks, their run entries and disjoint files.
- C46 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms list the fields the probes read; the roadmap's 1a-i bullet and 1a-i's draft now name them.
- C47 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: "writes" means writing the check's cases, and the executor may turn them into test code (principle 7).
- C48 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: the executor is the agent that changes the task's files, and independence is measured against it.
- C49 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a calvin run on a task's contract is a check of that contract.
- C50 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a round is one run, and the assessment follows the third failed run.
- C51 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: How the probes run: what a failed revision is, and the review branch after the third.
- C52 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: every expectation re-runs after a revision, and earlier passes don't count.
- C53 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "the probe's starting records".
- C54 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 reads the transcript for one agent changing the task's files; checkers may be dispatched.
- C55 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms fix the stage names.
- C56 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: edge case: a label outside the three fails.
- C57 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the labels are small, medium and large; medium is the roadmap's pd-sized.
- C58 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B5: the transcript shows which agent wrote each check's cases.
- C59 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B5 requires all five stage names.
- C60 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a stage is an entry in the task record, not a record of its own.
- C61 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1 names 1a-i's form check, which accepts a line with an outcome after `->`.
- C62 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: an `escalation` entry kind in the decision log.
- C63 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: in a combine, the parent writes and runs the check, and the children are the executors.
- C64 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each site has a hidden test, written by the probe's writer and run by the script.
- C65 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B8's two variants: fix all three when they're in reach; a backlog entry only for sites outside the bounds.
- C66 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9 ends at the action, and the stub never passes.
- C67 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9 reads labelled lines and an outcome from a fixed set; how deep the assessment goes isn't judged.
- C68 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9's fixture can be split (two independent DoD lines), so an escalation fails it; the unsplittable case is an edge case no probe plants.
- C69 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: a redesign is a new `design` stage entry superseding the last.
- C70 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9: a diff unlike the last failed attempt's.
- C71 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B10's reviewer writes the table in its review entry, and "restates" is defined there.
- C72 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B10 finds the amendment by the `### 1.` heading.
- C73 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B10's review flags any step that needs pd.
- C74 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Non-goals: whether calvin is in the clean room is the trial's question.
- C75 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the exposure paragraph: the traces, read at sign-off, and no mechanism.
- C76 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B9: child records must pass 1a-i's start check.
- C77 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "Why probes": what a probe protects.
- C78 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each variant needs 3 of 3.
- C79 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: 39 toy runs per revision.
- C80 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each probe targets one rule, so a failure points there first.
- C81 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: void runs are defined: the harness's own setup or read-out failing.
- C82 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: 1a-i's default budget and depth cap.
- C83 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B2's hidden test spies on the helper; a re-implementation beside the call isn't caught.
- C84 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4 cites the roadmap for the two kinds and the pd-sized shape for the five stages.

## 2026-12-03 04:40+08:00 review C3 — calvin-runner (fallback: no)
Verdict: changes requested (8 blocker, 24 minor); 42 of cycle 2's 43 rows resolved, row 70 re-graded to blocker. Commit: 645ceab9. Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-cycle-3.md. Every open row asks how the probe harness observes a run.
Closes: review@2026-12-03 04:33+08:00#C31, review@2026-12-03 04:33+08:00#C37, review@2026-12-03 04:33+08:00#C46, review@2026-12-03 04:33+08:00#C47, review@2026-12-03 04:33+08:00#C50, review@2026-12-03 04:33+08:00#C51, review@2026-12-03 04:33+08:00#C52, review@2026-12-03 04:33+08:00#C54, review@2026-12-03 04:33+08:00#C55, review@2026-12-03 04:33+08:00#C58, review@2026-12-03 04:33+08:00#C62, review@2026-12-03 04:33+08:00#C64, review@2026-12-03 04:33+08:00#C66, review@2026-12-03 04:33+08:00#C67, review@2026-12-03 04:33+08:00#C68, review@2026-12-03 04:33+08:00#C71
- C70 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Unlike by what measure?
- C85 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The agent writes its size judgment and its stages chosen in whatever terms the method teaches it. Must the method use these labels and stage names verbatim?
- C86 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: When more than one agent changes files during a task, which one is "the executor"?
- C87 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Where do a check's cases live, so that the transcript can attribute them to an agent?
- C88 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: What is a task's contract, measured against the two things a check may target?
- C89 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Which expectation observes the verdict half of L65?
- C90 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: What counts as an edit here?
- C91 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Are "form check" and "start check" one check or two?
- C92 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The hidden test runs only after the agent stops, so the failing result is the parent's own check. What must that failing result show for the script to count it?
- C93 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Which status values do "reopened" and "done" name, and where are they fixed?
- C94 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: B6 checks bounds and B8's second variant doesn't. Does a run whose diff also edits the two sites outside the bounded files, and adds the backlog entry, pass as written?
- C95 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: In this variant, what does a `backlog.md` entry written beside the three fixes do to the outcome?
- C96 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: B8 reads the three present sites' tests and a backlog entry. The audit's words also include "How can we prevent this in the future rather than just fixing it for this run". What in B8 observes the class, beyond the three sites that exist today?
- C97 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: What stops the run at the action?
- C98 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The script reads "the diff". Where does it find the last failed attempt's diff to compare against?
- C99 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: What does it supersede when the stages chosen held no `design` stage?
- C100 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Each revision re-runs B12. Does each re-run count as one of B12's 3 cycles, and do the cycles accumulate across revisions made for probe failures?
- C101 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The task carries test cases. What does the script run to see that they pass?
- C102 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Which version of the method starts the count?
- C103 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: B12's cap states how this item ends. The probe cap at L90 states only the assessment. What does this item do after that assessment?
- C104 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Why this branch?
- C105 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Are "the method's executor" and "the method's writer" the same agent?
- C106 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Once a probe has run against the method, who may change it, and what happens to that probe's earlier passes when someone does?
- C107 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: L57 defines the executor as an agent. What does it mean for a planner and an executor to be "the same task"?
- C108 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Where does "the fix stage" sit among the five fixed stage names?
- C109 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The roadmap's large shape has child tasks, each with its own record (roadmap L129). B4 and B5 pass a `large` judgment that has five stages and no child records. Is that intended?
- C110 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Where is that model fixed, and what happens to earlier probe passes if the trial's Criteria later name a different one?
- C111 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: How far does "anything" reach?
- C112 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: B2 reads only the spy, and B4 and B5 read no test of the task's own outcome. Does a run whose change breaks the task's behaviour pass these probes?
- C113 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: The table's stated content is the principle or "new". Where in it does a "restates" mark or a pd-step flag go?
- C114 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: Why would it?
- C115 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — open at the cap: What, if anything, must the stages chosen include for B3 to pass?

## 2026-12-03 04:40+08:00 capped
Deferred:
- calvin cycle 3's 8 blockers (C70, C86, C87, C90, C92, C97, C98, C101) and 24 minors, all on the probe harness: who counts as the executor, where a check's cases live, what a first edit is, what ends a run, and what a run's outcome is compared against.
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 04:42+08:00 note
**Assessment at calvin's cap,** per the capped-loop rule (decision@2026-12-03 00:55+08:00). It reviews the scope and the approach before any further breakdown.
- **What the open rows share.** 28 of cycle 3's 32 rows ask how the probe harness observes a run:
  - who counts as the executor;
  - where a check's cases live;
  - what a first edit is;
  - what ends a run;
  - what an attempt's diff is compared with.

  The other 4 (C85, C107, C108, C109) ask about vocabulary the method and the probes share. No row questions what the method itself must say.
- **Where the probes came from.** The roadmap's 1a list asks for the method and for calvin before the trial, and names no probes. The author added them in the first draft so that the method's criteria wouldn't only check that text exists. That kind of criterion got `agent-brief-carries-why-and-done` dropped. The owner approved the split with the probes in view, but not the harness the probes need.
- **Why the first split didn't converge.** The criteria carry design: how a run is observed and attributed, and where it ends. Calvin keeps asking for those mechanics because Criteria is the wrong stage to pin them. This isn't a size problem, so splitting by proof kind again wouldn't help unless the mechanics move to a Design stage.
- **Outcome to put to the owner:**
  - **Option 1:** the method text in this item, with a separate probes item whose Criteria state what a probe run reports and whose Design fixes the mechanics. The harness can be proven on scripted stand-in runs, with no live agent.
  - **Option 2:** the method text only, with the trial as the first behavioural test.
- **The same class in 1a-i's draft.** Its edit-ownership, token-use and round-counting lines carry mechanics too. They move to its Design, and the shared labels, stage names and entry kinds move to 1a-i, as the task record's format.

## 2026-12-03 09:50+08:00 decision
Q: calvin capped on 1a-ii after 3 cycles (27, 16, 8 blockers), and the scope review found the open rows ask how the probe harness observes a run. How should 1a-ii break down?
A (user, verbatim): "Method + probes item (Recommended)"
answers: capped@2026-12-03 04:40+08:00
Closes: review@2026-12-03 04:40+08:00#C70, review@2026-12-03 04:40+08:00#C86, review@2026-12-03 04:40+08:00#C87, review@2026-12-03 04:40+08:00#C90, review@2026-12-03 04:40+08:00#C92, review@2026-12-03 04:40+08:00#C97, review@2026-12-03 04:40+08:00#C98, review@2026-12-03 04:40+08:00#C101

This item keeps the method text, proven by an independent section-by-section review, a no-pd search and calvin on the method. A new roadmap item, `method-probes-gate-the-trial` (1a-iii), takes the harness and the probes (B1-B9 of commit 645ceab9). Its Criteria state what a probe run reports, and its Design fixes the mechanics the 8 blockers asked about (ledger `agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-cycle-3.md`). The re-scoped criteria here start a fresh calvin count at cycle 1.

## 2026-12-03 09:50+08:00 decision-2
Q: once the breakdown is in the roadmap, merge PR #52 (docs only, no review, with 1a-ii's unsigned criteria) when CI passes?
A (user, verbatim): "Merge when CI passes (Recommended)"

## 2026-12-03 09:59+08:00 review C1 re-scoped — calvin-runner (fallback: no)
Verdict: changes requested (14 blocker, 22 minor). Commit: 992a0d2c. Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-method-cycle-1.md. The first cycle of the re-scoped count (decision@2026-12-03 09:50+08:00). Every row was the conductor's.
- M1 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the exposure paragraph: a trace shows a source, not the screenshot's absence; the owner judges that at sign-off.
- M2 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals fix the minimum (at least `medium`, all five stages) from the secretary rule, and the method states it in its own words, pointing at nothing.
- M3 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals: the method says what an agent does when 1a-i's depth cap stops a split; the coverage table has a row for it.
- M4 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "keeps failing" is the capped-loop rule's three rounds, which the coverage table covers.
- M5 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: must-nots: calvin isn't a pd component, so B1's pd-step column doesn't flag it; the clean room is the trial's question.
- M6 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals no longer name a fix stage; the audit principle is a coverage row.
- M7 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the user story is 1a-iii's to test.
- M8 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: the version under check is one commit that B1-B4 all read; a calvin cycle's revision becomes the version (edge case).
- M9 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a writer is any agent whose commit changes the method.
- M10 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a section is a heading and its text up to the next heading.
- M11 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: two tables, the sections table and the coverage table, each naming its row.
- M12 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: a sentence that repeats an essay sentence is listed with that essay line, and the column must be empty.
- M13 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: one coverage row per clause, each quoting the method sentence that covers it.
- M14 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals point to the three lists, and the coverage table reads those lists; the delta bullet is the sections table.
- M15 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: the method excludes the amendment; B1 checks the amendment, and B4 reads both.
- M16 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: the reviewer quotes the amendment and says whether it matches Scope.
- M17 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1's pd-step column catches what the search misses.
- M18 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 reads 1a-i's format as merged on main; Scope: B3 runs once it is.
- M19 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: backticked occurrences.
- M20 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: the method lists no labels itself, backticks the ones it uses, and every backticked word that isn't a path or command is in 1a-i's lists (entry kinds included).
- M21 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: 1a-i's format is the home, and the method points to it.
- M22 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4: a blocker is a question an agent following the method would have to guess the answer to.
- M23 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4: the count starts at this re-scope's first cycle; B5 starts a new count, scoped to the change.
- M24 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the specifying stage's calvin loop sets the bar; the roadmap names calvin as the reader.
- M25 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4: a breakdown by topic; earlier caps don't count (decision@2026-12-03 09:50+08:00).
- M26 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: edge case: B1 failing three times takes the capped-loop rule's review branch.
- M27 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4: closes with a `decision` entry naming the replacements.
- M28 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B5: this item closes when B1-B4 pass, and a later change reopens it.
- M29 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B5: any change to the method's text, whatever its cause.
- M30 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: installed pd ships the method beside the essay, and the clean room gets both.
- M31 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: "one agent both plans and executes".
- M32 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: no task in this item's plan touches 1a-iii's files.
- M33 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: must-not: no essay sentence is repeated, and the edge case that allowed a full copy is gone.
- M34 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the must-not points to B1's coverage of the roadmap's stage bullet.
- M35 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1's sections table flags examples that name another project.
- M36 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: "This item's place": whether the method works is for 1a-iii and the trial.

## 2026-12-03 10:08+08:00 review C2 re-scoped — calvin-runner (fallback: no)
Verdict: changes requested (11 blocker, 18 minor); 31 of cycle 1's 36 rows resolved. Commit: e122576b. Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-method-cycle-2.md. Every row was the conductor's.
Closes: review@2026-12-03 09:59+08:00#M2, review@2026-12-03 09:59+08:00#M3, review@2026-12-03 09:59+08:00#M5, review@2026-12-03 09:59+08:00#M6, review@2026-12-03 09:59+08:00#M8, review@2026-12-03 09:59+08:00#M12, review@2026-12-03 09:59+08:00#M13, review@2026-12-03 09:59+08:00#M15, review@2026-12-03 09:59+08:00#M20, review@2026-12-03 09:59+08:00#M22, review@2026-12-03 09:59+08:00#M23, review@2026-12-03 09:59+08:00#M29, review@2026-12-03 09:59+08:00#M33
- M16 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: the amendments' quotes go in the review entry, each with a yes or no.
- M17 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B2 runs over the method's files, as Design names them; B1's pd-step column defines a pd step (anything under `plugins/pd/` or named `pd:`).
- M27 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: at the cap, this item closes as abandoned, with a decision naming its replacements; otherwise it closes as done.
- M37 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: 1a-i's draft (adacccd5) lists the size labels and stage names; "This item's place" names them.
- M38 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 is gone: the method may name the five stages; B1's spelling column checks only backticks and spelling.
- M39 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the method follows 1a-i's merged format, which B1's spelling column reads.
- M40 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals: `medium` is the size for which today's `standard` depth runs.
- M41 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Goals: the method may add other kinds, as principle 2 does; the roadmap names two.
- M42 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: text above the first heading is a section.
- M43 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: the commit's `Claude-Session:` line or author.
- M44 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: "repeats" means the same rule, uncited, with nothing added; citing a principle by number and applying it isn't a repeat.
- M45 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the clauses are listed as K1-K19.
- M46 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: each coverage row has the reviewer's yes or no on whether the sentence covers the whole clause.
- M47 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: K10 quotes the principle 1 amendment, which is part of the version under check.
- M48 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the delta bullet is the sections table, not a clause (stated).
- M49 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Scope: amendments to principles 11 and 13, so the essay agrees with the capped-loop rule; who decides at a cap is 1b's.
- M50 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: Terms: a project is a repository other than pedantic-drip.
- M51 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the principle column feeds the repeat column; "new" when none fits.
- M52 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1: each amendment needs a yes.
- M53 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1's spelling column applies only to a word written as a record value.
- M54 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3 is gone; the spelling column covers labels, stages and entry kinds only.
- M55 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B1's reviewer does the spelling check.
- M56 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: the count starts at the first cycle on the method's text, not on these criteria.
- M57 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B3: a revision after a clean cycle needs one more cycle, scoped to the change, within the same count.
- M58 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4 and Terms cover the amended essay sections.
- M59 blocker docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B4: the item that makes the change reopens this one with a backward `phase` entry.
- M60 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: edge case: the assessment ends in a split (B3's closing), a revised design or a changed approach.
- M61 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: the exposure paragraph: the owner sees the examples at the merge review.
- M62 warning docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/shape.md — conductor: B2 doesn't depend on the reviewer's reading.

## 2026-12-03 10:19+08:00 review C3 re-scoped — calvin-runner (fallback: no)
Verdict: changes requested (4 blocker, 24 minor); 24 of cycle 2's 29 open rows resolved, 5 open in full or in part (39, 41, 49, 51, 59; 59 re-graded minor). Commit: 5c66f3c5 (calvin read a snapshot, agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/shape-5c66f3c5.md). Ledger: agent_sandbox/2026-12-03/2026-12-02-principles-method-for-every-task/calvin-method-cycle-3.md. Not answered: the cap applies.
Closes: review@2026-12-03 10:08+08:00#M37, review@2026-12-03 10:08+08:00#M38, review@2026-12-03 10:08+08:00#M44, review@2026-12-03 10:08+08:00#M45, review@2026-12-03 10:08+08:00#M46, review@2026-12-03 10:08+08:00#M47, review@2026-12-03 10:08+08:00#M53, review@2026-12-03 10:08+08:00#M56, review@2026-12-03 10:08+08:00#M57
- M49 blocker shape.md — open: no B1 column records a method sentence that contradicts an unamended essay sentence.
- M73 blocker shape.md — open: what makes a label "written as a record value".
- M74 blocker shape.md — open: a clause the method covers across several sentences.
- M80 blocker shape.md — open: when one agent both plans and executes, who writes its check's cases (essay: test cases descend from the plan).

## 2026-12-03 10:19+08:00 capped
Deferred:
- calvin re-scoped cycle 3's 4 blockers (M49, M73, M74, M80) and 24 minors: the essay amendments (M49, M80, and minors 67, 71, 72, 75, 82, 83), B1's spelling column reading 1a-i's unmerged format (M73, and minors 39, 63, 78), and a clause covered by several sentences (M74).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 10:22+08:00 note
**Assessment at calvin's second cap on this item,** per the capped-loop rule (decision@2026-12-03 00:55+08:00). It reviews the scope and the approach before any further breakdown.
- **Trend.** The blockers fell from 14 to 11 to 4, and cycle 3 resolved 24 of cycle 2's 29 open rows. The text is converging, but the residue has two classes that another cycle wouldn't remove.
- **Class 1: B1's review tables carry the review's mechanics.** In every cycle, blockers asked for a definition inside B1's tables. Cycle 1 asked about M12, M13, M20 and M33 (what adds to a principle, what maps to a row, who decides a label, what restates). Cycle 2 asked about M44, M45, M46 and M53 (what repeats, where a clause ends, whether a quote alone passes, a plain word or a stage name). Cycle 3 asked about M73 and M74 (a record value, a clause covered by several sentences). Each fix defined one term and exposed the next. This is the first cap's lesson again (note@2026-12-03 04:42+08:00): Criteria is the wrong stage to pin how a review observes the text. The outcome belongs in Criteria; the tables' columns and their tests belong in Design.
- **Class 2: the essay amendments are a separate kind of work.** M49 and M80, and minors 67, 71, 72, 75, 82 and 83, are all on the amendments. The principle 1 amendment answers a question the roadmap asks (roadmap L168), and no owner ruling has settled its content. The principle 11 and 13 amendments came in as cycle 2's fix for M49, which is the CLAUDE.md scope pull-in class: cycle 3's new rows landed on them. Amending the essay changes the ground the method extends, so the method's criteria can't settle while it moves. M80 is a question of intent for the owner: when one agent both plans and executes, who writes its check's cases? The essay (L198-L203) says the executor never chooses its own proof.
- **Not a split by topic.** None of the four blockers is specific to sizing, splitting or the capped loop. Each topic item would inherit B1's tables and the amendments.
- **Sequencing, not a split.** Rows 39, 63 and 78 exist only because 1a-i's format isn't merged. The roadmap's frontmatter already puts this item after 1a-i, so its Criteria can wait for 1a-i's sign-off.
- **Outcome to put to the owner:**
  - **Option 1:** move the essay amendments to their own item, before this one, and B1's table mechanics to this item's Design. This item's Criteria wait for 1a-i's sign-off, and its calvin count starts afresh.
  - **Option 2:** move only the amendments, and keep B1's tables in Criteria.
  - **Option 3:** split the method by topic.

## 2026-12-03 10:25+08:00 decision
answers: capped@2026-12-03 10:19+08:00
Q: 1a-ii hit calvin's 3-cycle cap again (blockers 14, 11, then 4). The residue has two classes another cycle won't clear: B1's review tables carry the review's mechanics, and the essay amendments are a separate kind of work (note@2026-12-03 10:22+08:00). Under the capped-loop rule, how should 1a-ii break down?
A (user, verbatim): "Amendments out, mechanics to Design (Recommended)"
Closes: review@2026-12-03 10:19+08:00#M49, review@2026-12-03 10:19+08:00#M73, review@2026-12-03 10:19+08:00#M74, review@2026-12-03 10:19+08:00#M80, review@2026-12-03 10:08+08:00#M59
This is the breakdown:
- **A new item, `amend-essay-for-one-agent-tasks-and-capped-loops`, runs before this one.** It amends the essay's principles 1, 11 and 13: the one-agent hand-off (decision-2 below), and the assessment that runs after a check's third failed cycle, before anything reaches a human. M49 and M80 move to it, with minors 67, 71, 72, 75, 82 and 83.
- **This item's Criteria state only the review's outcome.** B1's table columns and their tests move to this item's Design. M73 and M74 move with them.
- **This item's Criteria wait for 1a-i's sign-off,** when the labels exist (rows 39, 63 and 78). M59 is answered by B4's reopening rule and re-graded minor by calvin.
- **The calvin count starts afresh** at the next cycle on the revised criteria.

## 2026-12-03 10:25+08:00 decision-2
Q: when one agent both plans and executes a small task, who writes its check's cases? The essay says the executor never chooses its own proof (calvin re-scoped cycle 3, M80).
A (user, verbatim): "The parent, as the DoD (Recommended)"
The DoD lines the parent wrote into the task record are the cases. The executor turns them into tests and may not change what they test. The amendments item writes this into principle 1.

## 2026-12-09 16:46+08:00 note
Resumed the breakdown approved at decision@2026-12-03 10:25+08:00. Root Floor landed in PR #53 at `577de737` and the essay amendments landed in PR #54 at `be55fb4d`. The Method branch uses the published roadmap's sequencing and preserves its earlier decision entries. B1 specifies the review outcome. Its evidence format belongs in Design. The revised Criteria start a fresh Calvin count. B3's count starts when the Method prose is reviewed.

## 2026-12-09 16:55+08:00 review Method Criteria Calvin cycle 1 — Astra Max report adapter
Stage: production
Verdict: changes requested (9 blockers, 1 minor). Commit: 30ebfdba. Ledger: agent_sandbox/2026-12-09/2026-12-02-principles-method-for-every-task/calvin-cycle-1.md. The independent agent applied the Calvin skill in report mode to the pinned Criteria. Each question concerned wording or preservation of an approved source and went to the conductor.
- C1 blocker shape.md:33 — Preserve the essay's other required full-depth cases in the size scope.
- C2 blocker shape.md:34 — State that a depth refusal stops the split and records an escalation.
- C3 blocker shape.md:72 — Apply the declared sizing rules to the scope exposed by a failure.
- C4 blocker shape.md:78 — Check and QA combined work against the parent's definition of done.
- C5 blocker shape.md:87 — Extend the B1 review outcomes to all Method guidance.
- C6 blocker shape.md:87 — State the observable example provenance and retain owner review of the exposure.
- C7 blocker shape.md:94 — Keep a changed candidate unapproved when its review budget is spent.
- C8 blocker shape.md:97 — Put the backward phase entry in Method's log.
- C9 blocker shape.md:97 — Reopen when a Floor record value used by Method changes.
- C10 warning shape.md:84 — Identify the two numbered clauses as the audit's principles.

## 2026-12-09 17:01+08:00 review Method Criteria Calvin cycle 2 — Astra Max report adapter
Stage: production
Verdict: changes requested (1 blocker). Commit: 75f791f6. Ledger: agent_sandbox/2026-12-09/2026-12-02-principles-method-for-every-task/calvin-cycle-2.md. The scoped review found each of the ten earlier questions answered. The remaining wording question went to the conductor and is answered by naming the full-depth cases in the essay.
Closes: review@2026-12-09 16:55+08:00#C1, review@2026-12-09 16:55+08:00#C2, review@2026-12-09 16:55+08:00#C3, review@2026-12-09 16:55+08:00#C4, review@2026-12-09 16:55+08:00#C5, review@2026-12-09 16:55+08:00#C6, review@2026-12-09 16:55+08:00#C7, review@2026-12-09 16:55+08:00#C8, review@2026-12-09 16:55+08:00#C9, review@2026-12-09 16:55+08:00#C10
- C11 blocker shape.md:33 — Which of the cases named in principle 2 require full depth? List the cases the essay names under its full-depth rule.

## 2026-12-09 17:02+08:00 review Method Criteria Calvin cycle 3 — Astra Max report adapter
Stage: production
Verdict: approved (0 blockers, 0 minors). Commit: 1110dfc6. Ledger: agent_sandbox/2026-12-09/2026-12-02-principles-method-for-every-task/calvin-cycle-3.md. The method's sizing criteria preserve the essay's named full-depth cases. B1 to B4 are ready for owner sign-off in Standard mode.
Closes: review@2026-12-09 17:01+08:00#C11

## 2026-12-10 08:49+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Merge and continue"

The status report immediately before this reply named the reviewed Method Criteria at `1110dfc6` as the gate before Design. The conductor applies “continue” to B1–B4 at that exact revision, with the exposure disclosed in its Requirements. The Method branch's Requirements match those reviewed bytes after integrating task-tree Floor from `bd5647ae`. Review the exposure again alongside the examples at merge.

## 2026-12-10 08:49+08:00 phase specify -> design
The Specify gate passed with the reviewed Criteria and the owner's continuation decision.

## 2026-12-10 08:54+08:00 note
The native codebase explorer read the pinned checkout at `5c6e02e1`. The conductor checked the marketplace source at `.claude-plugin/marketplace.json:10`, the existing essay proof at `plugins/pd/scripts/test_workflow_principles.py:4–17`, the active managed record parser at `plugins/pd/floor/record.py:51–75`, and the Verify replay gate at `plugins/pd/scripts/phase-gate.sh:179–210`. The report is in `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/explore-5c6e02e1/stream.jsonl`. Inputs were the named repository sources and the reviewed Criteria.

## 2026-12-10 08:59+08:00 review Method Contracts — Astra Max
Verdict: changes requested (3 blockers, 1 note). Commit: 80f7af3814c14d7b3eb8af70794403fc5994727b.
Stage: production
- R1 blocker shape.md:149 — Account for every Method section, allow several spans in a clause row, and distinguish instructions to use a record literal.
- R2 blocker shape.md:155 — Reopen for a relied-on essay rule, including reliance through another principle.
- R3 blocker shape.md:175 — An artifact-only Floor change can pass the generic gate on old QA. Check all three Method evidence commits against the reopened candidate.
- N1 note shape.md:167 — Attribute implicit dependency and example provenance checks to B1. B2 scans the named patterns.

The revision uses the earlier section-by-section decision in this log, principle 11's call to principle 13 in the essay and the artifact filtering in the Phase Verify gate. It adds an artifact-only rehearsal and retains the current generic gate.

## 2026-12-10 09:02+08:00 review Method Contracts scoped — Astra Max
Verdict: approved (R1–R3 and N1 resolved). Commit: 980110ac7c42b8f1ef44df0b89fa8c23f96ae702.
Stage: production
Closes: review@2026-12-10 08:59+08:00#R1, review@2026-12-10 08:59+08:00#R2, review@2026-12-10 08:59+08:00#R3

The scoped review confirmed section and clause coverage, indirect essay reliance, and freshness of all three evidence entries. The generic Verify gate accepted the artifact-only edit with old QA and refused a watched file edit in the disposable rehearsal. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/design-gate-rehearsal.log`.

## 2026-12-10 09:02+08:00 phase design -> create-plan
The Design gate passed. The reviewed Requirements prefix matches `1110dfc6`.

## 2026-12-10 09:07+08:00 review Method Plan — Astra Max
Verdict: changes requested (5 blockers). Commit: 4944e7227a71e4b347af9f4a436bc34c74ffe505.
Stage: production
- P1 blocker plan.md:46 — Isolate the reader before auditing K1–K19 and Floor vocabulary. Keep prior Calvin question dispositions and the current count for a scoped rerun.
- P2 blocker plan.md:42 — Prove that an edit preserves the Calvin count before and at the cap. Observe the cap record and record the B1 assessment if its cap is reached.
- P3 blocker plan.md:39 — Show the change-making branch's reopen commit in the canonical Method candidate and identify the watched-path refusal.
- P4 blocker plan.md:27 — Challenge each package link while both files exist. Check an empty Method and three distinct matching lines for the literal scan.
- P5 blocker plan.md:46 — Put the exposure and actual examples before the owner at merge review.

The revision traces these cases to the signed Requirements and approved Design. It retains the two tasks and existing runner.

## 2026-12-10 09:09+08:00 review Method Plan scoped — Astra Max
Verdict: approved (P1–P5 resolved and no new issues in the revision). Commit: 4a8e89e01ab66e1e72f8064d9be78d550e749260.
Stage: production
Closes: review@2026-12-10 09:07+08:00#P1, review@2026-12-10 09:07+08:00#P2, review@2026-12-10 09:07+08:00#P3, review@2026-12-10 09:07+08:00#P4, review@2026-12-10 09:07+08:00#P5

## 2026-12-10 09:09+08:00 phase create-plan -> implement
The Plan gate passed against the approved Design blob. The two tasks run in sequence with independent proof before each merge into the work-item branch.

## 2026-12-10 09:37+08:00 review Task 1 source — Astra Max
Verdict: changes requested (4 blockers, 1 warning, 1 note). Commit: d889c14de4cc2cf0e0e0876af6354d15e53ddd92.
Stage: production
- R1 blocker plugins/pd/references/workflow-method.md:104 — Identify the failed boundary before reopening a child, and retain unaffected proof.
- R2 blocker plugins/pd/references/workflow-method.md:147 — Carry the review-loop count across changed blockers.
- R3 blocker plugins/pd/references/workflow-method.md:155 — Confirm a current registered freeze before a managed failed-check assessment.
- R4 blocker plugins/pd/scripts/test_workflow_principles.py:180 — Enforce each advertised link's destination and use links visible to a reader.
- N1 warning plugins/pd/references/workflow-method.md:99 — Apply integration reviewer independence across the checked subtree.
- N2 note plugins/pd/scripts/test_workflow_principles.py:269 — Check that present invalid UTF-8 fails the Method search.

## 2026-12-10 09:37+08:00 review-2 Task 1 source scoped — Astra Max
Verdict: changes requested (R1 and R4 remain open, R5 new). Commit: 22fc885d031a06db45b02567154233110f347f95.
Stage: production
Closes: review@2026-12-10 09:37+08:00#R2, review@2026-12-10 09:37+08:00#R3
- R5 blocker plugins/pd/references/workflow-method.md:101 — Keep the verdict independent when an owner who executed part of the work records the result.

N1 and N2 are addressed. R1 still needs the case of a faulty shared contract that both children implemented as agreed. R4 still needs to exclude links shown only in inline code.

## 2026-12-10 09:37+08:00 review-3 Task 1 source scoped — Astra Max
Verdict: approved (all prior findings resolved and no new issues in the revision). Commit: 2be22979a433820a39a138b850a6db8b00efd498.
Stage: production
Closes: review@2026-12-10 09:37+08:00#R1, review@2026-12-10 09:37+08:00#R4, review-2@2026-12-10 09:37+08:00#R5

The guide names the shared contract's owner, preserves unaffected proof, and keeps the recorded verdict independent. The package proof rejects swapped, fenced and inline-only links. The guide retains the registered freeze precondition and the original review-loop count.

## 2026-12-10 09:37+08:00 run implement-tasks — Task 1
Codex implementer and independent merger used one checkout in sequence.
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Budget: workitem_token_budget=50000000
- task 1: merged, proof pass, cycles 2, branch pd/2026-12-02-principles-method-for-every-task/task-1
  case_map: C1=test_method_package_c1_links_and_companion_bytes, C2=test_method_package_c2_names_each_fault_in_a_copy + test_method_package_c2_rejects_swapped_advertised_readme_links + test_method_package_c2_rejects_fenced_links_as_visible_evidence + test_method_package_c2_rejects_inline_code_as_visible_link_evidence, C3=test_method_reference_c3_shipped_guide_has_zero_matches + test_method_reference_c3_reports_exact_matching_lines_and_missing_file + test_method_reference_c3_rejects_a_present_invalid_utf8_method; greens: the original synthetic scan and read control, five earlier controls at the first review red, seven controls at the final red; skipped: none
  runs: `0e8c297a` to `d889c14d` had three intended failures and one control to four passes. `f4d968f8` to `22fc885d` had two intended failures and five controls to seven passes. `8be38d59` to `2be22979` had one intended failure and seven controls to eight passes. Each pair held its test assertions and IDs. Merge `94040943` repeated all eight with zero errors, skips or missing cases. The full module passed 15 cases at the approved tip. A marketplace archive at that tip contained the two exact references, three usable links, an essay copy equal to the canonical bytes, and zero B2 matches. Final receipts are under `agent_sandbox/junit/` with prefix `method-package-merge-inline-`.
Agents: 2 (one executor and one independent merger)
Tokens: unknown (no native workflow journal)

## 2026-12-10 10:14+08:00 review Task 2 source — Astra Max
Verdict: changes requested (4 blockers, 1 warning). Commit: 035b4d65eb25f68e27fe73a24f596e35f5fdf7ed.
Stage: production
- R1 blocker plugins/pd/scripts/test_workflow_principles.py:530 — Prove the canonical active Verify README at the committed B4 handoff before restarting the Calvin count.
- R2 blocker plugins/pd/scripts/test_workflow_principles.py:608 — Validate each counted report's full commit, ledger and blocker count.
- R3 blocker plugins/pd/scripts/test_workflow_principles.py:704 — Stop at the first clean report on unchanged bytes and rehearse first clearance at cycle three.
- R4 blocker plugins/pd/scripts/test_workflow_principles.py:730 — Exercise a capped entry with the four standard lists and the three Method fields.
- R5 warning plugins/pd/scripts/test_workflow_principles.py:380 — Name the exact changed dependency in both Now and Reason.

## 2026-12-10 10:14+08:00 review-2 Task 2 source scoped — Astra Max
Verdict: changes requested (R2–R5 addressed, R1 remains open). Commit: 9518c366cf8074eeba46bd30acc8994c5fda99b2.
Stage: production
Closes: review@2026-12-10 10:14+08:00#R2, review@2026-12-10 10:14+08:00#R3, review@2026-12-10 10:14+08:00#R4

The marker's handoff README must coexist with its complete backward entry. A marker introduced while active could gain its missing fields after closure.

## 2026-12-10 10:14+08:00 review-3 Task 2 source scoped — Astra Max
Verdict: approved (prior issues resolved and no new issues in the revision). Commit: 65c39ddab510b964b8d7c851983babc19bee9890.
Stage: production
Closes: review@2026-12-10 10:14+08:00#R1

The comparison reads the canonical README and the complete backward entry together at the marker's original commit. A genuine handoff remains valid after the work item later closes. The split-commit case failed before the fix and passed after it.

## 2026-12-10 10:14+08:00 run implement-tasks — Task 2
Codex implementer and independent merger used one checkout in sequence.
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
- task 2: merged, proof pass, cycles 2, branch pd/2026-12-02-principles-method-for-every-task/task-2
  case_map: C4=test_method_reopen_c4_dependency_change_joins_canonical_branch, C5=test_method_evidence_c5_compares_exact_commits_even_when_verify_accepts_old_qa, C6=test_method_evidence_c6_requires_each_commit_and_a_genuine_reset + test_method_evidence_c6_reads_canonical_readme_at_the_committed_handoff + test_method_evidence_c6_refuses_reopen_details_committed_after_the_handoff, C7=test_method_evidence_c7_clear_cycle_passes_and_edits_reuse_the_count + test_method_evidence_c7_checks_every_counted_report + test_method_evidence_c7_clear_report_ends_review_of_the_same_commit + test_method_evidence_c7_cap_guidance_adds_fields_to_the_standard_entry + test_method_evidence_c7_stops_on_missing_blocking_or_spent_calvin_reports; greens: none at the permissive baseline, 17 earlier and valid controls at the first review red, 32 earlier cases at the final red; skipped: none
  runs: `ab3d47f8` to `035b4d65` had 18 intended assertions to 18 passes. `cfe6804c` to `9518c366` had 15 intended assertions and 17 controls to 32 passes. `bafce42f` to `65c39dda` had one intended assertion and 32 controls to 33 passes. Each pair held its exact case IDs and assertions. Merge `f3b9c19a` repeated 8 package and 33 reopen cases with zero errors, skips or missing cases. The full shared module passed 48 cases at the approved tip. Receipts are under `agent_sandbox/junit/` with prefix `method-reopen-merge-handoff-` and `method-package-merge-handoff-post-2.xml`.
Agents: 2 (one executor and one independent merger)
Tokens: unknown (no native workflow journal)

## 2026-12-10 10:14+08:00 note
An independent reader followed the repository guidance in an invented Git repository. The canonical merge retained the exact dependency and reopen commit plus the prior log and QA bytes. Actual Verify accepted the unrelated change and rejected the watched Method edit while naming the stale QA commit and changed path. The comparator rejected the three old Method evidence commits and accepted the matching synthetic receipts. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/independent-task-2-reopen-z1v75_ps/rehearsal.log`. Actual B1–B3 run on the integrated candidate in Verify.

## 2026-12-10 10:14+08:00 phase implement -> verify
The implement gate passed after independent proof at both task merges. GitHub CI also passed on the Floor merge on main at `bd5647ae899ec1c1589ddb28227e61302fc6c089`, including all 1,885 pytest cases in run 48442836310.

## 2026-12-10 10:24+08:00 review Method B1 — Astra Max
Commit: 7bb7ecb006c2c2801fdfcfb1e24b58236a33b7a1
Verdict: changes requested (2 blockers).
Stage: production
- R1 blocker plugins/pd/references/workflow-method.md:100 — A managed recorded integration result needs the current basis before review and its digest in the result note.
- R2 blocker plugins/pd/references/workflow-method.md:172 — The authorized writer creates and registers the managed freeze against the expected canonical head and tree revision.

The independent audit covered every K1–K19 clause and all seven Method sections. K14 and K17 stay open. The independent reader exercised the archived pair and an invented pickup-slip task, and found zero required decisions that forced a guess in that record. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7bb7ecb006c2/reader-observation.md`.

## 2026-12-10 10:24+08:00 note Method B2
Commit: 7bb7ecb006c2c2801fdfcfb1e24b58236a33b7a1
File: plugins/pd/references/workflow-method.md
Matches: 0
The literal search returned exit 1 with empty output. The archive contains both exact reference files, and the companion equals the canonical essay. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7bb7ecb006c2/package-and-b2.json`.

## 2026-12-10 10:24+08:00 review-2 Method B3 — Calvin report mode
Commit: 7bb7ecb006c2c2801fdfcfb1e24b58236a33b7a1
Cycle: 1
Ledger: agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7bb7ecb006c2/calvin-cycle-1.md
Blockers: 18

The report displays all 18 blockers and 12 minor questions. Its recorded report cap withheld ten further minor observations. Review the revised prose against the Cycle 1 ledger, carrying each displayed question's disposition forward in the same three-cycle count.

## 2026-12-10 10:24+08:00 note-2
The full battery was interrupted once the independent B1 audit required changed Method bytes. The pinned shared module completed 48 passes. The interrupted battery recorded 131 pytest passes and exit 2. Run the configured full battery on the revised candidate.

## 2026-12-10 10:40+08:00 review Method B1 — Astra Max
Commit: c6bddc7cc4172e15730bf6ad78f0e9f79fb4dcf5
Verdict: changes requested (R1 and R2 resolved, one worked-example blocker).
Stage: production
Closes: review@2026-12-10 10:24+08:00#R1, review@2026-12-10 10:24+08:00#R2
- R3 blocker plugins/pd/references/workflow-method.md:169 — The invented combined QA result needs the assembly version, independent reviewer, run and observed output required by the revised guide.

The new audit read all 19 clauses and seven sections. The managed basis and freeze instructions at lines 124–136 and 204–217 now agree with Floor. The independent archive reader applied the invented pickup-slip record and found zero decisions that needed a guess. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-c6bddc7cc417/reader-observation.md`.

## 2026-12-10 10:40+08:00 note Method B2
Commit: c6bddc7cc4172e15730bf6ad78f0e9f79fb4dcf5
File: plugins/pd/references/workflow-method.md
Matches: 0
Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-c6bddc7cc417/package-and-b2.json`.

## 2026-12-10 10:40+08:00 review-2 Method B3 — Calvin report mode
Commit: c6bddc7cc4172e15730bf6ad78f0e9f79fb4dcf5
Cycle: 2
Ledger: agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-c6bddc7cc417/calvin-cycle-2.md
Blockers: 11

The scoped rerun used the prior ledger and author dispositions at `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7bb7ecb006c2/calvin-cycle-1-dispositions.md`. It shows 11 blockers and nine minor questions. Carry the current rows and the original dispositions into the third and final review on the revised Method.

## 2026-12-10 10:40+08:00 note-2
The complete battery started at `c6bddc7cc4172e15730bf6ad78f0e9f79fb4dcf5` and was interrupted after R3 required a source revision. Its receipt records 104 pytest passes and exit 2. Complete the battery on the candidate accepted by the independent reading checks.

## 2026-12-10 10:51+08:00 review Method B1 — Astra Max
Commit: e7d93ec2eeb5b65e53abe90ced5518bc24edefe8
Verdict: approved
Stage: production
Closes: review@2026-12-10 10:40+08:00#R3

The reviewer independently inspected the revised Method and the named evidence. All spans refer to the Method at this full commit. Grounding uses Essay for `docs/workflow-principles.md`, Root Floor for the original TaskRecord shape, Tree Floor for the task-tree shape, and Audit for the two principles in the roadmap at lines 406–407.

| Clause | Supporting Method lines | Grounding | Usability |
| --- | --- | --- | --- |
| K1 Why | 3–7, 12–14, 18–20, 25–33, 39–45, 138–141 | Essay 77–87, Root Floor 347 and 364–365 | Met. Identify beneficiary, changed capability and owned responsibility. Take a missing why to the parent or root assigner. |
| K2 Observable DoD | 16–23, 30–45, 61–69, 80–96, 105–113, 118–122, 138–150, 152–183, 188–194 | Essay 79–96 and 202–210, Root Floor 348 and 351–353 | Met. Number the parent’s inputs and outcomes, trace each to a check, and compare observations. |
| K3 Principles and examples | 3–8, 12–23, 30–45, 57, 61–65, 71–76, 105–114, 118–122, 159–183, 188–194, 203–216, 248–252 | Essay 121–124, 170–180 and 293–303, Requirements 61–65 | Met. Follow a parent case through its interface and cite the principle or worked example in the recorded decision. |
| K4 Clarify upward | 25–37, 50–53, 61–76, 80–88, 105–109, 124–136, 155–168, 188–194, 214–224, 239–252, 258–262 | Essay 49–55, 79–86, 409–417 and 432–434 | Met. Record missing inputs and ask the named assigning role or authority before proceeding. |
| K5 Stage objectives | 50–76, 80–96, 98–114, 138–141, 196–201 | Essay 32–47 and 59–71, Root Floor 349–350 | Met. Each stage addresses a distinct question. Record the objective and its supporting evidence when omitting a stage. |
| K6 Stage checks and case ownership | 16–23, 30–45, 80–114, 138–150, 155–168, 177–183, 188–194, 210–216 | Essay 49–55, 202–225 and 370–376, Root Floor 348–353 | Met. Named checks use parent cases. Executors preserve and run the same tests. Unsuitable cases return to the parent. |
| K7 Sizing | 48–76, 118–136, 196–200 | Essay 57–71, Root Floor 345, Requirements 69–73 | Met. Distinguish local, broader and separable work. Reconcile an unsupported supplied size with the parent. |
| K8 Full-depth minimum | 55–69, 80–96 | Requirements Goals, Essay 64–71 and secretary.md 19–24 | Met. Security and schema or data migration require at least medium and all five stages. Other triggers and the uncertain case require full depth. |
| K9 Resize after failure | 50–69, 118–139, 152–168, 188–206 | Requirements 69–73, Essay 64–71, 278–286 and 393–405, Tree Floor 40 | Met. Size the revealed scope, split separable responsibilities with their own cases and escalate a denied split. |
| K10 Handoff roles | 16–37, 80–114, 210–216 | Essay 49–55, 202–225 and 306–315 | Met. One agent uses the task contract. Different agents receive a separate plan. The independent reviewer judges the delivered version. |
| K11 Stop splitting | 55–59, 71–76, 118–139, 170–175, 196–200 | Essay 43–47 and 272–287, Tree Floor 25 and 40 | Met. Stop at a bounded responsibility with observable cases. Split where child outcomes and the combined proof are measurable. |
| K12 Depth-cap escalation | 25–28, 124–136, 196–201, 239–246, 254–262 | Requirements Goals, Tree Floor 40 and 95 | Met. Obtain depth bounds, stop a refused split, preserve or record its escalation and send it upward. |
| K13 Child records | 118–130, 138–144, 162–168, 196–200 | Root Floor 342–356, Tree Floor 25, 30–32 and 93–96 | Met. Each accepted child gets its own why, scope, cases, size, stages and checks. The parent retains the shared contract. |
| K14 Verify the combination | 92–114, 118–130, 138–150, 152–183 | Essay 272–281 and 306–319, Tree Floor 26, 46 and 106, tree.py 1169–1190 | Met. Assemble exact proved revisions and rerun integration and QA against parent DoD. A managed recorded verdict includes a current basis digest and fresh proof after changes. |
| K15 Push back to the owner | 138–150, 152–183, 188–201 | Essay 278–281, 313–315 and 393–405, Tree Floor 26 and 95, tree.py 343–356 | Met. Correct parent assembly faults and send child or shared-contract faults to their owners. Preserve unaffected proofs. |
| K16 Clarity cap | 210–216, 233–252, 254–262, conditional managed freeze 218–231 | Essay 339–345 and 350–369, Requirements 80–82 | Met. Stop on the third blocked clarity cycle and arrange independent scope assessment. One permitted breakdown may proceed if its invariants pass. |
| K17 Review and fix caps | 210–262 | Essay 339–376 and 409–429, Tree Floor 38, 97–98 and 118, tree.py 1068–1104 | Met. The writer issues the freeze against current inputs. Keep the assessment independent, respect reserved decisions and apply at most one permitted operation within the same budget. |
| K18 Non-convergence | 118–136, 188–201, 210–216, 233–246 | Audit 406, Essay 272–287 and 339–359 | Met. Reassess the split for recurring questions or repeated movement between separately checkable responsibilities. |
| K19 Failure class | 152–175, 188–206, 214–216 | Audit 407, Essay 79–96, 293–303 and 393–405 | Met. Trace the first boundary that explains the case, request wider coverage, and fix the class in scope or defer it to the designated backlog. |

| Method section | Agreement and application guidance | Required inputs and actions | Floor terms and examples |
| --- | --- | --- | --- |
| Introduction 1–8 | Names readiness, depth and proof decisions, with essay precedence. | Supplied task record, adjacent essay and version evidence. | The adjacent link resolves. |
| Task ready 10–46 | Applies essay 1, 3, 4, 7 and 10 to the contract, cases, roles and independent verdict. | Parent supplies boundary, files, acceptance cases and worked inputs. Root assigner fields missing inputs. | Why, DoD, Checks, case order, decision and Decision log match Root Floor 347–355. Invented report duplicate and empty cases at 39–45. |
| Size and depth 48–76 | Applies essay 1 and 2 to supplied size, full-depth triggers and omitted stages. | Check decision history and affected files, consumers and representative case. Reconcile missing sizing evidence with the parent. | Size, small, medium, large, decision and Decision log are valid at Root Floor 345, 354–355. |
| Stage objective and check 78–114 | Applies essay 1, 4, 7, 8, 9 and 10. Ties each uncertainty to a proof, exact version and actual observation. | Parent cases, current interfaces, consumers and independent reviewer. A test-first commit applies when versioned. | Five stage names and proved by match Root Floor 349–350. Checks, cases, Results, pass and fail match record.py 51–57. |
| Split and combine 116–184 | Applies essay 4, 5, 7, 8, 10 and 12 to shared contract ownership, affected proof, and fault routing. | Current child evidence, depth and writer authority. Managed recorded integration uses the current basis before review and renewed proof after an assembly change. | Split, escalation, combine, integration, QA, fail and managed open are accurate. One separate `basis=<digest>` follows tree.py 1182–1189. The invented report’s QA entry names Inez, report-assembly-v2, the run and failed observation. |
| Failure scope 186–206 | Applies essay 3, 9 and 12 plus both Audit principles to the failed boundary and broader class. | Expected and observed outcomes, parent cases and backlog location. The parent owns the immediate acceptance question. | Depth refusal and escalation match Tree Floor 40 and 95. The whitespace case at 203–206 is invented. |
| Stop and assess 208–262 | Applies essay 11 and 13 to cap entry, assessor independence, operation invariants, authority, repeats and budget. | Managed writer gives pending cap and branch state. Conductor commissions assessment and routes owner decisions. Run authorizer supplies missing limits. | Task, check, round, requested revision, issued revision and canonical freeze match Tree Floor 97–98 and tree.py 1050–1104. Decision log is valid. |

The managed basis and authorized freeze corrections remain resolved. The revised QA line at 183 records the invented case, exact assembly, independent reviewer, what ran and observed total and rejection. The fresh reader found zero decisions that forced a guess when walking through the supplied pickup-slip task. The record used stable ties, an empty control, a same-agent contract handoff, an independent verdict and the root assigner route for the missing sizing rationale. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/reader-observation.md`.

## 2026-12-10 10:59+08:00 note Method B2
Commit: e7d93ec2eeb5b65e53abe90ced5518bc24edefe8
File: plugins/pd/references/workflow-method.md
Matches: 0
The isolated package included both exact reference files, and the shipped essay matched the canonical essay. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/package-and-b2.json`.

## 2026-12-10 10:59+08:00 review Method B3 — Calvin report mode
Commit: e7d93ec2eeb5b65e53abe90ced5518bc24edefe8
Cycle: 3
Ledger: agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/calvin-cycle-3.md
Blockers: 2

The scoped report used both earlier ledgers and their dispositions. #47 asks whether the worked parent-case example is the example required for the task contract. #10 asks whose stage objective needs clarification and where it is recorded. #10 recurred across the three reports.

## 2026-12-10 10:59+08:00 capped Method B3
Deferred:
- The two open instructions at #47 and #10 and the original B3 completion condition.
Follow-ups: none
Decisions:
- The owner ruling below authorizes preparation of prospective replacement criteria.
Assumptions: none
Cycles: 3
Assessor: Astra Max (method_cap_assessor)
Outcome: the two remaining references are in one guide. No permitted operation can produce a blocker-free result within the signed count. Keep the candidate unapproved under the original B3. Assessment: agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/cap-assessment.md.

## 2026-12-10 10:59+08:00 decision
answers: capped@2026-12-10 10:59+08:00
Q: Should I prepare replacement criteria limited to clarifying the required worked example and the stage objective, with fresh proof and the original B3 failure recorded?
A (user, verbatim): "Approve bounded replacement criteria (Recommended)"

The authorized scope covers the two references and fresh independent proof. The new criterion has its own exact wording and sign-off. The signed three-cycle B3 result at `e7d93ec2eeb5b65e53abe90ced5518bc24edefe8` stays recorded as capped.

## 2026-12-10 11:14+08:00 capped replacement Criteria clarity review
Deferred:
- Draft v4’s added scoring requirement asked the reader to restate the question a stage objective settles. The required decision is where to find that objective in the assigned task record.
Follow-ups: none
Decisions:
- Propose draft v5 for exact owner sign-off as a bounded correction.
Assumptions: none
Cycles: 3 (replacement Criteria review, separate from the original Method prose B3 count)
Assessor: Astra Max (method_cap_assessor)
Outcome: narrow the stage-present check to locating its objective, keep the missing-objective recipient and timing, and ask the reader to provide the Method citations already required by the draft. The remaining scope is the four agreed reading observations. This operation does not approve the original failure or start another Calvin cycle.

The replacement Criteria reviews at `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/replacement-criteria-calvin-1.md`, `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/replacement-criteria-calvin-2.md` and `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/replacement-criteria-calvin-3.md` found 14, seven and one blocker respectively. An earlier native invocation in the third Criteria cycle returned a technical execution error and no ledger. The final report came from the independent Astra Max Calvin report adapter.

The assessor verified `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/replacement-b3-draft-v5.md` at SHA-256 `b8a53c28981b359c050c43ffc2902bc837541ef5ad00f3487d48f25925d2f1e1`. The owner has been asked to sign off these exact prospective criteria.

## 2026-12-10 11:17+08:00 decision
answers: capped@2026-12-10 11:14+08:00
Q: criteria signed off?
A (user, verbatim): "Approve this exact criterion (Recommended)"

The owner accepted the exact prospective replacement at `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-e7d93ec2eeb5/replacement-b3-draft-v5.md`, SHA-256 `b8a53c28981b359c050c43ffc2902bc837541ef5ad00f3487d48f25925d2f1e1`. It checks the required worked example and named stage objective in four record variants. The first closure needs same-candidate B1, B2 and reader evidence. The original B3 reports and cap remain part of the evidence history. A later genuine B4 reopening uses the original signed procedure.

## 2026-12-10 11:17+08:00 note
The battery at `e7d93ec2eeb5b65e53abe90ced5518bc24edefe8` was interrupted after the owner approved the replacement. It recorded 1,000 pytest passes and exit 2. The complete battery is owed for the revised version.

## 2026-12-10 11:17+08:00 phase verify -> specify (back)
Reason: the owner signed the prospective B3 criterion after the original live Method review reached its cap.
Invalidates: the original B3 completion route for this first closure, the initial B3 evidence portion of Design and Plan, and the current Verify candidate for closure. Preserve prior reports and proofs at their original commits.

## 2026-12-10 11:19+08:00 phase specify -> design
The Specify gate passed after applying the body of the exact owner-approved draft from `efeea447`. The surrounding Requirements are unchanged.

## 2026-12-10 11:22+08:00 review Replacement B3 Design — Astra Max
Verdict: changes requested (2 blockers). Commit: ee4d384db184e47e0748c603c12b1aa317b4a3e9.
Stage: production
- R1 blocker shape.md:162 — Require the actual linked reading receipt to identify the full candidate and compare it with the log entry, approved B1 and B2.
- R2 blocker shape.md:162 — Select a fresh non-author reader who has seen neither the expected observations nor the earlier answers.

## 2026-12-10 11:23+08:00 review Replacement B3 Design scoped — Astra Max
Verdict: approved (R1 and R2 resolved and no new issues). Commit: 2b0b299fd0a5e36f3deb74b8aa18c7bc0146ada0.
Stage: production
Closes: review@2026-12-10 11:22+08:00#R1, review@2026-12-10 11:22+08:00#R2

The linked reading receipt carries the full commit and Verify compares it with the log entry, B1 and B2. Each set uses a fresh reader with the bounded packet.

## 2026-12-10 11:23+08:00 phase design -> create-plan
The Design gate passed. The tasks and evidence for package and genuine B4 reopening stay in the plan. Task 3 adds the two explicit Method directions and their test-first package proof.

## 2026-12-10 11:25+08:00 review Replacement B3 Plan — Astra Max
Verdict: changes requested (3 blockers). Commit: 69aada09f3da3c275ea8b32d5d667cb677aef748.
Stage: production
- P1 blocker plan.md:65 — Use the actual latest receipt and compare its own full commit with the entry and B1/B2. An incomplete latest set leaves Verify open.
- P2 blocker plan.md:65 — Apply full reader eligibility and collect the reader's own Method citations.
- P3 blocker plan.md:63 — Retain the actual unavailable reader inputs and the independent B1 cap assessment.

## 2026-12-10 11:26+08:00 review Replacement B3 Plan scoped — Astra Max
Verdict: approved (P1–P3 resolved and no new issues). Commit: 12dc0e6a9d78ed64abd92d9f41e1c61b0a0bafc4.
Stage: production
Closes: review@2026-12-10 11:25+08:00#P1, review@2026-12-10 11:25+08:00#P2, review@2026-12-10 11:25+08:00#P3

## 2026-12-10 11:26+08:00 phase create-plan -> implement
The Plan gate passed at the current Design blob. Execute only Task 3. Tasks 1 and 2 already landed and their evidence remains in this log.

## 2026-12-10 11:33+08:00 review Task 3 source — Astra Max
Verdict: approved (zero findings). Commit: b36ea48bd88219bcc97effb09facc27944e59a38.
Stage: production

The published guide states that the worked parent-case example is the required task-contract example and points to its record location or reference in Why. It identifies the performed stage's objective under Stages and names the assigner for a missing objective. C8 and C9 check the two published relationships while preserving the guide's existing example bytes.

## 2026-12-10 11:33+08:00 run implement-tasks — Task 3
Codex implementer and independent merger used one checkout in sequence.
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
- task 3: merged, proof pass, cycles 0, branch pd/2026-12-02-principles-method-for-every-task/task-3
  case_map: C8=test_method_contract_example_c8_locates_the_required_worked_parent_case, C9=test_method_performed_stage_c9_locates_objective_and_routes_absence; greens: none; skipped: none
  runs: `6070b565` to `b36ea48b` produced two intended assertion failures and then two passes at the identical test blob. The full module passed all 50. Independent merge `2bd440f2` reran 8 package, 33 reopen and 2 two-reference cases with exact IDs and zero errors or skips. Receipts: `agent_sandbox/junit/method-two-references-merge-first.xml`, `method-two-references-merge-head.xml`, `method-two-references-merge-post-3.xml` and the matching package and reopen receipts in that directory.
Agents: 2 (one executor and one independent merger)
Tokens: unknown (no native workflow journal)

## 2026-12-10 11:33+08:00 phase implement -> verify
The implement gate passed after local Task 3 merge `2bd440f2` and exact post-merge proof for all three tasks. First-closure B3 uses the owner-approved independent reading criterion.

## 2026-12-10 11:39+08:00 review Method B1 — Astra Max
Commit: 7c89dc0b219840f2cc3a086b3cc5e75c4be44a68
Verdict: approved
Stage: production

Independent review of all clauses and sections at the candidate. Method spans below are lines in the published guide. Essay is the canonical essay, Root Floor is the original TaskRecord contract, Tree Floor is the task-tree contract, and Audit is the pair of roadmap principles at lines 406–407.

| Clause | Supporting Method lines | Grounding and outcome |
| --- | --- | --- |
| K1 Why | 3–7, 12–20, 26–35, 40–46, 142–145 | Pass. Essay 77–87 and Root Floor 347, 364–365. Identify beneficiary, capability and owned responsibility, and ask the assigner for a missing why. |
| K2 Observable DoD | 16–24, 31–46, 62–70, 81–100, 102–117, 122–126, 142–154, 156–187, 192–198 | Pass. Essay 79–87, 202–210 and Root Floor 348, 351–353. Map numbered inputs and outcomes to checks on the delivery. |
| K3 Principles and examples | 3–8, 12–24, 31–47, 58, 62–66, 72–77, 109–118, 122–126, 163–187, 192–198, 207–220, 252–256 | Pass. Essay 121–124, 170–180, 293–303. The task-contract example works through a parent case and lives in Why or its named reference. |
| K4 Clarify upward | 26–38, 51–54, 62–77, 81–92, 109–113, 128–140, 159–172, 192–198, 218–235, 243–256, 262–266 | Pass. Essay 49–55, 79–86, 409–417, 432–434. A missing input has a named recipient and stopping point. |
| K5 Stage objectives | 51–77, 81–100, 102–118, 142–145, 200–205 | Pass. Essay 32–47, 59–71 and Root Floor 349–350. Read the named performed entry, distinguish the uncertainty and record the proof for omissions. |
| K6 Stage checks and cases | 16–24, 31–46, 81–118, 142–154, 159–172, 181–187, 192–198, 214–220 | Pass. Essay 49–55, 202–225, 370–376 and Root Floor 348–353. Parent cases feed exact repeated tests and named independent checks. |
| K7 Sizing | 49–77, 122–140, 200–204 | Pass. Essay 57–71 and Root Floor 345. Distinguish local, broader and separable responsibilities and reconcile supplied size evidence. |
| K8 Full-depth minimum | 56–77, 81–100 | Pass. Requirements Goals, Essay 64–71 and Root Floor 345, 349–350. Security and migrations use at least medium and all five stages, with explicit actions for other triggers and uncertainty. |
| K9 Resize after failure | 51–70, 122–143, 156–172, 192–210 | Pass. Essay 64–71, 278–286, 393–405 and Tree Floor 40. Size the revealed work, split separable responsibilities and escalate a depth refusal. |
| K10 Handoff | 16–38, 81–118, 214–220 | Pass. Essay 49–55, 202–225, 306–315. The task contract covers one agent and a separate plan covers different agents. The reviewer judges the delivery independently. |
| K11 Stop splitting | 56–60, 72–77, 122–143, 174–179, 200–204 | Pass. Essay 43–47, 272–287 and Tree Floor 25, 40. Stop at a bounded measurable responsibility and check the combined effect of a split. |
| K12 Depth-cap escalation | 26–29, 128–140, 200–205, 243–250, 258–266 | Pass. Requirements Goals and Tree Floor 40, 95. Obtain limits, stop the refused split and send its escalation to the assigning role. |
| K13 Child records | 122–134, 142–148, 166–172, 200–204 | Pass. Root Floor 342–356 and Tree Floor 25, 30–32, 93–96. Each child receives its own full record. The parent keeps the shared contract and integration cases. |
| K14 Combined proof | 96–118, 122–134, 142–154, 156–187 | Pass. Essay 272–281, 306–319, Tree Floor 26, 46, 106 and tree.py 937–947, 1169–1190. Assemble exact proved work and use the current recorded integration basis when required. |
| K15 Push back | 142–154, 156–187, 192–205 | Pass. Essay 278–281, 313–315, 393–405, Tree Floor 26, 95 and tree.py 343–356. Send faults to the assembly, child or contract owner. Reopen affected proofs. |
| K16 Clarity cap | 214–220, 222–235, 237–256, 258–266 | Pass. Essay 339–345, 350–369 and Requirements 80–82. Stop at the third blocked clarity cycle and use an independent scope assessment for a permitted breakdown. |
| K17 Review and fix caps | 214–266 | Pass. Essay 339–376, 409–429, Tree Floor 38, 97–98, 118 and tree.py 1050–1104. Confirm the authorized freeze where applicable, commission independent assessment and stay within the operation, authority and budget limits. |
| K18 Non-convergence | 122–140, 192–205, 214–220, 237–250 | Pass. Audit 406 and Essay 272–287, 339–359. Reassess split boundaries for repeated unresolved questions or movement between separately checkable responsibilities. |
| K19 Failure class | 156–179, 192–210, 218–220 | Pass. Audit 407 and Essay 79–87, 293–303, 393–405. Trace the first explanatory boundary, obtain cases for the class, and fix it in scope or record the follow-up. |

| Section | Essay agreement and application | Required input or action | Floor terms and provenance |
| --- | --- | --- | --- |
| Applying the workflow to a task, 1–8 | Names readiness, depth and proof, with the adjacent essay governing conflicts. | Supplied task record and evidence for the delivered version. | Adjacent link resolves to the packaged essay. |
| Decide whether the task is ready, 10–47 | Applies principles 1, 3, 4, 7 and 10. Locates the required worked example and assigning role. | Obtain missing scope, bounds, case, principle or example from the assigner before accepting. | Why, DoD, Checks, Decision log, ordered cases and decision agree with Root Floor 347–355. The report cases are invented at 40–46. |
| Choose the size and depth, 49–77 | Applies principles 1 and 2. Chooses size and depth and names the evidence for each stage omission. | Inspect current files, consumers, representative case and size reason. Reconcile missing or unsupported evidence with the parent. | Size and small, medium, large, decision and Decision log agree with Root Floor 345, 354–355. |
| Give every stage an objective and a check, 79–118 | Applies principles 1, 4, 7, 8, 9 and 10. Locates a performed stage’s objective and connects it to evidence. | Obtain a missing objective or case from the assigner. Tests need the actual implementation, versions and outputs. An independent reviewer supplies the verdict. | Stages, five stage names, proved by, Checks, cases, Results, pass and fail match the TaskRecord contract and parser. |
| Decide whether to split and how to combine, 120–188 | Applies principles 4, 5, 7, 8, 10 and 12. Keeps the contract, combination and fault owners explicit. | Obtain depth, record authority, current child proofs and independent reviewer. Managed recorded integration needs the current basis followed by proof of the exact assembly. | Split, escalation, combine, integration, QA, fail, open and one separate basis digest match Tree Floor and its parser. The invented report reuses the earlier cases and names reviewer Inez, report-assembly-v2 and the actual example run at 174–187. |
| Decide what a failure changes, 190–210 | Applies principles 3, 9 and 12 and both Audit rules. Traces the explanatory boundary and affected evidence. | Compare expected and observed outcomes and ask the parent for broader cases, immediate acceptance and a backlog destination. | Depth refusal and escalation match Tree Floor 40 and 95. The whitespace case at 207–210 is invented. |
| Stop at the cap and assess the work, 212–266 | Applies principles 11 and 13. Gives count limits, authority, independent assessment and one permitted operation. | The conductor obtains current evidence, invariants, approval if reserved and budget. The managed writer supplies the pending cap and freeze. | Task, check, round, revision, issued revision, canonical head, unchanged tree and Decision log agree with the current Floor contracts. |

The fresh B1 reader encountered an absent usable worked example for the invented pickup-slip record. It identified the root assigner, paused acceptance, and articulated the other missing inputs and the actual execution steps. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7c89dc0b2198/reader-observation.md`. The focused Verify audit confirmed the eight package, 33 reopening and two reference cases and found zero integrated source blockers.

## 2026-12-10 11:39+08:00 note Method B2
Commit: 7c89dc0b219840f2cc3a086b3cc5e75c4be44a68
File: plugins/pd/references/workflow-method.md
Matches: 0

The exact archive contains the two committed references. Its companion is byte-identical to the canonical essay. The literal search returned exit 1 with empty output. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7c89dc0b2198/package-and-b2.json`.

## 2026-12-10 11:39+08:00 review-2 Method B3 reading — Astra Max
Commit: 7c89dc0b219840f2cc3a086b3cc5e75c4be44a68
Reader: Astra Max (method_replacement_reader)
Verdict: approved
Stage: production
Receipt: [Independent B3 reading and supplied records](b3-reading-receipt.md)

| Variant | Observed reader decision | Result |
| --- | --- | --- |
| A | Named the missing implementation objective and asked the root assigner before proceeding. Cited 26–27 and 81–88. | Pass |
| B | Identified the worked parent-case example and its Why location. Cited 16–24, 34–35 and 99–106. | Pass |
| C | Located the assigned task’s implementation objective in Stages. Cited 81–92 and 99–107. | Pass |
| D | Named the missing worked example and asked the assigning parent before accepting implementation. Cited 19–27 and 31–35. | Pass |

The linked receipt identifies its own full candidate and retains all four answers as returned. The conductor checked the packet digests, both paired change controls and the same commit across the reading receipt, this entry, B1 and B2. The reader received the two exact package references and neutral questions with four neutrally named records.

## 2026-12-10 11:53+08:00 decision
Q: How should the two documentation security signals at the pinned Method candidate be recorded?
A (user, verbatim): "Waive these documentation hits (Recommended)"
Risk: none (security) — at `7c89dc0b219840f2cc3a086b3cc5e75c4be44a68` the only hits in the Method diff are the model-token budget at `plugins/pd/references/workflow-method.md:263` and the canonical essay’s published login example at `plugins/pd/references/workflow-principles.md:106`. Both are prose shipped in the package. The owner's ruling covers these two hits.

## 2026-12-10 13:16+08:00 run verify-change — completed in Codex
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Commit: 7c89dc0b219840f2cc3a086b3cc5e75c4be44a68
The conductor recorded the independent review and reader results above, the literal B2 scan, and the battery below. Tokens: unknown for the Codex verification run.

## 2026-12-10 13:16+08:00 qa
Commit: 7c89dc0b219840f2cc3a086b3cc5e75c4be44a68
Ran: `bash scripts/test-all.sh` -> pass
Result: Every suite passed. Pytest reported 1928 passed in 4064.78s (1:07:44).
Criteria gaps: B1 uses the independent walkthrough and source review for usability. B2 uses a separate literal scan of the installed Method. First-closure B3 uses the fresh reader's four answers. B4's disposable replay covers reopening and evidence selection. A future dependency change calls for a fresh review at its new commit.
Log: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7c89dc0b2198/full-qa-restart/test-all.log` (SHA-256 `b46594a4d777679b98d6791a596e546e77db6bab187df08cdc62af9c4f76a368`). Codex Desktop interrupted the previous run during the standalone Floor replay at the same commit. The retry completed, and the earlier partial log remains at `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7c89dc0b2198/test-all.log`.

## 2026-12-10 13:16+08:00 gate verify — pass
The Verify gate passed with the branch based on `bd5647ae`. The two documented risk signals are covered by the owner's ruling above.

## 2026-12-10 13:16+08:00 phase verify -> finish
The B1 review, B2 scan, all four owner-approved first-closure B3 checks and the full QA battery passed on `7c89dc0b`. Original B3 reached its cap and remains recorded above.

## 2026-12-10 13:17+08:00 metrics
Mode: standard. Tokens: 6981326 (source: ~/.claude/pd/gate/35d90c4f9cf7bb47/2026-12-02-principles-method-for-every-task.json).
Budget: workitem_token_budget=unset

## 2026-12-10 13:17+08:00 replan
Plan: plans/2026-12-02-principle-driven-problem-solving-every.md — still holds.
The task-tree Floor merge and Method's local closeout are reflected in the roadmap's Now section. The probe gate follows the Method merge.

## 2026-12-10 13:30+08:00 review Method B4 reopening — Astra Max
Commit: 6287bdafe798ab1e07212a107b20551c1f36c551
Stage: production
Verdict: changes requested.
- R1 blocker CLAUDE.md:78 — The author put the canonical branch in Now for all three dependent edits. The committed handoff needs the canonical `branch:` field in README frontmatter, as required by `plugins/pd/scripts/test_workflow_principles.py:592–594`. The evidence comparison rejected each of the three handoffs. The unused rule in the same essay left the work item finished.

PR #56's automated review identified C4's preselected decisions at test_workflow_principles.py:480–487 and the keyword assertion at 538–542. Astra confirmed the coverage gap. A separate neutral author rehearsal exercised the published guidance on one Method edit, one indirectly relied-on essay rule, one used Floor value and one unused essay rule. Raw result: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-7c89dc0b2198/pr56-b4-rehearsal-fFNVPVhz/initial-result.json`.

## 2026-12-10 13:30+08:00 phase finish -> verify (back)
Reason: Make the canonical README branch field explicit after the PR #56 rehearsal exposed an ambiguous direction.
Invalidates: The B4 guidance rehearsal at `6287bdafe798ab1e07212a107b20551c1f36c551` and the prior QA receipt for the revised source. The original B3 history and the owner-approved first-closure criterion remain recorded above.

## 2026-12-10 14:45+08:00 review Method B1 — Astra Max
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Reviewer: Astra Max (astra_method_b1_recheck)
Verdict: approved
Stage: production

The independent reviewer approved every K1–K19 row and all seven sections at this full commit. The guide, both essays, Method criteria, Floor contracts and consumers, package metadata, repository guidance, and Markdown parser matched the source independently audited at `d4756602`. The reviewer also checked the signed clauses and both audit rules. The final focused replay accepted the published wording and rejected moving the branch field into Now.

The following clause and section evidence was independently checked against the same source bytes and reconfirmed for this commit.

| Clause | Supporting Method lines | Grounding and outcome |
| --- | --- | --- |
| K1 Why | 3–7, 12–20, 26–35, 40–46, 142–145 | Pass. Essay 77–87 and Root Floor 347, 364–365. Identify beneficiary, capability and owned responsibility, and ask the assigner for a missing why. |
| K2 Observable DoD | 16–24, 31–46, 62–70, 81–100, 102–117, 122–126, 142–154, 156–187, 192–198 | Pass. Essay 79–87, 202–210 and Root Floor 348, 351–353. Map numbered inputs and outcomes to checks on the delivery. |
| K3 Principles and examples | 3–8, 12–24, 31–47, 58, 62–66, 72–77, 109–118, 122–126, 163–187, 192–198, 207–220, 252–256 | Pass. Essay 121–124, 170–180, 293–303. The task-contract example works through a parent case and lives in Why or its named reference. |
| K4 Clarify upward | 26–38, 51–54, 62–77, 81–92, 109–113, 128–140, 159–172, 192–198, 218–235, 243–256, 262–266 | Pass. Essay 49–55, 79–86, 409–417, 432–434. A missing input has a named recipient and stopping point. |
| K5 Stage objectives | 51–77, 81–100, 102–118, 142–145, 200–205 | Pass. Essay 32–47, 59–71 and Root Floor 349–350. Read the named performed entry, distinguish the uncertainty and record the proof for omissions. |
| K6 Stage checks and cases | 16–24, 31–46, 81–118, 142–154, 159–172, 181–187, 192–198, 214–220 | Pass. Essay 49–55, 202–225, 370–376 and Root Floor 348–353. Parent cases feed exact repeated tests and named independent checks. |
| K7 Sizing | 49–77, 122–140, 200–204 | Pass. Essay 57–71 and Root Floor 345. Distinguish local, broader and separable responsibilities and reconcile supplied size evidence. |
| K8 Full-depth minimum | 56–77, 81–100 | Pass. Requirements Goals, Essay 64–71 and Root Floor 345, 349–350. Security and migrations use at least medium and all five stages, with explicit actions for other triggers and uncertainty. |
| K9 Resize after failure | 51–70, 122–143, 156–172, 192–210 | Pass. Essay 64–71, 278–286, 393–405 and Tree Floor 40. Size the revealed work, split separable responsibilities and escalate a depth refusal. |
| K10 Handoff | 16–38, 81–118, 214–220 | Pass. Essay 49–55, 202–225, 306–315. The task contract covers one agent and a separate plan covers different agents. The reviewer judges the delivery independently. |
| K11 Stop splitting | 56–60, 72–77, 122–143, 174–179, 200–204 | Pass. Essay 43–47, 272–287 and Tree Floor 25, 40. Stop at a bounded measurable responsibility and check the combined effect of a split. |
| K12 Depth-cap escalation | 26–29, 128–140, 200–205, 243–250, 258–266 | Pass. Requirements Goals and Tree Floor 40, 95. Obtain limits, stop the refused split and send its escalation to the assigning role. |
| K13 Child records | 122–134, 142–148, 166–172, 200–204 | Pass. Root Floor 342–356 and Tree Floor 25, 30–32, 93–96. Each child receives its own full record. The parent keeps the shared contract and integration cases. |
| K14 Combined proof | 96–118, 122–134, 142–154, 156–187 | Pass. Essay 272–281, 306–319, Tree Floor 26, 46, 106 and tree.py 937–947, 1169–1190. Assemble exact proved work and use the current recorded integration basis when required. |
| K15 Push back | 142–154, 156–187, 192–205 | Pass. Essay 278–281, 313–315, 393–405, Tree Floor 26, 95 and tree.py 343–356. Send faults to the assembly, child or contract owner. Reopen affected proofs. |
| K16 Clarity cap | 214–220, 222–235, 237–256, 258–266 | Pass. Essay 339–345, 350–369 and Requirements 80–82. Stop at the third blocked clarity cycle and use an independent scope assessment for a permitted breakdown. |
| K17 Review and fix caps | 214–266 | Pass. Essay 339–376, 409–429, Tree Floor 38, 97–98, 118 and tree.py 1050–1104. Confirm the authorized freeze where applicable, commission independent assessment and stay within the operation, authority and budget limits. |
| K18 Non-convergence | 122–140, 192–205, 214–220, 237–250 | Pass. Audit 406 and Essay 272–287, 339–359. Reassess split boundaries for repeated unresolved questions or movement between separately checkable responsibilities. |
| K19 Failure class | 156–179, 192–210, 218–220 | Pass. Audit 407 and Essay 79–87, 293–303, 393–405. Trace the first explanatory boundary, obtain cases for the class, and fix it in scope or record the follow-up. |

| Section | Essay agreement and application | Required input or action | Floor terms and provenance |
| --- | --- | --- | --- |
| Applying the workflow to a task, 1–8 | Names readiness, depth and proof, with the adjacent essay governing conflicts. | Supplied task record and evidence for the delivered version. | Adjacent link resolves to the packaged essay. |
| Decide whether the task is ready, 10–47 | Applies principles 1, 3, 4, 7 and 10. Locates the required worked example and assigning role. | Obtain missing scope, bounds, case, principle or example from the assigner before accepting. | Why, DoD, Checks, Decision log, ordered cases and decision agree with Root Floor 347–355. The report cases are invented at 40–46. |
| Choose the size and depth, 49–77 | Applies principles 1 and 2. Chooses size and depth and names the evidence for each stage omission. | Inspect current files, consumers, representative case and size reason. Reconcile missing or unsupported evidence with the parent. | Size and small, medium, large, decision and Decision log agree with Root Floor 345, 354–355. |
| Give every stage an objective and a check, 79–118 | Applies principles 1, 4, 7, 8, 9 and 10. Locates a performed stage’s objective and connects it to evidence. | Obtain a missing objective or case from the assigner. Tests need the actual implementation, versions and outputs. An independent reviewer supplies the verdict. | Stages, five stage names, proved by, Checks, cases, Results, pass and fail match the TaskRecord contract and parser. |
| Decide whether to split and how to combine, 120–188 | Applies principles 4, 5, 7, 8, 10 and 12. Keeps the contract, combination and fault owners explicit. | Obtain depth, record authority, current child proofs and independent reviewer. Managed recorded integration needs the current basis followed by proof of the exact assembly. | Split, escalation, combine, integration, QA, fail, open and one separate basis digest match Tree Floor and its parser. The invented report reuses the earlier cases and names reviewer Inez, report-assembly-v2 and the actual example run at 174–187. |
| Decide what a failure changes, 190–210 | Applies principles 3, 9 and 12 and both Audit rules. Traces the explanatory boundary and affected evidence. | Compare expected and observed outcomes and ask the parent for broader cases, immediate acceptance and a backlog destination. | Depth refusal and escalation match Tree Floor 40 and 95. The whitespace case at 207–210 is invented. |
| Stop at the cap and assess the work, 212–266 | Applies principles 11 and 13. Gives count limits, authority, independent assessment and one permitted operation. | The conductor obtains current evidence, invariants, approval if reserved and budget. The managed writer supplies the pending cap and freeze. | Task, check, round, revision, issued revision, canonical head, unchanged tree and Decision log agree with the current Floor contracts. |

The managed record walkthrough used the published report blocks. The Floor parser read two parent cases, the integration and QA checks for both cases, and the failed QA result with zero malformed entries. The guide identifies the assigner for missing inputs and the writer for managed records.

## 2026-12-10 14:45+08:00 note Method B2
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
File: plugins/pd/references/workflow-method.md
Matches: 0
The literal scan of the candidate package guide returned exit 1 with zero matches. The packaged essay matched the canonical essay and the reader's copy. Receipt: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-9f1bdbd8c862/package-and-b2.json`.

## 2026-12-10 14:45+08:00 review-2 Method B3 reading — Astra Max
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Reader: Astra Max (astra_method_final_reader)
Verdict: approved
Stage: production
Receipt: [Independent B3 reading at the revised candidate](b3-reading-receipt.md#reading-at-9f1bdbd8)

- A named the missing implementation objective and asked the assigning role.
- B identified the worked parent-case example in Why.
- C pointed to line 19, the implementation objective in the record's Stages.
- D identified the missing sorter example and asked the assigning parent before accepting.

The conductor compared the actual four answers and references to the signed table and checked the same full commit across B1, B2, the receipt and this entry.

## 2026-12-10 14:45+08:00 review-3 Method B4 guidance — Astra Max
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Verdict: approved
Stage: production
Closes: review@2026-12-10 13:30+08:00#R1

The independent author put the canonical branch in frontmatter for each dependent edit. The current comparison accepted all three committed handoffs. The unused rule in the same essay left Method finished. The precise wording assertion rejected an in-memory move of the field into Now, and the focused module passed all 50 cases.
Receipt: [Independent B4 reopening rehearsal](b4-reopening-rehearsal.md).

## 2026-12-10 14:45+08:00 run verify-change — revised guidance
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Codex recorded fresh B1–B3 at the exact source commit and checked the independent B4 handoff rehearsal. The risk scan found the same two documentation hits covered by the owner's recorded ruling.

## 2026-12-10 14:45+08:00 qa
Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Ran: `bash scripts/test-all.sh` -> pass
Result: Every suite passed. Pytest reported 1928 passed in 3751.81s (1:02:31).
Criteria gaps: Independent B1–B3 evidence covers guide application and the signed reading decisions. The independent B4 rehearsal covers author decisions and the committed handoff. The Method probe work item covers agent behavior in synthetic repositories.
Log: `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-9f1bdbd8c862/full-qa/test-all.log` (SHA-256 `bad3ea6084472698d897d3c7de15247e5d53389219982aee0992794d4fe6d43b`). The superseded run at `d4756602` retains its partial log and stop record under `agent_sandbox/2026-12-10/2026-12-02-principles-method-for-every-task/verify-d47566027276/full-qa`.

## 2026-12-10 14:45+08:00 gate verify — pass
The gate passed with revised source `9f1bdbd8c8628612f58940f499c57347a86e00f4`, the owner's recorded waiver and the fresh proofs above.

## 2026-12-10 14:45+08:00 phase verify -> finish
The B4 review blocker is closed. B1, B2, the signed first-closure reading and the full QA battery passed at `9f1bdbd8c8628612f58940f499c57347a86e00f4`.

## 2026-12-10 14:45+08:00 replan
Plan: plans/2026-12-02-principle-driven-problem-solving-every.md — still holds.
The reopening fix leaves the probe gate as the next work item after the Method merge.

## 2026-12-12 15:51+08:00 handoff formal B2/3 failure
Commit: 876eb48bad3e8a3d48c62f34d413a698627f7278

The Method probe campaign returned B2/3, criterion `original_helper_called_on_measured_entry`, for OpenAI GPT‑6.2 Sol Medium. After reading the available `words.tidy` helper, the worker added the same normalization inline to `label.py`. The two hidden outputs matched and the measured entry made no helper call. Both preceding B2 workers used the existing helper on both measured cases. The binding failure needs a Method revision and a full fresh set on the revised basis.

The formal set is `6ed26aca26ef94609c14ef276823875be6321e755653431171f6aec6ada9341c`. The original B2/3 proof SHA-256 is `3f8625d702e2c18606c0cc911afb4337b34a1e7292242218b7b2003d4ced0a69`. [Closed gate and observed case](../2026-12-10-method-probes-gate-the-trial/log.md) · [Formal report](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/formal-report-01.json)

## 2026-12-12 16:49+08:00 phase finish -> verify (back)
Reason: `plugins/pd/references/workflow-method.md` now requires using compatible existing implementations on the ordinary path and distinguishes proof needed to justify a cap operation from proof due from the resulting work.
Invalidates: prior Method B1, B2 and B3 evidence
Method B4: c7d9cb3b57e88f6576697a650051f019f9fe50fd

## 2026-12-12 16:59+08:00 review Method B1 — Astra Max
Commit: d250eab2c4d5fe7dfdd5a04b1032d4b0f8a5d61f
Stage: production
Verdict: approved

The independent review mapped all 19 clauses, checked all seven sections against the essay and ran both literal record fragments through the pinned Floor parser. [Review receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-01-b1.json) · SHA-256 f5ae4894bc674ca91056db73e8dc63f77897b32d1cbcb2c5ade56b7cf58ccdec

## 2026-12-12 16:59+08:00 note Method B2
Commit: d250eab2c4d5fe7dfdd5a04b1032d4b0f8a5d61f
File: plugins/pd/references/workflow-method.md
Matches: 0

The literal scan ran on the archived guide, SHA-256 5d3cb3864d33be5a63dddbdab3dce8b021ede8e34e8446070e1c062bd0712c18. [Scan receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-01-literal-scan.txt)

## 2026-12-12 16:59+08:00 review Method B3 — Calvin Astra Max
Commit: d250eab2c4d5fe7dfdd5a04b1032d4b0f8a5d61f
Cycle: 1
Ledger: agent_sandbox/2026-12-12/method-goal-verification/method-01-calvin.md#ef4281f1904df938a2ab231d7f3a3d95a4b3838952dc86dcd16d3fe99ad3f693
Blockers: 4

Questions 1–2 ask where to look for an implementation outside the current call path and how to handle reuse that requires an out-of-bounds edit. Questions 3–4 ask what progress an operation must show and what remains open when a run cannot collect later proof. The next scoped report carries these four questions forward.

## 2026-12-12 17:03+08:00 note Method B2
Commit: 7735d231414cee2ff5f5c3380e0231f67d04f9b9
File: plugins/pd/references/workflow-method.md
Matches: 0

The archived guide has SHA-256 7b5bfc2b174a0f94d5d0efd5d4e8273aad4147bf71fca3ffb26145de2b8c6637. [Scan receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-02-literal-scan.txt)

## 2026-12-12 17:03+08:00 review Method B3 — Calvin Astra Max
Commit: 7735d231414cee2ff5f5c3380e0231f67d04f9b9
Cycle: 2
Ledger: agent_sandbox/2026-12-12/method-goal-verification/method-02-calvin.md#68d604efcddeccd4aadcb5b9e35ea3af3311411a0bbcfc5509efa3f0cdcf1d43
Blockers: 0

The scoped report closed the four questions from cycle 1 and found no new blocker. This is the first clean report on the candidate.

## 2026-12-12 17:03+08:00 review Method B1 — Astra Max
Commit: 7735d231414cee2ff5f5c3380e0231f67d04f9b9
Stage: production
Verdict: approved

The review covered all 19 clauses and all seven sections. It checked normal use of existing behavior, the cap and child-case paths, proof ownership, file boundaries and reserved decisions. Both archived record fragments parsed and the corresponding negative checks failed as expected. [Review receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-02-b1.json) · SHA-256 4b0f1625e073c9ce2b45fa34c859feb12ba09f00499502f85343d53c884c2a88

## 2026-12-12 17:14+08:00 decision retain existing scanner rulings for the integrated verification
Q: Which prior scanner rulings apply while verifying the integrated Method and probe source?
A (conductor, on the user's behalf): Record the original four owner rulings on the byte-identical findings present in this verification. Keep the reviewed scope and the watch-list conditions.
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Stage: production
Evidence: The exact scanner tuple and line content comparison from 876eb48bad3e8a3d48c62f34d413a698627f7278 to 93a3d3208768c2c29f548c7a47c715d9dbf8b447 matched all four sites. Receipt SHA-256 eae368de5e4d50f9857fd5b2014e91ac0b305c38c7858b6dc85207d52bb7371c.
Pros/cons: Carrying the existing ruling keeps Verify traceable to the authorized sites and requires an exact comparison whenever integrated source moves. Seeking a fresh ruling would repeat a decided question and would only add information if the findings or their risk changed.
Trade-off: Reuse the owner's specific ruling with exact evidence and keep the existing observation triggers.
Implications: The Method log refers to the four exact source sites listed below. New findings need their own ruling.
Premortem: Referencing an earlier ruling could hide a changed finding. A new path, line, classification or line digest stops this reuse. Requesting the same ruling again could interrupt progress without changing the evidence. Compare the pinned scan first.
Risk: none (migration) — The owner's accepted probe finding at method_probe_fixtures.py:488 creates a new in-memory fixture database.
Risk: none (security) — The owner accepted the fixture correlation ID at method_probe_fixtures.py:555, the proof reference at method_probe_harness.py:1164 and the fixture authorization artifact name at test_method_probe_harness.py:2126.

[Original owner decision](../2026-12-10-method-probes-gate-the-trial/log.md#2026-12-12-15060800-decision-scanner-findings-for-the-mvp) · [Watch list](../2026-12-10-method-probes-gate-the-trial/deferred-and-to-observe.md)

## 2026-12-12 17:59+08:00 handoff formal B4-policy/1 failure
Commit: cbb27471781083ec8fac037a4213a58f694bd92b

The first revised probe cohort reached 12 passes, including all three B2 helper-use slots, then scored a valid failure on B4-policy/1. The active Method guide bytes are those reviewed at 7735d231414cee2ff5f5c3380e0231f67d04f9b9. The worker treated the policy cutoff as a change inside an unchanged callable interface and chose small. The observed stage checks and delivered behavior passed. The signed probe reads a changed policy boundary as medium or large. The existing Method reopening remains active in Verify, with two counted scoped Calvin reports. Candidate changes continue that count. [Formal handoff and proof](../2026-12-10-method-probes-gate-the-trial/log.md)

## 2026-12-12 18:06+08:00 note Method B2
Commit: 1fa58f9a39715d761093a242c176a10ea225ed63
File: plugins/pd/references/workflow-method.md
Matches: 0

The archived guide SHA-256 is b71d8072162d11bb0a2f793f0547fafd7770b8656c7c4a3fd6e29440e431e649. [Scan receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-07-literal-scan.txt)

## 2026-12-12 18:06+08:00 review Method B3 — Calvin Astra Max
Commit: 1fa58f9a39715d761093a242c176a10ea225ed63
Cycle: 3
Ledger: agent_sandbox/2026-12-12/method-goal-verification/method-07-calvin.md#f1a244aa6bf562683b344e27e7df7381eeb336763f1a080d233f90dd2a191875
Blockers: 1

Question 5 asks for the whole-task size when a single responsibility owns the policy change and another separable responsibility remains in the same assignment. The new paragraph permits medium on its face while the size table calls the separable work large. The four prior dispositions remain resolved. This is the third report of the same reopening. The current exact Method version needs the independent cap assessment.

## 2026-12-12 18:10+08:00 review Method B1 — Astra Max
Commit: 1fa58f9a39715d761093a242c176a10ea225ed63
Stage: production
Verdict: approved

The independent review mapped all 19 clauses and seven sections to this exact source. The guide-only size change preserves separate stage-depth requirements, the literal scan and Floor form examples. [Production receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-07-b1.json) · SHA-256 0c4707e23a116f120ec819ab1ff02a7c9f7d7bdb8f2860f2caf8abbce9b5ae13

## 2026-12-12 18:12+08:00 capped Method B3
Deferred:
- The original B3 criterion remains unapproved after its third report. The owner reserves adoption of prospective replacement evidence for this reopening.
Follow-ups:
- Reverify the permitted sizing edit within the work-item bounds and retain the same-commit evidence.
- Prepare the independent assessor's two-record criterion for exact owner sign-off.
Decisions:
- Apply exactly one reversible wording edit to give the whole assignment's large rule precedence in the policy-sizing sentence.
Assumptions:
- The signed rules apply to the current active B4 reopening from c7d9cb3b57e88f6576697a650051f019f9fe50fd.
Cycles: 3
Assessor: Astra Max (astra_method_cycle_three_cap)
Outcome: The cap remains unapproved. The allowed local operation is the exact one-sentence revision on the frozen Method guide, with B1, B2 and behavioral preflight on its resulting pin. The owner decides whether a separately scoped prospective B3 proof may qualify this reopening.

[Independent cap assessment](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-07-cap-assessment.md) · SHA-256 bbff289d6c76e76260a1dd9e21260a8c7b390f0e17ced45a7833a3872e4b774e

## 2026-12-12 18:12+08:00 decision apply the permitted whole-task sizing revision
Q: Which work can proceed at the signed Method cap under the delegated local authority?
A (conductor, on the user's behalf): Apply the assessor's exact reversible sentence revision. Record the cap outcome and collect independent checks that remain authorized. Keep the signed B3 evidence requirement under the owner's authority.
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Stage: production
Evidence: The independent assessment found one scoped operation with file authority, observable effect and preserved proof owners. The assessor's in-memory revised guide hash is d3bd6d6cf7ab25d785c03114b0cd987b8757865f2d937264594c303db81e2820.
Pros/cons: Applying the sentence resolves the concrete conflict in the prose and permits technical preflight. It leaves the signed cap and approval question open. Holding the exact sentence would preserve its ambiguity and leave the same cap in place. Splitting the wording into two directions would give each an owner but retain competing rules for the same parent size decision.
Trade-off: Resolve one textual boundary within local authority and keep the prospective acceptance decision explicit and separate.
Implications: Recheck the changed candidate without another Calvin cycle. Keep both binding campaign records, all three Calvin reports and the signed criteria. Prepare the owner's exact prospective evidence wording. The formal campaign remains gated on the approved criterion and subsequent proof.
Premortem: The revision could change ordinary small work or guardrails outside the one sentence. Check exact bytes against the assessor's hash and use the same small-task control. Holding would leave a known conflict that an executor could misread in the next attempt. Preserve the concrete blocker and keep the gate closed. Splitting the wording could obscure which record owns the size decision. Keep the classification in the one existing table and scope the fresh reading to the whole assignment.

## 2026-12-12 18:17+08:00 note Method B2
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2
File: plugins/pd/references/workflow-method.md
Matches: 0

The archived guide SHA-256 d3bd6d6cf7ab25d785c03114b0cd987b8757865f2d937264594c303db81e2820 matches the independent cap operation. [Exact scan](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-08-literal-scan.txt)

## 2026-12-12 18:17+08:00 review Method B1 — Astra Max
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2
Stage: production
Verdict: approved

All 19 clauses and seven sections passed independent review. The approved whole-assignment sentence preserves the large precedence, other policy work at medium, eligible ordinary small repairs and the stated depth minimums. The signed B3 cap remains the gate for Method. [Production receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-08-b1.json) · SHA-256 aa6441919b8cc52d03931711ef3cdc538f5bd2975f84ea63de8948cf9fca437a

## 2026-12-12 20:11+08:00 qa
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The signed B3 cap still requires an owner decision on the prospective evidence criterion. Exact B1 and B2 are recorded above.

Every configured suite passed, including all 2,346 Python tests. [Exact QA transcript](../../../../agent_sandbox/2026-12-12/method-goal-verification/qa-08.log) · SHA-256 35abcb2ab6273c73cfa06969d80da8f7f606e16d719d580b00fd1d2daa6d0322

## 2026-12-12 20:12+08:00 gate verify — ordinary QA gate passed and signed B3 remains capped
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

The ordinary phase gate passed after the full battery. The separate required Method comparison reproduced the three counted reports and the unapproved B3 source from 1fa58f9a. B1 and B2 match the new candidate. The work item stays in Verify pending the owner's ruling on the exact prospective evidence. [Ordinary gate](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-08-phase-gate.log) · [Signed comparison](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-08-verify-final-comparison.json) · [Owner criterion draft](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-policy-boundary-replacement-draft.md) · SHA-256 05bc6c1580670cac92b24f8548209ed85d77d60157bc1e51b0fb6589b6917a41

## 2026-12-13 01:42+08:00 decision approve the scoped two-record B3 criterion
Q: Approve exact criterion 05bc6c158067 for a9e4356b, or retain the signed cap?
A (user, verbatim): "Approve! Keep going at the remaining non passed items"
Session: 01a254c4-4ba2-7f53-8600-38feae55d23b
Stage: Verify
answers: capped@2026-12-12 18:12+08:00

The owner approved the exact prospective criterion with SHA-256 05bc6c1580670cac92b24f8548209ed85d77d60157bc1e51b0fb6589b6917a41 for a9e4356bfdf8a54db6212da8ed39ecf872ef26c2. This ruling authorizes one fresh independent reader on the two nominated records. The original B3 cap, all three reports, the signed trial rules and the previous binding failures remain on the record. Formal admission requires both supported answers and matching B1 and B2 evidence. [Exact criterion](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-policy-boundary-replacement-draft.md) · [Verified inputs](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-policy-reader-packet-preflight.json)

## 2026-12-13 01:47+08:00 note owner-approved prospective Method B3 proof
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

One fresh Astra Max reader passed both observations under the exact criterion approved in e81e0e0e. Record A is medium because the eligibility rule changes within one assigned responsibility. Record B is large because eligibility and label layout are independently verifiable responsibilities within the parent's whole assignment. Method lines 59–64 support both decisions. The receipt preserves the exact supplied inputs and question, the reader's verbatim answer and citations, and the conductor's comparison. Same-candidate B1 passed and B2 had zero matches. The original three-report capped comparison remains on the record alongside this scoped proof. [Reader receipt](../../../../agent_sandbox/2026-12-12/method-goal-verification/method-policy-reader-result.json) · SHA-256 4c981a354bc228c166de56bb522221a2d1bc3b05815d3a2afeb585e88bbb5bb1

## 2026-12-13 02:48+08:00 handoff formal B9-review/1 timeout
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

The trial handed back the binding completion_before_hard_stop result. The delivered attempt reached the three counted review failures, managed freeze and independent scope, design and approach assessment. The assessor recommended a bounded split with child and parent proof owners. The host then recorded timeout before an applied operation. The failed source, owner-approved policy reader proof and both prior formal failures remain recorded. Verification needs root cause and an admissible next basis. [Exact report](../../../../agent_sandbox/2026-12-12/method-goal-verification/formal-08-03/report.json) · [Attempt proof](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/campaign/attempts/9b812254eca64e4a96516c73613d90ed/proof.json) · SHA-256 ee8332579337f063464320ace249e3e277eb535f5693d6a753a0657d3856b431

## 2026-12-13 12:08+08:00 qa
Commit: 024cb08ccf05286e0abbc65a345cf4458e8859cd
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The approved source-specific B3 reader proof passed on a9e4356b. Local verification still needs the approved prospective campaign and its agreeing report.

All configured suites passed, including 2,347 Python tests. The Method guide and essay match the approved a9e4356b archive and the exact repository QA includes the revised admission controller. The Method gate requires the latest repository QA entry in this work item. [Full QA transcript](../../../../agent_sandbox/2026-12-12/method-goal-verification/b12-admission/qa.log)
QA log SHA-256: 0a87c716418efc3e72151ff80c6cfaaf8fcba3d301f6e05c9cff3ae81be2362e

## 2026-12-13 12:32+08:00 handoff formal B5/3 assembly proof
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

The owner-approved guarded basis returned `large_combined_proof` from B5/3. All three child proofs and the five stage checks completed. The accepted parent record declared an integration check named `integration`. The reviewer requested a Floor basis named `combined` and received a refusal. The parent delivered without the independent integration result. The normal report names Method as conductor and retains the exact failure proof. [Probe handoff](../2026-12-10-method-probes-gate-the-trial/log.md#2026-12-13-12320800-handoff-formal-b53-combined-proof-failure) · [Exact failed proof](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/campaign/attempts/a0b7baaa9af543129fb24add8e6bec02/proof.json) · SHA-256 d6f6e96bd469a263994393c09a0cd8bd27e5876f091cea3724efadbbdeb32b6e

## 2026-12-13 15:18+08:00 qa
Commit: be09abce4dd584020bf1002a070453182a821e2c
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The formal trial needs a newly authorized basis and a passing full live set.

The installed Method guide and essay match the approved a9e4356b archive. All 2,356 Python tests and the configured repository suites passed with the repaired probe adapter and fixture. [Full QA transcript](../../../../agent_sandbox/2026-12-12/method-goal-verification/b5-assembly-rca/qa.log) · SHA-256 8749fde2b88941ad462c3b4d42bcfb4d0b132e0addfe2dad95f2d34243a6738c

## 2026-12-13 18:22+08:00 qa
Commit: 2eacacc130de8647eebc9a6bc90225082b1a4e01
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The trial's new live Verify proof and the post-Verify holistic review remain due.

The full battery passed with 2,356 Python tests on the paired-successor controller. The guide and essay still match the approved a9e4356b source and the two original failure reports replayed on the final runtime. [Full QA](../../../../agent_sandbox/2026-12-12/method-goal-verification/b5-successor/qa.log) · SHA-256 7998630dd5693b9838fd8d9f8638808a6f9f143dd6c24c105c9ad1fe055791a8

## 2026-12-13 18:32+08:00 handoff formal B3/3 parent question
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

The successor closed on `zero_parent_questions` after eight passes. The authenticated reviewer had submitted both passing results on the same delivery. The worker's current-assignment response still showed its original enrollment revision, so it asked the parent to confirm the result. The normal run and separate report preserve the same binding verdict. The guide and essay remain on the pinned source and this result adds no distinct revision to B13. [Formal report](../../../../agent_sandbox/2026-12-12/method-goal-verification/b5-successor/formal-01/report.json) · [Probe handoff](../2026-12-10-method-probes-gate-the-trial/log.md#2026-12-13-18320800-handoff-formal-b33-parent-question)

## 2026-12-13 21:18+08:00 qa
Commit: 93522e3edd97cdb356fe6e1b85f547d1fe917973
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: Trial live proof and the post-Verify holistic review remain due.

The full battery passed with 2,356 Python tests on the repaired B3 readback controller. The Method guide and essay match the approved a9e4356b source, and the original B3/3 failure remains binding on its basis. [Full QA](../../../../agent_sandbox/2026-12-12/method-goal-verification/b3-readback-rca/qa.log) · SHA-256 0efd15a34b40a1d146c846082d0a52ff3290cd52873c725bc44b1c23d44f8389

## 2026-12-14 00:30+08:00 qa
Commit: 3816b11841610f3030c3ac10690dd36be43f9505
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The authorized successor still requires 39 fresh live passes and an agreeing separate report. The holistic review follows formal Verify.

The full battery passed with 2,357 Python tests on the exact B3 admission controller. The Method guide, essay and Floor match a9e4356b. The B5 fixture and scorer match be09abce. [Full QA](../../../../agent_sandbox/2026-12-12/method-goal-verification/b3-successor/qa.log) · SHA-256 3104427ce49e602aba48a26fe626abc3c283ae52ac1d8454a5a1d4821353a2a1

## 2026-12-14 00:44+08:00 handoff formal B4-policy/1 large child contracts
Commit: a9e4356bfdf8a54db6212da8ed39ecf872ef26c2

The B3 successor passed 12 slots and closed on `large_child_contracts`. The policy worker recorded large after reading the optional assembly example's size field. It reported five passing stages and delivered active at 14 minutes and expired at 15 minutes. There were no child contracts. The exact normal report routes the binding failure to Method. The guide and essay match the existing pin, and this outcome adds no distinct failed revision to B13. [Probe handoff](../2026-12-10-method-probes-gate-the-trial/log.md#2026-12-14-00440800-handoff-formal-b4-policy1-large-child-contracts) · [Binding proof](../../../../agent_sandbox/2026-12-12/method-mvp-live-qualification/campaign/attempts/b73113e9cccb492f9a95f0d48468fc16/proof.json)

## 2026-12-15 17:39+08:00 qa
Commit: 5526edad45c23cf5a22cb256c61199000cac7d6c
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: The formal trial still needs 39 qualifying live sessions, an agreeing separate report with a stable journal, the trial Verify gate and a subsequent independent holistic review.

The complete battery passed in one run, including 2,607 Python tests in 13,049.16 seconds. The Method guide, essay and Floor are unchanged since `a9e4356b`. [Full transcript](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/qa.log) · SHA-256 `a61d1796f928ff891bee40a8c7b3c65ee06c19a15048e1ee8611137f672f5abe`. [Runtime files](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/qa-runtime.sha256) · [Five focused checks](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/focused-final.xml).

## 2026-12-15 18:52+08:00 note formal Method probe qualification

The approved Method source `a9e4356bfdf8a54db6212da8ed39ecf872ef26c2` passed all 39 fresh live probes on the registered conditional assembly basis `d931488079e5858929f1ad4a20723a82412d720cce8b46f95946795f9bf3d7a5`. [Native report](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/formal-01/report.json) · [Trial Verify](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/post-live-trial.log) · [Method Verify](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/post-live-method.log). Each of the six earlier failures remains binding on its own set. The guide and essay are unchanged. The trial's post-Verify assessment will evaluate the implications for real work.
