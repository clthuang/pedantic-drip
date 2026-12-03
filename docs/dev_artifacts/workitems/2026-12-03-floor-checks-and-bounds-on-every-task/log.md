<!-- Append-only history of 2026-12-03-floor-checks-and-bounds-on-every-task. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-03 10:15+08:00 decision
Q: the roadmap's 1a-i bullet says these checks "replace today's phase-exit checks ...; they don't run beside them", while its "Left to each item's Criteria" leaves classifying today's gates to the retirement item, and the owner's re-cut ruling (decision@2026-12-02 12:36+08:00) removes nothing before the trial (calvin cycle 1, rows 29, 31 and 32). Which holds?
A (conductor): the owner's ruling. These checks run beside today's phase-exit checks, and the retirement item classifies today's gates and removes the ones these replace. The "replace" wording was a conductor revision (commit 9944ec8b), not an owner ruling. The roadmap's bullet is reworded to match, as is its capped-loop line: "no fourth round runs before an assessment" (row 44), because the assessment replaces the fourth round and a redesigned task must be checkable again.

## 2026-12-03 10:15+08:00 review C1 — calvin-runner (fallback: no)
Verdict: changes requested (27 blocker, 25 minor). Commit: adacccd5 (calvin read a snapshot, agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/shape-adacccd5.md). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-cycle-1.md. Every row was the conductor's.
- C1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B1's passing record has a budget of its own or a configured default.
- C2 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B1: empty or only whitespace.
- C3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B2: a DoD line with no `->` is refused.
- C4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B3: any file that isn't a task record; Design fixes where records live.
- C5 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Design: what an edit is.
- C6 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Start names the first edit; B3 refuses every edit while the record fails.
- C7 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: a refusal names the task, the check and the missing or failing part.
- C8 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B4: results that predate a reopen don't count.
- C9 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B4: failing results don't count.
- C10 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B4: every runnable check, run by the done check itself, plus at least one passing independent result.
- C11 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B4: results older than the last observed edit don't count (today's stale-QA rule).
- C12 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B5: refused when every passing result was written by one of the task's executors.
- C13 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: a task's executors are observed, not taken from the result.
- C14 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: edge case: an empty executor field changes nothing; the observed executors decide.
- C15 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B6: an escalation is the entry a bound writes itself; a combine is required for any task with children.
- C16 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B6: a `split` entry naming that child.
- C17 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B7 and Terms: a check result of kind `combined`.
- C18 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: the executors exclude merging a child's work, so a parent that only combined is independent.
- C19 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B7: every child `done`, plus a passing `combined` result; a reopened child makes the parent not done.
- C20 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Design: the observed order of events.
- C21 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: each check has a kind.
- C22 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B8: each result written independently.
- C23 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: a merge is a root task's; B9 runs B8 on root tasks only.
- C24 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: into the base branch.
- C25 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: the stages chosen are a field of every record; B9's "no stage field" means the old phase, mode and stage frontmatter.
- C26 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B9 compares B1-B7 results; B7 on a childless task needs no children, so the same result holds.
- C27 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B10 compares against B9's root-task run.
- C28 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B10: the checks' own configuration.
- C29 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: decision@2026-12-03 10:15+08:00: run beside, and the retirement item classifies; B11 drops "exactly one refusal".
- C30 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B11: the pd release that ships this item.
- C31 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B11 no longer counts refusals.
- C32 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B11: a work item started before the release gets the floor checks from its next edit.
- C33 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B12: any tool call in the task, except reading its record.
- C34 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B13: an executor's change to its own budget is refused; a parent or the owner may change it.
- C35 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B12: each task's use is its own.
- C36 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: token use is observed by the checks, not a record field.
- C37 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B12: one escalation entry, at the first refusal.
- C38 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: a budget, if the task has one of its own; B13 covers the rest.
- C39 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: a child with no budget of its own uses the configured default (B1, B13).
- C40 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B14: a root task is at depth 1.
- C41 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B14: with no cap configured, creating a child is refused.
- C42 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Design: whose cap; the configuration holds one cap.
- C43 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Terms: fail closed covers the bounds and the loop stop.
- C44 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: decision@2026-12-03 10:15+08:00: the roadmap now says "no fourth round runs before an assessment".
- C45 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B15: rounds of the same check, meaning runs of its command or its results.
- C46 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B15 is a stop, not an escalation; the assessment is the method's (1a-ii).
- C47 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B16: the log check runs on every write to a decision log and inside the done check.
- C48 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B16: entries of any kind; an entry with no kind or an unknown one is refused.
- C49 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: B16's refused cases don't depend on the format's details.
- C50 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: edge case: an agent the checks never observed.
- C51 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: Goals, Terms and must-nots: the checks decide on facts they observe or run themselves, never on fields the run writes about itself.
- C52 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md — conductor: today the floor sits on a work item's phase exits, so a child task or a small change skips it; B9's child two levels down shows the fix.
