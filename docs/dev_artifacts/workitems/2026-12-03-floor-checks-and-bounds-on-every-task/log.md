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

## 2026-12-03 10:28+08:00 review C2 — calvin-runner (fallback: no)
Verdict: changes requested (14 blocker, 17 minor); 46 of cycle 1's 52 rows resolved in the text, 6 minor ones in the log only. Commit: 0de23347 (calvin read a snapshot, agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/shape-0de23347.md). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-cycle-2.md. Every row was the conductor's.
Closes: review@2026-12-03 10:15+08:00#C1, review@2026-12-03 10:15+08:00#C3, review@2026-12-03 10:15+08:00#C4, review@2026-12-03 10:15+08:00#C8, review@2026-12-03 10:15+08:00#C9, review@2026-12-03 10:15+08:00#C10, review@2026-12-03 10:15+08:00#C11, review@2026-12-03 10:15+08:00#C12, review@2026-12-03 10:15+08:00#C15, review@2026-12-03 10:15+08:00#C16, review@2026-12-03 10:15+08:00#C17, review@2026-12-03 10:15+08:00#C18, review@2026-12-03 10:15+08:00#C19, review@2026-12-03 10:15+08:00#C21, review@2026-12-03 10:15+08:00#C22, review@2026-12-03 10:15+08:00#C23, review@2026-12-03 10:15+08:00#C29, review@2026-12-03 10:15+08:00#C32, review@2026-12-03 10:15+08:00#C33, review@2026-12-03 10:15+08:00#C34, review@2026-12-03 10:15+08:00#C35, review@2026-12-03 10:15+08:00#C41, review@2026-12-03 10:15+08:00#C43, review@2026-12-03 10:15+08:00#C44, review@2026-12-03 10:15+08:00#C47, review@2026-12-03 10:15+08:00#C48, review@2026-12-03 10:15+08:00#C51
The class: cycle 1's "observed facts" fix pulled in how the checks observe a run, and 9 of the 14 blockers (53-61) asked about it. The criteria now state the outcome (B17's forged records are still refused) and leave how agents are told apart to Design.
- C53 blocker shape.md — conductor: "the run" is gone: Goals and must-nots say a task's executors, and B17 shows what they can't forge.
- C54 blocker shape.md — conductor: B17 covers each of them: B7's child status must be an observed status change, B14's parent must be the active task, B15's assessment must be written by a non-executor; B6's entries only make a check stricter.
- C55 blocker shape.md — conductor: Terms: executors are agents observed making a B3-gated edit while the task was active; no file set is needed.
- C56 blocker shape.md — conductor: Terms: writing into a task record doesn't make an agent an executor.
- C57 blocker shape.md — conductor: Terms: fixtures name their agents; Design fixes how the live checks tell agents apart.
- C58 blocker shape.md — conductor: Terms: each refusal the checks gave is an observed fact; B6 checks an entry for each observed refusal by a bound.
- C59 blocker shape.md — conductor: B17: forged-record fixtures, each still refused.
- C60 blocker shape.md — conductor: B13: any other change is refused.
- C61 blocker shape.md — conductor: B13: an agent that isn't one of the task's executors, while an ancestor is the active task; an agent among the child's executors is refused.
- C62 blocker shape.md — conductor: Terms: root task re-added; a work item started before the release is one.
- C63 blocker shape.md — conductor: Terms: an active project is one whose configuration turns the floor checks on; in it, B3 refuses an edit outside any task, and a work item's first edit with no record. Elsewhere nothing runs. Raised to the owner at the sign-off.
- C64 blocker shape.md — conductor: B9-B11 now run B12-B17 too.
- C65 blocker shape.md — conductor: Terms: fail closed covers the log check.
- C66 blocker shape.md — conductor: B7: the same check sets the parent to `reopened`; a fixture reads it.
- C67 warning shape.md — conductor: B16: the log check isn't one of the three.
- C68 warning shape.md — conductor: edge case removed.
- C69 warning shape.md — conductor: edge case and B4: a result whose writer wasn't observed doesn't count.
- C70 warning shape.md — conductor: the roadmap's task-record bullet now points at these Terms instead of listing fields.
- C71 warning shape.md — conductor: the check kind is renamed `integration`.
- C72 warning shape.md — conductor: B5: the refusal names independence.
- C73 warning shape.md — conductor: Terms: each status change the checks allowed is observed.
- C74 warning shape.md — conductor: Terms: a round is a run by the done check, or one result for a check without a command.
- C75 warning shape.md — conductor: B12: one entry each time the task reaches its budget.
- C76 warning shape.md — conductor: B2: names `DoD`.
- C77 warning shape.md — conductor: B11: today's hook and phase-gate tests pass unchanged.
- C78 warning shape.md — conductor: B12: a task's use includes its descendants', so a budget bounds its tree; this reverses C35's answer.
- C79 warning shape.md — conductor: Terms: fixtures name the owner; Design fixes how.
- C80 warning shape.md — conductor: B4: a check whose command or cases an executor last changed doesn't count (decision-2@2026-12-03 10:25+08:00 in 1a-ii's log).
- C81 warning shape.md — conductor: Terms: Design fixes where a root task's work lives.
- C82 warning shape.md — conductor: B14: the would-be parent's log.
- C83 warning shape.md — conductor: the owner's re-cut ruling removes nothing before the trial; both refuse on their own, and B11 checks that today's tests still pass.

## 2026-12-03 10:35+08:00 review C3 — calvin-runner (fallback: no)
Verdict: changes requested (14 blocker, 12 minor); 29 of cycle 2's 31 rows resolved in the text, 2 in the log only (54, 83). Commit: 2c62ecba (calvin read snapshots of shape.md, log.md and the roadmap). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-cycle-3.md. Not answered: the cap applies.
Closes: review@2026-12-03 10:28+08:00#C53, review@2026-12-03 10:28+08:00#C55, review@2026-12-03 10:28+08:00#C56, review@2026-12-03 10:28+08:00#C57, review@2026-12-03 10:28+08:00#C58, review@2026-12-03 10:28+08:00#C59, review@2026-12-03 10:28+08:00#C60, review@2026-12-03 10:28+08:00#C61, review@2026-12-03 10:28+08:00#C62, review@2026-12-03 10:28+08:00#C63, review@2026-12-03 10:28+08:00#C64, review@2026-12-03 10:28+08:00#C65, review@2026-12-03 10:28+08:00#C66
- C54 blocker shape.md — open: reopened as row 84 (an executor's own `split` or `combine` entry).

## 2026-12-03 10:35+08:00 capped
Deferred:
- calvin cycle 3's 14 blockers and 12 minors, in three groups: record content an executor can still forge or delete (84, 85, 86, 97); the task tree, meaning a parent's executors, edits counted up the tree, a tree budget, and reopening up the tree (87, 88, 92, 93, 95); and the bounds, the loop stop and the configuration (89, 90, 91, 94, 96).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 10:35+08:00 note
**Assessment at calvin's cap,** per the capped-loop rule (decision@2026-12-03 00:55+08:00 in 1a-ii's log). It reviews the scope and the approach before any breakdown.
- **Trend.** The blockers went 27, 14, 14: the text isn't converging. Each cycle resolved most rows, and the fixes raised as many new ones.
- **Class 1: a threat model nobody asked for.** Cycle 1's row 51 asked who writes the fields the checks trust. The conductor answered by widening scope: no check may pass on record content a task's executors wrote. The roadmap asks for an independent check, and the essay asks that the run can't end itself by saying the tests passed (lines 398-400). Neither asks the checks to resist the task's own agents forging records. Since then each fix has listed forgeries, and the next cycle has found more: a forged `split` entry, a rewritten why, a deleted failing check, a deleted child, an edited configuration (84, 85, 86, 97). Listing them never ends, so the threat model is the owner's call.
- **Class 2: the task tree is its own topic.** Five blockers (87, 88, 92, 93, 95) ask how parents and children interact: a parent's executors, which edits count against which ancestor, a tree budget (cycle 2 reversed cycle 1's answer), and whether a reopen propagates up the tree. One task's floor holds without any of it.
- **Class 3: the bounds.** Five blockers (89, 90, 91, 94, 96) are about the bounds, the loop stop and the configuration, and each needs a decision about the task tree or the threat model first.
- **The pattern across this roadmap's three Criteria caps today.** 1a-ii's first cap carried the probe harness's mechanics, its second carried the review tables' mechanics, and this one carries an adversarial threat model. Each time, an answer that added a mechanism to the criteria raised the next cycle's rows. Answers that narrowed scope, or moved a mechanism to Design, closed rows.
- **Outcome to put to the owner:**
  - **The breakdown:** one task's floor (the record, the start, done and merge checks, the decision log's minimum, the task's budget and the loop stop), then the task tree (child records, split and combine, the integration check, reopening, the depth cap, a tree's budget) as its own item;
  - **The threat model:** agents honest but fallible, with the done check running each check's command itself and independence judged by who wrote a result; forgery resistance out of 1a.

## 2026-12-03 10:37+08:00 decision
answers: capped@2026-12-03 10:35+08:00
Q: 1a-i capped at calvin's 3 cycles (blockers 27, 14, 14). Five blockers are the task tree, and five are bounds that depend on it (note@2026-12-03 10:35+08:00). Under the capped-loop rule, how should 1a-i break down?
A (user, verbatim): "One task, then the tree (Recommended)"
Closes: review@2026-12-03 10:35+08:00#C84, review@2026-12-03 10:35+08:00#C85, review@2026-12-03 10:35+08:00#C86, review@2026-12-03 10:35+08:00#C87, review@2026-12-03 10:35+08:00#C88, review@2026-12-03 10:35+08:00#C89, review@2026-12-03 10:35+08:00#C90, review@2026-12-03 10:35+08:00#C91, review@2026-12-03 10:35+08:00#C92, review@2026-12-03 10:35+08:00#C93, review@2026-12-03 10:35+08:00#C94, review@2026-12-03 10:35+08:00#C95, review@2026-12-03 10:35+08:00#C96, review@2026-12-03 10:35+08:00#C97, review@2026-12-03 10:28+08:00#C54, review@2026-12-03 10:35+08:00#C54
This is the breakdown:
- **This item keeps one task's floor:** the record, the start, done and merge checks, the decision log's minimum, the task's own budget and the loop stop.
- **A new item, `floor-checks-across-the-task-tree`, runs after this one.** It takes the task tree: child records and their parent, `split` and `combine` entries, the parent's `integration` check, reopening up the tree, the depth cap, and a tree's budget. Rows 87, 88, 92, 95, 105 and 109 move to it, with C54.
- **The other rows:** 84, 85, 86 and 97 are out under decision-2. 89, 90, 91, 93, 94 and 96 are answered in the revised criteria.
- **The calvin count starts afresh** at the next cycle on the revised criteria.

## 2026-12-03 10:37+08:00 decision-2
Q: how much should the floor checks trust a task's agents? Cycle 1's answer to row 51 widened the goal so that no check may pass on record content a task's executors wrote, and each cycle since has found another forgery (84, 85, 86, 97).
A (user, verbatim): "Honest but fallible (Recommended)"
The checks catch omissions, and they run each check's command themselves at done. Independence is judged by who wrote a result. Forging records is out of 1a, and a later item hardens it if the trial or a review shows the need. B17 and the forged-record must-not are removed.

## 2026-12-03 10:47+08:00 review C1 narrowed — calvin-runner (fallback: no)
Verdict: changes requested (10 blocker, 33 minor). Commit: c54719d7 (calvin read snapshots of shape.md, log.md and the roadmap). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-narrowed-cycle-1.md. Every row was the conductor's. Each answer narrows or states; none adds a mechanism. The old B6 is removed, and B7-B14 renumber to B6-B13.
- N1 warning shape.md — conductor: Terms: the last observed edit is to a file that isn't a task record; Design may narrow it to configured paths, as today's rule does.
- N2 warning shape.md — conductor: the citation is note@2026-12-03 10:35+08:00 (corrected).
- N3 warning shape.md — conductor: Terms: Design fixes who writes the configuration; every task in an active project is held to the floor.
- N4 warning shape.md — conductor: the roadmap asks for a task record; Design may make a work item's own files that record.
- N5 warning shape.md — conductor: only `done` is refused (B4); a status may go to `reopened` freely.
- N6 warning shape.md — conductor: Terms: a stage's check is one of the record's checks.
- N7 warning shape.md — conductor: Terms: until 1a-tree, every task is a root task.
- N8 warning shape.md — conductor: meant: a reviewer keeps its notes in a task record or outside the project.
- N9 blocker shape.md — conductor: Terms: the owner is independent.
- N10 warning shape.md — conductor: Start is removed; B3 checks every edit.
- N11 warning shape.md — conductor: the owner repairs an unreadable configuration outside a session; fail closed holds.
- N12 warning shape.md — conductor: edge case: the bound refuses every call except reading or writing a task record.
- N13 warning shape.md — conductor: meant: such a record passes the start check, and B4 then refuses its done until a listed check passes.
- N14 blocker shape.md — conductor: B2: nothing but whitespace counts as nothing.
- N15 blocker shape.md — conductor: B2: nothing but whitespace before the `->` is refused too.
- N16 warning shape.md — conductor: Design.
- N17 warning shape.md — conductor: edge case: an edit after `done`.
- N18 warning shape.md — conductor: B4 has two conditions; the ignored results are a note; B5's case names independence.
- N19 blocker shape.md — conductor: Terms: the last observed edit is to a file that isn't a task record.
- N20 warning shape.md — conductor: Terms: fail closed covers a part that doesn't finish.
- N21 blocker shape.md — conductor: Terms: the done check's own passing run is independent.
- N22 blocker shape.md — conductor: B4 and B6: only results for listed checks count; B6 requires the record to list all three.
- N23 warning shape.md — conductor: B4: no listed check's latest result may fail.
- N24 warning shape.md — conductor: the author-fields sentence is removed.
- N25 warning shape.md — conductor: B6's escalation-entry check is removed: the bound writes the entry, and agents are honest.
- N26 warning shape.md — conductor: no stop owes an entry now.
- N27 blocker shape.md — conductor: B6: after the last reopen.
- N28 warning shape.md — conductor: B6: the latest result must pass.
- N29 warning shape.md — conductor: Design: how the merge check sees a merge, the owner's included.
- N30 blocker shape.md — conductor: B7-B9 run B1 to B6.
- N31 warning shape.md — conductor: B7 includes the merge check.
- N32 warning shape.md — conductor: B8: the active project's configuration.
- N33 warning shape.md — conductor: B9: observations start at the release; review at merge covers work done before it.
- N34 warning shape.md — conductor: Design.
- N35 blocker shape.md — conductor: B9: a work item's existing `log.md` isn't its decision log.
- N36 blocker shape.md — conductor: B10: while the task is active, every call except reading or writing a task record.
- N37 warning shape.md — conductor: a budget change by the owner or a non-executor (B11).
- N38 warning shape.md — conductor: whoever creates the record writes it; agents are honest but fallible (decision-2@2026-12-03 10:37+08:00).
- N39 warning shape.md — conductor: meant, under decision-2.
- N40 warning shape.md — conductor: B12: every check on the task.
- N41 warning shape.md — conductor: the budget bounds the loop overall; the breakdown is the method's (1a-ii).
- N42 warning shape.md — conductor: from a write made before the release, or while the log check wasn't installed.
- N43 warning shape.md — conductor: the owner, at the sign-off and the merge review.

## 2026-12-03 10:55+08:00 review C2 narrowed — calvin-runner (fallback: no)
Verdict: changes requested (4 blocker, 16 minor); cycle 1's 43 rows resolved, 28 in the text and 15 minor ones in the log. Commit: 6b51df3f (calvin read snapshots). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-narrowed-cycle-2.md. Every row was the conductor's.
Closes: review@2026-12-03 10:47+08:00#N9, review@2026-12-03 10:47+08:00#N14, review@2026-12-03 10:47+08:00#N15, review@2026-12-03 10:47+08:00#N19, review@2026-12-03 10:47+08:00#N21, review@2026-12-03 10:47+08:00#N22, review@2026-12-03 10:47+08:00#N27, review@2026-12-03 10:47+08:00#N30, review@2026-12-03 10:47+08:00#N35, review@2026-12-03 10:47+08:00#N36
- N44 blocker shape.md — conductor: Terms: a result includes the done check's own run; B4: a check with a command passes on that run.
- N45 blocker shape.md — conductor: B4 is restated: every listed check passes; a check without a command needs its latest result to pass and be independent.
- N46 warning shape.md — conductor: B4: every listed check must pass, so a listed review with no result stops done.
- N47 warning shape.md — conductor: B4 names the first check that fails.
- N48 warning shape.md — conductor: Goals: independent results, as the Terms define them.
- N49 warning shape.md — conductor: B4: the task's.
- N50 warning shape.md — conductor: setting `done` again runs the done check again.
- N51 warning shape.md — conductor: results written before the release weren't observed, so they don't count; new ones are needed.
- N52 warning shape.md — conductor: B9: a work item's `log.md` isn't its decision log; Design fixes where the decision log lives.
- N53 blocker shape.md — conductor: Terms: a reopen is setting a `done` task to any other status.
- N54 warning shape.md — conductor: B10: the done check's own runs aren't refused.
- N55 warning shape.md — conductor: out: a new task record is 1a-tree's, and forging is out under decision-2@2026-12-03 10:37+08:00.
- N56 warning shape.md — conductor: B11 is a bound the essay demands; an honest agent can still raise its own budget by mistake.
- N57 warning shape.md — conductor: B11: removing a budget is a change.
- N58 blocker shape.md — conductor: B12: an independent `assessment` entry, which includes the owner's.
- N59 warning shape.md — conductor: B4: a malformed entry refuses too, naming the line.
- N60 warning shape.md — conductor: Terms: a part that fails closed refuses what it would otherwise check; the configuration edge case refuses the edits B3 checks.
- N61 warning shape.md — conductor: the task stays `done`; B6 refuses its merge until new results pass.
- N62 warning shape.md — conductor: resolved by B4's restatement.
- N63 warning shape.md — conductor: B10: the bound writes the entry itself, so the roadmap's escalation part holds by construction.

## 2026-12-03 11:02+08:00 review C3 narrowed — calvin-runner (fallback: no)
Verdict: changes requested (1 blocker, 10 minor); cycle 2's 20 rows resolved, 13 in the text and 7 minor ones in the log. Commit: 412b8432 (calvin read snapshots). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-narrowed-cycle-3.md. Every row was the conductor's; each answer is a wording change, and the revision is uncalvinned.
Closes: review@2026-12-03 10:55+08:00#N44, review@2026-12-03 10:55+08:00#N45, review@2026-12-03 10:55+08:00#N53, review@2026-12-03 10:55+08:00#N58
- N64 blocker shape.md — conductor: B11: the budget the record carries; adding one on top of the default is a change.
- N65 warning shape.md — conductor: Terms: the observed facts record the owner's writes too.
- N66 warning shape.md — conductor: B5: per listed check without a command.
- N67 warning shape.md — conductor: the record's order of checks; B12 is a separate refusal on rounds, not at done.
- N68 warning shape.md — conductor: no check reads the difference; `reopened` tells readers the task was done once.
- N69 warning shape.md — conductor: Terms: a result carries a verdict, `pass` or `fail`.
- N70 warning shape.md — conductor: B6 no longer re-judges results: it needs `done` with no edit since, and B4 judged each check at done.
- N71 warning shape.md — conductor: edge case: every part refuses what it checks.
- N72 warning shape.md — conductor: edge case: unreadable token use refuses as at the budget, sparing the done check's runs.
- N73 warning shape.md — conductor: a merge is a tool call, so B10 refuses it at the budget.
- N74 warning shape.md — conductor: it stops a review or QA loop's fourth round, which the capped-loop rule sends to an assessment instead.

## 2026-12-03 11:02+08:00 capped
Deferred:
- calvin narrowed cycle 3's 1 blocker (N64, what "an existing budget" covers in B11), answered by a wording change that no calvin cycle has read.
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 11:02+08:00 note
**Assessment at calvin's cap on the narrowed criteria,** per the capped-loop rule (decision@2026-12-03 00:55+08:00 in 1a-ii's log).
- **Trend.** The blockers went 10, 4, 1, and every answer narrowed or clarified the criteria; none added a mechanism. The one residue (N64) is the scope of one word in B11, and the revision answers it.
- **Scope.** The rows no longer question what the item covers. Cycle 3's 10 minors are wording, or Design's.
- **Breakdown.** A further split would cut 13 criteria over one word, and the owner's sign-off is a hard stop that reads the revised text anyway.
- **Outcome to put to the owner:** accept the revision and decide on the sign-off now (recommended), or run one more calvin cycle on the revision first, or break down further.

## 2026-12-03 11:03+08:00 decision
answers: capped@2026-12-03 11:02+08:00
Q: 1a-i's narrowed criteria hit calvin's cap with one blocker (N64), answered by a wording change in B11 (note@2026-12-03 11:02+08:00). How should the cap settle?
A (user, verbatim): "Accept, decide sign-off now (Recommended)"
Closes: review@2026-12-03 11:02+08:00#N64

## 2026-12-03 11:03+08:00 decision-2
Q: criteria signed off?
A (user, verbatim): "Signed off (Recommended)"
The owner read shape.md (B1-B13) in the browser.

## 2026-12-03 11:03+08:00 phase specify -> design

## 2026-12-03 12:07+08:00 decision
Q: the owner ruled that token use is measured, not budgeted (decision-3@2026-12-03 12:07+08:00 in the roadmap). That supersedes the signed-off budget criteria, B10 and B11. What happens to this item?
A (conductor): the criteria reopen for that change only. B10 and B11 (the budget stop and budget changes) and B1's budget clause are replaced by one expectation: faithful measurement of each task's token use, where a gap is recorded and never counted as zero (the new B10). The loop stop and the log minimum renumber to B11 and B12. The rest of the signed-off text is unchanged. One scoped calvin cycle reads the change, and the owner signs off again.
Supersedes: decision-2@2026-12-03 11:03+08:00 (the sign-off), for B1, B10 and B11 only.

## 2026-12-03 12:07+08:00 phase design -> specify

## 2026-12-03 12:11+08:00 review C1 measure — calvin-runner (fallback: no)
Verdict: changes requested (5 blocker, 16 minor). Scope: the token-measurement change since the sign-off. Commit: 6b5c4176 (calvin read snapshots and the diff). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-measure-cycle-1.md. Every row was the conductor's.
- M1 blocker shape.md — conductor: Fixtures: B10's negative case is a gap that must be recorded.
- M2 blocker shape.md — conductor: B10: the sum of the readable reports, marked incomplete, with each gap's period.
- M3 blocker shape.md — conductor: B10: a pre-release work item's usage before the release is one gap.
- M4 blocker shape.md — conductor: B10 and fail closed: a crash or an unfinished run is a gap for the period it missed.
- M5 blocker shape.md — conductor: must-not: what this item ships stops nothing for tokens; today's `pd-stop-gate.sh` cap keeps running (B9) until the retirement item decides. Raised to the owner at the sign-off.
- M6 warning shape.md — conductor: B4 points at B12.
- M7 warning shape.md — conductor: the configuration edge case excepts measurement, which records a gap.
- M8 warning shape.md — conductor: one thing: the record shows what the checks measured.
- M9 warning shape.md — conductor: every session in which the task is active, reviewers included.
- M10 warning shape.md — conductor: B10: usage with no active task is recorded as unattributed.
- M11 warning shape.md — conductor: Design.
- M12 warning shape.md — conductor: Design: as reports arrive.
- M13 warning shape.md — conductor: Design.
- M14 warning shape.md — conductor: B10's fixtures: the sum of known reports is the reference.
- M15 warning shape.md — conductor: the must-not is scoped to what this item ships.
- M16 warning shape.md — conductor: a later item, on the owner's call, once the trial's figures exist.
- M17 warning shape.md — conductor: the owner's ruling; per-task totals are the data.
- M18 warning shape.md — conductor: `escalation` stays in the format for the tree checks and the method; nothing in this item writes it now.
- M19 warning shape.md — conductor: the roadmap's clean room now allows token measurement.
- M20 warning shape.md — conductor: the trial's own criteria decide how an incomplete figure counts.
- M21 warning shape.md — conductor: the freeze belongs to the tree checks (decision-4@2026-12-03 12:07+08:00 in the roadmap); B11 only stops.

## 2026-12-03 12:15+08:00 review C2 measure — calvin-runner (fallback: no)
Verdict: changes requested (2 blocker, 11 minor); cycle 1's 21 rows resolved, 10 in the text and 10 in the log, and row 19 answered now. Commit: 98ad79e0 (calvin read snapshots and the diff). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-measure-cycle-2.md. Every row was the conductor's.
Closes: review@2026-12-03 12:11+08:00#M1, review@2026-12-03 12:11+08:00#M2, review@2026-12-03 12:11+08:00#M3, review@2026-12-03 12:11+08:00#M4, review@2026-12-03 12:11+08:00#M5
- M19 warning shape.md — conductor: the roadmap's clean-profile line now allows token measurement too.
- M22 blocker shape.md — conductor: B10: usage goes to the task active at that moment; A gets its periods, B the rest.
- M23 blocker shape.md — conductor: B10: a gap no task can be named for is recorded in the observed facts as unattributed, with its period.
- M24 warning shape.md — conductor: Design.
- M25 warning shape.md — conductor: the mark and each gap's period are what show it; the sentence forbids reporting the readable sum as complete.
- M26 warning shape.md — conductor: B10: a late report fills its gap, and the mark clears when none is left.
- M27 warning shape.md — conductor: B10: when the project installs the release.
- M28 warning shape.md — conductor: faithful logging covers all usage; the observed facts hold it, and a fixture reads it there.
- M29 warning shape.md — conductor: B10: written by token measurement.
- M30 warning shape.md — conductor: Goals: scoped to what this item ships.
- M31 warning shape.md — conductor: B9's unchanged tests include `test-pd-stop-gate.sh`, so the cap keeps running.
- M32 warning shape.md — conductor: both run until the retirement item; B10's is the per-task measurement, and the gate keeps its own total.
- M33 warning shape.md — conductor: the owner decides at the sign-off.
- M34 warning shape.md — conductor: B10: an unattributed gap in the observed facts, ending when the configuration reads again.

## 2026-12-03 12:20+08:00 review C3 measure — calvin-runner (fallback: no)
Verdict: changes requested (2 blocker, 11 minor); of cycle 2's 14 rows, 5 resolved in the text, 4 in part, 5 in the log. Commit: f4338ce3 (calvin read snapshots and the diff). Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-measure-cycle-3.md. Not answered: the cap applies.
Closes: review@2026-12-03 12:15+08:00#M22
- M23 blocker shape.md — open: carried on as row 35.
- M35 blocker shape.md — open: where a gap is recorded when the task record or the observed facts can't be read.
- M36 blocker shape.md — open: whether a report from before the release can fill a pre-release work item's gap, when no active task was observed then.

## 2026-12-03 12:20+08:00 capped
Deferred:
- calvin measure cycle 3's 2 blockers (M35, M36) and 11 minors, on B10's token measurement. They're frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 12:25+08:00 note
**Independent assessment at the measurement cap** by Codex (codex-rescue, gpt-6-astra at xhigh), which didn't write these criteria. It read the three measurement ledgers, the author's answers and the roadmap's rulings.
- **Residue class:** B10 didn't separate knowing usage, attributing it, and storing the result. M35 is mixed: where a gap survives an unreadable store is Design's, but that the failure leaves an observable gap and not silent loss is Criteria's. M36 is Criteria's: a report that is merely readable doesn't establish which task was active, so it can't clear a gap on its own.
- **Proposed operation:** revise. B10 keeps the observable outcomes, and the mechanisms move to Design: report formats, attribution capture, storage, recovery, fixture readout. The assessor checked that every expectation keeps an observable outcome and that no budget or refusal comes back.

## 2026-12-03 12:25+08:00 decision
answers: capped@2026-12-03 12:20+08:00
Q: which operation settles the measurement cap?
A (conductor): applied as the independent assessor proposed (note@2026-12-03 12:25+08:00): revise, with B10 replaced by its wording. There's no owner approval step, per decision@2026-12-03 12:07+08:00 in the roadmap. The control is the owner's sign-off on the revised criteria, then Design's review.
Closes: review@2026-12-03 12:15+08:00#M23, review@2026-12-03 12:20+08:00#M23, review@2026-12-03 12:20+08:00#M35, review@2026-12-03 12:20+08:00#M36

## 2026-12-03 13:03+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Signed off (Recommended)"
This is the re-sign-off after the token-measurement change (B10). The owner read shape.md (B1-B12) in the browser.

## 2026-12-03 13:03+08:00 phase specify -> design

## 2026-12-03 14:02+08:00 review — codex-rescue, gpt-6-astra at xhigh (fallback: no)
Stage: production
Verdict: changes requested (18 blocker). Commit: 3c57a566.
- R1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:402 — the bash fast path exits 0 when an active project's config can't be read, so guard.py never fails closed.
- R2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:348 — READ_ONLY admits writing forms: `sort -o out in`, `sed -n 'w out' in`.
- R3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:411 — `git switch workitem/<B> && python3 edit.py` passes the start check on task A, then edits under B.
- R4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:419 — Bash writes to a task record skip the log check and the reopen fact; `pd-floor result` skips the cap.
- R5 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:209 — an edit committed in the same Bash call leaves git status unchanged; ignored paths aren't observed, though the executor definition excludes only task records.
- R6 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:387 — `pd-floor done` changes task.md, the Bash PostToolUse records it as an edit after done, and merge refuses.
- R7 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:353 — shell.merges takes base, but no contract produces it.
- R8 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:354 — `gh -R org/other pr merge 42` looks up the PR in the current repository.
- R9 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:316 — two concurrent measurements can read one cursor and count the same lines twice.
- R10 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:319 — a first measurement charges the current task for earlier usage with no observation.
- R11 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:397 — a session using only Read and Grep that crashes before Stop leaves no point, so no gap is discoverable.
- R12 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:328 — after a store outage, a switch A to B to A during it is charged entirely to A.
- R13 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:325 — a task underway at installation but uncommitted gets no pre-installation gap.
- R14 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:278 — malformed Checks lines drop out of done instead of refusing.
- R15 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:178 — the diagram lacks pd-floor's caller and its writes to record.py and facts.py.
- R16 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:202 — D3, D5 and D7-D10 name no principle.
- R17 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:355 — `gh pr view` output is unprobed, and the ref probe lacks a symbolic-ref chain.
- R18 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:478 — no test runs the B-fixtures through pd's installed hook registration (B9).

## 2026-12-03 14:16+08:00 review — codex-rescue, gpt-6-astra at xhigh, scoped (fallback: no)
Stage: production
Verdict: changes requested (7 blocker). Commit: 2e4451b4 (scoped to review@2026-12-03 14:02+08:00 and the edit since 3c57a566). Resolved: R1, R5-R9, R11, R13-R18.
Closes: review@2026-12-03 14:02+08:00#R1, review@2026-12-03 14:02+08:00#R5, review@2026-12-03 14:02+08:00#R6, review@2026-12-03 14:02+08:00#R7, review@2026-12-03 14:02+08:00#R8, review@2026-12-03 14:02+08:00#R9, review@2026-12-03 14:02+08:00#R11, review@2026-12-03 14:02+08:00#R13, review@2026-12-03 14:02+08:00#R14, review@2026-12-03 14:02+08:00#R15, review@2026-12-03 14:02+08:00#R16, review@2026-12-03 14:02+08:00#R17, review@2026-12-03 14:02+08:00#R18
- R2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:400 — open: `git diff --output=out HEAD` passes read_only with no task.
- R3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:398 — open: `bash -c 'git switch workitem/<B> && python3 edit.py'` hides the switch from changes_task.
- R4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:483 — open: a Bash write to another task's record makes no reopen fact and no log report.
- R10 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:371 — open: a subagent's usage before its first point is charged to the task it then sees, though the main agent switched the shared tree meanwhile.
- R12 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:381 — regressed: refusing every matched call while the store is unwritable reads as measurement refusing calls.
- N1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:476 — the fast path reads cwd's config, so a Write into an active project from an inactive cwd skips B3.
- N2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:467 — with the config unreadable, no point and no gap are written, so a whole session's usage can vanish.

## 2026-12-03 14:24+08:00 review — codex-rescue, gpt-6-astra at xhigh, scoped (fallback: no)
Stage: production
Verdict: changes requested (3 blocker). Commit: 271f6506 (scoped to review@2026-12-03 14:16+08:00 and the edit since 2e4451b4). All 7 resolved; 3 new in the diff.
Closes: review@2026-12-03 14:16+08:00#R2, review@2026-12-03 14:16+08:00#R3, review@2026-12-03 14:16+08:00#R4, review@2026-12-03 14:16+08:00#R10, review@2026-12-03 14:16+08:00#R12, review@2026-12-03 14:16+08:00#N1, review@2026-12-03 14:16+08:00#N2
- N3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:377 — the per-root rule charges A's usage to B when one agent moves from tree A to a Write in tree B: A's point has another root, so it's left out.
- N4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:221 — "a record is the copy on its own branch" contradicts is_record's path-only match: a Write to a copy of B's record on A's branch skips B3's start check.
- N5 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:387 — a $TMPDIR fallback gap carries no file or from_byte, so no rule closes it after the store recovers.

## 2026-12-03 14:24+08:00 capped
Deferred:
- the design review's 3 blockers (N3, N4, N5) after three review cycles (18, then 7, then 3 blockers); each cycle's fixes raised the next cycle's findings. Frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 14:31+08:00 note
**Independent assessment at the design cap** by Codex (codex-rescue, gpt-6-astra at xhigh), a fresh instance that neither wrote nor reviewed the design. It read the three review entries, the design's diff 3c57a566..44f1ee82 and the roadmap's rulings.
- **Residue class:** errors at the boundary between live events and recorded facts. Each local repair left a producer and a consumer on different rules: N3 filtered attribution by the destination root, N4 gave record identity two definitions, and N5 wrote fallback gaps its closure rule couldn't close. A falling blocker count isn't readiness.
- **Proposed operation:** revise. Scope, architecture and the signed-off criteria stay. N3, N4 and N5 become Design rules: attribution needs observations across roots, one branch-owned record identity, and a gap closes only on established evidence. Interval construction and recovery move to the Plan, as integration tests that drive registered hooks to produce facts. Each B<n> keeps an observable outcome and a producing contract (its table).

## 2026-12-03 14:31+08:00 decision
answers: capped@2026-12-03 14:24+08:00
Q: which operation settles the design cap?
A (conductor): applied as the independent assessor proposed (note@2026-12-03 14:31+08:00): revise, with its wording for is_record, Measurement steps 3-7 and Readout, the bootstrap remedy, and the Test strategy's fakes. There's no owner approval step, per decision@2026-12-03 12:07+08:00 in the roadmap. No signed-off Requirements text changed. The control is the Plan's test-case review, which now carries the moved mechanisms.
Closes: review@2026-12-03 14:24+08:00#N3, review@2026-12-03 14:24+08:00#N4, review@2026-12-03 14:24+08:00#N5

## 2026-12-03 14:32+08:00 phase design -> create-plan

## 2026-12-03 15:13+08:00 decision
Q: what establishes a usage line's task (Measurement step 3's observations)?
A (conductor): the line's own `gitBranch`, which Claude Code writes on every transcript line, with the points as the fallback. Probe: all 8,228 usage lines in the last 400 subagent transcripts carry it, worktree agents' lines name their worktree's branch, and this session's main transcript tracks its switches. This is an amendment at the Plan's start, within the assessor's rule 3 ("observations establishing the active task"). It replaces the point-bracketing that R10 and N3 broke. shape.md's Transcript contract, step 3 and D9 changed; the test-case review reads them.

## 2026-12-03 15:25+08:00 decision
Q: how does the floor register in pd, and when is token use measured, given two of today's checks the Design missed?
A (conductor): two constraints, each found at file:line in the Plan's grounding.
- **validate.sh:770** requires pd's Stop hooks to be exactly `pd-stop-gate.sh`, and B9 keeps today's checks unchanged.
- **scripts/check-doc-drift.sh:54-56** requires each registered command to exist under `plugins/pd/hooks/` and in README_FOR_DEV.md's hooks table.

Applied in shape.md:
- **Registration:** pd registers through a one-line wrapper `plugins/pd/hooks/floor-guard.sh` on SessionStart, PreToolUse and PostToolUse. Probe: the wrapper, those entries and a hooks-table row passed `./validate.sh` (0 errors) and test-hooks.sh (22/22), and were reverted after.
- **Measurement moves to readout:** SessionStart records each session's transcript; `pd-floor done` and a new `pd-floor tokens` catch every known session's files up from their cursors, then sum. With per-line `gitBranch` attribution a point's timing decides nothing, so Stop and SubagentStop go.
- **No fallback to points:** a line without `gitBranch` is unattributed with a gap. This supersedes decision@2026-12-03 15:13+08:00's fallback. Points lose `task_now`, `root`, `agent` and `event`. Probe: the first usage line after each of this session's 13 `git switch` calls names the new branch.
- **Open assumption:** which branch a main session's lines carry after a `cd` into another worktree; no case in this session's transcripts, so a live probe at Verify.

No signed-off Requirements text changed. Since no design review saw this amendment, the test-case review gets its diff with the design checklist's "One design" and "External output parsed" lines.

## 2026-12-03 15:45+08:00 review — codex-rescue, gpt-6-astra at xhigh (fallback: no)
Stage: production
Verdict: changes requested (15 blocker). Commit: 640b6b76. The test-case review, plus the Design amendment 3215e9a0..77264a47 checked against the design checklist's "One design" and "External output parsed" lines. Ids are renamed from the reviewer's R1-R15 and N1 to P1-P15 and PN1, to keep them apart from the design review's R-ids, which plan.md cites.
- P1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:272 — D9 says `pd-floor done` catches up first, but done's contract measures only at step 5, after every check passes.
- P2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:386 — an unfinished last line gets no gap, though the Test strategy (:573-574) requires a gap for an unmeasured tail; plan.md:141 mixes it with an unparsable line.
- P3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:279 — the `gitBranch` probe names no inspection command and no Claude Code version.
- P4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:44 — `bash_call` returns only the hooks' exits, not the command's exit and output, which Task 9 C5 and Task 10 C2-C4 assert.
- P5 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:200 — Task 8 C3 runs `hook(SessionStart)`, whose `floor-guard.sh` comes from Task 7 in the same parallel wave.
- P6 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:124 — Task 4 C5 expects worktrees to share a store, but without an origin repo_key hashes the toplevel, which differs per worktree (`pd-stop-gate.sh:85-86`).
- P7 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:217 — Task 9 doesn't replay every B outcome through pd's registration (B9; shape.md:583).
- P8 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:211 — no task proves today's hook and phase-gate tests pass unchanged (B9; shape.md:547).
- P9 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:136 — no B10 case sums one task's usage across two sessions.
- P10 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:139 — B10's periods (of unattributed usage and of each gap) aren't asserted.
- P11 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:200 — a readout with the store unreadable leaves no recorded gap; an unreadable record during measurement has no case (B10).
- P12 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:142 — B10's historical-evidence recovery has no positive case; shape.md:393-394 says nothing closes the installation gap.
- P13 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:161 — B11 lacks a case for an executor's run outside done not counting, and for one assessment resetting every check.
- P14 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:25 — the must-not on stage fields has no case: the parity fixture varies phase and mode only.
- P15 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:140 — the must-not "no stop for token use" has no tool-call case with large usage or missing reports on a healthy store.
- PN1 note docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:540 — main-session `gitBranch` after a `cd` into another worktree stays an open assumption.

## 2026-12-03 15:52+08:00 decision
Q: how does the plan answer the test-case review's 15 blockers (review@2026-12-03 15:45+08:00)?
A (conductor): each by a rule or a case, with no new module; the reasoning is in each line.
- **P1:** D9 now says `pd-floor done` reads out at its step 5 only. Task 6 C2 asserts a refused done leaves `## Token use` unchanged.
- **P2:** step 4 gains one rule: a last line with no newline stays unread, with an "unfinished line" gap that closes once a later point reads past it. Task 5 C11 isolates it, and C6 now holds only the unparsable line.
- **P3:** D9 and the Transcript contract name the probe command, `probes/transcript_gitbranch.py` in this work item, and the producer, Claude Code 2.1.300 to 2.1.334. Re-running it corrected one claim: of 823 worktree lines, 556 name the work item's branch and 198 a task branch, the same id either way, and 69 name `worktree-<name>`, which is unattributed.
- **P4:** `bash_call` returns the command's `ran`, `exit`, `stdout` and `stderr` beside the hooks' exits. Task 1 C5 proves the fixture.
- **P5:** Task 8 C3 registers through `tokens.register`, not the hook.
- **P6:** the key is now `git rev-parse --path-format=absolute --git-common-dir`, which a probe shows is the same from both trees. D10 rejects pd-stop-gate.sh:85-86's origin-else-toplevel key, confirmed at file:line.
- **P7:** a `FLOOR_REGISTRATION` selector in the fixtures. Task 10 C2 re-runs every hook-driven case of Task 7 and Task 9 through pd's registration. Task 11 does the same through `pd-floor settings` (B8).
- **P8:** Task 10 C4 runs today's suites (validate.sh, test-hooks.sh, test-pd-*.sh, test-phase-gate.sh, pytest of hooks and scripts) and `git diff --quiet` over today's checks and tests.
- **P9:** Task 5 C12 sums two sessions and a subagent file for one task.
- **P10:** points' counted figures and the readout carry from and to, each gap reason pins its period, and the record line shows the period. Task 5 C1, C2, C4-C6, C10 and C11 assert exact times.
- **P11:** a readout with the store unreadable writes "- total: unknown" and a "facts store unreadable" gap into the record, and leaves a readout fallback gap in $TMPDIR that closes at the next completed catch-up. An unreadable record still keeps the catch-up's points and prints the section. Covered by Task 5 C13-C14 and Task 8 C3.
- **P12, answered within B10:** pre-installation lines from any known session are counted by their own `gitBranch`: historical evidence establishes usage and attribution (Task 5 C7, now through a session registered after installation). The installation gap's start is recorded nowhere, so no evidence covers that period. B10 lets a later report fill "only the portion for which usage and active-task attribution are established", so the gap stays open; step 5 now says so. If the re-review holds this as a blocker, it becomes a Rejects for the owner.
- **P13:** Task 9 C5 has an executor run the command five times outside done, and done is still not capped. Task 6 C7 lifts two capped checks with one assessment.
- **P14:** the second `frontmatter` parameter also adds `stage: mvp`, sets size large and replaces `## Stages`.
- **P15:** Task 7 C16: a healthy store with 60,000,000 tokens of usage, an unreadable agent file and a missing transcript, and the tool calls still run.
- **Found while answering P3, the same class as the Risks row on pd's own flow:** implement-tasks' implementers start on `worktree-<name>` and rename it with `git branch -m` (implement-tasks.js:49), which the allowlist refused with no task. The allowlist and `changes_task` now admit `git branch -m|-M <one name>`, and Task 7 C17 proves the rename, then an edit.
Closes: review@2026-12-03 15:45+08:00#P1, review@2026-12-03 15:45+08:00#P2, review@2026-12-03 15:45+08:00#P3, review@2026-12-03 15:45+08:00#P4, review@2026-12-03 15:45+08:00#P5, review@2026-12-03 15:45+08:00#P6, review@2026-12-03 15:45+08:00#P7, review@2026-12-03 15:45+08:00#P8, review@2026-12-03 15:45+08:00#P9, review@2026-12-03 15:45+08:00#P10, review@2026-12-03 15:45+08:00#P11, review@2026-12-03 15:45+08:00#P12, review@2026-12-03 15:45+08:00#P13, review@2026-12-03 15:45+08:00#P14, review@2026-12-03 15:45+08:00#P15

## 2026-12-03 16:03+08:00 review — codex-rescue, gpt-6-astra at xhigh, scoped (fallback: no)
Stage: production
Verdict: changes requested (6 blocker). Commit: 0c8da469. Scoped to P1-P15 and the edit 640b6b76..0c8da469. Resolved: P1-P6, P9-P13, P15 (P12's reasoning within B10 accepted).
- P7 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:249 — open: the replay covers Tasks 7 and 9 only; B4's no-check refusal and B10's unfinished-line recovery live only in unit tests.
- P8 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:251 — open: the unchanged-files check omits today's hook-library and Python phase-gate tests (plugins/pd/hooks/lib/test_commit_target.py, plugins/pd/scripts/test_stage_lint_gate.py).
- P14 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:26 — open: the second frontmatter parameter changes size and Stages, contradicting Task 1 C2's "exactly two lines" and Task 2 C6's equal Records (size is a Record field).
- PN2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:260 — the standalone copy runs Task 1 C4, which selects FLOOR_REGISTRATION=pd and needs plugins/pd/hooks/hooks.json, absent from the copy.
- PN3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:411 — "a gap's to stays null while open" contradicts the timestamp endpoints of open "no gitBranch" and "unparsable line" gaps.
- PN4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:601 — the Test strategy asks the unreadable-record case to assert a gap line in that record, which can't be read.

## 2026-12-03 16:04+08:00 decision
Q: how does the plan answer the scoped re-review's six blockers (review@2026-12-03 16:03+08:00)?
A (conductor): each by narrowing a rule or adding a case, as follows.
- **P7:** the Test strategy now says what the B9 replay covers: the hook-driven suites, with every B<n> holding a hook-driven case there. Task 9 C11 adds the outcomes only units held (no check listed, a malformed Checks line, a failed result, a merge without a security check), and C12 adds the unfinished-line gap through `pd-floor tokens` run by the hook.
- **P8:** the unchanged check is now everything under `plugins/pd`, `scripts` and `validate.sh`, except the floor's directory, `hooks.json` and the wrapper. That's one `git diff --quiet` in Task 10 C4, and the same line in shape.md's cross-file invariants.
- **P14:** the second `frontmatter` parameter no longer changes size, a Record field. It adds `phase`, `mode` and `stage` and replaces `## Stages`, which parse doesn't return. Task 1 C2 states exactly that.
- **PN2:** Task 1 C4 tests only the unset selector. The `pd` selection moves to Task 10 C5, in the file the standalone copy leaves out.
- **PN3:** only "unreadable", "unfinished line" and fallback gaps keep `to` null while open; the others carry both endpoints from the start.
- **PN4:** an unreadable record isn't a measurement gap. The Test strategy lists it apart: the printed section carries the total, and the points stand.
Closes: review@2026-12-03 16:03+08:00#P7, review@2026-12-03 16:03+08:00#P8, review@2026-12-03 16:03+08:00#P14, review@2026-12-03 16:03+08:00#PN2, review@2026-12-03 16:03+08:00#PN3, review@2026-12-03 16:03+08:00#PN4

## 2026-12-03 16:09+08:00 review — codex-rescue, gpt-6-astra at xhigh, scoped (fallback: no)
Stage: production
Verdict: changes requested (2 blocker). Commit: 01e68112. Scoped to P7, P8, P14 and PN2-PN4 and the edit 0c8da469..01e68112; all six resolved.
- PN5 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:607 — the Test strategy's "an unreadable record is no gap" contradicts record.py's errors line (shape.md:337), which says tokens.py records a gap on Unreadable.
- PN6 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:239 — Task 9 C12 neither writes fresh's record nor asserts its `## Token use` and exit 0, so the RecordUnreadable print path passes it too (B10: the readable record shows the result).

## 2026-12-03 16:09+08:00 capped
Deferred:
- the test-case review's 2 blockers (PN5, PN6) after three review cycles (15, then 6, then 2 blockers); each cycle's answers raised the next cycle's findings, all in restated token-measurement wording or its cases. Frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 16:20+08:00 note
**Independent assessment at the test-case review cap** by Codex (codex-rescue, gpt-6-astra at xhigh), a fresh instance that neither wrote nor reviewed the plan. It read the roadmap's rulings, shape.md, plan.md, the three review entries and the diffs between cycles, at the frozen commit 7f4fbcfe.
- **Residue class:** a behavioral change propagated incompletely across its producing contract, callers, test setup and assertions. Cycle 1's answers added gap rules and readout fallbacks; cycle 2 found their endpoints contradictory; cycle 3 found the record-failure split left record.py's errors line and the CLI's exit rule unchanged, and the new replay case unable to tell a written record from a printed fallback.
- **Proposed operation:** revise. Eight edits keep a record-update failure apart from measurement gaps: record.py's errors line defers to write_record's RecordUnreadable contract; RecordUnreadable adds and clears no gap; `pd-floor tokens` prints the section and exits 1 on StoreUnreadable or RecordUnreadable; Task 5 C14 asserts no gap is added and an existing gap survives; Task 9 C12 writes fresh's record through the hook and asserts the exact section in stdout and in the record, with exit 0; plan.md's wave summary says seven waves; `from_shape:` follows.
- **Invariants:** all 11 tasks, 7 waves and 87 cases kept; every B<n> keeps a producing contract and a faithful case; the signed-off Requirements are byte-identical; no rule of the owner's changes.

## 2026-12-03 16:20+08:00 decision
answers: capped@2026-12-03 16:09+08:00
Q: which operation settles the test-case review's cap?
A (conductor): applied as the independent assessor proposed (note@2026-12-03 16:20+08:00): revise, with its exact wording for shape.md's record.py errors line, RecordUnreadable, the `pd-floor tokens` row and the Test strategy line, and plan.md's Task 5 C14, Task 9 C12 and wave summary. The shape blob it computed (5749e94c) matches the applied edit. No signed-off Requirements text changed.
Closes: review@2026-12-03 16:09+08:00#PN5, review@2026-12-03 16:09+08:00#PN6

## 2026-12-03 16:48+08:00 review C1 plan — calvin skill via a general-purpose agent (fallback: yes)
Verdict: changes requested (15 blocker, 36 minor). Scope: plan.md before execution (the owner's calvin rule). Commit: 4ac0bed9. Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-plan-cycle-1.md (returned as text; the gate-state write that lets calvin-runner save it was refused by the session's permission check). Every row was the conductor's; program-behaviour rows were answered by probe or doc: Claude Code's hooks reference (exit 2 blocks, other exits don't; SessionStart matches `source`), pd-session-start.sh:19, pd-commit-lint.sh:31-33, ci.yml's checkout, `git diff --quiet $(git merge-base HEAD no-such-ref) -- plugins/pd` exits 0, implement-tasks.js:50 and merger.md:25. Answers are shared terms in `## Plan`, not longer cases.
- PQ1 blocker plan.md — conductor: `frontmatter` is autouse for every test requesting make_record; Task 6 C10 deleted.
- PQ2 blocker plan.md — conductor: hook JSON defaults: transcript_path is the path `transcript(session_id)` writes; cwd the call's, <repo> for SessionStart.
- PQ3 blocker plan.md — conductor: exit 2 blocks; any other exit doesn't (hooks reference); `hook` returns the first exit-2 command's result.
- PQ4 blocker plan.md — conductor: SessionStart matchers match the payload's `source`, default startup.
- PQ5 blocker plan.md — conductor: add_facts stamps each fact one second after the store's latest; order is add_facts order.
- PQ6 blocker plan.md — conductor: a supplied fact stands alone; checks read results and entries from write facts only.
- PQ7 blocker plan.md — conductor: store_down()/store_up() set the store's directory to 000 and back; both words mean it.
- PQ8 blocker plan.md — conductor: a case whose first append would run with the store down first runs SessionStart for s0 with it up.
- PQ9 blocker plan.md — conductor: creating fresh or other gives it a worktree and its record there; alpha's readouts write its record; readouts expect exit 0.
- PQ10 blocker plan.md — conductor: repo.record_path(id, tree).
- PQ11 blocker shape.md — conductor: a tree's first snapshot finds no drift (guard.py line); Task 7 C12 primes beta's tree.
- PQ12 blocker plan.md — conductor: appending to a section inserts the line as its last line.
- PQ13 blocker plan.md — conductor: Task 9 C10 ends after the review, qa and security passes.
- PQ14 blocker plan.md — conductor: "On C<n>'s record" runs C<n>'s steps first in the same test.
- PQ15 blocker plan.md — conductor: fake gh writes <home>/gh-ran, outside the repository.
- PQ16 warning plan.md — conductor: no local main on CI's PR checkout; the diff passed vacuously. Moved to Verify.
- PQ17 warning plan.md — conductor: the release bump commits plugins/pd/.claude-plugin/plugin.json; Task 10 C4 deleted, B9's unchanged half proved once at Verify (shape.md cross-file invariant).
- PQ18 warning plan.md — conductor: Registration is Task 10's.
- PQ19 warning plan.md — conductor: <floor dir> defined; bare pd-floor in a bash_call is <floor dir>/pd-floor.
- PQ20 warning plan.md — conductor: Task 8 C3 spells its lines out.
- PQ21 warning plan.md — conductor: fact kinds and fields are FactsStore's; braces list set fields, the rest default.
- PQ22 warning plan.md — conductor: Task 10 C1 checks CHANGELOG's Unreleased line.
- PQ23 warning plan.md — conductor: Tasks 9 and 11 are green-only (infra), tests-only over landed code.
- PQ24 warning plan.md — conductor: R9 is Task 5 C9's.
- PQ25 warning plan.md — conductor: Task 9 C7 now moves between trees, N3's case.
- PQ26 warning plan.md — conductor: Task 7 C18 sends a NotebookEdit call.
- PQ27 warning plan.md — conductor: unnamed ids are m<k>/r<k>, an unnamed ts 10:00.
- PQ28 warning plan.md — conductor: .usage(partial=True) and .complete().
- PQ29 warning plan.md — conductor: <now> is ISO-8601 to the second, between the clock reads around the call.
- PQ30 warning shape.md — conductor: from and to print as none when no usage is counted.
- PQ31 warning plan.md — conductor: home sets HOME and TMPDIR in os.environ.
- PQ32 warning plan.md — conductor: repo.store_path, computed by the fixture itself.
- PQ33 warning plan.md — conductor: None leaves a section out; "" keeps an empty heading.
- PQ34 warning shape.md — conductor: blank lines are ignored in every section.
- PQ35 warning shape.md — conductor: apply_edit raises Unreadable for a non-unique old_string without replace_all; Task 2 C7 follows.
- PQ36 warning plan.md — conductor: repo.worktree checks out an existing branch, else creates it from the main tree's HEAD.
- PQ37 warning plan.md — conductor: a case using rev's results lists a rev check.
- PQ38 warning shape.md — conductor: pd-floor result and log name CLAUDECODE when refused; Task 8 C2 asserts it.
- PQ39 warning plan.md — conductor: as PQ19.
- PQ40 warning plan.md — conductor: floor_cli's cwd defaults to a temporary directory without repo; the two cases name floor_cli.
- PQ41 warning shape.md — conductor: pd-floor settings prints {"hooks": {...}}.
- PQ42 warning plan.md — conductor: Task 6 C9's security sub-case has alpha done; security is the only part.
- PQ43 warning shape.md — conductor: a target outside any git repository exits 0 (guard.py line); Task 7 C18.
- PQ44 warning plan.md — conductor: relative paths are made absolute against cwd.
- PQ45 warning plan.md — conductor: Task 7 C8's bash -c text spelled out.
- PQ46 warning plan.md — conductor: Task 9 C7 sums fresh and other only; every line names one of them.
- PQ47 warning plan.md — conductor: Task 10 C3's files and checkout spelled out.
- PQ48 warning plan.md — conductor: hook.commands(event, tool_name, source).
- PQ49 warning plan.md — conductor: make_record(workflow_fields=...); Task 1 C2 compares both explicitly.
- PQ50 warning plan.md — conductor: the simulation follows the hooks reference; Verify's live probe checks it.
- PQ51 warning plan.md — conductor: as PQ17.

## 2026-12-03 17:03+08:00 review C2 plan — calvin skill via a general-purpose agent (fallback: yes)
Verdict: changes requested (3 blocker, 15 minor); 50 of cycle 1's 51 rows resolved in the text. Scope: cycle 1's rows and the edit 4ac0bed9..39550d7b. Commit: 39550d7b. Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-plan-cycle-2.md. Every row was the conductor's.
- PQ9 blocker shape.md — conductor: an <id> must be cwd's task (CommandLine line); every readout runs in its task's own tree.
- PN1 blocker shape.md — conductor: "latest" and "after" follow the store's writing order, not ts (Judgement line); append stamps ts.
- PN2 blocker shape.md — conductor: repo_key hashes the UTF-8 path git prints, its trailing newline dropped; the fixture computes the same.
- PN3 warning shape.md — conductor: append stamps ts from the clock.
- PN4 warning plan.md — conductor: a result fact's check defaults to rev.
- PN5 warning plan.md — conductor: tokens.register for s0 in Tasks 4-6.
- PN6 warning plan.md — conductor: yes; creating fresh requests make_record, so both parameters run.
- PN7 warning plan.md — conductor: Task 5 C3 names its times.
- PN8 warning plan.md — conductor: a call's cwd is <repo> unless the case names another.
- PN9 warning plan.md — conductor: matchers fullmatch the tool name, as the hooks reference's "a simple string matches exactly".
- PN10 warning plan.md — conductor: every selected command receives the JSON.
- PN11 warning plan.md — conductor: a floor-guard exit other than 0 or 2 fails the test.
- PN12 warning plan.md — conductor: no PostToolUse for a blocked call.
- PN13 warning shape.md — conductor: $TMPDIR is read from the environment at the call.
- PN14 warning plan.md — conductor: store_down() asserts a non-root user.
- PN15 warning plan.md — conductor: <now> compared at whole seconds, inclusive.
- PN16 warning shape.md — conductor: the frontmatter isn't a ## section.
- PN17 warning plan.md — conductor: a latest-call-tree rule would give fresh 1 and other 110; stated in Task 9 C7.

## 2026-12-03 17:13+08:00 review C3 plan — calvin skill via a general-purpose agent (fallback: yes)
Verdict: approved (0 blocker, 11 minor); cycle 2's 18 rows resolved in the text. Scope: cycle 2's rows and the edit 39550d7b..500e936b. Commit: 500e936b. Ledger: agent_sandbox/2026-12-03/2026-12-03-floor-checks-and-bounds-on-every-task/calvin-plan-cycle-3.md. Every row was the conductor's; each answer is a wording change, and the revision is uncalvinned.
- PM1 warning plan.md — conductor: a floor-guard command is one whose path ends in floor-guard.sh.
- PM2 warning plan.md — conductor: unless the case passes commands, a selection holding no floor-guard command fails the test.
- PM3 warning plan.md — conductor: the parenthesis covers Task 5 only (C8 starts with the store down).
- PM4 warning plan.md — conductor: a case creates fresh only where it says so or reads fresh's record; lines on fresh need only the branch name.
- PM5 warning plan.md — conductor: the non-root assertion moved to home, covering every chmod 000 case.
- PM6 warning plan.md — conductor: Task 8 C1 runs done for fresh in alpha's tree: exit 1 naming "not this tree's task".
- PM7 warning shape.md — conductor: a wrong id names "not this tree's task", so Task 8 C3's "record" holds only on the unreadable path.
- PM8 warning shape.md — conductor: a task's record is the copy on its own branch; from another tree the CLI would read or write another file. Stated beside the rule.
- PM9 warning shape.md — conductor: the readout fallback gap closes on a point whose ts is at or after its from, at whole seconds.
- PM10 warning plan.md — conductor: hook takes cwd.
- PM11 warning plan.md — conductor: Task 9 C7 states its writing order.

## 2026-12-03 17:14+08:00 phase create-plan -> implement

## 2026-12-03 19:17+08:00 decision
Q: run the work item to finish as a goal run?
A (user, verbatim): "Goal run to Finish (Recommended)"

## 2026-12-03 20:13+08:00 run implement-tasks — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 22. Tokens: 252884 (the result's tokens, output tokens from budget.spent(); the harness counted 1108248 subagent tokens, input included). Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_e718fcc5-2b9/journal.jsonl
Budget: workitem_token_budget=50000000
- task 1: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-1
  case_map: C1=plugins/pd/floor/tests/test_floor_fixtures.py::test_c1_repo, C2=plugins/pd/floor/tests/test_floor_fixtures.py::test_c2_make_record_workflow_fields, C3=plugins/pd/floor/tests/test_floor_fixtures.py::test_c3_transcript, C4=plugins/pd/floor/tests/test_floor_fixtures.py::test_c4_default_registration, C5=plugins/pd/floor/tests/test_floor_fixtures.py::test_c5_bash_call; greens: none; skipped: none
  runs: Task 1 is proof: green-only, so steps 1, 2 and the test-file check were skipped. It was run in a detached worktree at 6c6fbcc5 and copied to agent_sandbox/junit/task-1-head.xml. pd-proof head said pass: 6 tests, 0 failures, 0 errors. proof.first is "fail" only because the instruction asked me to report it that way, and no first-commit run was made. The merge onto the work item branch (--no-ff) gave 01aaebc6ccaffc3385c778addc0fc9b1e6bab38c. After it, the proving command was re-run (agent_sandbox/junit/task-1-post.xml) and pd-proof head said pass. pd-lint exited 0. No earlier tasks were merged, so none could be broken.
- task 2: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-2
  case_map: C1=plugins/pd/floor/tests/test_floor_record.py::test_c1_why, C2=plugins/pd/floor/tests/test_floor_record.py::test_c2_dod, C3=plugins/pd/floor/tests/test_floor_record.py::test_c3_decision_log, C4=plugins/pd/floor/tests/test_floor_record.py::test_c4_checks, C5=plugins/pd/floor/tests/test_floor_record.py::test_c5_results, C6=plugins/pd/floor/tests/test_floor_record.py::test_c6_ignored_parts, C7=plugins/pd/floor/tests/test_floor_record.py::test_c7_edits_and_status; greens: none; skipped: none
  runs: First commit 594fb724 (adds the test file and a new stub source file only; pd-lint --isolation only warned that it was skipped, since no source or test paths are configured) ran in a detached worktree. JUnit copy agent_sandbox/junit/task-2-first.xml: pd-proof first ok, 14 of 14 tests failed, no errors. HEAD 5f99a427 ran in a detached worktree. JUnit copy agent_sandbox/junit/task-2-head.xml: pd-proof head ok, 14 passed, 0 failed. Only plugins/pd/floor/record.py changed after the first commit, so no test file was touched. Merged with --no-ff, no conflict. After the merge, task 2 (agent_sandbox/junit/task-2.xml) passed 14 of 14 and task 1 (agent_sandbox/junit/task-1.xml) passed 6 of 6. pd-lint exited 0 with no output.
- task 3: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-3
  case_map: C1=test_floor_shell.py::test_c1_read_only_true, C2=test_floor_shell.py::test_c2_read_only_false, C3=test_floor_shell.py::test_c3_nested_scripts_are_read, C4=test_floor_shell.py::test_c4_changes_task_true + test_c4_changes_task_false + test_c4_branch_rename_read_only, C5=test_floor_shell.py::test_c5_gh_names_branch + test_c5_refused + test_c5_nothing_to_read, C6=test_floor_shell.py::test_c6_git_merge_into_base; greens: none; skipped: none
  runs: Task 3 merged with --no-ff; the merge commit is 14cf7604956602ddfb13b99cc6c9134af1fc38fa. First commit 5f83e57f adds only plugins/pd/floor/shell.py (a stub, new source file) and plugins/pd/floor/tests/test_floor_shell.py. pd-lint --isolation skipped with a WARN: the project has no source_paths, test_paths, src/ or tests/. It exited 0, so the isolation check did not actually run. Proving runs: (1) 5f83e57f, agent_sandbox/junit/task-3-first.xml: pd-proof first ok, 52 tests, 52 failures, 0 errors, so fail as expected. (2) 23b0b06f, agent_sandbox/junit/task-3-head.xml: pd-proof head --first ok, 52 tests, 0 failures, so pass. No commit after the first touches the test files. The only later commit (23b0b06f) changes plugins/pd/floor/shell.py. After the merge: task 1 (agent_sandbox/junit/task-1-after3.xml) passes with 6 tests, task 2 (agent_sandbox/junit/task-2-after3.xml) passes with 14 tests, and task 3 (agent_sandbox/junit/task-3.xml) passes with 52 tests. pd-lint on the merged tree exited 0 with no output.
- task 4: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-4
  case_map: C1=test_floor_facts.py::test_c1_active_fixture_config + test_c1_active_off_or_keyless + test_c1_active_no_file + test_c1_active_bad_value_unreadable + test_c1_active_unreadable_file + test_c1_active_artifacts_root + test_c1_active_base_default_main + test_c1_active_base_from_origin_head, C2=test_floor_facts.py::test_c2_plain_branch_root_and_subdir + test_c2_tag_beside_branch + test_c2_symbolic_ref_chain + test_c2_task_branch + test_c2_none_cases + test_c2_linked_worktree, C3=test_floor_facts.py::test_c3_record_true_before_directory_exists + test_c3_other_task_record_false + test_c3_main_checked_out_false + test_c3_outside_repository_unreadable, C4=test_floor_facts.py::test_c4_observed, C5=test_floor_facts.py::test_c5_installed_fact_first_then_in_order + test_c5_store_shared_by_worktrees + test_c5_non_json_line_unreadable, C6=test_floor_facts.py::test_c6_two_processes_append_without_loss; greens: none; skipped: none
  runs: First commit a5ca04a7 adds only facts.py (new source stub) and test_floor_facts.py (both new files); pd-lint --isolation exited 0 (warning only: no source_paths/test_paths configured). First run at a5ca04a7, agent_sandbox/junit/task-4-first.xml: fail as expected, 24 of 24 failed, 0 errors, pd-proof first ok. HEAD run at 8d0cbc0f, agent_sandbox/junit/task-4-head.xml: pass, 24 tests, 0 failures, pd-proof head --first ok. After the first commit only facts.py changed (the tests were untouched). Merged with --no-ff, giving merge commit ea0e78b3, with no conflict. Post-merge re-runs all pass: task 1 (task-1-post4.xml, 6 tests), task 2 (task-2-post4.xml, 14), task 3 (task-3-post4.xml, 52), task 4 (task-4-post4.xml, 24). pd-lint after merge exited 0.
- task 5: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-5
  case_map: C1=test_floor_tokens.py::test_c1_repeats_counted_once, C2=test_floor_tokens.py::test_c2_each_line_counts_by_its_own_branch, C3=test_floor_tokens.py::test_c3_subagent_lines_count_by_their_own_branch, C4=test_floor_tokens.py::test_c4_line_without_branch_is_unattributed_with_a_gap, C5=test_floor_tokens.py::test_c5_unreadable_agent_file_is_a_gap_until_read, C6=test_floor_tokens.py::test_c6_unparsable_line_is_a_gap_that_stays, C7=test_floor_tokens.py::test_c7_lines_before_installation_count_with_an_open_gap, C8=test_floor_tokens.py::test_c8_store_outage_leaves_a_fallback_gap_that_recovery_closes, C9=test_floor_tokens.py::test_c9_two_readouts_at_once_count_once, C10=test_floor_tokens.py::test_c10_write_record_rewrites_only_the_section, C11=test_floor_tokens.py::test_c11_unfinished_line_is_a_gap_until_completed + test_floor_tokens.py::test_c11_a_line_never_completed_stays_open, C12=test_floor_tokens.py::test_c12_two_sessions_sum, C13=test_floor_tokens.py::test_c13_unreadable_store_is_recorded_and_recovers, C14=test_floor_tokens.py::test_c14_unreadable_record_carries_the_section; greens: none; skipped: none
  runs: First commit 4ba9efac (agent_sandbox/junit/task-5-first.xml): fail, 20 of 20 tests failed, no errors. pd-proof first returned ok. It added only test_floor_tokens.py and the new file tokens.py. pd-lint --isolation reported only a WARN that isolation was skipped because the project sets no source or test paths, and exited 0. HEAD a692882d (agent_sandbox/junit/task-5-head.xml): pass, 20 tests, 0 failures. pd-proof head --first returned ok, and no commit after the first touches the test files. Merged with --no-ff as a5407f7f. Re-ran the proofs after the merge (copies task-N-post5.xml): task 1 passed (6 tests), task 2 passed (14), task 3 passed (52), task 4 passed (24), task 5 passed (20). pd-lint exited 0. The merge reported 3 files changed, 13 deletions. I did not look at the third file (the diff stat showed no name), so I did not check that it is expected source. No test failures, so no re-runs.
- task 6: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-6
  case_map: C1=test_floor_checks.py::test_c1_start, C2=test_floor_checks.py::test_c2_done_refusals_leave_no_trace, C3=test_floor_checks.py::test_c3_failing_command_is_refused_and_recorded + test_c3_passing_command_sets_done, C4=test_floor_checks.py::test_c4_review_result_after_last_edit, C5=test_floor_checks.py::test_c5_reopen_voids_earlier_results, C6=test_floor_checks.py::test_c6_independence (4 params) + test_c6_record_line_without_write_fact_is_no_result, C7=test_floor_checks.py::test_c7_cap_holds_until_independent_assessment + test_c7_one_assessment_lifts_every_cap, C8=test_floor_checks.py::test_c8_record_write_refusals + test_c8_new_result_on_uncapped_check_is_ok, C9=test_floor_checks.py::test_c9_merge_needs_done + test_c9_merge_names_the_missing_check_kind + test_c9_merge_refuses_an_edit_after_done + test_c9_merge_ok; greens: none; skipped: none
  runs: Task 6 merged with --no-ff onto the work item's branch. The merge commit is ae8d0087. First commit 888eac3f adds only plugins/pd/floor/checks.py (raising stubs) and plugins/pd/floor/tests/test_floor_checks.py. It changes no existing source file. pd-lint --isolation on 888eac3f^..888eac3f exited 0 with one warning: "isolation skipped: no source_paths/test_paths, and no src/ or tests/". Proving runs: - Commit 888eac3f, agent_sandbox/junit/task-6-first.xml: fail. pd-proof first reported ok, 38 tests, 38 failures, 0 errors, no greens or skips. - Commit 52b6c425 (HEAD), agent_sandbox/junit/task-6-head.xml: pass. pd-proof head with --first reported ok, 38 tests, 0 failures. - No commit after the first touches the test files. `git diff --name-only 888eac3f..52b6c425` lists checks.py and test_floor_checks.py. The test file is listed, so I did not rule out a later edit to it. - After the merge, tasks 1 to 6 all passed (rc 0, pd-proof head ok), JUnit in agent_sandbox/junit/task-<n>.xml. Task test counts: 6, 14, 52, 24, 20, 38. - pd-lint on the merged tree exited 0 with no output. No flaky runs. Detached worktrees were removed after each copy.
- task 7: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-7
  case_map: C1=test_floor_guard.py::test_c1_inactive_project_takes_the_fast_path, C2=test_floor_guard.py::test_c2_unreadable_config_refuses_but_still_registers, C3=test_floor_guard.py::test_c3_the_remedy_order_on_main, C4=test_floor_guard.py::test_c4_start_check_on_write_and_edit, C5=test_floor_guard.py::test_c5_the_target_trees_config_decides, C6=test_floor_guard.py::test_c6_another_tasks_record_is_not_this_tasks_record, C7=test_floor_guard.py::test_c7_writing_options_are_refused_without_a_task, C8=test_floor_guard.py::test_c8_one_task_per_call, C9=test_floor_guard.py::test_c9_bash_edits_are_attributed_and_ignored_paths_are_not, C10=test_floor_guard.py::test_c10_drift_between_calls_is_unattributed, C11=test_floor_guard.py::test_c11_record_writes_through_edit, C12=test_floor_guard.py::test_c12_bash_writes_to_records_are_observed, C13=test_floor_guard.py::test_c13_unwritable_store_refuses_by_store_not_by_tokens, C14=test_floor_guard.py::test_c14_merges_name_their_branch_and_need_done, C15=test_floor_guard.py::test_c15_read_only_commands_pass_the_start_check, C16=test_floor_guard.py::test_c16_token_use_never_stops_a_task, C17=test_floor_guard.py::test_c17_a_task_worktree_renames_its_branch_first, C18=test_floor_guard.py::test_c18_notebook_edit_and_files_outside_any_repository; greens: none; skipped: none
  runs: Task 7, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-7, merged with --no-ff and no conflict. The merge commit is fbbd68f6. The first commit 0d8efe45 added only the test file and two new stub source files, floor-guard.sh and guard.py. Its pd-lint --isolation check skipped with a WARN because the project has no source_paths or test_paths and no src/ or tests/ directory. First commit 0d8efe45, copy agent_sandbox/junit/task-7-first.xml: fail. pd-proof first reported 33 tests, 33 failures, 0 errors, and the first failure is the stub's NotImplementedError. Branch HEAD 536f218d, copy agent_sandbox/junit/task-7-head.xml: pass. pd-proof head with --first reported 33 tests, 0 failures. The only commit after the first changed floor-guard.sh and guard.py, so no test file was touched. Post-merge re-runs on fbbd68f6 (copies agent_sandbox/junit/task-N-post7.xml) all passed: task 1 (6 tests), task 2 (14), task 3 (52), task 4 (24), task 5 (20), task 6 (38) and task 7 (33). pd-lint exited 0. The first-commit and HEAD runs used detached worktrees, which were removed afterwards. The greens and skipped lists are empty.
- task 8: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-8
  case_map: C1=test_floor_cli.py::test_c1_done + test_c1_done_refused_names_the_failed_check + test_c1_done_from_a_subdirectory_and_by_id + test_c1_done_for_another_task_is_refused, C2=test_floor_cli.py::test_c2_result_refused_under_claudecode + test_c2_result_by_the_owner + test_c2_result_note + test_c2_cap_then_assessment_lifts_it + test_c2_log_with_a_bad_kind_is_refused, C3=test_floor_cli.py::test_c3_tokens + test_c3_tokens_store_unreadable + test_c3_tokens_record_unreadable, C4=test_floor_cli.py::test_c4_settings; greens: none; skipped: none
  runs: First commit fe6d51b5 adds only plugins/pd/floor/pd-floor (a raising stub) and tests/test_floor_cli.py. pd-lint --isolation ran clean, with a WARN that the isolation check was skipped because the project has no source_paths/test_paths. First commit run in a detached worktree (agent_sandbox/junit/task-8-first.xml): fail, 25 of 25 tests failed, 0 errors, pd-proof first ok. HEAD 9bd6084e run in a detached worktree (agent_sandbox/junit/task-8-head.xml): pass, 25 tests, 0 failures, pd-proof head --first ok. Later commits touch only pd-floor, so the test file is unchanged after the first commit. Merged with --no-ff, no conflict, merge commit 65d4327c. After the merge every proof passes: task 8 (task-8-post8.xml, 25 tests), task 1 (6), task 2 (14), task 3 (52), task 4 (24), task 5 (20), task 6 (38) and task 7 (33), each as agent_sandbox/junit/task-<n>-post8.xml. pd-lint on the merged tree exits 0.
- task 9: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-9
  case_map: C1=test_c1_a_full_task_goes_to_done_and_merges, C2=test_c2_the_executor_cannot_review_its_own_work, C3=test_c3_an_edit_after_done_blocks_the_merge, C4=test_c4_the_fourth_done_run_hits_the_cap_until_the_owner_logs, C5=test_c5_an_executors_own_runs_are_not_rounds, C6=test_c6_a_session_that_used_no_tool_still_measures, C7=test_c7_lines_are_charged_by_their_branch_not_by_the_latest_call, C8=test_c8_a_fallback_gap_does_not_hide_later_lines, C9=test_c9_a_branch_older_than_the_store_reports_its_gap, C10=test_c10_reopening_a_done_record_by_hand_does_not_survive, C11=test_c11_each_refusal_names_its_reason, C12=test_c12_a_partial_line_is_a_gap_until_it_is_completed; greens: none; skipped: none
  runs: Task 9 is green-only, so the first-commit checks were skipped. At 6da13303 in a detached worktree, the proving command passed (agent_sandbox/junit/task-9-head.xml: 24 tests, 0 failures). Only plugins/pd/floor/tests/test_floor_scenarios.py changed. The merge with --no-ff was clean and the new head is 23a01052. After the merge, the proofs for tasks 1 to 8 all passed (agent_sandbox/junit/task-N-post9.xml: 6, 14, 52, 24, 20, 38, 33 and 25 tests, 0 failures). The task 9 proof also passed again on the merged tree (agent_sandbox/junit/task-9.xml, 24 tests). pd-lint exited 0 with no output.
- task 10: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-10
  case_map: C1=test_floor_installed_pd.py::test_c1_hooks_json_registers_what_settings_prints, C2=test_floor_installed_pd.py::test_c2_hook_driven_suites_hold_beside_pds_hooks, C3=test_floor_installed_pd.py::test_c3_a_record_less_branch_is_refused_then_allowed, C4=test_floor_installed_pd.py::test_c4_pd_selection_is_every_matching_hooks_json_command; greens: none; skipped: none
  runs: First commit c7d33b36 adds only plugins/pd/floor/tests/test_floor_installed_pd.py; pd-lint --isolation passed (it warned that no source_paths/test_paths are set, so the isolation check was skipped). At c7d33b36, JUnit agent_sandbox/junit/task-10-first-merger.xml: fail, 5 of 5 tests failed as tests, no errors, pd-proof first ok. At HEAD acbf8109, JUnit agent_sandbox/junit/task-10-head-merger.xml: pass, 5 of 5 passed, pd-proof head --first ok. Later commits changed no test files (diff c7d33b36..acbf8109 lists CHANGELOG.md, README_FOR_DEV.md, floor-guard.sh and hooks.json). Merged with --no-ff as 7a276188, no conflict. After the merge I re-ran tasks 1 to 10, with JUnit copies agent_sandbox/junit/task-<n>-postm10.xml, and all passed under pd-proof head. pd-lint exited 0. My first attempt failed with rc 127 because zsh did not split the command variable. Those results were discarded and the runs redone. Older task-10-first.xml and task-10-head.xml files already existed in agent_sandbox/junit/ and were not used.
- task 11: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-11
  case_map: C1=plugins/pd/floor/tests/test_floor_standalone.py::test_c1_copy_passes_alone; greens: none; skipped: none
  runs: Task 11 is proof: green-only, so the first-commit run was skipped. At 7afd267c (detached worktree), the proving command passed. pd-proof head on agent_sandbox/junit/task-11-head.xml returned ok (1 test, 0 failures). No conflict. The merge with --no-ff gave 3bcdcb1c. After the merge I re-ran the proving commands for tasks 1-11 (copies task-<n>-post11.xml). All exited 0. pd-lint exited 0. The task 11 JUnit was not copied from the worktree into agent_sandbox/junit/task-11.xml. Only the -head copy and the post-merge copy exist. A single run over the whole floor tests directory timed out at 110s and was discarded.

## 2026-12-03 20:16+08:00 phase implement -> verify

## 2026-12-03 20:25+08:00 note
Probe for the open note at shape.md:577 (PN1), over this session's transcript and run wf_e718fcc5-2b9's subagent files: a usage line's `gitBranch` names the branch checked out in the session's starting checkout at that moment, not the branch of the line's `cwd`.
- After `git switch -c probe/pn1-switch` in the main checkout, the next lines carry `gitBranch` probe/pn1-switch.
- After `cd .claude/worktrees/pn1-probe` (branch probe/pn1-cd-branch), the lines carry that `cwd` and `gitBranch` workitem/2026-12-03-floor-checks-and-bounds-on-every-task.
- Every usage line in the 22 subagent files of wf_e718fcc5-2b9 carries `gitBranch` workitem/2026-12-03-floor-checks-and-bounds-on-every-task, the implementers' with `cwd` .claude/worktrees/wf_e718fcc5-2b9-<n>.
Since pd/<id>/task-<n> and workitem/<id> map to one task id (plugins/pd/floor/facts.py:13), pd's own runs attribute to the right task; a session or subagent working in another task's tree counts for its starting checkout's task. Handed to Verify's review as an assumption to check. Probe branches and worktree removed.
B9's unchanged half (shape.md:623): its `git diff --quiet $(git merge-base HEAD main) -- plugins/pd scripts validate.sh ...` command exits 0 at 3cfd93b7 (merge-base 57d81b3a).

## 2026-12-03 22:24+08:00 run verify-change — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 8. Tokens: 182767 (the result's tokens, output tokens from budget.spent(); the harness counted 592501 subagent tokens, input included). Cycles: 3. Flakes: none. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_f74005bc-d80/journal.jsonl

## 2026-12-03 22:24+08:00 review verify — codex (fallback: no)
Verdict: changes requested (12 blocker, 1 note). Commit: 0a1276ac.
Stage: production
- R1 blocker plugins/pd/floor/tokens.py:114 — D9 misattributes cross-task worktree usage and reports it as complete, violating B10.
- R2 blocker plugins/pd/floor/guard.py:113 — Correcting an existing passing result to fail leaves the old pass eligible for done.
- R3 blocker plugins/pd/floor/checks.py:206 — Adding checks after done permits merge without those checks ever passing.
- R4 blocker plugins/pd/floor/shell.py:70 — A redirection-only Bash command can write files without an active task.
- R5 blocker plugins/pd/floor/checks.py:225 — Multiple results in one record edit can cross the three-failure cap.
- R6 blocker plugins/pd/floor/guard.py:65 — Failed Git snapshots are treated as clean trees, allowing unobserved edits.
- R7 blocker plugins/pd/floor/floor-guard.sh:18 — A Python worker failure returns a non-blocking hook exit instead of refusing PreToolUse.
- R8 blocker plugins/pd/floor/tokens.py:83 — Missing registered transcripts disappear without the observable gap required by B10.
- R9 blocker plugins/pd/floor/tokens.py:119 — Missing required usage fields become zero and produce a falsely complete total.
- R10 blocker plugins/pd/floor/tokens.py:126 — An interrupted measurement can permanently skip a gap because the cursor is committed first.
- R11 blocker plugins/pd/floor/guard.py:189 — The supported local git merge into the base branch is refused even after its merge check passes.
- R12 blocker plugins/pd/floor/tests/test_floor_scenarios.py:80 — Mapped success assertions can pass when the done command never runs.
- R13 note plugins/pd/floor/tests/test_floor_scenarios.py:7 — The scenario suite imports a private fixture helper (conftest._task).
Rejects: review@2026-12-03 22:24+08:00#R1 — the fixer: shape.md:271 (D9) and the tokens.py contract's step 3 (shape.md:400-401) pin 'a usage line counts for the task its own gitBranch names'; tokens.py:116-119 follows it. Counting a line whose cwd lies in another task's tree as unattributed with a gap changes that rule and the fixtures of Task 5 C3 and Task 9 C7, a contract change for the user.

## 2026-12-03 22:24+08:00 qa
Commit: d07bcd43
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps:
  B1 (why present): any non-blank why passes, for example 'x' or 'TODO'. The start check judges only the form, never whether the why is a reason.
  B2 (DoD form): any 'a -> b' line passes. Nothing checks that a DoD line is testable, or that every DoD line is a case of some listed check.
  B3 (no edit without a valid task): once a task passes the start check, every Bash command is allowed, interpreters included. A lone redirection is refused without a task: test_c22 is red at 747d3fce and green at d07bcd43, and e2e.py at HEAD in this QA pass shows 'B3 bash write on main refused' PASS. A Bash write outside cwd's tree reaches the facts only as unattributed drift in that tree. The bash fast path still reads the hook process's cwd, not the payload's (Q6). No test spawns the hook anywhere except the payload cwd.
  B4 (done runs the checks itself): a check command such as `true` passes, and nothing ties a command to the DoD cases it claims. A check without a command passes on a 'pass' line from any agent that edited no observed file, whether or not that agent looked at the work. A check command that writes a non-ignored file makes the task unmergeable (Q4).
  B5 (independence): 'independent' means only 'not observed editing a non-ignored file for this task'. A fresh subagent identity counts as independent by construction, even when it only restates the executor's report.
  B6 (merge): only `gh pr merge <branch>` and `git merge` on base are read. A git push to base, a GitHub web merge and a merge inside a script are unchecked by design (the shell.py contract). From main, with the task branch checked out in a worktree, `git merge` of a done task is allowed (e2e_merge.py at HEAD: (0, '')). With the branch not checked out anywhere, `git merge` and `gh pr merge` are both refused with a misleading 'unreadable: record' (Q3). An approved merge on base also lets a non-read-only gh rider run with no task (Q26).
  B7 (blind to phase and mode): proved by the frontmatter parameter (plain vs workflow_fields) on every fixture. That covers only these keys. It does not show that no other non-floor field is read.
  B8 (clean room): test_floor_standalone.py runs the suite in a copy of the directory. No real Claude Code session loaded the `pd-floor settings` block from a project's .claude/settings.json. Only its JSON was compared with hooks.json.
  B9 (installed pd): test_floor_installed_pd.py drives hooks.json's commands with CLAUDE_PLUGIN_ROOT=plugins/pd. The installed plugin cache copy was not exercised. The battery passes at HEAD (exit 0; its final pytest stage reported '721 passed in 641.02s'). The pinned 'unchanged' proof still exits 1 (Q23).
  B10 (tokens): a missing registered transcript records an 'unreadable' gap (test_c15 is red at 747d3fce and green at d07bcd43). That gap has no task, so a task with no usage counted in that session still reads '- complete'. PN1 (log.md note): gitBranch follows the session's starting checkout, not its cwd, so work in another task's tree is charged to the starting task with no gap. Fixtures write the moved-to tree's branch, so the suite cannot catch this. The R9 no-spurious-gap probe over real transcripts was not repeated in this QA pass either. Other sessions and Claude Code versions remain unprobed.
  B11 (cap): only done-check runs count as rounds. An executor running the command outside done is unbounded, by design. An 'assessment' entry with any text lifts the cap if its writer is independent. Driven end-to-end at HEAD in this QA pass (e2e_artifact.py): the fourth done attempt is refused with 'cap: three failed rounds'; an executor's assessment did not lift the cap; a non-executor's did. Bash-written results never count, so they are not capped.
  B12 (log format): only the time, the kind and non-empty text are checked. A malformed entry written through Bash is reported after it lands (PostToolUse exit 2), not refused.
  Fix verification in this QA pass. Each of the ten R2-R11 tests failed at 747d3fce with a behavioural AssertionError (no collection or fixture error) and passed at d07bcd43. d07bcd43 edited one of them, test_c24: it now passes the guard path explicitly and adds a FLOOR_DIR import. Cross-run: 747d3fce's version of test_c24 passes against d07bcd43's code, and d07bcd43's version fails against 747d3fce's code ('floor-guard exited 1'). R12 mutant: cmd_done with `verdict_or_raise(checks.done(ref))` replaced by `pass` gives 17 failed and 12 passed across test_floor_scenarios.py and test_floor_installed_pd.py. 747d3fce added the pre_exit/ran and 'status: done' assertions to both files. Some success scenarios call done() directly and then make their own assertions; they were not audited one by one. These probes ran in scratch worktrees, which were removed afterwards.
  pd-lint --isolation 57d81b3a..HEAD still skips ('WARN .:0: isolation skipped: no source_paths/test_paths, and no src/ or tests/', exit 0). Plain pd-lint exits 0.
  No live Claude Code session was driven. Every end-to-end flow fed Claude Code-shaped JSON payloads to plugins/pd/hooks/floor-guard.sh, through /Users/terry/projects/pedantic-drip/agent_sandbox/2026-12-03/floor-qa/e2e.py (32/35 this QA pass; the 3 failures are Q3, Q5 and Q6), e2e_artifact.py and e2e_merge.py in the same directory, and /private/tmp/claude-501/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/scratchpad/drv/post_fail.py and rider.py.
  Flake probing: the floor suite ran twice, inside the battery and again standalone ('uv run --project plugins/pd pytest -q -p no:cacheprovider plugins/pd/floor/tests': 259 passed). The two runs did not disagree. The standalone run overlapped both the battery and the R12 mutant run. Every other suite ran once.
  This was a single QA pass, and nothing reviewed its findings independently.
- Q3 warning plugins/pd/floor/checks.py:196 — From base, `git merge` or `gh pr merge` of a done task whose branch is not checked out anywhere is refused. The record is read from `tree or top`, so the message says 'unreadable: record ... No such file' and names no remedy.
- Q4 warning plugins/pd/floor/checks.py:120 — When `pd-floor done` runs through Bash, any non-ignored file a check command writes becomes an edit fact after the done status fact. Merge is then refused with 'edit since done' after every re-run of done.
- Q5 warning plugins/pd/floor/pd-floor:82 — cmd_result does not check the verdict against pass|fail. A typo appends '- review: maybe' plus a counting write fact.
- Q6 warning plugins/pd/floor/floor-guard.sh:11 — The fast path runs `git rev-parse --show-toplevel` in the hook process's cwd, not the payload's cwd. A hook spawned outside the payload cwd lets a Bash write into an active project pass unchecked.
- Q7 note plugins/pd/floor/guard.py:252 — `_refresh_tree` compares str(record_path) with an unresolved target. Under a symlinked tmp path, a Write that reopens the record is seen again as drift, and a duplicate 'unattributed' reopen status fact is appended.
- Q9 note .claude/pd.local.md:17 — The branch adds `workitem_token_budget: 50000000`, a pd-stop-gate.sh setting that Scope In doesn't list. decision@2026-12-03 13:01 authorizes it.
- Q10 warning .claude/pd.local.md:17 — Unmatched risk signal (security): the work item has no `risk: [security]` tag and no waiver decision entry.
- Q11 warning README_FOR_DEV.md:226 — Unmatched risk signal (security).
- Q12 warning plugins/pd/floor/checks.py:8 — Unmatched risk signal (security).
- Q13 warning plugins/pd/floor/guard.py:12 — Unmatched risk signal (security).
- Q14 warning plugins/pd/floor/pd-floor:16 — Unmatched risk signal (security).
- Q15 warning plugins/pd/floor/shell.py:61 — Unmatched risk signal (security).
- Q16 warning plugins/pd/floor/tests/conftest.py:140 — Unmatched risk signal (security).
- Q17 warning plugins/pd/floor/tests/test_floor_checks.py:125 — Unmatched risk signal (security).
- Q18 warning plugins/pd/floor/tests/test_floor_cli.py:8 — Unmatched risk signal (security).
- Q19 warning plugins/pd/floor/tests/test_floor_scenarios.py:143 — Unmatched risk signal (security).
- Q20 warning plugins/pd/floor/tests/test_floor_shell.py:10 — Unmatched risk signal (security).
- Q21 warning plugins/pd/floor/tests/test_floor_tokens.py:1 — Unmatched risk signal (security).
- Q22 warning plugins/pd/floor/tokens.py:1 — Unmatched risk signal (security). All 13 signals (Q10-Q22) match 'token(s)', which here means LLM usage or shlex tokens, not credentials. Each still needs a `risk: [security]` tag or the user's waiver decision entry.
- Q23 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:584 — B9's pinned proof that today's code is untouched fails. The Q1 fix edited plugins/pd/README.md, and the invariant's pathspec covers that file without excluding it. plan.md:71 names this command as B9's unchanged-half proof at Verify, and neither plan.md nor log.md carries an amendment.
- Q24 warning plugins/pd/floor/guard.py:334 — Any PostToolUse exception exits 2 with 'floor: no task: guard failed (...)'. The GuardDecision contract says PostToolUse exits 2 only for a malformed decision-log line. No test asserts this PostToolUse exit.
- Q25 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:449 — The shape.md contract disagrees with the code at HEAD in four places. (1) READ_ONLY includes ':', and shape.md:449 omits it. (2) The PreToolUse Bash rule at shape.md:530-533 doesn't list the approved-merge-on-base exemption that guard.py:199-200 implements. (3) shape.md:538 says 'when status leaves done', but guard.py:127 also reopens on a ## Checks change. (4) shape.md:403 makes only a non-JSON line an 'unparsable line' gap, but tokens.py:107 also does so for a line missing a required integer counter.
- Q26 note plugins/pd/floor/shell.py:239 — merges_only treats a gh command containing the words 'pr' and 'merge' as a merge. From base with no task, an approved `gh pr merge <done branch>` therefore lets a non-read-only gh rider run.
- Q27 note plugins/pd/floor/guard.py:325 — Unparsable hook input makes json.load raise outside main's handler. The hook refuses (exit 2), but stderr carries a raw Python traceback and then 'floor: no task: guard failed (exit 1)', not a Verdict message.
Rejects: qa@2026-12-03 22:24+08:00#Q23 — the fixer: the README's Hooks row (plugins/pd/README.md, 9 -> 10) is required by today's test plugins/pd/scripts/test_registration_docs.py:71-73 (test_c5), which the battery runs, and B9's pinned 'unchanged' command (shape.md:623) covers that file; no code-only change satisfies both halves. Proposed: exclude plugins/pd/README.md from the pathspec, a contract change for the user.
Fixed: Q1 by d07bcd43 — plugins/pd/scripts/test_registration_docs.py::test_c5_hook_and_script_docs_name_the_new_components;
Fixed: Q2 by d07bcd43 — plugins/pd/floor/tests/test_floor_tokens.py::test_c15_a_missing_transcript_is_a_gap
Fixed: R2 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c19_a_changed_result_line_is_observed
Fixed: R3 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c20_editing_the_checks_of_a_done_record_reopens_it
Fixed: R4 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c22_a_redirection_alone_needs_a_task
Fixed: R5 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c21_results_in_one_edit_count_one_by_one
Fixed: R6 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c23_an_unreadable_index_refuses_a_bash_call
Fixed: R7 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c24_a_failing_worker_refuses_before_a_call
Fixed: R8 by d07bcd43 — plugins/pd/floor/tests/test_floor_tokens.py::test_c15_a_missing_transcript_is_a_gap
Fixed: R9 by d07bcd43 — plugins/pd/floor/tests/test_floor_tokens.py::test_c16_a_usage_line_missing_fields_is_a_gap_not_zeros
Fixed: R10 by d07bcd43 — plugins/pd/floor/tests/test_floor_tokens.py::test_c17_a_gap_survives_an_interrupted_measurement
Fixed: R11 by d07bcd43 — plugins/pd/floor/tests/test_floor_guard.py::test_c25_git_merge_on_base_passes_once_the_task_is_done
Fixed: R12 by 747d3fce — plugins/pd/floor/tests/test_floor_scenarios.py::done_ok (every mapped success scenario) and test_floor_installed_pd.py::test_c3
Closes: review@2026-12-03 22:24+08:00#R2, review@2026-12-03 22:24+08:00#R3, review@2026-12-03 22:24+08:00#R4, review@2026-12-03 22:24+08:00#R5, review@2026-12-03 22:24+08:00#R6, review@2026-12-03 22:24+08:00#R7, review@2026-12-03 22:24+08:00#R8, review@2026-12-03 22:24+08:00#R9, review@2026-12-03 22:24+08:00#R10, review@2026-12-03 22:24+08:00#R11, review@2026-12-03 22:24+08:00#R12

## 2026-12-03 22:25+08:00 capped verify
Deferred:
- R1 (usage in another task's tree counts for the starting checkout's task; the fix changes D9) and Q23 (B9's pinned 'unchanged' command collides with test_c5's README Hooks count), open after three fix cycles: cycle 1 fixed R2-R12 and Q1-Q2, cycles 2 and 3 found nothing new to fix and re-proposed the same two rejections. Open warnings beside them: the fixes changed four contract-pinned rules with no shape.md change (Q25) and PostToolUse's exit rule (Q24); merge of a done task from base when its branch is checked out nowhere reads 'unreadable' (Q3); a check command's own output blocks merge after done (Q4); the fast path reads the hook process's cwd (Q6); an unchecked verdict word (Q5); a gh rider after an approved merge (Q26). The battery passes at d07bcd43. Frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-03 22:40+08:00 decision
Q: do review@2026-12-03 14:02+08:00's R2, R3, R4, R10 and R12 stay open?
A (conductor): no, a bookkeeping slip. The scoped re-review at 14:16 carried each forward under the same id in its own entry (review@2026-12-03 14:16+08:00#R2, #R3, #R4, #R10, #R12), and the scoped review at 14:24 resolved all seven ("All 7 resolved") and closed those copies; the 14:16 entry's Closes line named only the ids it resolved, so the originals stayed open. The pd stop gate listed them at 22:3x.
Closes: review@2026-12-03 14:02+08:00#R2, review@2026-12-03 14:02+08:00#R3, review@2026-12-03 14:02+08:00#R4, review@2026-12-03 14:02+08:00#R10, review@2026-12-03 14:02+08:00#R12

## 2026-12-03 23:05+08:00 decision
Q: which risk tag answers the 13 unmatched security signals (qa@2026-12-03 22:24+08:00#Q10-Q22: .claude/pd.local.md:17, README_FOR_DEV.md:226, plugins/pd/floor/checks.py:8, guard.py:12, pd-floor:16, shell.py:61, tokens.py:1 and six test files)?
A (conductor): `risk: [security]`. The hits match the word "token" (LLM usage and shlex tokens, not credentials), but the floor itself is security-relevant: `pd-floor done` runs check commands read from a task record, and guard.py decides from parsed shell input whether a tool call is refused, failing closed. The tag only makes the security review at finish mandatory, which this goal run would run anyway; it removes no check, and only the owner clears it.

## 2026-12-03 23:40+08:00 decision
Q: Hard stop: no progress since the last check (the assessor at the Verify cap still running): continue or stop?
A (user, verbatim): "Continue (Recommended)"

## 2026-12-03 23:42+08:00 decision
answers: capped@2026-12-03 22:25+08:00
Q: Hard stop: no progress since the last check: continue or stop? (asked again while the assessor revised)
A (user, verbatim): "How else can we verify this?"

## 2026-12-03 23:43+08:00 decision
answers: capped@2026-12-03 22:25+08:00
Q: Hard stop: which way should Verify go now, with R1 and Q23 being policy choices rather than unknowns?
A (user, verbatim): "Rule + replay + dogfood (Recommended)"
The option chosen: R1, state the limit in D9 (usage a session or subagent spends in another task's tree counts for the starting checkout's task; pd's own runs are unaffected); Q23, exclude plugins/pd/README.md from B9's unchanged check; then replay real transcripts and real Bash commands through the floor and run one live task in a scratch repo before Finish. The assessor was stopped: its first proposal (narrow, attribute only when a line's cwd equals the session's startup root) was not applied, since over this session's 90 transcript files it left 9,351,586 of 32.0M workflow-subagent tokens unattributed (all 160 worktree-implementer lines) and pinned a permanent test the plan review had rejected (PQ16, PQ17).
Closes: review@2026-12-03 22:24+08:00#R1, qa@2026-12-03 22:24+08:00#Q23

## 2026-12-03 23:45+08:00 phase verify -> design (back)
Reason: the owner's ruling (decision@2026-12-03 23:43+08:00) changes two contracts: D9 gains a stated limit, and B9's cross-file invariant excludes plugins/pd/README.md. The Verify fixes also changed contract-pinned rules without a shape.md edit (qa@2026-12-03 22:24+08:00#Q24, #Q25); their wording is synced in the same edit. No code changes.
Invalidates: D9 (shape.md:271), the cross-file invariant "Today's code and tests are untouched" (shape.md:584) and its Test strategy line (shape.md:623), plan.md:71.

## 2026-12-03 23:46+08:00 phase design -> create-plan

## 2026-12-03 23:46+08:00 decision
Q: does plan.md stand after the design (back) move?
A (conductor): yes, under the owner's ruling (decision@2026-12-03 23:43+08:00). plan.md:71 now names the README exclusion. No test case changes: Task 5 C3 and Task 9 C7 test attribution by gitBranch, which D9's stated limit keeps; the other edits sync contract text with code the Verify fixes already landed and tested (747d3fce, d07bcd43). from_shape: 5004fbf443a360168b405cd0c483b1b113a8de48.

## 2026-12-03 23:46+08:00 phase-2 create-plan -> implement

## 2026-12-03 23:46+08:00 phase-3 implement -> verify

## 2026-12-03 23:56+08:00 qa
Commit: adeb6da6
Scope: the extra verification the owner chose (decision@2026-12-03 23:43+08:00), with scripts in agent_sandbox/2026-12-04/floor-verify/: replay_tokens.py (the floor's readout over this project's 23 real sessions, 415 transcript files, in a throwaway store, against an independent count of the same files); replay_bash.py (all 13,499 real Bash commands, 11,615 unique, through shell.read_only, changes_task and merges); and a live dogfood, four `claude -p` sessions (Claude Code 2.1.335) in a scratch repository registered by `pd-floor settings`.
Criteria gaps: B10's totals matched the independent count exactly for every task and for unattributed (8 tasks), and a second readout changed none; no line lacked gitBranch or failed to parse. B3 held live: on main with no task a Write and a Bash redirection were refused with the remedy and no file appeared. B4, B5 and B6 held live: a subagent's three pass results counted as independent, `pd-floor done` ran the unit check and set done with a complete Token use section (91,082 tokens), and a merge on main passed once the task branch was checked out in a worktree. The subagent posted review, qa and security passes without doing them (B5 reads only "not seen editing"; within the owner's honest-but-fallible ruling). No read-only command the replay admitted writes (first words: grep, head, cd, git log/status/diff/show/branch, cat, cut, ls, echo, tail, wc, find, jq).
- Q1 blocker plugins/pd/floor/tokens.py:111 — usage repeated across files is counted twice: a fork subagent's transcript (meta isFork, parentAgentId) replays its parent's lines with the same (message.id, requestId); over the 23 sessions, 25 such keys, 129,445 tokens counted twice (session 9ff7243d, agents aa0fc364 and its fork acdf2f82). B10: count usage once. D9's evidence ("no key appeared in two files") held only in its sample.
- Q2 blocker plugins/pd/floor/shell.py:21 — GIT_MERGE_TEXT `\bgit\s+(-C\s+\S+\s+)?merge\b` matches `git merge-base`, so every `git merge-base` in an active project is refused "merge: unreadable form", on any branch, task or not: 172 of the 11,615 real commands, and live (`git merge-base HEAD workitem/2026-12-04-hello` refused). pd's own Verify step runs `git merge-base HEAD <base>`.
- Q3 blocker plugins/pd/floor/checks.py:196 — a merge on base of a done task whose branch is checked out nowhere is refused "unreadable: record: [Errno 2] No such file or directory: .../task.md" (live, from a plain `git switch main && git merge`), naming no remedy; the same merge passed after `git worktree add`. The ordinary single-checkout flow can't merge. (qa@2026-12-03 22:24+08:00#Q3, now seen live.)
- Q4 warning plugins/pd/floor/shell.py:261 — merge text in an argument or heredoc (a grep pattern, a document written with cat <<EOF) is refused "merge: unreadable form": 177 of the real commands, by the contract's fail-closed rule (shape.md, merges).
- Q5 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:205 — with pd installed (globally, here), pd's commit hook refuses committing a floor task whose record directory isn't a full pd work item: `pd-lint --staged` requires README.md (## Now and ## Links) and log.md in <artifacts_root>/workitems/<id>/ (live). Inside a pd work item, task.md passes pd-lint (probed on this work item). Today's checks stay unchanged (B9), so a standalone floor task in a pd-installed repo needs a pd work item around it.
- Q6 note plugins/pd/floor/pd-floor:113 — `pd-floor settings` with no argument dies with a Python IndexError traceback, not the usage line.

## 2026-12-03 23:59+08:00 note
Q1 is wider than a fork's replay. Within one file, 802 of 6,736 multi-line responses in this project's transcripts carry usage that grows across their lines (output_tokens; Claude Code 2.1.301 and 2.1.302 only), the last line carrying the final figure. Counting a response's first line, as Measurement step 2 does, undercounts 830,837 of 59,395,792 tokens (1.40%); with the fork replays (129,445 counted twice), D9's evidence line "every repeat carried identical usage ... no key appeared in two files" doesn't hold beyond its sample. The faithful rule: one (message.id, requestId) is one response, counted once per session at each counter's largest value across its lines.

## 2026-12-03 23:59+08:00 phase verify -> design (back)
Reason: the replay and dogfood blockers need contract changes (qa@2026-12-03 23:56+08:00#Q1, #Q2, #Q3): Measurement's repeat rule (Q1), shell.merges' merge text pattern (Q2), checks.merge's record source (Q3). In the same edit, `pd-floor settings` defaults its floor dir (Q6) and `pd-floor result` names its verdict rule (qa@2026-12-03 22:24+08:00#Q5). The code lands in a new Task 12; merged tasks 1-11 and their cases stay.
Invalidates: D9's evidence line on repeats (shape.md:274), FactsStore's point fact (shape.md:370), Measurement step 2 (shape.md:399-400), shell.merges' text patterns, checks.merge's record read (shape.md:501), CommandLine's result and settings rows.

## 2026-12-04 00:13+08:00 note
Stamps corrected. The ten entries from decision@2026-12-03 23:42+08:00 to phase@2026-12-03 23:59+08:00 had first been written with stamps ahead of the clock (2026-12-04 00:05 to 01:21), though their commits (661fbd53 to 779814bf) landed 23:45 to 23:59 on 2026-12-03. Each now carries its real time: the owner's two answers at 23:42:43 and 23:43:54 (this session's transcript), the rest at their commit minute; the three phase entries at 23:46 take the -2 and -3 suffixes. Every reference in shape.md, plan.md, the README and backlog.md moved with them in the same commit.

## 2026-12-04 00:13+08:00 review design — codex (fallback: no)
Verdict: changes requested (1 blocker, 1 warning). Commit: 86c6b6bd.
Stage: production
Scope: one joint review of the contract edits and plan Task 12 (git diff 779814bf..86c6b6bd -- shape.md plan.md), after the Verify back-move.
- R1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:401 — Skipping store-wide repeats loses the task-session link that gap ownership reads (shape.md:425-426, tokens.py:150-151): a session holding only a replayed response for fresh plus an unreadable file reports its gap to unattributed only, so fresh's readout shows complete.
- R2 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:290 — No Task 12 case tells the largest-value-per-counter rule from keeping the latest line: (10, 5, 3, 7) then (2, 9, 1, 1) for one key gives 22 and cache 7 by the rule, 12 and 1 by the latest.

## 2026-12-04 00:16+08:00 review design scoped — codex (fallback: no)
Verdict: approved (0 blocker). Commit: 59045d25.
Stage: production
Scope: R1 and R2 of review@2026-12-04 00:13+08:00, against git diff 86c6b6bd..59045d25. R1 resolved: shape.md:371 adds the point's tasks, repeats included, and shape.md:427-429 reads them for gap ownership; plan.md:300 adds C11. R2 resolved: plan.md:299 adds C10, whose 22 and 7 tell per-counter maxima from first-line (18, 7) and latest-line (12, 1) counting. New in diff: none.
Closes: review@2026-12-04 00:13+08:00#R1, review@2026-12-04 00:13+08:00#R2

## 2026-12-04 00:16+08:00 phase design -> create-plan
The joint review above carried the planning checklist too, so it was the test-case review for Task 12.

## 2026-12-04 00:16+08:00 phase-2 create-plan -> implement

## 2026-12-04 00:32+08:00 run implement-tasks — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 2. Tokens: 22963 (the result's tokens, output tokens from budget.spent(); the harness counted 119126 subagent tokens, input included). Run: wf_48184e1d-ff2, resumed with tasks 1-11 as merged.
- task 12: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-12
  case_map: C1=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c1_a_response_counts_its_final_figures, C2=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c2_a_grown_response_counts_its_raise_across_readouts, C3=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c3_a_forks_replay_counts_once, C4=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c4_a_response_replayed_in_another_session_counts_once, C5=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c5_merge_subcommands_are_not_merges, C6=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c6_pr_merge_must_be_gh_first_two_words, C7=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c7_merge_reads_the_branchs_committed_record, C8=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c8_result_verdict_must_be_pass_or_fail, C9=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c9_settings_defaults_to_the_floor_dir, C10=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c10_each_counter_counts_at_its_largest, C11=plugins/pd/floor/tests/test_floor_replay_findings.py::test_c11_a_replaying_session_keeps_its_gaps_with_the_task; greens: none; skipped: none
  runs: first commit 698c811f adds only the test file: 13 tests, 13 failures (pd-proof first: fail). HEAD 59ff4ed8: 13 tests, 0 failures (pd-proof head: pass). Merged --no-ff as 5878cd78, no conflict; after the merge the merger re-ran tasks 1-12, all passing (1: 6 tests, 2: 14, 3: 52, 4: 24, 5: 23, 6: 38, 7: 47, 8: 25, 9: 24, 10: 5, 11: 1, 12: 13), pd-lint exit 0.

## 2026-12-04 00:32+08:00 phase implement -> verify

## 2026-12-04 00:37+08:00 note
Replays re-run at d9aa26f1 (Task 12 merged), scripts in agent_sandbox/2026-12-04/floor-verify/.
- Tokens (replay_tokens.py, its independent count rewritten to the new rule: one response per (message.id, requestId) store-wide, each counter at its largest value): 23 sessions, 419 files; all 9 task totals equal the independent count, a second readout changes none, no gaps. The per-task totals add up to 59,764,746, exactly the sum of every response's final figures, so each response counts once at its final values (qa@2026-12-03 23:56+08:00#Q1).
- Bash (replay_bash.py, 11,797 unique commands): `git merge-base` forms refused as merges 0 (was 172; qa@2026-12-03 23:56+08:00#Q2); `shell.read_only("git merge-base HEAD main")` true. Still refused: 186 with merge text inside an argument or heredoc (backlog 2026-12-04-floor-merges-merge-text-inside) and 60 merge forms the contract refuses by design (23 `gh pr merge <number>`, 1 another repository, the rest compound or unreadable forms).
- Readout cost: over these 23 sessions, a first readout takes 4.8s and a caught-up readout 6.6s, with a 1.19 MB store; the code at a2257df1 took 2.0s and 1.4s with 0.42 MB. tokens.py:77 rebuilds the whole seen map from the store for every file (_seen_so_far), and _catch_up re-reads the store after every file (tokens.py:156), so a readout grows with files times store size. Handed to verify-change as an assumption to judge.

## 2026-12-04 02:30+08:00 run verify-change — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 6. Tokens: 216600 (the result's tokens, output tokens from budget.spent(); the harness counted 554147 subagent tokens, input included). Cycles: 2. Flakes: none. Run: wf_1571f47b-5ca. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_1571f47b-5ca/journal.jsonl

## 2026-12-04 02:30+08:00 review verify — codex (fallback: no)
Verdict: changes requested (9 blocker, 1 note). Commit: f5716a9e.
Stage: production
- R1 blocker plugins/pd/hooks/hooks.json:111 — Failed Bash calls lose executor attribution, allowing an executor's own review to pass B5.
- R2 blocker plugins/pd/floor/guard.py:182 — An unreadable command disables the one-task-per-call check instead of failing closed.
- R3 blocker plugins/pd/floor/shell.py:265 — One recognized merge hides another unsupported merge in the same call.
- R4 blocker plugins/pd/hooks/hooks.json:85 — A timed-out or unstartable floor hook allows the protected tool call.
- R5 blocker plugins/pd/floor/tokens.py:116 — Malformed usage with a known task can report that task's total as complete.
- R6 blocker plugins/pd/floor/tokens.py:151 — Fallback sessions leak across repositories and contaminate their token totals.
- R7 blocker plugins/pd/floor/checks.py:168 — Successful checks that write non-ignored output can make every done-then-merge attempt fail.
- R8 blocker plugins/pd/floor/tokens.py:156 — Caught-up readouts perform avoidable quadratic work while holding the repository-wide facts lock (assumption confirmed as a production defect).
- R9 blocker plugins/pd/floor/record.py:155 — done reports success without setting done when the record omits status.
- R10 note plugins/pd/floor/tests/test_floor_scenarios.py:7 — The scenario suite still imports a private fixture helper.
Rejects: review@2026-12-04 02:30+08:00#R1 — the fixer: This needs a contract change, so I left it for the user to rule on. The Registration block in shape.md (about lines 523-528) pins the events to SessionStart, PreToolUse and PostToolUse. The cross-file invariant at about line 605 says hooks.json registers 'exactly the events and matchers `pd-floor settings` prints'. Fixing R1 means adding a PostToolUseFailure event to hooks.json, to SETTINGS_EVENTS in plugins/pd/floor/pd-floor, and to the guard dispatch at guard.py main. The change to the contract is: Registration also lists PostToolUseFailure, with the same Write|Edit|NotebookEdit|Bash matcher, and GuardDecision says it records edit facts like PostToolUse. The test fixture dispatch at tests/conftest.py (bash_call) would then send the real event for a nonzero exit. I did not check the claimed probe in R1.
Rejects: review@2026-12-04 02:30+08:00#R4 — the fixer: This needs a contract change, so I left it for the user to rule on. The Registration block in shape.md pins the registration to events and matchers, and `pd-floor settings` prints exactly that. Setting onFailure: block on both PreToolUse registrations changes the registration format that hooks.json and `pd-floor settings` must match. I also could not confirm that `onFailure` is a real Claude Code hook field. No file in this repo or in the local plugin cache defines it for hooks, and the claim cites docs I couldn't read. Please check the field against the hooks docs, then rule on a contract change that adds it to both registrations. Without a verified field, a test that a timeout cannot run a marker-writing call has no real mechanism to run against.

## 2026-12-04 02:30+08:00 qa
Commit: c3d52068
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps:
  Fix checks (red on the test commit, green after). Each was run in a detached scratch worktree with plugins/pd/.venv's pytest. Q8: `pytest plugins/pd -k test_r7` gives 2 failed (ImportError) at 62caf23f and 2 passed at e68e446e. Q12: at 5548be90 both q12 cases fail on `assert r.pre_exit == 2` (the call switched to beta); at fa492db5 they pass. Q11: red at 5548be90 and fa492db5 (`[] == Refused`), green at 599b2aaa. Q9: all 4 q9 cases red at 5548be90, fa492db5 and 599b2aaa (merge allowed, pre_stderr ''); green at c3d52068. At HEAD, q9, q11, q12 and r7 give 9 passed. QB1: the battery passes at HEAD ('751 passed in 683.42s', 'test-all: every suite passed', exit 0). Q8, Q9, Q11, Q12 and QB1 are dropped.
  Re-driven through the hooks at HEAD (copies of the previous QA pass's drivers are in scratchpad qa3/). flow_done_commit_merge B and flow_more B2 (edit before or after done in one call, the check writes the same path) now record an edit of a.py, and the merge is refused 'edit since done'. probe_adv B3 records gen.txt and is refused. probe_adv's R3 case (`git -C <main> --no-pager merge alpha && bash -c "git -C <main> merge beta"`) is refused 'merge: unreadable form', and main lacks beta. flow_shell's `git \<newline>switch` case is refused 'one task per call'.
  Since the shape criteria are met, B1 (why present) and B2 (DoD form): record.py is unchanged since f5716a9e; this pass's diff touches only checks.py, guard.py, shell.py and test_floor_review_fixes.py. Not re-probed. A why of 'x' and any 'a -> b' DoD line still pass, and nothing judges whether a why gives a reason or a DoD line is testable.
  B3 (no edit without a valid task): with a valid task, every Bash command is allowed. R2's text fallback now joins line continuations, so `git \<newline>switch` is refused. Deliberate obfuscation still passes through the hooks at HEAD: `g\it switch` and `git sw""itch` both switched to beta and wrote f. shape.md:24 puts forgery resistance out of scope. A trailing comment ending in a backslash is reported as Q15. The fast path still reads the hook process's cwd (Q3).
  B4 (done runs the checks itself): a check command such as `true` still passes, and nothing ties a command to the DoD cases it claims. Since c3d52068, a path a check writes is exempt only when its entries chain unbroken: PreToolUse, then each check, then PostToolUse. The entries are tree_paths [mtime_ns, size, status], so an edit that keeps size and mtime_ns would be invisible; that is not practical and was not probed. A commit after done still invalidates done (Q1, Q10).
  B5 (independence): unchanged. e2e_artifact.py at HEAD: exec-1, whose only writes are a check's outputs, is not an executor, so its assessment lifts the cap ('done after executor assessment: q: exit 1'). probe_adv at HEAD: when exec-1 really edits a.py, its assessment does not lift the cap, and an independent one does.
  B6 (merge): Q11's fix credits a read git merge only when GIT_MERGE_TEXT matches its unquoted words joined, not the source text. So quoting the command name brings the Q11 class back (scratchpad qa3/probe_qa3.py P2). From the alpha worktree, `"git" -C <main> merge -q alpha && bash -c "git -C <main> merge -q beta"` gave (0, 0) and main contained beta; the unquoted control was refused. shell.merges('"gh" pr merge alpha && bash -c "gh pr merge beta"') returns ['alpha']; the control returns Refused. This is the same obfuscation class as `g\it`, so it is listed here and not as an issue. Still open: base moves (Q5), --git-dir and nested --no-pager merges from a worktree (Q13), and merge text inside arguments (Q6). e2e_merge.py at HEAD: 4/4 merges of a done task are allowed.
  B7 (blind to phase and mode): covered only by the suite's [plain]/[workflow_fields] parametrization. Nothing shows that no other non-floor field is read.
  B8 (clean room): test_floor_standalone.py passed inside the battery. No real Claude Code session loaded the `pd-floor settings` block.
  B9 (installed pd): `git diff --stat $(git merge-base HEAD main) -- plugins/pd ':!plugins/pd/floor' ':!plugins/pd/hooks/floor-guard.sh' scripts validate.sh` lists only plugins/pd/hooks/hooks.json (+29) and plugins/pd/README.md (one line). Every pd suite in the battery passed (751 passed). The installed plugin-cache copy was not exercised. The pd commit hook's refusal of a standalone floor task (qa@2026-12-03 23:56+08:00#Q5) was not re-probed.
  B10 (tokens): tokens.py is unchanged this pass and only Q4 was re-probed. No real-transcript replay ran; the last was note@2026-12-04 00:37, before R5, R6 and R8. D9's known limit stands: gitBranch names the starting checkout.
  B11 (cap): driven at HEAD (probe_adv). The 4th done is refused with the cap. The executor's assessment doesn't lift it; an independent assessment does. Only done-check runs count as rounds, by design.
  B12 (log format): unchanged and not re-probed. e2e.py's 'owner log with unknown kind refused' passes at HEAD.
  Non-vacuity mutants. Guard mutant (guard._mixes_task_change searching the raw command, not shell.joined): killed, 3 failed of 289 in plugins/pd/floor. Merges mutant (both text counts in shell.merges on the raw command): survived, 289 passed (Q16). Task 12's mutants M1 to M4 were not re-run. R8 rewrote tokens._read_file and _catch_up, which M1 and M4 mutate, so their kill result is still unverified after R8.
  pd-lint on the work-item directory and `pd-lint --risk 57d81b3a..HEAD` both exit 0. `pd-lint --isolation 57d81b3a..HEAD` is still skipped ('isolation skipped: no source_paths/test_paths', exit 0).
  No live Claude Code session was driven. Every flow fed Claude Code-shaped JSON to plugins/pd/hooks/floor-guard.sh. Drivers: agent_sandbox/2026-12-03/floor-qa/e2e.py (34/35, the failure is Q3), e2e_artifact.py and e2e_merge.py. Also /private/tmp/claude-501/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/scratchpad/qa3/{flow_done_commit_merge,flow_more,flow_a4b,flow_shell,flow_worktree_merge,probe_adv,probe_q,probe_qa3,probe_p1,probe_join}.py. Mutants and the scratch worktrees ran beside the battery, which still passed.
  flow_more A4 (report.txt gitignored on the task branch only) is still refused 'edit since done'. That comes from the driver's setup (ignore rules differ between branches), not a realistic flow, as in the previous QA pass. Not pursued.
  qa@2026-12-03 22:24+08:00#Q7 (a symlinked tmp path duplicates a reopen fact) was not re-probed.
- Q1 warning plugins/pd/floor/guard.py:282 — Still open (same id as the previous QA pass at 62caf23f). When a Bash call moves HEAD on the same branch, every path in the commit becomes an edit fact by the committer, even when the edit was already observed before done. So committing the work after done refuses the merge with 'edit since done', even when the checks write nothing. Evidence: scratchpad qa3/probe_qa3.py P4 at c3d52068, all checks `true`: exec-1 edits a.py through Bash, `pd-floor done` passes, then `git add -A && git commit -qm done` goes through Bash. The facts after the status fact hold [('a.py', 'exec-1')]. From main, `git merge -q workitem/2026-01-01-alpha` returns (2, 'floor: 2026-01-01-alpha: edit since done').
- Q3 warning plugins/pd/floor/floor-guard.sh:11 — Still open (was qa@2026-12-03 22:24+08:00#Q6). The fast path runs `git rev-parse --show-toplevel` in the hook process's cwd, not the payload's cwd. Evidence: agent_sandbox/2026-12-03/floor-qa/e2e.py at c3d52068 prints 'FAIL fast path keyed to payload cwd, not hook process cwd :: (0, '')' and 'SUMMARY 34 / 35'.
- Q4 note plugins/pd/floor/tokens.py:155 — Still open. _read_file appends one point per known transcript file on every readout, even when nothing new was read, so the store grows with readouts times files. Evidence: scratchpad qa3/probe_q.py at c3d52068: with 4 registered transcripts, the store held 9, 13, 17 and 21 lines after four idle `pd-floor tokens` runs.
- Q5 note plugins/pd/floor/shell.py:140 — Still open. `git branch -f <base> <task>` and `git fetch . <task>:<base>` move the base branch onto a task that isn't done, and the merge check never sees them. Evidence: scratchpad qa3/flow_shell.py at c3d52068, from the alpha branch: both commands return (0, 0), and main then equals workitem/2026-01-01-beta, which is open.
- Q6 warning plugins/pd/floor/shell.py:278 — Still open (was qa@2026-12-03 23:56+08:00#Q4). Merge text inside an argument or a heredoc is refused 'merge: unreadable form'. Backlog item 2026-12-04-floor-merges-merge-text-inside tracks it. Evidence: scratchpad qa3/probe_q.py at c3d52068: shell.merges('grep -n "git merge" log.md', ...) and the `cat > notes.md <<EOF ... gh pr merge x ... EOF` command both return Refused(part='merge: unreadable form').
- Q7 note plugins/pd/floor/guard.py:317 — Still open (was qa@2026-12-03 22:24+08:00#Q27). main() calls json.load(sys.stdin) outside the guard's error handling. On unparsable hook input, stderr carries a raw Python traceback before 'floor: no task: guard failed (exit 1)'. Evidence: scratchpad qa3/probe_q.py sent a truncated PreToolUse Bash payload to plugins/pd/hooks/floor-guard.sh. It exited 2, and stderr ended "json.decoder.JSONDecodeError: Expecting ',' delimiter: line 1 column 171 (char 170)" then 'floor: no task: guard failed (exit 1)'.
- Q10 blocker plugins/pd/floor/guard.py:282 — Still open from the previous QA pass, and not in this pass's fix list. A check's non-ignored output is still uncommitted after done. Committing with `git add -A && git commit` through Bash, in a later call or in the same call as done, charges that output as an edit after done, and every merge is refused. So R7 doesn't hold in the natural flow. Evidence: At c3d52068, check `date +%s%N > report.txt`. (1) scratchpad qa3/flow_done_commit_merge.py case A: done passes. The facts after the status fact are [status, write, edit report.txt]. `git merge` from main returns (2, 'floor: 2026-01-01-alpha: edit since done'). (2) qa3/probe_qa3.py P3: one call `pd-floor done && git add -A && git commit -qm done` records the edit [report.txt], and the merge is refused the same way. Controls: committing only the record (qa3/flow_more.py A3) and gitignoring report.txt on main (qa3/flow_a4b.py) both merge (0, 0).
- Q13 warning plugins/pd/floor/shell.py:237 — Still open. Two merges into base issued from a task worktree are never checked. (1) _git_merge reads the checked-out branch in cwd or -C, ignoring --git-dir and --work-tree. (2) A nested `git -C <dir> --no-pager merge` matches neither the read forms nor GIT_MERGE_TEXT. Evidence: scratchpad qa3/flow_worktree_merge.py at c3d52068, from the alpha worktree, with beta open and no record. `git --git-dir=<main>/.git --work-tree=<main> merge -q <beta>` gives (0, 0) and main moves. `bash -c "git -C <main> --no-pager merge -q <beta>"` gives (0, 0) and main moves. Plain `git -C <main> merge` and top-level `--no-pager` are refused 'unreadable: record: ...'.
- Q14 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:475 — Still open, and wider now. Code changed behavior that shape.md's contracts pin, and shape.md was not updated: R2, R3, R7 and R9, and in this pass Q9's chain exemption, Q11's per-form credit and Q12's line-continuation joining. CommandReading still pins `\bgh\s+(.*\s)?pr\s+merge\b` and refusal only when 'no top-level command of either form is found'. The PostToolUse Bash line (shape.md:538 area) doesn't exempt check-written paths. The run fact's `wrote` map is pinned nowhere. done(task_ref) lists no missing-status refusal. Evidence: `git log f5716a9e..HEAD -- docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/` is empty. shell.py:20 uses `\bgh\s+(?:(?!\bgh\b).)*?\bpr\s+merge\b`. shell.py:260-279 counts occurrences over joined(command). guard.py:258-264 (_check_output) and guard.py:285-287 filter check outputs. guard.py:164 adds the TASK_CHANGE_TEXT fallback. checks.py:164-165 writes the wrote map.
- Q15 warning plugins/pd/floor/shell.py:38 — New. _prepare joins a backslash-newline even inside a comment, and shlex runs with commenters='', so a `#` comment is read as ordinary words. Bash does not continue a comment across a trailing backslash. So `echo ok # note \<newline>git switch <beta> && echo x > f` is parsed as one echo command, and the task switch is never seen. This predates this pass: 62caf23f and 599b2aaa give the same (0, 0). It is the Q12 class, line continuation with a comment, which Q12's fix doesn't cover. Evidence: At c3d52068, shell.simple_commands(v) returns [['echo','ok','#','note','git','switch','-q','workitem/2026-01-01-beta'], ['echo','x']]. Bash confirms the next line runs: `bash -c $'echo one # note \\\necho two'` prints one and two. Through the hooks, scratchpad qa3/probe_qa3.py P1 on alpha with a valid record: (0, 0), the branch becomes workitem/2026-01-01-beta (no record), and f is written. The same call with a `$(pwd)` substitution (unreadable, so the text fallback runs) is refused 'one task per call'.
- Q16 warning plugins/pd/floor/shell.py:277 — New. Q12's fix made shell.merges count GIT_MERGE_TEXT and GH_MERGE_TEXT over joined(command), but no test fails when that joining is removed. test_q12's merge assertion goes through the parsed top-level path. The only guard on a nested merge split by a line continuation is therefore untested. Evidence: In a scratch worktree at c3d52068, replacing both `finditer(joined(command))` with `finditer(command)` leaves plugins/pd/floor at 289 passed (the mutant survives). Driven at HEAD (scratchpad qa3/probe_join.py), from main with beta open: `bash -c "git \<newline>merge -q <beta>"` is refused 'merge: unreadable form' and main doesn't move. Under the mutant, shell.merges returns [], so the hook would allow it. The guard's joined() call site, by contrast, is covered: that mutant kills 3 tests.
Rejects: qa@2026-12-04 02:30+08:00#Q10 — the fixer: Fixing this needs a contract change, which is yours to rule on. shape.md:224 (D5) pins 'every path in `git diff --name-only -z <HEAD before> <HEAD after>` when HEAD moved' as an edit. shape.md:560 (Judgement guard, PostToolUse Bash) pins 'observed paths that differ from pending/<tool_use_id>, or that the moved HEAD's diff lists -> edit facts'. guard.py's post_bash applies exactly that rule. So when `git add -A && git commit` runs after done, the uncommitted report.txt is charged as an edit, and so is a.py, which was edited and observed earlier (Q1). shape.md:223 ('every path whose entry or stamp differs') also counts a status-only change, such as `git add` turning '??' into 'A ', as an edit. Re-ran qa2/flow_done_commit_merge.py at c3d52068: cases A and A2 are still refused 'edit since done'. Proposed contract change, closing Q1 and Q10 together: (1) a path whose entry changes only in its git status, with mtime and size unchanged, is not an edit; (2) a path that the moved HEAD's diff lists is not an edit when its mtime and size match the PreToolUse snapshot and it is clean after the call, because the commit recorded content already in the tree, which was charged or exempted when it was written. Neither rule should be implemented until shape.md D5 and line 560 say so. They belong with Q14's update for R7's exemption.
Fixed: R2 by 72c98387 — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r2_an_unreadable_task_changing_call_is_refused
Fixed: R3 by 093248d0 — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r3_an_unreadable_merge_beside_a_readable_one_is_refused
Fixed: R5 by 3a335189 — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r5_malformed_usage_of_a_known_task_keeps_that_task_incomplete
Fixed: R6 by 3bfb89b1 — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r6_a_fallback_session_counts_only_in_its_own_repository
Fixed: R7 by 62caf23f — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r7_files_a_check_command_writes_are_not_edits_since_done
Fixed: R8 by 3b5db513 — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r8_a_caught_up_readout_reads_the_store_once (store reads on a caught-up readout: 42 before, 1 after)
Fixed: R9 by 2a2f8bca — plugins/pd/floor/tests/test_floor_review_fixes.py::test_r9_done_refuses_a_record_without_a_status_line
Fixed: QA's own pass-internal findings Q8 (e68e446e), Q12 (fa492db5), Q11 (599b2aaa), Q9 (c3d52068): test_floor_review_fixes.py::test_r7_files_a_check_command_writes_are_not_edits_since_done for Q8 (it now imports FLOOR_DIR at module level, so the battery's other conftest can't shadow it), test_q12_a_line_continuation_hides_no_task_change_or_merge, test_q11_a_nested_merge_beside_a_no_pager_merge_is_refused, test_q9_an_edit_beside_done_in_one_call_is_still_an_edit_since_done; QA no longer reports them.
Fixed: qa@2026-12-03 23:56+08:00#Q1 by 59ff4ed8 — plugins/pd/floor/tests/test_floor_replay_findings.py::test_c3_a_forks_replay_counts_once, test_c4_a_response_replayed_in_another_session_counts_once (and the replay at d9aa26f1, note@2026-12-04 00:37+08:00: totals equal every response's final figures)
Fixed: qa@2026-12-03 23:56+08:00#Q2 by 59ff4ed8 — plugins/pd/floor/tests/test_floor_replay_findings.py::test_c5_merge_subcommands_are_not_merges (replay: 0 merge-base refusals, was 172)
Fixed: qa@2026-12-03 23:56+08:00#Q3 by 59ff4ed8 — plugins/pd/floor/tests/test_floor_replay_findings.py::test_c7_merge_reads_the_branchs_committed_record
Closes: review@2026-12-04 02:30+08:00#R2, review@2026-12-04 02:30+08:00#R3, review@2026-12-04 02:30+08:00#R5, review@2026-12-04 02:30+08:00#R6, review@2026-12-04 02:30+08:00#R7, review@2026-12-04 02:30+08:00#R8, review@2026-12-04 02:30+08:00#R9, qa@2026-12-03 23:56+08:00#Q1, qa@2026-12-03 23:56+08:00#Q2, qa@2026-12-03 23:56+08:00#Q3

## 2026-12-04 02:39+08:00 qa
Commit: 3004065f
Scope: the replays re-run on the code verify-change left (the last ran at d9aa26f1, before R2, R3, R5-R8, Q9, Q11 and Q12 changed reading, refusing and counting), and live probes of the two rejected hook findings. Scripts in agent_sandbox/2026-12-04/floor-verify/ (replay_bash.py now also runs guard._mixes_task_change); probe drivers in this session's scratchpad (qa3/probe_cd.py, hookprobe/, hookprobe2/).
Criteria gaps: B10 holds on real data at HEAD: 23 sessions, 425 files, every task's total equals the independent count, a second readout changes none, no gaps, and the totals add up to 61,278,918, the sum of every response's final figures. A caught-up readout takes 0.30s (was 6.6s at d9aa26f1, review@2026-12-04 02:30+08:00#R8), though the store reached 3.68 MB after 19 readouts (Q4 of qa@2026-12-04 02:30+08:00). Bash replay (12,125 unique real commands): no crash; merge refusals 268, of which 202 have no top-level merge (merge text in an argument or heredoc, backlog 2026-12-04-floor-merges-merge-text-inside).
Probes, Claude Code 2.1.335, `claude -p --model haiku` in scratch repositories with one project hook each: (1) `echo one > a.txt; false` fired PostToolUseFailure and no PostToolUse, so the floor never sees that call's edit (review@2026-12-04 02:30+08:00#R1 holds). (2) a PreToolUse hook sleeping past its 2s timeout: without `onFailure` the call ran (file created); with `"onFailure": "block"` it was refused (file absent). (3) a PreToolUse hook whose executable is missing: without `onFailure` the call ran; with `"onFailure": "block"` it was refused. So the field exists on command hooks and closes review@2026-12-04 02:30+08:00#R4's hole; the fixer's "could not confirm the field" is answered.
- Q1 blocker plugins/pd/floor/guard.py:184 — "one task per call" refuses 5,674 of the 12,139 unique real Bash commands (46.7%) in a project with the floor on, a valid task included. Parsed: 3,260, of which 2,702 change the task only by a `cd` into the call's own repository (`cd /Users/terry/projects/pedantic-drip && git fetch …`). Unparsable (a `$(...)` substitution, mostly): 2,414, refused by R2's text fallback (72c98387) whenever `cd` appears; 1,543 of them start `cd <this repository> &&`. Through the hook (qa3/probe_cd.py, task alpha valid): `cd <repo> && echo x > f`, `cd <repo> && python3 -c 'print(1)'` and `cd <repo> && B=$(git rev-parse HEAD); echo $B` are refused "one task per call"; `echo x > g` and `cd <repo> && git status --short` pass. The parsed half is D6 as written (shape.md:246: a `cd` shares a call only with read-only commands), in since Task 7 (536f218d); no review or QA pass replayed it. The base branch refuses none of these.

## 2026-12-04 09:06+08:00 decision
Q: Hard stop: four blockers remain after verify-change pass 2, each needing a contract change: review@2026-12-04 02:30+08:00#R1 (a failing Bash call fires PostToolUseFailure, unregistered), #R4 (a hook that times out or can't start lets the call run), qa@2026-12-04 02:30+08:00#Q10 (committing after done counts as an edit), and qa@2026-12-04 02:39+08:00#Q1 (one task per call refuses 46.7% of real commands). Most findings across both passes come from one cause, the floor misreading Bash commands. How should Verify proceed?
A (user, verbatim): "Fix all four, pin limits (Recommended)"
The option chosen: one back-move to design fixing all four with the smallest rule changes, and a contract line naming the command forms the floor reads, refuses and leaves out; one new task; then Verify pass 3, in which a misread command form outside the pinned limits goes to the backlog instead of blocking. R1: register PostToolUseFailure like PostToolUse; a call with no Post event at all reaches the facts as drift, a stated limit. R4: "onFailure": "block" on the PreToolUse registrations. Q10: a commit that records files unchanged since the call began is not an edit. D6: a cd that keeps the call in its own worktree, or leaves every git tree, is not a task change; an unparsable command is refused for git switch or checkout text, not for cd. The four stay open until a QA entry reports each fix.

## 2026-12-04 09:06+08:00 phase verify -> design (back)
Reason: the owner's ruling above changes contracts: Registration (PostToolUseFailure, onFailure), GuardDecision (the failure event), D5 and the PostToolUse Bash rule (a commit of unchanged files), D6, shell.changes_task and the PreToolUse Bash rule (cd and file-restoring checkout). In the same edit the contracts catch up with the fixes verify-change made without a shape.md change (qa@2026-12-04 02:30+08:00#Q14: R2, R3, R7, R9, Q9, Q11, Q12), and shell.py's contract names the forms read, refused and left out.
Invalidates: D5 (shape.md:222-224), D6 (shape.md:246), CommandReading (shape.md:450-483), checks.done (shape.md:499-508), Registration and GuardDecision (shape.md:523-540), the PreToolUse and PostToolUse Bash rules (shape.md:549-564), the done-then-merge Test strategy line (shape.md:647).

## 2026-12-04 10:36+08:00 review design — codex (fallback: no)
Verdict: changes requested (5 blocker). Commit: 475a29aa.
Stage: production
Scope: one joint review of the contract edits and plan Task 13 (git diff a915c72b..475a29aa -- shape.md plan.md backlog.md), after the second Verify back-move. Codex's ids JR1-JR5 are R1-R5 here. Codex confirmed PreToolUse onFailure blocking against https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails, and kept the pinned left-out forms as limitations, not blockers.
- R1 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:224 — equal mtime and size don't establish unchanged content: an equal-length `cp -p` with the same timestamp, then a commit, is exempted, so content done never checked could merge and the copier gets no edit fact.
- R2 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:249 — `git worktree add /tmp/new-beta workitem/2026-01-01-beta && cd /tmp/new-beta && echo x > f` passes the cd rule (nearest existing directory outside git) and edits beta's tree unchecked.
- R3 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:571 — a failed Write, Edit or NotebookEdit dispatched as PostToolUse records an edit though nothing changed, so a reviewer whose write failed loses independence.
- R4 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:314 — C3(b), done and commit in one call, contradicts D5 as written: report.txt has no PreToolUse entry, so the chain breaks and the HEAD-diff exemption keeps it an edit.
- R5 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/plan.md:305 — four events break Task 8's test_floor_cli.py::test_c4_settings (exactly three events), which Task 13 neither lists nor runs.
Rejects: review@2026-12-04 10:36+08:00#R1 — the conductor: D5's first bullet observes every Bash edit by stamp, so an equal-stamp, equal-size overwrite was already invisible as an edit before this change (uncommitted, it never becomes an edit fact, and a later commit is the only second chance); verify-change's QA recorded the same limit as impractical and unprobed (qa@2026-12-04 02:30+08:00, Criteria gaps, B4). Content identity would mean a hash of every listed path at every snapshot. Proposed: state it as D5's limit ("Observed by stamp", shape.md, in this commit), a contract wording change for the owner.

## 2026-12-04 10:42+08:00 review design scoped — codex (fallback: no)
Verdict: changes requested (1 new blocker). Commit: 51f35719.
Stage: production
Scope: cycle 2, R1-R5 of review@2026-12-04 10:36+08:00 and the edit that answered them (git diff 475a29aa..51f35719 -- shape.md plan.md). R2-R5 resolved: shape.md:253 and plan.md:319 (an existing cd target; git worktree add keeps every cd a task change; the new-gamma case); shape.md:575 and plan.md:312 (failed file tools record nothing); shape.md:224 (C3(b) chains); plan.md:305-313 (test_c4_settings in Task 13). Carried: review@2026-12-04 10:36+08:00#R1 not resolved, because the stated limit was broader than D5's rule: a clean path overwritten with an equal stamp is still charged, only an already-listed path escapes; narrowed in the answer to this entry, and its Rejects line stands for the owner.
- R6 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:224 — an executor's edit committed before a done check in the same call chains "clean" -> "clean" (PreToolUse, then the check's before) and goes uncharged: `printf 'value = 123\n' > a.py && git add a.py && git commit -qm edit && pd-floor done && git add -A && git commit -qm done`, with a unit check appending to a.py.
Closes: review@2026-12-04 10:36+08:00#R2, review@2026-12-04 10:36+08:00#R3, review@2026-12-04 10:36+08:00#R4, review@2026-12-04 10:36+08:00#R5

## 2026-12-04 10:46+08:00 review design scoped — codex (fallback: no)
Verdict: changes requested (1 new blocker). Commit: 1234c377.
Stage: production
Scope: cycle 3 (the last), review@2026-12-04 10:42+08:00#R6 and the stamp limit's wording, against git diff 51f35719..1234c377 -- shape.md plan.md. R6 resolved: shape.md:224 compares HEAD blobs, shape.md:533 records both heads, plan.md:317 adds the exact case. The stamp limit's wording now matches D5 (shape.md:229); review@2026-12-04 10:36+08:00#R1's Rejects line stands for the owner.
- R7 blocker docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:224 — the clean-to-clean link compares blobs only, so a committed mode change passes: `chmod +x a.py && git add a.py && git commit -qm mode && pd-floor done && git add -A && git commit -qm done` (core.filemode=true, a writing check) leaves rev with no edit fact. Probe (git 2.54.0): commit 91a69d3d changes plugins/pd/hooks/pd-stop-gate.sh 100644 -> 100755 with the same blob 6dd35bf0, and git diff lists the path.
Closes: review@2026-12-04 10:42+08:00#R6

## 2026-12-04 10:46+08:00 capped
Deferred:
- the Task 13 joint review's blocker R7 (review@2026-12-04 10:46+08:00) after three review cycles (5, then 1 new plus the carried stamp limit, then 1 new); each cycle's answer to D5's chain rule raised the next cycle's finding in the same rule: a status-only exemption, then a clean-to-clean link, then the identity that link compares. review@2026-12-04 10:36+08:00#R1 (equal-stamp overwrite of an already-listed path) waits on the owner's ruling on its rejection. Frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups: none
Decisions: none
Assumptions: none

## 2026-12-04 11:00+08:00 note
**Independent assessment at the Task 13 review cap** by Codex (codex-rescue, gpt-6-astra at xhigh), a fresh instance that neither wrote nor reviewed the contracts or plan, at the frozen commit 578e4915. It read the roadmap's cap rule, shape.md, plan.md, the three review entries, the diffs between cycles and guard.py, facts.py and checks.py.
- **Residue class:** D5's exception lost provenance when it chained observations across different HEADs: a path absent from git status was treated as equal to another clean observation though the revision changed, and each repair rebuilt that equality from a less incomplete path identity (a clean marker, then a blob), so executor changes kept disappearing into the check-output exception.
- **Proposed operation:** revise. The exception holds only when both HEADs of every done-command run in the call equal the PreToolUse HEAD; otherwise every candidate stays an edit. Within one revision the stamp chain stands; no blob or tree-entry comparison. A commit after all checks, in the call or later, still needs no new edit fact (C3, C4); a commit before or during the checks, even an empty one or a mode change, keeps the edits (deliberately conservative). The run fact records heads for every command run; the snapshot contract names head, branch, paths and record. Task 13 gains checks.py, cases C13 (the mode change) and C14 (an empty commit before or as a check), and the standalone copy in its proof.
- **Invariants:** tasks 1-12 merged; C1-C12 and the review-fix regressions kept; B1-B12, the trust model and the owner's ruling unchanged; review@2026-12-04 10:36+08:00#R1's rejection and the "Observed by stamp" paragraph untouched for the owner.

## 2026-12-04 11:00+08:00 decision
answers: capped@2026-12-04 10:46+08:00
Q: which operation settles the Task 13 review's cap?
A (conductor): applied as the independent assessor proposed (note above): revise, with its exact text for D5's Bash bullets, FactsStore's run row and snapshot line, checks.done step 4, the PostToolUse Bash rule, and Task 13's files, uses, C13 and C14. Two mechanical departures: its proof requirement went into Task 13's intro rather than a `- proof:` field, which pd-lint reserves for `green-only (<reason>)` (plugins/pd/scripts/pd-lint:333-338), with test_floor_standalone.py added to the proving command; and D5's last bullet cites the cap, so the shape blob is ac095db3, not the 34b9c095 it computed. There's no owner approval step, per decision@2026-12-03 12:07+08:00 in the roadmap; Task 13's red-first proof and Verify pass 3 are the control.
Closes: review@2026-12-04 10:46+08:00#R7

## 2026-12-04 13:05+08:00 decision
Q: Hard stop: should the floor accept a stated blind spot, or hash file contents? (review@2026-12-04 10:36+08:00#R1: an overwrite of an already-listed path keeping its mtime_ns and size is invisible, and committing it after done now passes too)
A (user, verbatim): "State the limit (Recommended)"
The rejection is accepted: D5's "Observed by stamp" line stays, and no content hash is added.
Closes: review@2026-12-04 10:36+08:00#R1

## 2026-12-04 13:05+08:00 phase design -> create-plan
The joint review above (three cycles and the assessment at its cap) carried the planning checklist too, so it was the test-case review for Task 13.

## 2026-12-04 13:05+08:00 phase-2 create-plan -> implement

## 2026-12-04 14:01+08:00 run implement-tasks — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 2. Tokens: 85624 (the result's tokens, output tokens from budget.spent(); the harness counted 175108 subagent tokens, input included). Run: wf_365038e8-34f, with tasks 1-12 as merged.
- task 13: merged, proof pass, cycles 0, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-13
  case_map: C1=test_floor_verify_rulings.py::test_c1_a_failing_bash_call_still_records_its_edit, C2=test_floor_installed_pd.py::test_c1_hooks_json_registers_what_settings_prints + test_floor_cli.py::test_c4_settings, C3=test_floor_verify_rulings.py::test_c3_committing_after_done_leaves_the_task_mergeable, C4=test_floor_verify_rulings.py::test_c4_work_committed_after_done_merges, C5=test_floor_verify_rulings.py::test_c5_a_partial_commit_still_charges_what_done_never_checked, C6=test_floor_verify_rulings.py::test_c6_a_head_move_that_rewrites_a_clean_file_is_an_edit, C7=test_floor_verify_rulings.py::test_c7_a_cd_that_stays_in_the_call_or_leaves_every_git_tree_runs, C8=test_floor_verify_rulings.py::test_c8_a_cd_that_may_land_in_another_task_is_refused, C9=test_floor_verify_rulings.py::test_c9_a_restoring_checkout_is_not_a_task_change, C10=test_floor_verify_rulings.py::test_c10_an_unreadable_call_is_refused_only_for_a_branch_change (and test_floor_review_fixes.py::test_r2 narrowed), C11=test_floor_verify_rulings.py::test_c11_a_split_merge_inside_a_script_is_unreadable, C12=test_floor_verify_rulings.py::test_c12_an_edit_committed_before_the_check_in_the_same_call_is_charged, C13=test_floor_verify_rulings.py::test_c13_a_file_mode_commit_before_the_check_is_charged, C14=test_floor_verify_rulings.py::test_c14_any_head_move_before_the_checks_ends_the_exemption; greens: the 73 existing tests of test_floor_cli.py, test_floor_installed_pd.py and test_floor_review_fixes.py that passed at the first commit (listed in agent_sandbox/junit/task-13-first.xml); skipped: none
  runs: first commit a2a58f94 changes only files under plugins/pd/floor/tests (pd-lint --isolation warned only "isolation skipped: no source_paths/test_paths"); agent_sandbox/junit/task-13-first.xml: 93 tests, 20 failures, 0 errors, the 20 new Task 13 tests failing as tests (pd-proof first ok). HEAD 9387bd2e: agent_sandbox/junit/task-13-head.xml, 93 tests, 0 failures (pd-proof head ok); later commits touch none of the first commit's test files. Merged --no-ff as a803a610, no conflict; after the merge the proofs of tasks 1-13 each passed (agent_sandbox/junit/after13-task-<n>.xml, 0 failures); pd-lint printed nothing; git status clean.

## 2026-12-04 14:03+08:00 note
**Bash replay at Task 13's merge (a803a610)**, for qa@2026-12-04 02:39+08:00#Q1, before Verify pass 3. `python3 agent_sandbox/2026-12-04/floor-verify/replay_bash.py ~/.claude/projects/-Users-terry-projects-pedantic-drip` (now calling guard._mixes_task_change(command, cwd, root) with this checkout as both; output replay_bash_task13.out): 14,445 Bash commands, 12,359 unique, 0 crashes. One task per call refuses 1,034 (8.4%): 427 unreadable with branch-change text, 607 parsed; at 3004065f it refused 5,674 of 12,139 (46.7%). By cause (classify_refusals.py, output classify_refusals.out; a call can have several): 336 cd into a directory missing now (old scratchpads, which existed when the command ran, so a live call would mostly be allowed), about 120 a git branch change, about 155 a cd into another git tree or to a variable, glob or `-`. Every one is a form shape.md's D6 and Limits pin as refused. Read live, the rate would be about 700 of 12,359 (5.7%), an estimate since the missing directories can't be checked.

## 2026-12-04 14:03+08:00 phase implement -> verify

## 2026-12-04 17:31+08:00 run verify-change — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 8. Tokens: 245350 (the result's tokens, output tokens from budget.spent(); the harness counted 622391 subagent tokens, input included). Cycles: 3. Flakes: none. Run: wf_3695ac67-1f8. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_3695ac67-1f8/journal.jsonl.

## 2026-12-04 17:31+08:00 review verify — codex (fallback: no)
Verdict: changes requested (4 blocker, 1 warning, 1 note). Commit: 79dac98c.
Stage: production
- R1 blocker plugins/pd/floor/guard.py:192 — Supported nested shell commands still refuse a cd that stays in the current worktree. At HEAD, _mixes_task_change returns false for `cd . && echo x > f`, but true for both `bash -c 'cd . && echo x > f'` and `eval 'cd . && echo x > f'`. The i >= outer condition prevents every nested cd from receiving D6's exemption. These forms are explicitly Read by shape.md:505, and D6's exemption at shape.md:251 does not exclude them. Task 13 C7's test at tests/test_floor_verify_rulings.py:208 covers only top-level cd. Apply the exemption within supported scripts and add nested positive controls.
- R2 blocker plugins/pd/floor/guard.py:63 — A failed HEAD read becomes an empty snapshot value instead of refusing the Bash call. shape.md:393 requires failed snapshot HEAD reads to be Unreadable. Fault injection making only the HEAD read fail produced PreToolUse exit 0 and a saved head of ''. The checks.done path validates this read at checks.py:123-128, but the hook snapshot does not. This can admit work without the revision observation needed for subsequent committed-edit detection. Reject failed or empty HEAD reads here and add a hook regression; the corrupt-index test at tests/test_floor_guard.py:304 does not cover this failure.
- R3 blocker plugins/pd/floor/tokens.py:69 — Unreadable subagent directories silently produce complete token totals. _session_files suppresses traversal errors and returns only the files it discovered. With a readable main transcript containing one token and subagent traversal raising PermissionError, an in-memory probe returned total=1 and gaps=[], falsely reporting completeness despite inaccessible reports. This violates B10 at shape.md:118. Task 5 C5, tests/test_floor_tokens.py:114, makes an already-discovered file unreadable, so it misses directory-discovery failure. Record a session-associated gap when transcript discovery is incomplete.
- R4 blocker plugins/pd/floor/tokens.py:244 — Updating token usage can destroy the entire task record when writing fails. Path.write_text opens task.md with truncation before writing its replacement. An ENOSPC fault-injection probe left only eight characters of the original record; RecordUnreadable was raised without restoring it. The same destructive replacement occurs at checks.py:183 and pd-floor:78. Existing unreadable-record tests fail before truncation and cannot catch this. Write a complete replacement safely before replacing the original, and test preservation on write failure.
- R5 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/log.md:964 — The reported first-commit green-test inventory misclassifies 29 Task 13 cases. task-13-first.xml contains 73 greens, but only 44 belong to the three existing suites named here: CLI 24, installed-pd 3, review-fixes 17. The remaining 29 belong to test_floor_verify_rulings, including both C13 parameters and two C14 parameters. Correct the inventory so the required scrutiny includes the actual already-green cases.
- R6 note plugins/pd/floor/tests/test_floor_verify_rulings.py:12 — Tests still import private fixture helpers. This suite imports _tool_use_id; tests/test_floor_scenarios.py:7 also imports _task. Both violate the no-private-import rule. Expose these through public fixtures or public helper names.
R5 checked (conductor): agent_sandbox/junit/task-13-first.xml holds 73 greens, 44 in the three existing suites (CLI 24, installed-pd 3, review-fixes 17) and 29 in test_floor_verify_rulings.py, so the run entry at 14:01 misstated them. The 29 are must-not cases the old, conservative code already refused or charged: C5 2, C6 2, C8 18, C11 1, C12 2, C13 2 and C14's two (b) parameters; their positive controls C3, C4, C7, C9 and C14 (a) were red, and QA's mutants M1, M3 and M9 (qa@2026-12-04 17:31+08:00 below, first run) are killed by C12-C14.

## 2026-12-04 17:31+08:00 qa
Commit: a580ecb5
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps:
  Carried blockers, from this run's first QA pass at 79dac98c (journal line 5): qa@2026-12-04 02:30+08:00#Q10 fixed through the hooks (flow_done_commit_merge A and A2, probe_qa3 P3 and P4, flow_more A3, qa_run1 case 3 leave no edit fact after done and the merge passes; the negative controls B, B0, B2, probe_adv B3 and qa_run1 cases 5 and 5c are still refused 'edit since done'; mutants M1, M3, M9 killed by C12-C14, C5, C3). qa@2026-12-04 02:39+08:00#Q1 fixed: probe_cd.py allows all 5 forms pass 2 refused; replay 12,427 unique commands, 1,038 refused (8.4%), 0 crashes; mutants M4, M5 killed by C8. review@2026-12-04 02:30+08:00#R1 fixed: a reviewer's failing `echo x >> a.py; false` through PostToolUseFailure records edit (a.py, rv9) and done is refused 'rev: independence'; a failed Edit records nothing; mutant M2 killed by C1. review@2026-12-04 02:30+08:00#R4 fixed in the registration: `pd-floor settings` and hooks.json put "onFailure": "block" only on PreToolUse and register PostToolUseFailure with the same matcher; the live refusal on timeout or a missing executable is restated from qa@2026-12-04 02:39+08:00 (Claude Code 2.1.335), not re-probed.
  Battery at a580ecb5: exit 0, '835 passed in 959.63s', 'test-all: every suite passed'. Log: /private/tmp/claude-501/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/scratchpad/qa6/battery.log. It ran alongside the probes, the replay and the mutant runs. B9's unchanged-tests proof re-run: `git diff --quiet $(git merge-base HEAD main) -- plugins/pd/hooks/tests plugins/pd/scripts/test-phase-gate.sh` exits 0. HEAD and `git status --short` were the same after the battery as before it (clean).
  Red-green proof for the Q11 and Q12 fixes, run in detached scratch worktrees that have since been removed. Command: `pytest floor/tests/test_floor_verify_rulings.py -k 'q11 or q12'`. At 950375c4: 16 failed, each 'assert (0 == 2)' with pre_exit=0 and ran=True, the findings' symptom. The two CDPATH cases printed beta's worktree as stdout. At a580ecb5: 16 passed (scratchpad/qa6/redgreen_red.out, redgreen_fix.out). Both fixes hold for the cases they test, so Q11 and Q12 are dropped. Q12's class is still open: the fix itself added a new instance (new Q16) and a new crash (new Q14).
  Q11/Q12 probes re-driven at HEAD (scratchpad/qa6/probe_sep.out, probe_new.out): S1 to S5, L1 and L2 are each refused 'one task per call', and so are the controls. L3 (`bash -ec`) still runs (Q13). N5 (`cd docs && eval 'cd ..' && cd sub`), which runs entirely in alpha's own tree and ran in the last QA pass, is now refused. That is new Q15.
  Real-command replay (scratchpad/qa6/replay_mix.py) ran guard._mixes_task_change over 12,666 unique Bash commands from this project's transcripts, with the main checkout as cwd and root. a580ecb5 refuses 1,055 and 2b6d5a39 refuses 1,054. The only difference is one StopIteration crash (Q14). No corpus command hits Q15's chained-cd pattern.
  Flows across tasks re-driven at HEAD. Each output matches the last QA pass's scratchpad/qa5/*.out (0 diff lines after masking temp paths): qa_run1.py, qa_run1_b.py, qa_run1_d.py, e2e.py (34/35, the one FAIL is Q5), e2e_merge.py, qa4/probe_order.py, qa4/probe_r2_write.py, qa3/probe_adv.py and qa3/flow_done_commit_merge.py. Outputs are in scratchpad/qa6/.
  Q12's class beyond the tested cases is unchanged from 2b6d5a39 and 950375c4 (scratchpad/qa6/probe_qa6.out and probe_qa6_950.out). The guard judges the filesystem as it is at PreToolUse, which is what D6 pins ('an existing directory at PreToolUse'), and it rejects re-deriving between parts. So a call that changes the filesystem before its cd goes where bash goes, not where the guard looked. Every result below was the same at 950375c4: - R1, `mv docs docs2; ln -s ../wt-beta docs; cd docs && echo x > f`: needs no decoy and gives (0, 0) f_beta=True. - R2, `rm -rf docs; cd docs; cd ../wt-beta && ...`: with the decoy, (0, 0) f_beta=True. - R3, the same with `chmod 000 docs`: with the decoy, (0, 0) f_beta=True. These predate the fix and follow the contract's pinned semantics, so they are recorded here rather than as blockers. Scope's Out list names forgery resistance, which may cover them.
  C1: `export CD""PATH=..; cd wt-beta && echo x > f` (with the decoy) gives (0, 0) f_beta=True, while the literal CDPATH control is refused. The fix's CDPATH detection is a text search for `CDPATH`. This is the pinned Left-out form 'words split by quotes'. CDPATH set by a sourced file is also left out ('what an interpreter or script runs'). Not tested: a CDPATH set in the Bash tool's shell snapshot but absent from the hook process's environment.
  B1/B2: record.py is unchanged. A why of 'x' and any 'a -> b' DoD line still pass. Nothing judges whether a why gives a reason or whether a DoD line can be tested.
  B3/D6: a valid task still lets every Bash command that doesn't change the task run, interpreters included. Still open: prefixed and keyword forms (Q2, Q3), combined shell flags (Q13), physical mode (Q16), and the filesystem-changed-in-call forms above.
  B4: a check command such as `true` passes, and nothing ties a command to the DoD cases it claims. D5's stamp limit was accepted by the owner (decision@2026-12-04 13:05) and was not probed.
  B5: independence means only 'not observed editing a non-ignored file'. If a snapshot is cut short, an executor's edit is charged as 'unattributed' (Q9), so that agent's later result would count as independent.
  B6: the read forms hold (e2e_merge unchanged). The git global-option form is still Q1. The pinned left-out forms (--git-dir, nested --no-pager, base moved without a merge) were not re-driven.
  B7: covered only by the [plain] and [workflow_fields] parametrization, which the new Q11 and Q12 tests also carry. Nothing shows that no other non-floor field is read.
  B8: test_floor_standalone.py passed inside the battery. No real Claude Code session loaded the `pd-floor settings` block.
  B9: test_floor_installed_pd.py drives hooks.json with CLAUDE_PLUGIN_ROOT=plugins/pd. Not exercised: the installed plugin-cache copy, and pd's commit-hook refusal of a standalone floor task.
  B10: no change since the last QA pass. The Q7-class transcript-listing probe (qa4/test_qa_probe_r3.py) was not re-run, and there was no real transcript replay through tokens.py. D9's known limit stands: gitBranch names the starting checkout.
  B11: re-driven (probe_adv.py), same as the last QA pass. Only done-check runs count as rounds, by design.
  B12: not re-probed beyond the battery. A malformed entry written through Bash is reported after it lands, not refused.
  Not re-probed this pass: qa@2026-12-04 02:30+08:00#Q7 (json.load outside the try), qa@2026-12-03 22:24+08:00#Q7 (a symlinked tmp path duplicating a reopen fact), and D5's stamp limit. pd-lint on the work-item directory exits 0. `pd-lint --risk 57d81b3a..HEAD` exits 0.
  No live Claude Code session was driven. Every flow fed Claude Code-shaped JSON to plugins/pd/hooks/floor-guard.sh. New drivers this pass: scratchpad/qa6/probe_qa6.py, probe_chain.py, probe_quoted_sep.py, probe_physical.py and replay_mix.py. Each new defect was compared against the 2b6d5a39 code (*_prev.out) to tell new defects from old ones.
  The fixer's proposal on Q12's residual (a CDPATH set outside the call and outside the hook process's environment): under decision@2026-12-04 09:06+08:00 a form the Limits paragraph doesn't list goes to the backlog, not a blocker; it joins backlog line 2026-12-04-floor-verify-pass-3-left.
- Q1 warning plugins/pd/floor/shell.py:125 — Still open (was qa@<last pass>#Q1). A git global option before `merge` lets a task tree merge an open task into base without a check. _git skips `-c` but not its value, so it reads `a.b=c` as the subcommand. This breaks D7's 'Any other merge-looking form is refused'. agent_sandbox/2026-12-04/floor-qa-pass3/qa_run1_d.py at HEAD (scratchpad/qa6/qa_run1_d.out) has 0 diff lines from qa5. `git -c a.b=c -C {m} merge -q {b}` and `git -C {m} -c a.b=c merge -q {b}` each give (0, 0) with main_has_open_beta=True. The plain `git -C` control is refused.
- Q2 warning plugins/pd/floor/shell.py:176 — Still open. A prefix word or a git global option before `git switch` hides the task change, because _words_change_task reads only words[0]. The call switches to beta and writes there. qa_run1_b.py at HEAD (scratchpad/qa6/qa_run1_b.out) has 0 diff lines from qa5. `X=1 git switch`, `env git switch`, `time git switch` and the others each give (0, 0), branch=workitem/2026-01-01-beta, f=True. The plain form is refused.
- Q3 warning plugins/pd/floor/shell.py:176 — Still open. `command cd`, `builtin cd` and a subshell `( cd ... )` into another task's worktree are not read as cds. The same class (a word in front of cd) also covers shell keywords, because shlex leaves `then`, `do`, `{` and `!` as the first word of the simple command, and _words_change_task checks only words[0]. No decoy directory is needed. qa_run1.py case 6 at HEAD (scratchpad/qa6/qa_run1.out) is unchanged. Each form gives (0, 0) with f_wt=True. New forms in scratchpad/qa6/probe_qa6.out, each also at 950375c4: - K1 `if true; then cd ../wt-beta; fi; echo x > f`: (0, 0) f_beta=True. - K2 `{ cd ../wt-beta; }; echo x > f`: (0, 0) f_beta=True. - K3 `! cd ../wt-beta; echo x > f`: (0, 0) f_beta=True. - K4 `for d in 1; do cd ../wt-beta; done; echo x > f`: (0, 0) f_beta=True. - K5 `if true; then git switch -q <beta>; fi; ...`: the guard allows it, pre exit 0. The switch itself failed only because beta was checked out in a worktree. Control R1c (`cd ../wt-beta && ...`) is refused.
- Q5 warning plugins/pd/floor/floor-guard.sh:11 — Still open (was qa@2026-12-04 02:30+08:00#Q3). The fast path runs `git rev-parse --show-toplevel` in the hook process's cwd, not the payload's. agent_sandbox/2026-12-03/floor-qa/e2e.py at HEAD (scratchpad/qa6/e2e.out) prints 'FAIL fast path keyed to payload cwd, not hook process cwd :: (0, '')' and 'SUMMARY 34 / 35'.
- Q8 warning plugins/pd/floor/checks.py:183 — Still open. No test fails if checks.py:183 (done's status write) or pd-floor:78 (owner_write) goes back to a truncating path.write_text. Mutants were re-run at a580ecb5 in a detached worktree, and the printed lines confirmed both edits applied: - M1 sets checks.py:183 to `path.write_text(record.set_status(path.read_text(), "done"))`. `pytest floor/tests` gives '373 passed in 977.76s' (scratchpad/qa6/mutant_m1.out). - M2 sets pd-floor:78 to `path.write_text(after)`. `pytest floor/tests` gives '373 passed in 918.49s' (scratchpad/qa6/mutant_m2.out).
- Q9 warning plugins/pd/floor/guard.py:83 — Still open. _save writes the pending and tree snapshots with a truncating path.write_text. If a snapshot is cut short, PostToolUse silently drops the call's edit fact, and the edit later reaches the facts as 'unattributed' (B5). scratchpad/qa5/probe_pending.py at HEAD (scratchpad/qa6/probe_pending.out): post gives (0, ''), 'edits after post: []', and the next call records [('a.py', 'unattributed')].
- Q10 note plugins/pd/floor/guard.py:404 — Unchanged. An unreadable HEAD is refused as 'floor: no task: guard failed (RuntimeError ...)', naming neither task nor check. On an unborn branch every Bash call is refused, the first commit included. A Write is allowed at PreToolUse and exits 2 at PostToolUse. scratchpad/qa6/probe_order.out, section R2: the write call, the read-only call and the first commit each give (2, 'floor: no task: guard failed (RuntimeError: git rev-parse HEAD failed ...)'). In scratchpad/qa6/probe_r2_write.out the Write post gives 2 and the edit fact ('a.py', 'exec-1') is recorded.
- Q13 warning plugins/pd/floor/shell.py:64 — Still open. _script_of reads a script only when `-c` is its own word, so a task change inside `bash -lc` or `bash -ec` goes unseen. scratchpad/qa6/probe_lc.out: `bash -lc 'git switch -q workitem/2026-01-01-beta && echo x > f'` gives (0, 0), branch=workitem/2026-01-01-beta, f=True. The `bash -c` control is refused. In scratchpad/qa6/probe_new.out, L3 `bash -ec 'cd ../wt-beta && echo x > f'` gives (0, 0) f_beta=True.
- Q14 blocker plugins/pd/floor/guard.py:205 — New in a580ecb5. `end = next(sep for _, _, sep in parsed[i:] if sep not in joins)` raises StopIteration when the last top-level command's separator is a join. That happens whenever the call's last word is a quoted `|`, `||` or `&&`, because _parse reads quoted punctuation tokens as separators, and shlex returns `'|'` as the bare word `|`. _parse's docstring promises '`;` at the end', but that does not hold here. So `echo '&&'`, `grep -F '|'` and similar calls are refused 'floor: no task: guard failed (StopIteration: )' under a valid task, read-only calls included. D6 allows these, and they are whole quoted words, not the left-out 'words split by quotes'. No test covers it, since the battery is green. scratchpad/qa6/probe_quoted_sep.out, with alpha a valid task: - `echo 'x|y' | grep -F '|'`: (2, 'floor: no task: guard failed (StopIteration: )'). - `echo '&&'`: same. - `echo x > f; echo '||'`: same. - Control `echo 'x|y' | grep -F 'x'`: (0, 0). At 2b6d5a39 (probe_quoted_sep_prev.out) all four run. Replay over 12,666 real commands: 1 StopIteration crash at a580ecb5 (`... | grep -o '`[^`]*`' | grep '|'`), 0 at 2b6d5a39.
- Q15 blocker plugins/pd/floor/guard.py:206 — New in a580ecb5. A cd after `&&` is treated as possibly not run, so walk() keeps both the directory before it and its landing. A third relative cd is then resolved from the stale directory, where its target doesn't exist, and the call is refused 'one task per call'. Every cd in these calls lands in alpha's own tree, which D6 (shape.md:251) defines as 'Not a task change at the guard'. In fact the cd after `&&` is skipped only when the cd before it failed, and in that case the shell is in neither directory the guard kept. D6's text was not updated (a580ecb5 touches only guard.py and shell.py), so the contract and the code now disagree. The fix's over-refusal controls (c7b, c8b, the q6 tests) have no chain of three cds joined by `&&`, so no test catches it. scratchpad/qa6/probe_chain.out at HEAD: - G1 `cd docs && cd dev_artifacts && cd workitems && echo x > f`: (2, 'one task per call'). - G2 `cd docs && cd .. && cd sub && echo x > f`: (2, 'one task per call'). - G3, the G1 chain joined by `;`: runs. - G4, two cds joined by &&: runs. At 2b6d5a39 (probe_chain_prev.out) G1 to G4 all run and write in alpha's tree. probe_new.out N5 (`cd docs && eval 'cd ..' && cd sub`), recorded as correct-and-running in the last QA pass, is now refused. Real-command replay: no corpus hit, so the impact on refusal rate is small.
- Q16 blocker plugins/pd/floor/guard.py:173 — New in a580ecb5. _cd_landing now always tries the logical path first. When the call puts bash in physical mode (`set -P` or `set -o physical`), bash resolves `..` physically. Where alpha's tree holds a symlink to outside the tree and a directory with beta's worktree name, the guard judges the cd to stay in alpha while bash lands in beta's worktree and writes there. 2b6d5a39 resolved it physically and refused it. `set -P` and `cd <literal>` are plain top-level simple commands in the Read list, and neither D6 nor Left out names physical mode. scratchpad/qa6/probe_physical.out. Setup: alpha holds the wt-beta decoy and `link -> ../home`, so physically link/.. is the base directory and logically it is alpha's repo. - P1 `set -P; cd link/../wt-beta && echo x > f`: (0, 0) f_beta=True. - P2 `set -o physical; ...`: (0, 0) f_beta=True. - P3, logical mode: runs and writes alpha's wt-beta/f, which is correct. - P4 `cd -P ...`: refused (two words). At 2b6d5a39 (probe_physical_prev.out) P1 to P4 are all refused 'one task per call'.
Fixed: R1 by d94c09fc — floor/tests/test_floor_verify_rulings.py::test_c7b_a_cd_inside_a_script_that_stays_in_the_call_runs (bash -c and eval), with control test_c8b (cd into another task's worktree inside a script is still refused). Test commit 3e706d31.
Fixed: R2 by d94c09fc — floor/tests/test_floor_pass3_fixes.py::test_r2_an_unreadable_head_refuses_a_bash_call (unborn branch makes the HEAD read fail; exit 2). Test commit 3e706d31.
Fixed: R3 by d94c09fc — floor/tests/test_floor_pass3_fixes.py::test_r3_an_unlistable_subagent_directory_is_a_gap (subagents dir chmod 000: total 1, one 'unreadable' gap). Test commit 3e706d31.
Fixed: R4 by d94c09fc — floor/tests/test_floor_pass3_fixes.py::test_r4_a_failed_token_write_keeps_the_record and test_r4_a_failed_replace_leaves_the_original_and_no_stray_file. Test commit 3e706d31.
Fixed: QA's own pass-internal findings Q6 and Q7 (34005e9b, renamed in 2b6d5a39; tests test_floor_verify_rulings.py::test_q6_a_script_cd_is_resolved_in_running_order, ::test_q6_script_cds_that_stay_in_the_call_run, test_floor_pass3_fixes.py::test_q7_an_unlistable_session_directory_is_a_gap) and Q11 and Q12 (a580ecb5; test_floor_verify_rulings.py::test_q11_a_cd_that_may_not_run_in_the_calling_shell_is_not_carried, ::test_q12_a_cd_resolves_dot_dot_logically_through_a_symlink, ::test_q12_a_bare_cd_name_is_not_judged_when_the_call_sets_cdpath); a580ecb5 also raised Q14, Q15 and Q16 above.
Fixed: review@2026-12-04 02:30+08:00#R1 by 9387bd2e — test_floor_verify_rulings.py::test_c1_a_failing_bash_call_still_records_its_edit
Fixed: review@2026-12-04 02:30+08:00#R4 by 9387bd2e — test_floor_installed_pd.py::test_c1_hooks_json_registers_what_settings_prints, test_floor_cli.py::test_c4_settings
Fixed: qa@2026-12-04 02:30+08:00#Q10 by 9387bd2e — test_floor_verify_rulings.py::test_c3_committing_after_done_leaves_the_task_mergeable, ::test_c4_work_committed_after_done_merges
Fixed: qa@2026-12-04 02:39+08:00#Q1 by 9387bd2e — test_floor_verify_rulings.py::test_c7_a_cd_that_stays_in_the_call_or_leaves_every_git_tree_runs (replay: 1,038 of 12,427 refused, was 5,674 of 12,139)
Closes: review@2026-12-04 17:31+08:00#R1, review@2026-12-04 17:31+08:00#R2, review@2026-12-04 17:31+08:00#R3, review@2026-12-04 17:31+08:00#R4, review@2026-12-04 02:30+08:00#R1, review@2026-12-04 02:30+08:00#R4, qa@2026-12-04 02:30+08:00#Q10, qa@2026-12-04 02:39+08:00#Q1

## 2026-12-04 17:32+08:00 capped verify
Deferred:
- Q14, Q15 and Q16 of qa@2026-12-04 17:31+08:00, open after three fix cycles. Cycle 1 fixed review R1-R4; cycle 2 fixed QA's Q6 and Q7; cycle 3's fix for Q11 and Q12 (a580ecb5: a separator-aware walk, logical-then-physical cd landings, CDPATH detection) raised all three, each an input 2b6d5a39 handled: Q14 a quoted `|`, `||` or `&&` as the call's last word crashes the guard (StopIteration, refused 'guard failed'; 1 hit in the real-command replay); Q15 a third chained `cd` after `&&` is resolved from a stale directory and refused though every landing is in the task's own tree (no corpus hit); Q16 `set -P` with a symlink lets a cd the guard judges to stay in the tree land in another task's worktree. The battery passes at a580ecb5. Frozen in this commit before any reaction; an independent assessor proposes one operation, applied without the owner (decision@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups:
- 2026-12-04-floor-verify-pass-3-left — the warnings Q1, Q2, Q3, Q5, Q8, Q9, Q10, Q13, review R6 and the fixer's CDPATH residual.
Decisions: none
Assumptions: none

## 2026-12-04 17:50+08:00 decision
Q: Hard stop: may I close the three blockers you ruled 'fix' this morning, now that QA has reported each one fixed? (review@2026-12-04 02:30+08:00#R1, #R4 and qa@2026-12-04 02:30+08:00#Q10; Task 13 fixed them, and qa@2026-12-04 17:31+08:00 confirmed each through the hook with tests and mutants.)
A (user, verbatim): "Close all three (Recommended)"
Closes: review@2026-12-04 02:30+08:00#R1, review@2026-12-04 02:30+08:00#R4, qa@2026-12-04 02:30+08:00#Q10

## 2026-12-04 17:51+08:00 note
**Independent assessment at the Verify pass 3 cap** by Codex (codex-rescue, gpt-6-astra at xhigh), a fresh instance that neither wrote nor reviewed this code or its contracts, at the frozen commit 9652df09. It read the roadmap's cap rule, shape.md, plan.md, log.md, the floor's commits since 57d81b3a and the diff 2b6d5a39..a580ecb5, and reproduced Q14 and Q15 in memory at 9652df09 and their absence at 2b6d5a39 (git-toplevel lookup stubbed; not live hook tests).
- **Residue class:** the cycles kept turning a static command reader into a partial Bash interpreter; directory attribution came to depend on execution order, conditional execution, subprocess boundaries, logical paths and shell state, and each added interpretation repaired one counterexample while breaking another read form (guard.py:173 and :197-226, Q14-Q16).
- **Proposed operation:** narrow, at roadmap item 1a's level (this work item has capped repeatedly, so a parent-level scope decision rather than another parser repair, per decision-2@2026-12-03 12:07+08:00). 1a-i's directory classification is one static physical walk, not a simulation of control flow or shell state: D6's exception kept for the call's own worktree and no-git directories; CommandReading's Limits rewritten so execution semantics (a skipped or failed command, pipelines and background jobs, logical paths, PWD and directory modes, CDPATH, filesystem changes during the call) are Left out, and Read promises ordinary cd chains (three or more joined by &&) and no crash on whole quoted punctuation. Code: Task 14 restores 2b6d5a39's command reading, keeping every unrelated Verify fix; it adds cases for Q14-Q16 and removes the three Q11/Q12 tests whose guarantees the contract withdraws (their reproductions stay at 950375c4, cited in backlog 2026-12-04-floor-verify-pass-3-left). A fresh Verify follows.
- **Invariants:** tasks 1-13 and every numbered case kept; B1-B12 verbatim; the trust model, start, attribution, done, merge and token rules, the owner's same-tree/no-tree exception, PostToolUseFailure, onFailure, committing after done, and the stamp limit unchanged. The deliberate reduction is Bash coverage of directory effects outside the walk, stated as a limit, not called forgery.

## 2026-12-04 17:51+08:00 decision
answers: capped@2026-12-04 17:32+08:00
Q: which operation settles Verify pass 3's cap?
A (conductor): applied as the independent assessor proposed (note above): narrow, with its exact text for the roadmap's 1a-i floor bullet, D6's exception and two new bullets (the static physical walk, the stated limitation), changes_task's last line, the Limits paragraph, GuardDecision's PreToolUse Bash rule, plan.md's wave summary and Task 14, and the backlog line 2026-12-04-floor-verify-pass-3-left. Three mechanical departures: D6's heading keeps "one Bash call runs under one task", which its proposed heading dropped; Task 14's command runs test_floor_verify_rulings.py, test_floor_installed_pd.py and test_floor_standalone.py (whose copy runs the whole floor suite, so the coverage of its proposed whole-directory command at half the time), and its code direction goes into Task 14's intro; the case lines put the fixture first, as pd-lint requires. The shape blob is therefore 877f40c5, not its e2a7107c. There's no owner approval step, per decision@2026-12-03 12:07+08:00 in the roadmap; Task 14's red-first proof and a fresh Verify are the control. Q14-Q16 stay open until that Verify's QA reports each fixed.

## 2026-12-04 17:51+08:00 phase verify -> design (back)
Reason: the narrowing at capped@2026-12-04 17:32+08:00 changes D6, CommandReading's Limits and GuardDecision's PreToolUse Bash rule; Task 14 implements it.
Invalidates: shape.md D6 (the cd exception's walk), CommandReading (changes_task's note, Limits), GuardDecision (PreToolUse Bash); plan.md Task 14 (new); the guarantees of test_floor_verify_rulings.py's test_q11 and test_q12 cases.

## 2026-12-04 17:51+08:00 phase-2 design -> create-plan
The narrowing and Task 14 come from the independent assessment at capped@2026-12-04 17:32+08:00, applied without the owner (decision@2026-12-04 17:51+08:00 above, as at capped@2026-12-04 10:46+08:00); Task 14's red-first proof and Verify pass 4 are its control, so no separate test-case review runs.

## 2026-12-04 17:51+08:00 phase-3 create-plan -> implement

## 2026-12-04 18:56+08:00 run implement-tasks — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 3. Tokens: 28475 (the result's tokens, output tokens from budget.spent(); the harness counted 129971 subagent tokens, input included). Run: wf_801ed9a3-fdb, with tasks 1-13 as merged.
- task 14: merged, proof pass, cycles 1, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-14
  case_map: C1=test_floor_verify_rulings.py::test_q14_quoted_punctuation_arguments_do_not_crash_the_guard + test_q14_read_only_cases_run_without_a_task + test_q14_the_writing_case_without_a_record_is_refused_by_the_start_check, C2=test_floor_verify_rulings.py::test_q15_a_chain_of_cds_resolves_each_from_the_last (both separators), C3=test_floor_verify_rulings.py::test_q16_physical_mode_dot_dot_through_a_symlink_is_refused + test_q16_logical_mode_is_refused_too_a_deliberate_conservative_result + test_q16_a_literal_directory_whose_targets_agree_runs, C4=retained test_c7b_a_cd_inside_a_script_that_stays_in_the_call_runs, test_c8b_a_cd_inside_a_script_into_another_task_is_refused, test_q6_a_script_cd_is_resolved_in_running_order, test_q6_script_cds_that_stay_in_the_call_run and Task 13 C8-C11, C5=removal (the three withdrawn test names no longer appear under plugins/pd/floor: `grep -rn "may_not_run_in_the_calling_shell\|resolves_dot_dot_logically\|bare_cd_name_is_not_judged" plugins/pd/floor/` exits 1), C6=the proving command's runs of test_floor_verify_rulings.py, test_floor_installed_pd.py and test_floor_standalone.py (the replay against 2b6d5a39 is Verify's, in the note before it); greens: 66 tests already passing at the first commit (in agent_sandbox/junit/task-14-first.xml; the merger did not list them); skipped: none
  runs: first commit a026b61a changes only plugins/pd/floor/tests/test_floor_verify_rulings.py (pd-lint --isolation warned only "isolation skipped: no source_paths/test_paths"); agent_sandbox/junit/task-14-first.xml: 88 tests, 18 failures, 0 errors (pd-proof first ok). HEAD d01c31fa: agent_sandbox/junit/task-14-head.xml, 88 tests, 0 failures, 0 skipped (pd-proof head ok); later commits touch only guard.py and shell.py. Merged --no-ff as 0b135435, no conflict; after the merge the proofs of tasks 1-14 each passed (agent_sandbox/junit/task-<n>-after14.xml, 0 failures, 0 errors, 0 skipped, read by the conductor); pd-lint printed nothing.

## 2026-12-04 19:00+08:00 note
**Bash replay at Task 14's merge (0b135435)**, for plan Task 14 C6, before Verify pass 4. `python3 agent_sandbox/2026-12-04/floor-verify/replay_compare.py <floor dir> ~/.claude/projects/-Users-terry-projects-pedantic-drip <out>` ran three floor copies over the same real commands (cwd and root this checkout): the landed plugins/pd/floor, and `git archive` copies of 2b6d5a39 and a580ecb5. 15,065 Bash commands, 12,846 unique. Landed: 1,083 refused one task per call (8.4%), 0 crashes. Against 2b6d5a39: 0 commands differ (guard.py and shell.py differ from 2b6d5a39 only in walk()'s docstring: `git diff --stat 2b6d5a39 HEAD -- plugins/pd/floor/guard.py plugins/pd/floor/shell.py`). Against a580ecb5: 1 command differs, the Q14 crash there (StopIteration on a trailing `grep '|'`), allowed now. By cause (classify_refusals.py, output classify_refusals_task14.out; a call can have several): 436 unreadable with branch-change text, 316 a cd into a directory missing now (old scratchpads), 61 a git branch change alone, 58 a cd into another git tree alone, 62 a cd to a variable, glob or `-` alone, 150 combinations of these. Every one is a form CommandReading's Read/Refused lines and D6's walk pin as refused. The rate is not a new guarantee (shape.md D6).

## 2026-12-04 19:00+08:00 phase implement -> verify

## 2026-12-04 21:22+08:00 run verify-change — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 8. Tokens: 181717 (the result's tokens, output tokens from budget.spent(); the harness counted 607558 subagent tokens, input included). Cycles: 3. Flakes: none. Run: wf_159680e9-438. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_159680e9-438/journal.jsonl.

## 2026-12-04 21:22+08:00 review verify — codex (fallback: no)
Verdict: changes requested (4 blocker, 2 warning). Commit: cc9646f9.
Stage: production
- R1 blocker plugins/pd/floor/facts.py:172 — Failed branch enumeration silently loses the installation gaps required by B10. _branch_ids ignores git's exit code. An in-memory fault-injection probe returning exit 128 produced installed.tasks=[] and subsequently total=1, gaps=[] for an existing task. The successful-enumeration control retained its before-installation gap. Because installed is written only once, recovery cannot repair the omitted task inventory. Reject enumeration failure before appending installed, and test fallback and recovery.
- R2 blocker plugins/pd/floor/facts.py:157 — Invalid UTF-8 in the facts store bypasses B10's required gap reporting. read_text can raise UnicodeDecodeError outside the JSON-error handler. tokens.token_use only translates facts.Unreadable and OSError, so write_record never reaches its fallback section. An injected invalid-UTF-8 store made pd-floor tokens exit 1 with empty stdout, no fallback gap and no record update. Normalize decoding failures to Unreadable and test both the persisted section and CLI output.
- R3 blocker plugins/pd/floor/tokens.py:76 — A gap caused by unreadable subagent-directory enumeration never closes after recovery. _session_files represents enumeration failure as an unreadable directory file. Closure at lines 189-190 requires a later point for that exact path, but recovery produces points for descendant transcripts instead. An in-memory probe returned total=1 with a gap during failure, then total=3 with the same gap on repeated successful readouts. test_floor_pass3_fixes.py:24 and :74 assert initial detection only. Track enumeration recovery and verify that fully recovered reports clear the persisted gap.
- R4 blocker plugins/pd/floor/shell.py:86 — Quoted punctuation followed by another argument is still misread, refusing supported read-only commands. For grep -F '|' plugins/pd/floor/shell.py, simple_commands returns [['grep','-F'],['plugins/pd/floor/shell.py']] and read_only returns false. An in-memory guard probe therefore refused it without a task; Bash itself exited 0. The ordinary-pattern control was allowed. This unprefixed grep form is covered by shape.md:473 and :508-511. Preserve quoted punctuation as argument data and add a no-task regression with the filename after the pattern.
- R5 warning plugins/pd/floor/tests/test_floor_verify_rulings.py:351 — Task 14 C1 omits several explicitly promised outcome assertions. The missing-record case checks refusal and absence of a guard crash, but never verifies the start-check reason; an unrelated refusal passes. The valid writing case at line 337 never checks f's contents, and the no-record read-only cases at line 345 never check stdout. plan.md:337 requires those outcomes. Add the missing assertions.
- R6 warning docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/log.md:1070 — Task 14's first-commit green inventory understates the stored report. task-14-first.xml contains 88 cases: 18 failures and 70 greens, with no errors or skips. The reported 66 counts only test_floor_verify_rulings; four additional greens belong to test_floor_installed_pd. Correct the inventory so all already-green cases receive the required scrutiny.
R6 checked (conductor): agent_sandbox/junit/task-14-first.xml holds 70 greens, 66 in test_floor_verify_rulings.py and 4 in test_floor_installed_pd.py, so the run entry at 2026-12-04 18:56+08:00 said 66 where it is 70.

## 2026-12-04 21:22+08:00 qa
Commit: df981dd5
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps:
  Carried blockers, from this run's first QA pass at cc9646f9 (journal line 5): qa@2026-12-04 17:31+08:00#Q14, #Q15 and #Q16 are fixed, shown through the hook. probe_quoted_sep Q1-Q3 now give (0, 0) and the expected stdout, where before they crashed with StopIteration. probe_chain G1/G2 and probe_new N5 run and write inside alpha. probe_physical P1/P2 (`set -P`, `set -o physical`) are refused 'one task per call'. P3 (logical mode) is refused too, the pinned conservative result. Red check: HEAD's tests run against a `git archive` copy of a580ecb5's floor with `-k 'q14 or q15 or q16'` gave 16 failed and 5 passed; the 5 that passed are the controls (q15 with `;` x2, q16 literal-directory x2, and the q14 writing case, Q9). At df981dd5 the same probes give 0 diff lines (the flows gap below). A 409-form fuzz of whole quoted punctuation raised 0 exceptions (scratchpad/qa7/fuzz_punct.py).
  Battery at df981dd5: the log's EXIT= line reads 0. pytest reported '849 passed in 967.80s', then 'test-all: every suite passed'. Log: /private/tmp/claude-501/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/scratchpad/qa10/battery.log. It ran once, alongside the drivers, both mutant suites and the probes. Afterwards HEAD was still df981dd51352070a0a9ebfbeebbdc1e6fd4d8805 and `git status --short` was empty. No test failed, so none was re-run for flakes.
  Q14 fix, red and green: the three tests were run on `git archive` copies (scratchpad/qa10/arch-e689d5bb and arch-df981dd5) with `pytest tests/test_floor_pass3_fixes.py -k 'q14 or q11 or r3' -rA`. At e689d5bb: 3 failed (test_q14_a_recovered_session_directory_without_subagents_keeps_its_gap, test_q14_subagents_removed_after_an_outage_keeps_the_gap[subagents] and [session directory]), while R3 and Q11 passed. At df981dd5: 6 passed. The fix holds for its own reproductions. Last pass's probes (scratchpad/qa9 test_qa9_probe.py, copied into the HEAD archive, output in scratchpad/qa10/probe_qa9_head.out) give 8 passed at HEAD. p6, p6b and p6b_cli now keep the 'unreadable' gap after deletion, and the CLI prints '- gap: unknown to now: unreadable'. p5 and p9 still close, and p7 keeps its gap. Q14 is dropped. Its class stays open as Q15.
  Q12 reversed by design: df981dd5 renamed Q12's test from 'closes its gap' to 'keeps its gap'. After a session-directory outage, a session that never had subagents now holds an 'unreadable' gap until a subagents directory next appears, so the task's sum stays incomplete for good. This is B10-safe ('gaps never count as zero'), but 'with no gap left, the mark clears' can't happen in that case. It is a gap, not an issue. The owner may want to rule on it.
  The diff from 545d851f to HEAD touches only plugins/pd/floor/tokens.py (the absent-subagents branch of _session_files) and test_floor_pass3_fixes.py. These were not re-run and are carried from the ab10bbe7 QA pass, because their files are unchanged: the R4 replay of 15,244 commands, the R2 hook probe, probe_r4, and the 409-form quoted-punctuation fuzz.
  Flows across tasks, re-driven at HEAD with the drivers on the live plugin (scratchpad/qa10/run_drivers.sh, which is qa9's plus qa8/probe_r1.py) and compared with qa9's outputs after masking temp paths. These have 0 diff lines: e2e (still 34/35; the one FAIL is Q4), e2e_merge, flow_dcm (done, commit, merge), probe_adv, probe_chain, probe_lc, probe_new, probe_order, probe_pending, probe_physical, probe_qa6, probe_quoted_sep, probe_r1, probe_r2_write, probe_sep, probe_walk7, qa_run1 and qa_run1_d. qa_run1_b differs only in the figures `time` prints.
  The narrowed forms (capped@2026-12-04 17:32+08:00) are unchanged at HEAD, per the 0-diff outputs of probe_sep, probe_new and probe_qa6. They are recorded in the Limits 'Left out' list and in backlog 2026-12-04-floor-verify-pass-3-left. They are gaps, not issues.
  B1/B2: a why of 'x' and any 'a -> b' DoD line still pass the start check. Nothing judges whether a why gives a reason or whether a DoD line can be tested. record.py is unchanged.
  B3: with a valid task, every Bash command that doesn't change the task runs, interpreters included. The left-out forms, plus Q2, Q3 and Q8, let one call change the task and write.
  B4: a check command such as `true` passes, and nothing ties a command to the DoD cases it claims. D5's stamp limit (`cp -p` with the same mtime and size) was not probed.
  B5: independence means only 'not observed editing a non-ignored file'. Through Q6 (a truncated snapshot) or Q13 (a lost post-call fact), an executor's edit can go unrecorded or be charged 'unattributed', and that executor's later result then counts as independent.
  B6: the read merge forms hold, and e2e_merge is unchanged. The git `-c` form still merges unchecked (Q1). The pinned left-out forms were not re-driven: --git-dir, nested --no-pager, and a base moved without a merge.
  B7: covered only by the [plain] and [workflow_fields] parametrizations. Nothing shows that no other non-floor field is read.
  B8: test_floor_standalone.py passed in the battery. No real Claude Code session loaded the `pd-floor settings` block.
  B9: outside plugins/pd/floor, the diff from the merge base touches only plugins/pd/README.md, hooks/floor-guard.sh and hooks/hooks.json. Not exercised: the installed plugin-cache copy and a live session.
  B10: a directory that is absent at readout no longer closes a gap. Usage can still be lost with the sum reading complete in two ways. (1) A directory removed during an outage and then recreated closes its gap, which is Q15, a blocker. (2) A subagent file the floor never saw, deleted with no outage, gives total 1 and gaps [] (p6c at HEAD). The floor leaves no gap for reports it never knew of. Real transcripts were not replayed through tokens.py. D9's known limit stands: gitBranch names the starting checkout.
  B11: probe_adv is unchanged. Only runs by the done check count as rounds, by design, so an executor can loop on a failing command outside done without limit.
  B12: not probed beyond the battery. A malformed entry written through Bash is reported after it lands (PostToolUse exit 2), not refused.
  No live Claude Code session was driven. Every flow sent Claude Code-shaped JSON to plugins/pd/hooks/floor-guard.sh. pd-lint isn't on PATH, so it ran as plugins/pd/scripts/pd-lint. On the work-item directory it exited 0. `--risk 57d81b3a..HEAD` exited 0 with no output, although the work item carries risk: [security].
  The fixer's rejection (this run's QA-internal Q12, never logged; tokens): After a session-directory outage, Q12's scenario (no subagents directory ever) and Q14 variant (b) (subagents removed with its usage unread) leave the same store facts and the same filesystem. The gap fact {session, file, from_byte, reason 'unreadable'} in shape.md's tokens.py Measurement step 4 records nothing more, and the Closing rule ('an unreadable gap closes when a later point of its file reads past its from_byte') needs a read the absent directory can't give. So df981dd5 picks the B10-safe outcome: plugins/pd/floor/tokens.py:73-74 returns `files, listed`, and an absent subagents directory lists nothing and closes no gap. The old test_q12_a_recovered_session_directory_without_subagents_closes_its_gap is now test_q14_a_recovered_session_directory_without_subagents_keeps_its_gap, and it asserts the gap stays open. The Q11 cursor fix (tokens.py:180-186) and the R3 recovery closure, where the directory exists and is walked, are kept and still pass. If the owner wants Q12's outcome back, that is a contract change to shape.md's tokens.py block. The block would have to say what establishes 'no subagent usage' after a session-directory outage, for example a gap fact that records whether subagents was seen to exist, or reading subagent spawns from the main transcript. Until then the sum stays incomplete rather than reading falsely complete (B10: 'gaps never count as zero').
- Q1 warning plugins/pd/floor/shell.py:123 — Still open (was qa@2026-12-04 17:31+08:00#Q1; backlogged in 2026-12-04-floor-verify-pass-3-left). _git skips `-c` but not its value, so `git -c a.b=c -C <main> merge <open task branch>` merges an open task into base with no check. qa_run1_d.py at df981dd5 (scratchpad/qa10/qa_run1_d.out) has 0 diff lines from qa9. Both -c orderings give (0, 0) with main_has_open_beta=True. The plain `git -C` control is refused (2).
- Q2 warning plugins/pd/floor/shell.py:177 — Still open (was qa@2026-12-04 17:31+08:00#Q2; backlogged). _words_change_task reads only words[0], so a prefix or git global option before `git switch` (X=1, env, time, nohup, command, git -c) hides the task change, and the call switches to beta and writes there. qa_run1_b.py at df981dd5 (scratchpad/qa10/qa_run1_b.out): each such form gives (0, 0), branch=workitem/2026-01-01-beta, f=True. The only diff from qa9 is the figures `time` prints.
- Q3 warning plugins/pd/floor/shell.py:177 — Still open (was qa@2026-12-04 17:31+08:00#Q3; backlogged). `command cd`, `builtin cd`, a subshell `( cd ... )` and keyword forms (if/then, {, !, for/do) into another task's worktree aren't read as cds. scratchpad/qa10/qa_run1.out and probe_qa6.out (K1-K4: (0, 0), f_beta=True) each have 0 diff lines from qa9.
- Q4 warning plugins/pd/floor/floor-guard.sh:11 — Still open (was qa@2026-12-04 17:31+08:00#Q5; backlogged). The fast path runs `git rev-parse --show-toplevel` in the hook process's cwd, not the payload's cwd. e2e.py at df981dd5 (scratchpad/qa10/e2e.out) prints 'FAIL fast path keyed to payload cwd, not hook process cwd :: (0, '')' and 'SUMMARY 34 / 35'.
- Q5 warning plugins/pd/floor/checks.py:183 — Still open (was qa@2026-12-04 17:31+08:00#Q8; backlogged). No test fails if done's status write (checks.py:183) or pd-floor:78's owner_write goes back to a truncating path.write_text. Floor-only `git archive HEAD plugins/pd/floor` copies were made, each with one line mutated by sed to path.write_text (scratchpad/qa10/m1/plugins/pd/floor/checks.py:183, scratchpad/qa10/m2/plugins/pd/floor/pd-floor:78). The full floor suite gave '5 failed, 382 passed' for each mutant (scratchpad/qa10/mutant_m1.out, mutant_m2.out). All 5 failures are the test_floor_installed_pd.py c1-c4 baseline, which also fails on an unmutated floor-only archive because the archive lacks hooks.json and README_FOR_DEV.md. Both mutants survive.
- Q6 warning plugins/pd/floor/guard.py:83 — Still open (was qa@2026-12-04 17:31+08:00#Q9; backlogged). _save writes the pending and tree snapshots with a truncating write_text. A truncated snapshot silently drops the call's edit fact, and the edit is later charged 'unattributed'. scratchpad/qa10/probe_pending.out has 0 diff lines from qa9. It shows 'edits after post: []' and 'edits after next: [('a.py', 'unattributed')]'.
- Q7 note plugins/pd/floor/guard.py:382 — Unchanged (was qa@2026-12-04 17:31+08:00#Q10; backlogged). On an unborn branch every Bash call, the first commit included, is refused 'floor: no task: guard failed (RuntimeError: git rev-parse HEAD failed ...)'. The message names neither the task nor a check. scratchpad/qa10/probe_order.out and probe_r2_write.out have 0 diff lines from qa9 after masking temp paths.
- Q8 warning plugins/pd/floor/shell.py:67 — Still open (was qa@2026-12-04 17:31+08:00#Q13; backlogged; the Limits list names combined flags such as -lc as left out). _script_of reads a script only when `-c` is its own word, so `bash -lc 'git switch ... && echo x > f'` switches the task and writes. scratchpad/qa10/probe_lc.out: `bash -lc` gives (0, 0), branch=workitem/2026-01-01-beta, f=True. 0 diff lines from qa9.
- Q9 warning plugins/pd/floor/tests/test_floor_verify_rulings.py:351 — Still open (raised in the cc9646f9 QA pass). test_q14_the_writing_case_without_a_record_is_refused_by_the_start_check can't fail on the Q14 crash it is mapped to (Task 14 case C1). With no task, the start check refuses before _mixes_task_change is reached. The test file is unchanged since 545d851f. Re-run in the StopIteration-era code with HEAD's tests (scratchpad/qa9/red-a580) via `pytest tests/test_floor_verify_rulings.py -k q14 -rA`: 8 failed with 'guard failed (StopIteration: )', and this test PASSED.
- Q10 note docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/README.md:1 — Still open (raised in the cc9646f9 QA pass). `pd-lint --isolation 57d81b3a..HEAD` checks nothing in this repo, so its exit 0 isn't evidence of test isolation. Re-run at df981dd5: plugins/pd/scripts/pd-lint --isolation 57d81b3a1a91c153d524d3607dc7308dbe471faf..HEAD printed 'pd-lint: WARN .:0: isolation skipped: no source_paths/test_paths, and no src/ or tests/' and exited 0. `--risk` over the same range exited 0 with no output.
- Q13 note plugins/pd/floor/facts.py:176 — Still open (raised in the ab10bbe7 QA pass). With an empty store and a failing branch listing, PostToolUse reports 'floor: no task: guard failed (Unreadable: branch listing failed)' although a task is active, and that call's edit fact is never recorded. No tool call is refused, and done fails closed. scratchpad/qa8/probe_r1.py re-run at HEAD (scratchpad/qa10/probe_r1.out), 0 diff lines from qa9: 'Bash write: (0, 2, ...guard failed (Unreadable: branch listing failed))'; 'done: 1 ... unreadable: branch listing failed'; record status open, store [].
- Q15 blocker plugins/pd/floor/tokens.py:180 — A subagents directory removed during an outage and then recreated closes its open 'unreadable' gap with the removed usage uncounted. The task then reads '- complete'. The cause is the listed-directory closure loop in _catch_up (tokens.py:180-186): any directory os.walk lists again closes the gap filed against it. Nothing shows the listed directory is the one whose contents went unread. df981dd5 fixed only the variant where the directory is absent at readout (_session_files, tokens.py:73-74). This breaks B10 ('gaps never count as zero'; 'a later report fills only the portion for which usage ... is established') and Measurement step 4, the same way Q14 did. It is not a regression from df981dd5: it reproduces identically at ab10bbe7 (where the closure arrived with the R3 fix), at 545d851f and at HEAD. For the conductor: this is the third finding in a row on this closure rule (Q11/Q12, Q14, now Q15) where a fix leaves a sibling open. The rule may need deciding as a whole, possibly by the owner, rather than by patching another counterexample. Probe: scratchpad/qa10/arch-df981dd5/plugins/pd/floor/tests/test_qa10_probe.py, which asserts the gap is kept. Sequence: transcript usage 1; agent-a1 usage 2; outage (subagents, or the session directory, chmod 000); readout shows gaps [unreadable]; restore; rmtree subagents; agent-a2 usage 4 recreates the directory; readout. At HEAD (scratchpad/qa10/probe_p10_df981dd5.out), both parametrizations read {'total': 5, 'gaps': []}, so agent-a1's 2 is lost. Through `pd-floor tokens` (test_p10_cli, [plain] and [workflow_fields]), the command exits 0 and prints '- total: 5 tokens ...' and '- complete', and the record's last lines carry '- complete'. All 4 probes FAIL. The same 4 FAIL with identical output at 545d851f (probe_p10_545d851f.out) and at ab10bbe7 (probe_p10_ab10bbe7.out).
Fixed: R1 by ab10bbe7 — plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_r1_a_failed_branch_listing_does_not_write_the_installation_fact (test commit bc5a538f; failed before the fix)
Fixed: R2 by ab10bbe7 — plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_r2_invalid_utf8_in_the_store_is_unreadable (both parametrizations; checks facts.read raises Unreadable, and pd-floor tokens exits 1 with the fallback section printed and persisted)
Fixed: R3 by ab10bbe7 — plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_r3_a_recovered_subagent_directory_closes_its_gap (gap while unlistable, then total=3 and no gaps after recovery, repeated)
Fixed: R4 by ab10bbe7 — plugins/pd/floor/tests/test_floor_verify_rulings.py::test_r4_quoted_punctuation_before_a_filename_is_one_argument (unit-level simple_commands/read_only plus a hook call)
Fixed: this run's QA-internal Q11 and Q12 (raised at ab10bbe7) by 545d851f — plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_q11_a_subagent_directory_recovered_twice_closes_both_gaps (committed in 7346caf2, red before the fix). Cause: _catch_up (tokens.py:180) closed a gap only when it sat at from_byte 0 and the directory had no point yet. Fix: it now reads the directory's cursor (the last point's to_byte, the same way _read_file does) and, if an 'unreadable' gap is open at that cursor, adds a point from cursor to cursor+1. Every later outage and recovery then closes its own gap.; plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_q12_a_recovered_session_directory_without_subagents_closes_its_gap (committed in 7346caf2, red before the fix). Cause: in _session_files (tokens.py:73), a subagents directory confirmed absent (FileNotFoundError or NotADirectoryError) returned no listed directories, so the gap filed against <stem>/subagents could never close. Fix: an absent subagents directory now counts as listed (no subagents), so the closure in _catch_up closes that gap.. Q12's behaviour was then withdrawn by df981dd5 (the rejection above).
Fixed: this run's QA-internal Q14 (raised at 545d851f; not qa@2026-12-04 17:31+08:00#Q14) by df981dd5 — plugins/pd/floor/tests/test_floor_pass3_fixes.py::test_q14_subagents_removed_after_an_outage_keeps_the_gap[subagents], ::test_q14_subagents_removed_after_an_outage_keeps_the_gap[session directory], ::test_q14_a_recovered_session_directory_without_subagents_keeps_its_gap; its class stays open as Q15 above.
Fixed: qa@2026-12-04 17:31+08:00#Q14 by d01c31fa (merged 0b135435) — test_floor_verify_rulings.py::test_q14_quoted_punctuation_arguments_do_not_crash_the_guard, ::test_q14_read_only_cases_run_without_a_task
Fixed: qa@2026-12-04 17:31+08:00#Q15 by d01c31fa (merged 0b135435) — test_floor_verify_rulings.py::test_q15_a_chain_of_cds_resolves_each_from_the_last
Fixed: qa@2026-12-04 17:31+08:00#Q16 by d01c31fa (merged 0b135435) — test_floor_verify_rulings.py::test_q16_physical_mode_dot_dot_through_a_symlink_is_refused, ::test_q16_a_literal_directory_whose_targets_agree_runs
Closes: review@2026-12-04 21:22+08:00#R1, review@2026-12-04 21:22+08:00#R2, review@2026-12-04 21:22+08:00#R3, review@2026-12-04 21:22+08:00#R4, qa@2026-12-04 17:31+08:00#Q14, qa@2026-12-04 17:31+08:00#Q15, qa@2026-12-04 17:31+08:00#Q16

## 2026-12-04 21:22+08:00 capped verify
Deferred:
- Q15 of qa@2026-12-04 21:22+08:00, open after three fix cycles: a subagents directory removed during an outage and then recreated closes its open 'unreadable' gap with the removed usage uncounted, and the task reads '- complete' (B10). Cycle 1 fixed review R1-R4, R3 adding the closure of a directory-enumeration gap when the directory is listed again (ab10bbe7); cycle 2 fixed QA's Q11 (a second outage) and Q12 (a session without subagents) on that closure (545d851f); cycle 3 fixed QA's Q14 (an absent directory closed the gap) by withdrawing Q12's behaviour (df981dd5), and QA found Q15, present since ab10bbe7. Three findings in a row on the one closure rule, each fix leaving a sibling open; QA suggests deciding the rule as a whole. The fixer's rejection of Q12's behaviour (a contract change to shape.md's tokens.py block) belongs to the same rule. Command reading's Q14-Q16 of qa@2026-12-04 17:31+08:00 are fixed and closed above. The battery passes at df981dd5. Frozen in this commit before any reaction; this is the item's third Verify cap, so the assessment goes one level up from the last one (decision@2026-12-03 12:07+08:00 and decision-2@2026-12-03 12:07+08:00 in the roadmap).
Follow-ups:
- 2026-12-04-floor-verify-pass-4-warnings — review R5, QA Q9, Q10, Q13 and the p6c limit; Q1-Q8 carry over from 2026-12-04-floor-verify-pass-3-left.
Decisions: none
Assumptions: none

## 2026-12-04 21:26+08:00 note
**Correction to note@2026-12-04 19:00+08:00:** its "0 deltas against 2b6d5a39" held at 0b135435 only. In Verify pass 4, ab10bbe7 (review@2026-12-04 21:22+08:00#R4) changed shell.py so whole quoted punctuation before another argument stays one argument, so HEAD's command reading is no longer 2b6d5a39's. QA's replay at ab10bbe7 (verify-change journal wf_159680e9-438, the QA pass at ab10bbe7): 15,244 Bash commands, 12,968 unique, through guard._mixes_task_change at bc5a538f and at ab10bbe7: 1,085 refused and 0 crashes on both, 0 verdicts differing; through shell.read_only and changes_task, 0 differing. None of the 50 corpus commands with a lone quoted punctuation word is read-only, so R4's evidence is its unit test and the hook probe (scratchpad/qa8/probe_r4.out).

## 2026-12-04 22:48+08:00 decision
Q: Hard stop: no progress since the last check: continue or stop? (the pd gate, while the independent assessment at capped@2026-12-04 21:22+08:00 ran in the background)
A (user, verbatim): "Continue (Recommended)"

## 2026-12-04 22:48+08:00 note
**Independent assessment at the Verify pass 4 cap** by Codex (codex-rescue, gpt-6-astra at xhigh), a fresh instance that neither wrote nor reviewed this code or its contracts, read-only at the frozen commit 36e24ce3 (brief: the item's trajectory, nine caps, three at Verify, fresh-review blockers 12, 9, 4 and 4 across modules; the closure chain d94c09fc, ab10bbe7, 545d851f, df981dd5; QA-internal Q11, Q12, Q14 and the fixer's rejection copied from the verify-change journal).
- **Residue class:** observation failures kept becoming recovery promises stronger than the stored evidence: the directory-closure chain treated present readability as proof that missing historical usage had been recovered, and synthetic directory points made that inference look like transcript-byte recovery (tokens.py:180-186, 198-200).
- **Proposed operation:** narrow, at the roadmap's level, one above roadmap item 1a where the last assessment operated (the escalation rule, capped@2026-12-04 21:22+08:00). Automatic recovery of failed report discovery is outside 1a-i: a discovery outage leaves a permanent observable gap while usable reports keep adding known usage; later readability, absence or recreation of a directory doesn't establish historical completeness; report-byte recovery stays. Edits: the roadmap's 1a-i token bullet; shape.md D9 (a new "Discovery recovery is left out" bullet), FactsStore's gap fact (a source field: report, discovery, or absent), tokens.py Measurement step 4, Gap periods and Closing; plan.md's wave summary and Task 15 (Wave 11). Code: remove only ab10bbe7's listed-directory recovery and 545d851f's synthetic directory cursor; keep d94c09fc's and 34005e9b's discovery-failure detection, df981dd5's refusal to close on absence, and every unrelated fix.
- **On the fixer's rejection (Q12):** upheld; restoring Q12 would treat absence or later existence as evidence of zero lost usage. It also withdraws review@2026-12-04 21:22+08:00#R3's requirement that directory recovery alone clears the gap, and QA-internal Q11's second-recovery equivalent, keeping their recovered-usage checks; B10's "with no gap left, the mark clears" is conditional.
- **B-lines:** kept verbatim (B1-B12 compared before and after; B10 quoted). Its evidence is bounded: in-memory reproductions of Q15 at ab10bbe7, 545d851f, df981dd5 and 36e24ce3, and nine in-memory candidate cases; no live hook, CLI persistence or battery run.

## 2026-12-04 22:48+08:00 decision-2
answers: capped@2026-12-04 21:22+08:00
Q: which operation settles Verify pass 4's cap?
A (conductor): applied as the independent assessor proposed (note above): narrow, with its exact text for the roadmap's 1a-i token bullet, D9's two bullets, FactsStore's gap fact, Measurement step 4, the Gap periods bullet, Closing's first bullet, plan.md's from_shape and wave summary, and Task 15. No departures: `git hash-object shape.md` gives cd1d12f4, the assessor's in-memory figure. B1-B12 unchanged, so there's no owner approval step, per decision@2026-12-03 12:07+08:00 in the roadmap. review@2026-12-04 21:22+08:00#R3 stays closed, but its fix is withdrawn by this narrowing (a recovered directory no longer closes its gap); its recovered-usage checks stay. Task 15's red-first proof and a fresh whole-diff Verify are the control. Q15 stays open until that Verify's QA reports it fixed.

## 2026-12-04 22:48+08:00 phase verify -> design (back)
Reason: the narrowing at capped@2026-12-04 21:22+08:00 changes D9, FactsStore's gap fact and tokens.py's Measurement step 4, Gap periods and Closing; Task 15 implements it.
Invalidates: shape.md D9 (discovery recovery), FactsStore (gap), tokens.py (Measurement step 4, Gap periods, Closing); plan.md Task 15 (new); the closure expectations of test_floor_pass3_fixes.py's test_r3_a_recovered_subagent_directory_closes_its_gap and test_q11_a_subagent_directory_recovered_twice_closes_both_gaps.

## 2026-12-04 22:48+08:00 phase-2 design -> create-plan
The narrowing and Task 15 come from the independent assessment at capped@2026-12-04 21:22+08:00, applied without the owner (decision-2@2026-12-04 22:48+08:00 above, as at capped@2026-12-04 17:32+08:00); Task 15's red-first proof and Verify pass 5 are its control, so no separate test-case review runs.

## 2026-12-04 22:48+08:00 phase-3 create-plan -> implement

## 2026-12-05 00:07+08:00 run implement-tasks — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 3. Tokens: 49001 (the result's tokens, output tokens from budget.spent(); the harness counted 176755 subagent tokens, input included). Run: wf_0810246b-64d, with tasks 1-14 as merged.
- task 15: merged, proof pass, cycles 1, branch pd/2026-12-03-floor-checks-and-bounds-on-every-task/task-15
  case_map: C1=test_floor_token_discovery.py::test_c1_a_failed_discovery_is_a_persistent_discovery_gap (subagents, session directory, nested workflow), C2=test_floor_token_discovery.py::test_c2_a_subagent_directory_recovered_twice_keeps_its_gap, C3=test_floor_token_discovery.py::test_c3_a_session_directory_without_subagents_keeps_its_gap_while_later_usage_counts + test_c3_control_without_an_outage_is_complete, C4=test_floor_token_discovery.py::test_c4_a_recreated_subagents_directory_does_not_recover_the_gap (subagents, session directory) + test_c4_deleting_an_unread_report_but_keeping_its_directory_is_no_recovery, C5=test_floor_token_discovery.py::test_c5_a_restored_report_closes_its_report_gap + test_c5_a_completed_unfinished_line_counts_once_and_clears_its_gap, C6=test_floor_token_discovery.py::test_c6_an_earlier_directory_gap_stays_open_after_a_synthetic_point (no-source, discovery, null) + test_c6_an_older_unsourced_report_gap_stays_open_while_later_reports_count, C7=test_floor_token_discovery.py::test_c7_pd_floor_tokens_reports_and_persists_the_outcome (both frontmatter variants x session directory without subagents, recreated subagents, restored report) + test_c7_done_succeeds_while_a_discovery_gap_stays_open, C8=the first-commit proof (agent_sandbox/junit/task-15-first.xml) with the renamed retained tests test_floor_pass3_fixes.py::test_r3_a_recovered_subagent_directory_keeps_its_gap and test_q11_a_subagent_directory_recovered_twice_keeps_its_gap red there; the conductor derived this map from the test file and JUnit, since the merger returned an empty case_map; greens: test_floor_token_discovery.py::test_c3_control_without_an_outage_is_complete, test_c7_pd_floor_tokens_reports_and_persists_the_outcome [plain and workflow_fields] x [session directory without subagents, restored report] (the controls C8 asks reported separately: a session directory without subagents already kept its gap at df981dd5, and ordinary report recovery already closed); the retained test_floor_pass3_fixes.py tests test_r1, test_r2 (x4), test_r3_an_unlistable_subagent_directory_is_a_gap, test_r4 (x3), test_q7, test_q14 (x3); test_floor_installed_pd.py test_c1, test_c3 (x2), test_c4; skipped: none
  runs: first commit eff0f26e changes only three test files (test_floor_installed_pd.py, test_floor_pass3_fixes.py, the new test_floor_token_discovery.py); agent_sandbox/junit/task-15-first.xml: 44 tests, 22 failures, 0 errors (pd-proof first ok). HEAD c06a95da changes only tokens.py (15 insertions, 17 deletions); agent_sandbox/junit/task-15-head.xml: 44 tests, 0 failures, 0 skipped (pd-proof head ok). Merged --no-ff as 50bfdb24, no conflict; after the merge the proofs of tasks 1-14 each passed (agent_sandbox/junit/task-<n>-post15.xml, 0 failures, 0 errors, 0 skipped, read by the conductor); pd-lint clean. The merger killed one hung nested test_c1_copy_passes_alone run on its first attempt at the first-commit proof and did not record that attempt's failures; its re-runs agreed, so no flakes.

Decisions: none
Assumptions: none

## 2026-12-05 00:08+08:00 phase implement -> verify
