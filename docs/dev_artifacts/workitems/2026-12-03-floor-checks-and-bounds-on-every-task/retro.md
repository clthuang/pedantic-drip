# Retro: Floor checks and bounds on every task

<!-- Work item 2026-12-03-floor-checks-and-bounds-on-every-task (roadmap item 1a-i). One pd:retro-facilitator dispatch drafted it on 2026-12-05 from log.md, shape.md, the roadmap and earlier retros, re-deriving every figure. Times are +08:00. -->

## Trigger

phase-gate.sh finish: "retro.md missing: log.md records a retro trigger (second backward move, capped)".
- **12 capped entries:**
  - **Before code:** capped@12-03 10:35, 11:02 and 12:20 (calvin); 14:24 (design review); 16:09 (test-case review).
  - **During the backward moves:** capped@12-04 10:46 (Task 13's joint review) and capped@12-05 11:31 (calvin on the plain-text edit).
  - **Verify:** five `capped verify` entries, at 12-03 22:25, 12-04 17:32, 12-04 21:22, 12-05 03:07 and 12-05 06:55. note@12-05 09:34 confirms "the fifth Verify cap".
- **7 backward moves marked `(back)`, plus 1 unmarked:**
  - **Marked, verify -> design:** phase@12-03 23:45 and 23:59, phase@12-04 09:06, 17:51 and 22:48, and phase@12-05 03:19.
  - **Marked, verify -> specify:** phase@12-05 10:45.
  - **Unmarked:** phase@12-03 12:07 `design -> specify`, with no `(back)`, `Reason:` or `Invalidates:`. `retro_triggers` in pd_common.py counts only the suffix, so it missed this one.
- **Cost overrun, not fired:**
  - **The overrun:** the Stop gate counted 53,684,293 tokens against `workitem_token_budget` 50,000,000 (decision@12-05 17:34). The owner raised the budget to 100,000,000.
  - **Why no trigger:** `retro_triggers` reads `Tokens:` only from a `metrics` entry, and that entry is written after this retro.

## Aims

- **One task's floor** (shape.md "This item's place in 1a", after the breakdown at decision@12-03 10:37):
  - the task record;
  - the start, done and merge checks;
  - the decision log's minimum;
  - the stop after a check's third failed round;
  - faithful per-task token measurement, with no budget (decision-3@12-03 12:07 in the roadmap).
- **Trust:** agents are honest but fallible, and forged records are out of scope (decision-2@12-03 10:37).
- **Purpose:** the mechanical floor that both trial arms run on (roadmap, "The floor stays mechanical", and the 1a-i bullet).

## Outcomes

**Delivered**
- **Tasks:** 16 merged with proof pass, over 6 implement-tasks runs (run@12-03 20:13, 12-04 00:32, 14:01, 18:56, 12-05 00:07 and 13:43). Only tasks 14 and 15 needed a fix cycle.
- **Verify:** pass 7 passed at bc87d71b (phase@12-05 21:01). The battery passed 1,167 tests (qa@12-05 17:14).
- **Security:** approved with one warning and one note (review@12-05 21:15). The warning, S1, is a fail-open: floor-guard.sh greps `^floor_checks:` while facts.py strips the key. With a non-canonical config, file edits are refused but Bash calls skip every check. Backlog 2026-12-05-floor-security-review-warnings-review.
- **Pass 7 met a bounded promise, not a complete reader.** qa@12-05 17:14 still records these, all graded warnings under the B3 limits the owner signed off (decision-2@12-05 11:53):
  - **No-task writes in forms the Limits leave out:** Q2 (a prefix before `git switch`), Q3 (`builtin cd`) and Q8 (`bash -lc`).
  - **Q1:** `git -c a.b=c -C <main> merge` merges an open task.
  - **Q36:** `--mov` and `-fm` renames are not read as task changes.
- **Review gap:** the fix range e2e91b6a..bc87d71b had QA but no code review. Only the security review covered it (note@12-05 17:40).

**Cap trajectory** (blockers per round; who settled it; the assessment's level and operation; the residue class)

| Cap | Loop | Blockers | Settled by | Level -> operation | Residue class |
|---|---|---|---|---|---|
| 12-03 10:35 | calvin | 27, 14, 14 | owner, 10:37 | scope -> split the tree out; trust narrowed | a threat model and the task tree added as mechanisms |
| 12-03 11:02 | calvin, narrowed | 10, 4, 1 | owner, 11:03 | accept | one word (N64) |
| 12-03 12:20 | calvin, measurement | 5, 2, 2 | assessor, 12:25 | revise: mechanisms to Design | B10 mixed knowing, attributing and storing |
| 12-03 14:24 | design review | 18, 7, 3 | assessor, 14:31 | revise | producer and consumer on different rules |
| 12-03 16:09 | test-case review | 15, 6, 2 | assessor, 16:20 | revise | a change propagated incompletely |
| 12-03 22:25 | Verify 1 | 12 | owner, 23:43 (assessor stopped) | narrow proposed, not applied (it would leave 9,351,586 tokens unattributed) | policy calls R1 and Q23 |
| 12-04 10:46 | Task 13 review | 5, 1, 1 | assessor, 11:00 | revise | D5's chain lost provenance |
| 12-04 17:32 | Verify 3 | 4 | assessor, 17:51 | roadmap item 1a -> narrow (restore 2b6d5a39's reader) | the reader becoming a partial Bash interpreter |
| 12-04 21:22 | Verify 4 | 4 | assessor, 22:48 | roadmap -> narrow (drop discovery recovery) | recovery promised beyond the evidence |
| 12-05 03:07 | Verify 5 | 5 | assessor, 03:19 | roadmap's Why -> narrow at the item (closed redirection vocabulary, no code) | "same class as passes 3-4 at a higher level" |
| 12-05 06:55 | Verify 6 | 4 | owner, 10:45 | owner's level -> plain-text character set; B3 and B6 reworded | partial reading extended "one counterexample at a time" |
| 12-05 11:31 | calvin, plain | 11, 10, 5 | owner, 11:53 | owner's level -> B3 and B6 point at one definition | contract amplification |

- **Who settled:** the assessor settled 7 caps without the owner, and the owner settled 5.
- **Pass 2 didn't cap** (review@12-04 02:30, 9 blockers). The owner's hard stop at decision@12-04 09:06 sent it back.
- **Plain calvin's third cycle** has no review entry. Its 5 blockers appear only in capped@12-05 11:31.
- **Fresh Verify-review blockers per pass:** 12, 9, 4, 4, 5, 4 and 2, with 20 fix cycles (the run entries' `Cycles:` lines read 3, 2, 3, 3, 3, 3 and 3).
- **Review load:** 33 review entries (14 calvin, 11 Codex at Contracts and Plan, 7 Verify, 1 security) and 9 qa entries.
- **Wall time:** 12-03 10:15 to 12-05 21:15, about 59 hours. Verify ran from phase@12-03 20:16 to phase@12-05 21:01, backward moves included: about 49 of those hours.

**Cost** (four measures; never add them together)
- **Workflow runs:** 13 runs and 88 agents. Their `Tokens:` lines (output only) sum to 2,106,161. The harness counts (input included) sum to 6,354,385: 1,858,235 for implement runs and 4,496,150 for verify runs.
- **Stop gate:** 53,684,293 (decision@12-05 17:34).
  - **Outside the runs:** about 88% of it. That is the conductor's own session plus its calvin, Codex and assessor dispatches.
  - **Inflation:** the gate counts a response once per content block (backlog line on the stop gate's usage count).
  - **Codex:** log.md records no figure for Codex's own model usage.
- **The floor's own count:** note@12-05 17:37's 76,566,783 covers 9 tasks over 8 sessions of this project. log.md has no per-item figure.
- **Baselines:** the roadmap's two small items used 5.2M and 8.4M (roadmap "Why"), and the YOLO baseline item used 4,922,857 (its retro).

**Owner**
- **Answers:** 22, and 21 took the recommended option.
- **The exception was the most useful answer:** "How else can we verify this?" (decision@12-03 23:42) led to the replay and the dogfood. They found qa@12-03 23:56 Q1-Q3, and qa@12-04 02:39 Q1: the one-task-per-call rule refused 5,674 of 12,139 real commands (46.7%), a rule "no review or QA pass replayed" since Task 7.
- **No-progress stops:** five, each while a background run was going (decision@12-03 23:40 and 23:42, @12-04 22:48, @12-05 09:44 and its decision-2).

**Bookkeeping slips** (each cost a review finding)
- **Green-test counts:** misstated in run@12-04 14:01 (review@17:31#R5) and run@12-04 18:56 (review@21:22#R6, raised again at review@12-05 02:55#R7). Task 16's implementer reported 172 failures where the JUnit holds 174 (note@12-05 13:50).
- **Timestamps:** written ahead of the clock (note@12-04 00:13).
- **A Closes-line slip** (decision@12-03 22:40).

## Reflections

1. **The first cap diagnosed the pattern, yet the pattern kept recurring.**
   - **The diagnosis:** note@12-03 10:35 found that "an answer that added a mechanism to the criteria raised the next cycle's rows. Answers that narrowed scope, or moved a mechanism to Design, closed rows."
   - **The confirmation:** the narrowed cycles converged at 10, 4 and 1 blockers (review@12-03 10:47).
   - **The recurrence:** the same shape came back in every kind of loop: 12:20, 14:24, 16:09, 12-04 11:00, Verify passes 3-6, and the 12-05 11:50 assessment ("contract amplification").
   - **Why:** the diagnosis lived in a note, and nothing carried it into how later rows were answered.
2. **Escalating the assessment's level didn't change the operation.**
   - **Same operation at every level:** Verify caps 3-5 escalated as the rule says (to 1a, the roadmap, then the Why), yet every operation was a narrowing inside the item.
   - **The class moved upstream each time:** the cd walk, then discovery recovery, then redirection spellings, then quote and comment lexing ("pass 6 moved upstream", note@12-05 09:56).
   - **What ended a class:** operations that took parsing off the trust path. These were 17:51's restored reader and 10:45's character set, checked before any parsing.
   - **What didn't:** bounding the parsed language (03:19's closed vocabulary) moved the hole upstream.
   - **After the character set:** pass 7's fixes were in other modules. QA found 500,000 generated plain-alphabet commands unchanged by the reader's preprocessing (qa@12-05 17:14, V3).
3. **The "B-lines verbatim" condition probably kept three assessments away from the criterion that over-promised.** Confidence: medium; it rests on one counter-case.
   - **The condition:** passes 3-5 were applied without the owner because B1-B12 stayed verbatim (notes@12-04 17:51 and 22:48, @12-05 03:19; decision@12-05 03:19 states the condition).
   - **The counter-case:** the pass-6 assessor, working at the owner's level, held that B3's "any edit" was already contradicted by D6's stated limits (note@12-05 09:56).
   - **Whose condition:** roadmap line 173 and decision@12-03 12:07 make applying a proposal depend on the topology's invariants, not on unchanged criteria. The verbatim condition was the conductor's reading.
4. **Replaying real inputs caught what review lenses missed.**
   - **The yield:** 4 blockers (qa@12-03 23:56 Q1-Q3; qa@12-04 02:39 Q1).
   - **Why no rule asked for it:** verifying/SKILL.md asks for a corpus run only "when the change rewrites a parser", and this reader was new, with no base to compare.
   - **Who ran it:** in three passes QA left the replay to the conductor (notes@12-05 03:07, 09:34 and 17:37). R5 stayed open from review@12-05 02:55 to decision@21:01.
5. **The same class as the 2026-11-03 commit-guard retro.**
   - **What that retro found:** `$'…'` decoding opened a shell-reading surface. It rejected "a closed input grammar" (its line 102).
   - **What ended it here:** a closed alphabet, narrower than a grammar.
   - **The gap in its lessons:** its landed lessons stand (name the forms read and left out; diff against the base), but none says to prefer an allow-list when a reader grants an exemption.
6. **Most of the cost isn't measured per loop.** 6.35M of the gate's 53.7M is in workflow runs. Calvin, Codex, the assessors and the conductor's own context carry no per-loop figure, so loops can't be compared on cost.

## Takeaways

Each lesson changes pd itself and needs its own review, so none lands on this branch: an edit under plugins/pd/ here would reopen Verify's QA. Each is a backlog line instead, filed with the retro's commit.

- **Lesson:** a cap whose residue class recurs must take the reading off the trust path, not bound it again.
  - **Landing:** a proposal for the capped-loop rule that 1a-ii writes into the method.
  - **Backlog:** 2026-12-05-capped-loop-rule-proposals-principles.
- **Lesson:** applying without the owner shouldn't require the criteria to stay verbatim. An over-promising criterion is in scope for the assessment, and its change goes to the owner.
  - **Landing:** the same proposal (the roadmap's rule text is the owner's).
  - **Backlog:** 2026-12-05-capped-loop-rule-proposals-principles.
- **Lesson:** answer a calvin row by narrowing, or by pointing at the one definition in Design, never by restating it.
  - **Landing:** a skill edit to plugins/pd/skills/specifying/SKILL.md, step 4.
  - **Backlog:** 2026-12-05-pd-specifying-verifying-lessons-each.
- **Lesson:** a new reader of another program's input is replayed over the project's real input.
  - **Landing:** a skill edit to plugins/pd/skills/verifying/SKILL.md, the blocker paragraph.
  - **Backlog:** 2026-12-05-pd-specifying-verifying-lessons-each.
- **Lesson:** an unmarked backward move hides from the retro trigger.
  - **Landing:** a check in plugins/pd/scripts/pd-lint.
  - **Backlog:** 2026-12-05-pd-retro-trigger-checks-pd.
- **Lesson:** a budget raised by decision is a cost overrun.
  - **Landing:** a check in retro_triggers, plugins/pd/scripts/pd_common.py.
  - **Backlog:** 2026-12-05-pd-retro-trigger-checks-pd.
- **Lesson:** the greens list carries node ids from the JUnit, never a count or a summary.
  - **Landing:** an agent edit to plugins/pd/agents/merger.md.
  - **Backlog:** 2026-12-05-pd-merger-greens-list-carries.

## Actions

- **Raise priority:** 2026-12-02-stop-gate-count-running-background. It caused five more no-progress stops here.
- **Filed by this item:**
  - 2026-12-05-floor-verify-pass-7-warnings;
  - 2026-12-05-floor-security-review-warnings-review (S1, S2);
  - 2026-12-05-floor-plain-text-refusal-names;
  - 2026-12-05-floor-richer-bash-exemptions;
  - 2026-12-04-floor-command-reader-left-out;
  - the earlier pass-warning lines;
  - the four retro lines above.
- **For the owner:**
  - qa@12-05 17:14 Q12 still waits on a ruling: a task whose only usage sits in unlistable subagent reports reads total 0 with no gap.
  - The next roadmap item is floor-checks-across-the-task-tree.

## Not checked

- **The commit list and diff stat:** the facilitator had no shell. The conductor's count is 137 commits before finish.
- **This item's own token total by the floor's count:** not in log.md.
- **Codex's wrapper tokens:** whether they fall inside the Stop gate's count.
- **Earlier retros:** only the five dated 2026-11-03 and later were read.

## Addendum: PR #53's review and Verify pass 8 (2026-12-06)

<!-- Written by the conductor at the second Finish, from log.md's 2026-12-06 entries; figures cite their entries. -->

**Trigger, again**
- **An eighth backward move:** phase@2026-12-06 00:20 `finish -> design (back)`, the seventh marked `(back)`.
- **The cause:** the CI review on PR #53 (review@2026-12-06 00:20#R1). A failed git lookup refused every Bash, Write and Edit call even in projects that never set `floor_checks`. That covered an empty `.git/`, a broken `.git` file, a corrupt HEAD and a dubious-ownership checkout. pd registers the hook for every project, so it would have hit any pd user's container checkout.
- **The owner's answer:** "Fix on this PR first" (decision@2026-12-06 00:20). It supersedes decision-2@2026-12-05 21:01.

**What the earlier passes saw**
- **Q33 was graded a warning.** qa@2026-12-05 17:14#Q33 flagged this very case.
- **The hard-stop question named too little.** It listed only a corrupt HEAD and a stale worktree admin dir, so the owner ruled "fail closed" without the dubious-ownership, broken-pointer and empty-`.git` layouts (decision@2026-12-06 00:20, `Supersedes:`).
- **The security review approved the range.** It approved e2e91b6a..bc87d71b (review@2026-12-05 21:15) and read the raise as "fail closed".
- **The second warning-turned-blocker:** pass 8's review R1 (review@2026-12-06 03:29) was qa@2026-12-05 17:14's Q39, also graded a warning.

**Outcomes**
- **Design and plan:** one joint Codex review, three cycles:
  - 4 blockers (review@2026-12-06 00:38);
  - 1 new blocker, N1 (review@2026-12-06 00:42);
  - approved (review@2026-12-06 00:44).
- **Task 17:** merged with proof pass and 0 fix cycles (run@2026-12-06 01:40):
  - 19 test_t17 nodes red at the first commit, 20 green;
  - the merger again passed no greens, so the conductor read them from the JUnit;
  - the implementer ran no mutants, so QA ran them at Verify.
- **Verify pass 8:** passed (qa@2026-12-06 03:29, commit 17a8f282, the battery at 1208 passed).
  - **Review R1:** fixed in one cycle.
  - **PR review findings:** R1 and R2 closed, on V6 at 17a8f282 plus V7 and Task 17's mutants at ee0bcf27.
- **Q1, measured live:** SessionStart still writes 'guard failed' to stderr in failed-lookup layouts. A `claude -p` session showed it reaches neither the model nor the reply (note-2@2026-12-06 03:29). Backlogged.
- **Cost:** the Stop gate's count rose from 55,997,581 (metrics@2026-12-05 23:02) to 60,529,589 (metrics@2026-12-06 03:38+08:00). The two pd workflow runs report 24,841 and 107,132 output tokens (run@2026-12-06 01:40, run@2026-12-06 03:29).

- **Security review, second Finish:** approved (review@2026-12-06 03:38+08:00) over bc87d71b..071b62c7: S1 unchanged as a warning, S2-S5 notes. S3 and S4 are the pass-through zones Task 17's C3 and C4 sanction inside an active tree (backlog 2026-12-06-floor-second-security-review-notes).

**Reflections**
1. **A warning on a refusal or observation seam doesn't stay a warning.** Q33 and Q39 were both graded warnings in pass 7, and the next reviewer made each a blocker. The grade measured how often a layout occurs. It didn't measure the hook's reach: every pd project, every container checkout.
2. **A ruling is only as good as the cases its question names.** The Q33 question was decision-ready in form but listed two rare layouts. The layouts that made the CI review a blocker were the common ones.
3. **The rule was pinned where the design reviewer looked, not where the code branches.** Task 17 pinned the failed-lookup rule at `_context`. `session_start` calls `_toplevel` itself, so SessionStart still reports the failure (Q1). The advisor's earlier brief named `_context` alone.

**Takeaways** (each lands as one backlog line; none edits pd on this branch)
- **Lesson:** in a `risk: security` item, a QA warning on a refusal or observation seam goes to the owner as a hard stop, with every layout it hits, before Finish.
  - **Backlog:** 2026-12-06-pd-verifying-hard-stop-questions.
- **Lesson:** a hard-stop question about a refusal rule lists the layouts the rule hits, the common ones first, each probed.
  - **Backlog:** 2026-12-06-pd-verifying-hard-stop-questions.
- **Lesson:** a rule pinned at one call site lists every caller of the function it guards.
  - **Backlog:** 2026-12-06-pd-verifying-hard-stop-questions.

## Addendum: reopens after the second Finish, Tasks 18-23 and Verify passes 9-13 (2026-12-06 to 2026-12-07)

<!-- One pd:retro-facilitator dispatch wrote this from log.md's entries after metrics@2026-12-06 03:38 up to phase@2026-12-07 12:49 verify -> finish, and from the branch reflog; the conductor checked its cited entries and added the fourth security review's lines. Every figure cites its entry. Times are +08:00. -->

**Trigger, again**
- **Six more backward moves,** each marked `(back)` with `Reason:` and `Invalidates:` lines.
  - **Owner rulings (5):** phase@2026-12-06 09:27 `finish -> design` (PR #53's second CI review, W1); phase@2026-12-06 13:31 `finish -> design` (pass 9's QA Q1); phase@2026-12-06 16:09 `verify -> design` (pass 10's QA Q1-Q3); phase@2026-12-06 19:30 `verify -> design` (pass 11's QA Q1 and Q2); phase@2026-12-07 02:11 `verify -> design` (pass 12's QA Q1 and Q2).
  - **The conductor's own (1):** phase@2026-12-06 17:12 `implement -> create-plan`: the gate prototype's whole suite failed 12 cases Task 20's C4 didn't name; the run stopped before its first commit.
  - **Running count:** the 9th to 14th marked moves, 15 in all with the unmarked move at 12-03 12:07.
  - **A correction to addendum 1:** it called phase@2026-12-06 00:20 "the seventh marked"; the retro's Trigger lists seven marked moves before it, so it was the eighth.
- **Two more caps:** capped@2026-12-06 16:41 (Task 20) and capped@2026-12-06 23:54 (Task 21), the 13th and 14th capped entries. Both were design reviews; the independent assessor settled both with "narrow". No Verify pass capped.

**What happened** (per reopen: the finding, who found it, who saw its class first)
1. **W1, symbolic-ref's `-m <reason>` (09:27).** PR #53's CI review graded it a warning (review@2026-12-06 09:27#W1); the owner said "Fix the warning first". No earlier entry names symbolic-ref's option values. Task 18 merged with 0 cycles (run@2026-12-06 11:27). Verify pass 9: 2 blockers fixed in 1 cycle (review@2026-12-06 13:18); R1 was pass 8's `_in_git_dir` fix still exempting a lookalike ancestor, graded a note twice before (qa@2026-12-06 03:29#Q6, the second security review's S5). The third security review approved (review@2026-12-06 13:26) and advised keeping the git global-option gap as a limit: "fixing -c alone closes no class".
2. **Git global options hide a task change (13:31).** Pass 9's QA, a warning (qa@13:18#Q1), seen since pass 3 (qa@2026-12-04 17:31#Q1, backlog 2026-12-04-floor-verify-pass-3-left). The owner chose "Fix on this PR" over the recommended limit (decision@13:31). Task 19 (run@15:23); pass 10 approved with 0 blockers (review@16:02), battery 1,272.
3. **The same class on two more paths, plus a hole Task 19 opened (16:09).** Pass 10's QA: Q1 (an unreadable call) and Q2 (a nested `bash -c` merge), pre-existing; Q3 new: Task 19 let `git -c core.hooksPath=<dir> merge <done task>` run a hook on base with no task, a merge allowance review@14:21 had accepted. "Fix on this PR (Recommended)" (decision@16:09). Task 20's design review capped after three entries, blockers 2, 2 and 1 (review@16:25, 16:35, 16:41): each fix to the merge-text backstop raised the next bypass. The assessor narrowed (note@16:54): judge plainness on the original command, 70 of 15,092 commands toward refusal, none released. Task 20 merged (run@18:45); pass 11 approved (review@19:23), battery 1,314.
4. **Redirections, quoted values and `git branch -m` get past the text checks (19:30).** Pass 11's QA, both pre-existing; "the third QA pass in a row" (qa@19:23#Q1) checks out. "Fix the class on this PR" (decision@19:30), the stretch's first question offering the class. The conductor chose a fail-closed text rule ORed beside the landed patterns: 124 mixes and 38 merges newly refused, 0 released (decision@20:06). A second hard stop added git and gh by path or case (decision@20:23); its question overcounted (6 and 5, re-derived 2 and 2 by note@20:28, which also withdrew decision@20:06's "no fail-open seam"). Task 21's design review capped after four entries, blockers 3, 1, 1 and 1 (review@22:48, 23:04, 23:47, 23:54): each replacement of the `$"…"` reading released refusals the base held. The assessor narrowed (note@2026-12-07 00:12): shell `-c` recursion keeps the base's case-sensitive rule and `BASH -c` becomes a Limit (backlog 2026-12-07-floor-guard-read-shell-c); its matrix found 128 releases in proto14 that 1,300 generated calls had missed. Task 21 merged (run@2026-12-07 01:30); pass 12 approved (review@02:08), battery 1,418.
5. **`gh api` merges, and a transcript unreadable from its start (02:11).** Pass 12's QA, both pre-existing: Q1 (a PR merge through `gh api` runs from an undone task; no entry names `gh api` before qa@2026-12-07 02:08) and Q2 (an unreadable transcript leaves "- complete" with 0 tokens; the class of the pending Q12, a note since qa@2026-12-05 02:55). "Fix both on this PR (Recommended)" (decision@02:11). Codex's design review: R1-R10 over four entries, blockers 5, 1 and 1, then approved (review@03:10, 07:50, 08:58, 09:18); calvin's two cycles (review-2@03:10, review-2@07:50). Task 23 split off Task 22 "so a cap on one doesn't hold the other". A narrowing was reversed: calvin's row 40 narrowed the gap rule, Codex R9 showed it left a task complete with none of its usage recovered, and decision@08:58 widened it, with a stop: another placement hole in cycle 3 goes to a cap, not a fifth rule. Cycle 3 approved. Tasks 22 and 23 merged (run@11:47); pass 13 approved with no blocker and no QA warning (review@12:48, qa@12:48), battery 1,511.
- **Owner answers in this stretch: 16.** Rulings (6): 3 took the recommended option (16:09, 20:23, 02:11), 1 overrode it (13:31), 2 had none marked (09:27, 19:30). Continue answers (10), all "Continue (Recommended)". One delegated ruling (decision@22:49: weigh three findings together).

**What worked**
- **Every task merged first time:** Tasks 18-23 each passed proof with 0 fix cycles (run@2026-12-06 11:27, 15:23, 18:45; run@2026-12-07 01:30, 11:47).
- **Prototype first:** for Tasks 21-23 the merged shell.py, guard.py and tokens.py are byte-identical to the reviewed prototypes (run@01:30, run@11:47).
- **The whole-suite run caught a plan gap before any commit:** the 17:12 move cost one stopped launch and one scoped review (review@17:14).
- **An added reading ended the `$"` cycle:** "replacing the parser's reading released refusals twice; an added reading can't" (review@23:47).
- **A generated base-vs-change differential backed the no-release invariant from review@22:48 on,** growing from 1,056 calls to 2,476 (note@00:12) and 3,244 (review@07:50); it still missed two releases the fourth security review found (below).
- **Reviewer claims were checked before acting:** each design-review entry carries a "Verified by the conductor" or "Checked by the conductor" line.
- **Verify converged once the class was fixed:** pass 9 had 2 blockers, passes 10-13 none.

**What didn't** (with the cost)
- **The instance was fixed before the class:** two reopens and about six hours (13:31 to 19:30). 13:31 offered only the instance fix (Task 19) or a limit, after the security review had said fixing `-c` alone closes no class; Task 19's fix produced pass 10's Q3.
- **Findings on refusal and observation seams kept turning into work:** pass 8's Q6 note became pass 9's R1 blocker; four of the five owner reopens (13:31, 16:09, 19:30, 02:11) came from QA warnings asked under addendum 1's lesson, and every QA warning behind 19:30 and 02:11 was in pre-existing code.
- **Review load:** 28 review entries and 5 qa entries (design and plan: 19 Codex, 2 calvin; Verify 5, PR 1, security 1).
- **The generated checks shared the author's blind spots:** the differential lacked directory commands (review@23:04), wrapper and directory targets (review@23:47) and shell spellings (note@00:12); each time a reviewer or the assessor found the release.
- **Claims led their verification:** decision@20:06's "no fail-open seam"; decision@20:23's overcounted figures; decision-2@2026-12-07 00:26 cited a calvin ledger at plan.md:502 that note@02:38 found doesn't exist.
- **Greens bookkeeping slipped again:** no greens on Task 18 (run@11:27), a pointer on Task 19 (run@15:23), a count on Task 22 (review@12:48#R6); Task 23's merger wrote no JUnit on its first attempt (run@11:47).
- **Ten more no-progress stops,** each while a review or suite ran (decision@2026-12-06 22:31, 22:40, 23:40; decision@2026-12-07 00:21, 00:23, 00:26, 07:44, 08:41; decision-2@08:58; decision@09:09); 17 on the item.
- **Debt carried through every pass:** review R3 (Task 15 C7's weak assertion) and R4 (private fixture imports) in all five passes; `pd-lint --isolation` checked nothing on any task or pass (qa@12:48#Q5).
- **Wall time:** 27h22m from phase@2026-12-06 09:27 to phase@2026-12-07 12:49: about 3h51m for W1, 2h38m for global options, 3h21m for pass 10's findings, 6h41m for the class, 10h38m for `gh api` and the gap rule. No entry from 03:10 to 07:44 while the cycle-1 re-review ran.
- **Cost:** 10 workflow runs, 24 agents; the `Tokens:` lines sum to 463,147 output tokens (implement 135,963, verify 327,184), the harness counts 1,632,064 with input; the stopped launch wf_c16761b1-984 has no run entry. Stop gate at this Finish: 84,779,778 (metrics@2026-12-07 13:00, inflated units, backlog 2026-12-03-pd-stop-gate-sh-s).

**Takeaways** (none edits pd on this branch, since an edit under plugins/pd/ would reopen Verify; each is a backlog line, or already filed or landed)
- **A hard-stop question about a QA warning offers three options, each with its measured cost:** the class fix, the instance fix and the limit, measured at the scope the rule judges. Backlog 2026-12-07-pd-verifying-hard-stop-question.
- **Change a fail-closed reader by adding a reading ORed with the old one, never by replacing it;** back no-release with a generated base-vs-change differential that gains each form a reviewer's release shows. Backlog 2026-12-07-pd-designing-change-fail-closed (also input to 2026-12-05-capped-loop-rule-proposals-principles).
- **A plan built from a prototype records the prototype's whole-suite run and names every existing assertion it changes** before implement-tasks launches. Backlog 2026-12-07-pd-planning-plan-built-prototype.
- **A note or warning on an observation seam goes to the owner before Finish:** already filed, 2026-12-06-pd-verifying-hard-stop-questions; pass 8's Q6 added as evidence.
- **A decision's claims trail their verification:** already landed, CLAUDE.md's "Non-vacuity test guard".
- **The greens list carries node ids from the JUnit:** already filed, 2026-12-05-pd-merger-greens-list-carries; Tasks 18, 19 and 22 added as evidence.
- **Every ordinal in a retro is re-derived:** already landed, CLAUDE.md's "Dispatch-briefing figures are restated literals too"; addendum 1's "seventh marked" slipped past it.

**Actions**
- New backlog lines: 2026-12-07-pd-verifying-hard-stop-question, 2026-12-07-pd-designing-change-fail-closed, 2026-12-07-pd-planning-plan-built-prototype.
- Evidence added: 2026-12-05-pd-merger-greens-list-carries (Tasks 18, 19, 22), 2026-12-06-pd-verifying-hard-stop-questions (pass 8's Q6), 2026-12-02-stop-gate-count-running-background (17 stops on this item).
- Fixed in place: 2026-12-06-floor-verify-pass-9-notes no longer says the git global-option gap stays on 2026-12-04-floor-verify-pass-3-left.
- Filed during this stretch: 2026-12-06-floor-post-file-leaks-pending, 2026-12-06-floor-verify-pass-9-notes, 2026-12-06-floor-third-security-review-notes, 2026-12-07-floor-guard-read-shell-c, 2026-12-07-floor-text-backstop-table-rows, 2026-12-07-floor-guard-oserror-arm-guard.
- For the owner: Task 23's C9 files an open discovery gap under the tasks its session called into, which may narrow Q12; the log records neither a ruling on Q12 nor a re-check.

**The fourth security review** (resolved on this branch)
- review@13:03 found S9 and S11, two releases against this PR's own earlier reviewed state (3f57327b) that every differential missed, and S10, a pre-existing merge bypass.
- The owner chose to fix all three on PR #53 (decision@2026-12-07 13:32+08:00). Task 24 retained S10 and S11. The assessor moved S9 to Task 25 at the cap (decision@2026-12-08 09:30+08:00).
- The scoped Opus re-check closed all three and returned no issues (review@2026-12-08 19:42+08:00, recorded in `3dc743d1`). It traced the Task 25 matcher, both redirection readings and the Git global-option check in the landed source.

**Not checked:** the facilitator had no shell; commit figures come from the branch reflog (66 updates after 17d120ac, 6 of them merges).

## Addendum • Tasks 24–25 and Verify pass 14

The scoped `pd:retro-facilitator` review used the work-item log and Git history through `b6f76d90`.

### Outcomes

- Three caps shaped the work (capped@2026-12-07 19:32+08:00, capped@2026-12-08 01:33+08:00 and capped@2026-12-08 12:45+08:00). The last Task 24 cap split S9 from S10 and S11. Tasks 24 and 25 then merged with proof passes and zero fix cycles (run@2026-12-08 16:21+08:00, merges `4bcc697d` and `dbde614f`).
- The owner selected the coarse xargs rule at 101 additional corpus refusals. Two documented refinements raised the expected count to 115 (decisions@2026-12-08 09:34, 11:03 and 13:21+08:00). The landed V19 run attributed all 115 added refusals to that rule (note@2026-12-08 18:32+08:00).
- The full battery passed with 1,671 pytest cases at `f7f55a33` after the final CHANGELOG correction (qa@2026-12-08 19:14+08:00). V18 matched all eight planned inputs through the committed tests, with 10 passes in each registration mode (note@2026-12-08 19:29+08:00). V19 found zero baseline releases and zero exceptions, with all 135 planned S9 verdicts matching (note@2026-12-08 18:32+08:00).

### Takeaways and actions

- A no-release comparison protects outcomes the baseline already gets right. An expected-verdict check covers behavior the patch is meant to add. The hardened V19 oracle checks both and fails on exceptions, invalid verdict types, lost merge-head counts or incorrect refusal attribution (note@2026-12-08 18:32+08:00). Carry this evidence into backlog `2026-12-07-pd-designing-change-fail-closed`.
- Compare the effective landed source with the reviewed prototype. The battery could pass with a shadowed definition. Source and AST checks verified the removal in `3db5a0c7` (note@2026-12-08 18:32+08:00).
- The recurring S9 misses needed a decision about the rule's scope and cost. The choice at decision@2026-12-08 09:34+08:00 addressed that class after the two Task 24 caps. Carry this evidence into backlog `2026-12-07-pd-verifying-hard-stop-question`.
- Pin QA after the release notes settle. The CHANGELOG is a test fixture for the Verify gate, so the final correction required a fresh battery (notes@2026-12-08 18:32 and 19:14+08:00).

Prototype reports are retained as historical receipts. The later QA entries and acceptance notes identify the revisions actually tested. The runner and interpreter cases outside Task 25's rule are tracked in the three reconciled backlog entries (note@2026-12-08 19:43+08:00).
