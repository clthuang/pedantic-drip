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
