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
