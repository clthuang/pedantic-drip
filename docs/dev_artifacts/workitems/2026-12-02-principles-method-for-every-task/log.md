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
