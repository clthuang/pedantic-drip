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
