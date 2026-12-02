# Retro: pd-proof empty JUnit on the first post-merge run

<!-- Work item 2026-12-02-yolo-baseline-on-a-real-item. Written from one pd:retro-facilitator dispatch (2026-12-02), which re-derived every figure from log.md and git. Times are 2026-12-02 +08:00 unless another date is given. -->

## Trigger

Only one trigger fired: the `capped` entry, capped@16:24 (specify). phase-gate.sh finish reported "retro.md missing: log.md records a retro trigger (capped)".

- **What was capped:** calvin's third Criteria cycle (review C3@16:24) still had 3 blockers open, C49-C51. The revision answered them, but no fourth cycle checked it (assumption A1).
- **The owner's ruling:** "Accept, go to sign-off (Recommended)" (decision@18:02).
- **Other triggers:** none. No backward phase move, no defect entry, and no budget set (metrics@20:14: `workitem_token_budget=unset`).

## Aims

- **The fix:** make the merger's proving runs mean what the plan's command means. Under zsh, the Bash tool's shell here, an unsplit `pytest $a` became one missing path. pytest exited 4 with a 0-test report, and the merger logged it as a flake (note@16:04 and note@16:08 trace all three of the origin item's flake notes to such lines).
- **What was signed off:** B1-B10 in shape.md at 193466b7 (decision-2@18:02). The fix is one proving step, `pd-proof run`, which reads the command from plan.md and runs it under `/bin/bash -c` (decision@16:10, decision@16:16).
- **The roadmap's aim:** measure the baseline cost of one real item run at standard depth with YOLO on (decision@15:58).

## Outcomes

**What was delivered**
- **Tasks:** 2 of 2 merged, proof pass, 0 fix cycles. 4 agents, 52,228 tokens by the workflow's count (run@19:33).
- **Verify:** review@20:08 found 5 blockers. All 5 were fixed in 2 cycles (run@20:08: 6 agents, 106,609 tokens by the workflow's count), each with a test red before its fix (qa@20:08 Fixed lines: 696d490a→816c82c6, c91e23fc→5e347813; R5 a removal at 94331b2a).
- **Battery:** 462 passed at 94331b2a (qa@20:08) and again at 871018ca after Finish's docs edit (qa@20:18).
- **Security:** approved with 2 notes (review@20:13), filed as backlog 2026-12-02-pd-proof-run-require-junit.
- **Branch:** 15 files changed, +1,380/-30. The code part: pd-proof +138 lines changed, test_pd_proof_run.py +399, test_merger_proving_step.py +63, merger.md 22 lines changed.
- **Item total:** 4,922,857 tokens by the Stop gate (metrics@20:14).

**Stage by stage**

| Stage | Window (log) | Passes | Blockers per pass | Notes |
|---|---|---|---|---|
| Criteria | 15:58-16:24 active; 16:24-18:02 waiting on the owner | calvin C1@16:11, C2@16:16, C3@16:24 | 14, 7, 3 | capped@16:24; C66 deferred to backlog 2026-12-02-merger-bash-guard-refuse-merger |
| Contracts | 18:03-18:52 | Codex @18:29, @18:38, @18:45, @18:52 | 7; 3; 2; 0 | 3 fix cycles; R8@18:29 confirmed the cap's assumption A1 |
| Plan | 18:52-19:25 | Codex @19:00, @19:03; calvin @19:08, @19:17, @19:25 | Codex 7, 0; calvin 17, 6, 0 | calvin changed shape.md's contract after both Codex passes (note@19:17) |
| Execute | 19:25-19:34 | run@19:33 | none | the item's own bug recurred live (note@19:33) |
| Verify | 19:34-20:11 | run@20:08 (2 cycles) | 5 | 2 hard stops at 20:11 |
| Finish | 20:11- | security@20:13, qa@20:18 | 0 (2 notes) | 1 hard stop at 20:15 |

**Where review effort went**
- **Before code:** 12 of the 14 review entries, about 108 active minutes. Calvin wrote 151 rows (C1-C66, Q1-Q85), 47 of them blockers; Codex wrote 19 blocker lines (12 at Contracts, 7 at Plan).
- **After code:** 2 entries, Verify (5 blockers) and security (0).
- **Wall time:** Execute took 9 minutes; the owner wait at the Criteria cap took 98.

**What each round caught**
- **Criteria calvin** found the two structural decisions: a rule in merger.md or a runnable step (decision@16:10), and which shell defines a command's meaning (decision@16:16).
- **Contracts Codex** found git and filesystem hazards about one per pass, in two chains where each fix brought a git primitive with its own variant: R3 → N1 → N5 (tracked-path lookup) and R7 → N4 (commit resolution).
- **Plan Codex** found missing coverage: no valid `--first` case (R1), an express case that couldn't tell the two files apart (R5), today's merger.md:22 surviving C14 and C15 (R3).
- **Plan calvin** made the tests precise (fixtures, commit names, stderr wording). None of its 85 rows asked what the re-run rule's call must pass, and it left the erroring worktree run (Q53) and a failing `git worktree add` (Q39) as accepted gaps.

**Hard stops that reached the owner** (log.md, verbatim answers)
1. decision@15:57: turn YOLO on. Required.
2. decision@18:02: the Criteria calvin cap. The recommended answer held; Contracts' R8@18:29 confirmed A1 27 minutes after sign-off. It cost a 98-minute wait.
3. decision@20:11: the verify gate failing only on the owner's 9 untracked files. The owner: "In theory this should be handled more gracefully rather than a hard stop." The cause is phase-gate.sh:200-209 counting `ls-files --others` when no `source_paths` is set.
4. decision-2@20:11: the YOLO guard refusing the mergers' `git worktree remove`. The guard refused the conductor too.
5. decision@20:15: the Stop gate's "no progress" while the QA battery re-ran in the background. pd-stop-gate.sh:132-141 waits only for workflow and subagent tasks.

The roadmap's note@20:14 counts 7: also a first no-progress stop during a background Codex review (not logged), and "ready to merge?" at the PR.

**The bug recurred live in Execute (note@19:33).** Task 1's merger, the installed pd 8.2.0 merger.md, ran its proving command through an unsplit zsh variable (exit 127), and pd-proof then judged stale `task-1-first.xml` and `task-1-head.xml` (43 tests, not 39). The merger caught the count by eye and re-ran into `-2` copies; no check caught it. The record knew at 19:17 (Q74) that Execute runs the installed copy. The new merger.md was never run by a live agent (qa@20:08's B1 gap; A2 open).

**What Verify's review caught that Plan's reviews and calvin did not (review@20:08)**

| Finding | Already visible in the contract or plan? |
|---|---|
| R1: the re-run rule forces head mode and drops `--first` | Partly: MergerInstructions names the re-run but not its mode or `--first`; C15 checked only that the paragraph names `pd-proof run`. |
| R2: tracked-file checks skip paths behind a symlinked directory | No: the deletion rule and the tracked check are silent on symlinks. |
| R3: a failed worktree removal reported as a successful proof | Yes, as an outcome with no failure path; Q53 and Q39 left it untested. |
| R4: an unusable copy destination deletes the old report, then crashes | Yes: remove-before-run with no usability refusal breaks "On 2, nothing is removed". |
| R5: the old `pd-proof first/head` kept with no caller | Yes: Contracts R2@18:29 rerouted the last caller without asking what became dead. |

**One file-deletion surface, found at four layers.** Judgement's remove-before-run rule (D6) drew 8 findings: Contracts R1, R3, N1, N5; Verify R2, R4; security N1; QA Q9, still open. The risk decision at 15:58 ("no security surface") was never revisited after Contracts added deletion of plan-named paths.

**Record-keeping**
- **Tokens disagree by source:** a run entry's `Tokens:` is the workflow's own count (52,228 and 106,609), while the harness's usage lines give 203,269 and 392,130 subagent tokens for the same runs (roadmap note@20:14).
- **qa@20:08's lines are cut mid-word** (log.md:376-393). The cause is the conductor's log-writing script, which cut each gap at 420 characters and each issue line at 360; the full text is in the verify-change journal (note in log.md, 2026-12-02 finish).
- **A fix weakened a test:** the R1 fix 816c82c6 relaxed C15's every-call regex (qa@20:08#Q11); plan.md C15 now names the exception.

## Reflections

1. **Calvin earned its cost at Criteria, not at Plan.** Criteria's cycles produced the two decisions the design rests on. Plan's 85 rows on a 57-line, 2-task plan sharpened test wording but caught none of Verify's five blockers, and its contract edit (note@19:17) came after both Codex plan passes, unreviewed; QA's Q8 then found the R3 fix breaking that rule. This ordering is open backlog 2026-11-04-planning-run-calvin-plan-md.
2. **Git and filesystem hazards were again found one per pass.** The 2026-11-03 worktree retro landed `External output parsed` (designing/SKILL.md:37) for output a contract parses; here the hazards were inputs: a commit string git resolves, a path looked up as a pathspec, and paths the step deletes.
3. **An item that changes pd's own agents runs its Execute on the old copy.** The defect recurred live, and the fix's central behaviour was never run by a live agent. It rests on the next release's first implement-tasks run, or on the C66 guard.
4. **The stop the owner called unnecessary has been filed before and never fixed.** The 2026-11-03 worktree retro, the 2026-11-03 codebase-explorer retro and the 2026-11-26 retro all record the verify gate counting untracked files with `source_paths` unset (backlog 2026-11-04-pd-local-md-set-source).
5. **Under YOLO, two of the five logged stops had a recommended answer that held:** the cap (98 minutes) and the no-progress stop during a background job. Neither is a one-way door or a goal conflict.
6. **Deleting before the run was the most expensive design choice,** made knowingly (D6 rejected comparing modification times): 8 findings and one open crash (Q9).

## Takeaways

- **Resolving a git input from a string has its own traps** → CLAUDE.md `## Gotchas`, "Resolving a git input from a string" (landed, bd69ba27). Evidence: review@18:38#R7, @18:45#N4 and #N5.
- **The verify gate should not stop on untracked files the branch never touched** → check in `phase-gate.sh:204-207`, plus `source_paths`/`test_paths` in `.claude/pd.local.md`. Not landed: backlog 2026-11-04-pd-local-md-set-source (2026-12-02-verify-gate-pd-lint-isolation now marked the same fix). Evidence: decision@20:11 and Reflection 4.
- **Checklist lines:** a contract that deletes a path names its filesystem variants and rechecks the risk tag; an agent-instruction case pins the tool call's arguments; a new entry point names the old one's fate; log-entries says what a run's `Tokens:` measures → designing and planning skill edits, `references/log-entries.md`. Not landed (a skill edit after Verify needs its own review): backlog 2026-12-02-designing-planning-checklist-lines-yolo.
- **A pd item that changes an agent runs its own Execute on the installed copy** → backlog 2026-12-02-pd-item-changes-agent-skill (the `--plugin-dir` remedy is unverified).
- **The Stop gate waits for a background shell, and every owner answer to it is logged** → check in `pd-stop-gate.sh:132-141`. Backlog 2026-12-02-stop-gate-count-running-background.
- **Leftover proof worktrees are invisible** → backlog 2026-12-02-pd-status-lists-every-registered.
- **calvin on plan.md before the test-case review** → existing backlog 2026-11-04-planning-run-calvin-plan-md.

## Actions

- **Filed by this item:** 2026-12-02-pd-proof-run-refuse-file (QA Q5, Q8, Q9); 2026-12-02-pd-proof-run-require-junit (security N1, N2); 2026-12-02-designing-planning-checklist-lines-yolo; 2026-12-02-pd-item-changes-agent-skill; 2026-12-02-pd-status-lists-every-registered; 2026-12-02-stop-gate-count-running-background.
- **Merged:** 2026-12-02-verify-gate-pd-lint-isolation into 2026-11-04-pd-local-md-set-source.
- **Raise the priority of** 2026-12-02-merger-bash-guard-refuse-merger (C66): the only mechanical test of A2.
- **Widen** 2026-11-04-conftest-hostile-refs-repository-fixture with a branch named like a short hash and a path holding glob characters.
- **For the owner:** remove the 4 proof worktrees (`agent_sandbox/wt/first`, `wt/head`, `wt2/first`, `wt2/head`) in a terminal or with YOLO off; the 9 untracked `docs/workflow-*` files are in `stash@{0}`; decide whether a calvin cap under YOLO may proceed on your behalf when the next review checks its assumption; after the next release, read the first implement-tasks run's merger transcripts for a typed runner line (closes or reopens A2).

## Not checked

- The exact moment the cap question was asked (commit times not read); the 98 minutes is capped@16:24 to decision@18:02.
- Whether a finished background shell wakes the session, which the Stop gate proposal depends on.
- Whether `--plugin-dir` reaches workflow-dispatched agents.
- Earlier retros read: the four dated 2026-11 and later only.
