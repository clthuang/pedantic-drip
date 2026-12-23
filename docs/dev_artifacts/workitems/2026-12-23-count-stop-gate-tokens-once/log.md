<!-- Append-only history of 2026-12-23-count-stop-gate-tokens-once. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-23 12:19+08:00 note
Request (verbatim):
> summarise the findings and proposal from the harness audit
> Design, plan properly all changes at once and then use a subagent to premortem the design and plan and iterate up to three times. Don't implement yet
> ok, proceed with your proposal

The second message produced a draft design and plan for all nine audit changes, kept in agent_sandbox/2026-12-23/harness-audit-fixes/ (not committed). Codex premortemed them in three rounds: 5 blockers, 3 blockers, 1 blocker. The last blocker was fixed and not reviewed again, so the proposal was to split the work. The third message accepted it.

## 2026-12-23 12:19+08:00 decision
Q: Split the work in two (the defects first, then the agent instructions), set the token budget to 17 million, and remove the Unicode guard now although that restarts the CI timing trial?
A (user, verbatim): "ok, proceed with your proposal"

## 2026-12-23 12:31+08:00 review C1 — calvin-runner, cycle 1
Verdict: 27 questions, 9 blocker rows. Commit: f9cbfef6.
Ledger: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/calvin-cycle-1.md
Every question went to the conductor: each was about wording, consistency or observable behaviour, and none needed a new ruling.
Answered in shape.md's Requirements (ledger rows):
- 1, 2, 10, 14: a response is one (message.id, requestId) pair across all of a session's files, each token figure at its own largest. Probe over this project's saved transcripts: 20,554 usage lines, 1 without a requestId (0 tokens); 10,355 responses, 0 in two files, 0 in two sessions.
- 3, 11, 15, 16: the gate doesn't tell a gone file from an unreadable one; the misses this allows are listed as accepted, bounded and one-time.
- 4, 5, 17, 18: "returns nothing" is defined, B5 covers the output cap too, and labels name their question.
- 6: new expectation B8, what the two skills tell the conductor to do.
- 7, 8: counted as different scripts. Probe: hooks.json has 15 entries naming 10 scripts, 14 and 9 without the guard. "Live document" is replaced by a scan that must print nothing.
- 9: the budget's arithmetic is written out.
- 12, 13, 22, 24, 25, 26: claims narrowed to what is meant or measured, or their source cited.
- 19: the message names the command that shows the error.
- 20: a pd-status that never exits is Out; Claude Code's hook timeout ends it.
- 21: a raise in an item's log still wins; one unfinished item has one, 50,000,000.
- 23: new cases go inside the bash and node suites that existing pytest tests run whole.
- 27: the changelog lines are in Scope.

## 2026-12-23 12:41+08:00 review C2 — calvin-runner, cycle 2 (scoped)
Verdict: 25 of cycle 1's 27 rows answered; 11 open questions, 3 blocker rows. Commit: 89139440.
Ledger: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/calvin-cycle-2.md
Every question went to the conductor. Answered in shape.md's Requirements (ledger rows):
- 1: B8 is judged on the skills' text by the node suite; the opening paragraph now says what the second item holds instead of "agent instructions".
- 2, 3, 5, 6: B8 lists one report per label, `refute:<n>` and `synthesize` included, and where it goes; labels count from 1.
- 4, 10: a file is charged again only when others could still be read, by that file's whole total.
- 7: the scan is case-insensitive and allows a space. Probe: every other "unicode" outside history is a Python exception name.
- 8, 9: the comment above the key is rewritten; "about twice" is replaced by the measured 2 to 3.5.
- 11: saved original budgets stay.
Correction to cycle 1's row 21: no unfinished item has a raise. The 50,000,000 in 2026-12-02-principles-method-for-every-task stands in a `run` entry, and pd-stop-gate.sh:145 reads `decision` entries only, so the new default applies to that item.

## 2026-12-23 12:47+08:00 review C3 — calvin-runner, cycle 3 (scoped)
Verdict: all 11 rows of cycle 2 answered; 3 open questions, 0 blocker rows. The loop ends. Commit: 985d1877.
Ledger: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/calvin-cycle-3.md
All three went to the conductor and are answered in shape.md's Requirements:
- 1: the report template's verdict column gains "Untested" and "Unchecked".
- 2: an unchecked cause isn't named as a root cause unless the conductor checks it.
- 3: a miss happens once per occurrence and doesn't grow with later stops.

## 2026-12-23 13:43+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Sign off"

## 2026-12-23 13:43+08:00 phase specify -> design
Criteria signed off after three calvin cycles.

## 2026-12-23 14:02+08:00 review D1 — codex (fallback: no)
Verdict: changes requested. Commit: 8a583de585a17e396f94298ceac04847caccc093.
Stage: production
- R1 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/shape.md:203 — the design names no cross-file agreements with their proving commands.
- R2 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/shape.md:205 — the test strategy omits the assertions that tell the new failure reports from today's fallbacks.
- R3 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/shape.md:87 — the GateState edge points at finish's metrics, which read another file.
All three hold at source. Answers: "Agreements across files" lists six agreements, each with a command that was run; the Test strategy names the assertions that fail on today's code; the GateState edge now joins the session's saved count to the gate, and the metrics edge is gone.

## 2026-12-23 14:08+08:00 review D2 — codex (fallback: no)
Verdict: approved; scoped re-review, R1 to R3 resolved, nothing new. Commit: 13f9a99ac94f4dc3de12ad96b2d3d3ef684baaca.
Stage: production
Closes: review@2026-12-23 14:02+08:00#R1, review@2026-12-23 14:02+08:00#R2, review@2026-12-23 14:02+08:00#R3

## 2026-12-23 14:08+08:00 phase design -> create-plan
The design review closed after one revision.

## 2026-12-23 14:20+08:00 review P1 — codex (fallback: no)
Verdict: changes requested. Commit: 10e960899f440cdb567fb8ab75e088c281598f50.
Stage: production
- R1 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/plan.md:22 — C1 to C5 would pass with a count per file, a key of message id alone, or the largest single line.
- R2 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/plan.md:49 — C13 accepts weaker skill text than B8 asks for.
- R3 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/plan.md:48 — nothing checks that RESULT's verdict enum admits `unchecked`.
- R4 blocker docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/plan.md:56 — nothing compares REFERENCE_PARTITION itself with the collected inventory.
- R5 note docs/dev_artifacts/workitems/2026-12-23-count-stop-gate-tokens-once/plan.md:26 — C5 and C7 hold today and should say so.
All five hold at source. Answers: C1, C2, C5, C11 and C13 are rewritten; cases that hold today are marked; the constant moves from Task 4 to the conductor, after the merges, with a command that compares it.

## 2026-12-23 14:20+08:00 review-2 K1 — calvin-runner on plan.md
Verdict: 22 questions, 6 blocker rows. Commit: 10e960899f440cdb567fb8ab75e088c281598f50.
Ledger: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/calvin-plan.md
Every question went to the conductor. Answered (ledger rows):
- 1, 5, 6, 9, 11, 12: the same gaps as P1's R1 to R3, answered with them; C13 names the step, the place and the words looked for.
- 2, 3, 10: C6's fake prints an active item before it fails, the contract drops that output, and the line must hold the command's full path.
- 4: the contract and C10 say which agents nobody needed.
- 7, 8, 15, 22: the shared text says which cases must fail first, calls the patch differences a partial list, and states the problem; Task 4's author reports the scan's output.
- 13, 21: the constant's comment moves with it, and the CI trial's own steps for a changed inventory are listed.
- 14: the hook guide's `{"continue": true}` goes with the guard. Probe: no other hook prints it.
- 16 to 20: the conductor's steps, the changelog's contents, the undo and the install order are written out.
The contract edits in shape.md's Design go through the same scoped re-review as the plan's.

## 2026-12-23 14:27+08:00 review P2 — codex (fallback: no)
Verdict: approved; scoped re-review of the plan and the contract edits, R1 to R5 resolved, nothing new. Commit: d1230ebe53ea73a61f8321d0cbfea8564c282011.
Stage: production
Closes: review@2026-12-23 14:20+08:00#R1, review@2026-12-23 14:20+08:00#R2, review@2026-12-23 14:20+08:00#R3, review@2026-12-23 14:20+08:00#R4

## 2026-12-23 14:27+08:00 note
After that review one sentence of plan.md changed: which cases must fail at the first commit. A run of C1 to C5 in throwaway clones gave every expected number on the proposed gate (39 checks passed), and showed that C4 and C5 fail on today's gate only through totals carried over from C1 to C3.
No goal run is offered: the budget lands in this item while the installed gate still counts the old way.

## 2026-12-23 14:27+08:00 phase create-plan -> implement
The plan review closed after one revision, and calvin's questions on plan.md are answered.

## 2026-12-23 14:45+08:00 run implement-tasks — finished
Session: 9988a166-361c-49a0-ab7f-5bbe6dab1648. Agents: 8. Tokens: 108095. Journal: ~/.claude/projects/…/subagents/workflows/wf_8c0000de-bf7/journal.jsonl
- task 1: merged, proof pass, cycles 0, branch pd/2026-12-23-count-stop-gate-tokens-once/task-1
  case_map: C1=plugins/pd/hooks/tests/test_pd_stop_gate_goals.py::test_c6_existing_stop_gate_suite_passes, C2=plugins/pd/hooks/tests/test_pd_stop_gate_goals.py::test_c6_existing_stop_gate_suite_passes, C3=plugins/pd/hooks/tests/test_pd_stop_gate_goals.py::test_c6_existing_stop_gate_suite_passes, C4=plugins/pd/hooks/tests/test_pd_stop_gate_goals.py::test_c6_existing_stop_gate_suite_passes, C5=plugins/pd/hooks/tests/test_pd_stop_gate_goals.py::test_c6_existing_stop_gate_suite_passes; greens: test_c1_no_progress_asks_with_hard_stop, test_c1_token_cap_asks_with_hard_stop, test_c2_goal_reached_keeps_yolo_on, test_c3_brainstorm_or_rca_goal_holds_the_stop[brainstorm-Better onboarding], test_c3_brainstorm_or_rca_goal_holds_the_stop[rca-Crash on empty input], test_c3b_promotion_hold_yields_to_background_work_and_stops_nagging[brainstorm-Better onboarding], test_c3b_promotion_hold_yields_to_background_work_and_stops_nagging[rca-Crash on empty input], test_c4_promoted_brainstorm_defers_to_its_work_item, test_c5_a_held_stop_resets_the_read_count, test_c5b_an_unresettable_read_counter_does_not_release_the_stop; skipped: none
  runs: first 5e7ced34: fail (agent_sandbox/junit/task-1-first.xml: C1 231 not 217, C2 250 not 221, C3 and the rest off with them); head 3a87e873: pass; after the merge ee435b80: pass
- task 2: merged, proof pass, cycles 0, branch pd/2026-12-23-count-stop-gate-tokens-once/task-2
  case_map: C6=plugins/pd/scripts/test_pd_status_leftovers.py::test_c28_comment_and_hook_test, C7=plugins/pd/scripts/test_pd_status_leftovers.py::test_c28_comment_and_hook_test; greens: test_c25_every_reason_in_order, test_c26_no_leftovers_and_early_reports, test_c27_run_in_flight_and_other_branch_items_not_listed, test_c28_session_start_passes_the_section[clear], test_c28_session_start_passes_the_section[compact], test_c28_session_start_passes_the_section[resume], test_c28_session_start_passes_the_section[startup], test_c29_git_failure_drops_the_section[all], test_c29_git_failure_drops_the_section[branch --list], test_c29_git_failure_drops_the_section[worktree list], test_c29_outside_git, test_c30_git_cost_is_two_calls, test_c31_shared_helpers_only, test_c37_self_test_and_docstring, test_c39_same_named_tags_do_not_hide_branches, test_c41_held_branches_are_listed_once_and_are_not_strays, test_c46_pd_status_lists_a_stray_with_a_slash; skipped: none
  runs: first 1a058aba: fail (agent_sandbox/junit/task-2-first.xml: five C6 checks); head 1180ad11: pass; after the merge 804ae20b: tasks 1 and 2 pass
- task 3: merged, proof pass, cycles 0, branch pd/2026-12-23-count-stop-gate-tokens-once/task-3
  case_map: C8=plugins/pd/workflows/tests/test_workflows_node.py::test_c11_workflow_stubs_pass, C9=plugins/pd/workflows/tests/test_workflows_node.py::test_c11_workflow_stubs_pass, C10=plugins/pd/workflows/tests/test_workflows_node.py::test_c11_workflow_stubs_pass, C11=plugins/pd/workflows/tests/test_workflows_node.py::test_c11_workflow_stubs_pass, C13=plugins/pd/workflows/tests/test_workflows_node.py::test_c11_workflow_stubs_pass; greens: none; skipped: none
  runs: first dfe8c4be: fail (agent_sandbox/junit/task-3-first.xml: eleven checks across C8 to C11 and C13); head 5784b1c1: pass; after the merge b20f6f65: tasks 1 to 3 pass
- task 4: merged, proof pass, cycles 0, branch pd/2026-12-23-count-stop-gate-tokens-once/task-4
  case_map: C12=plugins/pd/scripts/test_registration_docs.py::test_c5_hook_and_script_docs_name_the_new_components and plugins/pd/scripts/test_registration_docs.py::test_c7_drift_validate_and_hook_suites_pass; greens: none; skipped: none
  runs: green-only, no first run; head af5534a2: pass; after the merge 348bd09d: tasks 1 to 4 pass
Every case not marked "holds today" is among the failures at its task's first commit, by name. The greens are the suites' other tests, which the change doesn't touch.
The merger saw pd-lint errors after each merge. They sit in two other active items and are the same at a496151a, before the build.

## 2026-12-23 14:53+08:00 note
The conductor's steps before Verify, each its own commit after the merges:
- Test inventory: 2,630 ids before, 2,622 after. Only the removed hook's 8 are gone and none is new. `REFERENCE_PARTITION` is the digest of the new list, the value measured before the build.
- The CI timing series that ends here: 14 attempts from run 49875490935, 11 agreeing, 11 timed trial runs with a median of 1,613 seconds against a goal of 60. The report is saved beside this item's other local files (`ci-trial-series-1.json`).
- Changelog, then the budget: 17,000,000 in the new count.

## 2026-12-23 14:53+08:00 gate agreements across files
Commit: 62ecf224035a0fc2d6c98921a4fda65734d67321. Each command in shape.md's table of that name gave the result stated for after the change:
- fan-out fields, verdicts and the skills' words: the node suite, all passed.
- hooks.json, hook files and the README's count: 8 passed.
- the removal scan: nothing. It first found the new comment in scripts/ci_report.py, reworded in the commit above.
- the inventory: 2622 True.
- the budget the gate reads: 17000000.
- Method files changed against main: none.

## 2026-12-23 14:53+08:00 phase implement -> verify
All four tasks are merged with their proofs, and the conductor's steps are done.

## 2026-12-23 17:18+08:00 run verify-change — stopped, not credited
Session: 9988a166-361c-49a0-ab7f-5bbe6dab1648. Agents: 2. Tokens: 166498. Cycles: 0. Reviewed commit: 1e0001cca751aa4185bf310101326b806dc59d1b. Journal: ~/.claude/projects/…/subagents/workflows/wf_e72a1f12-478/journal.jsonl; both results: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/verify-run-1-results.json
Codex stopped at the handoff (R0) before reviewing any code: the gate entry of 14:53 names no raw output. The finding is right, and the gate entry below supplies it.
QA passed `bash scripts/test-all.sh` at that commit (2622 tests, 2:05:13, no flakes). This doesn't count for the exit check: the commit has changed since, so the next run repeats it. QA found three test gaps and no fault in the code. Commit cd3e57d03e0011d95c5656249b32727965743172 closes them, and each of QA's four mutations now fails the node suite.

## 2026-12-23 17:18+08:00 gate agreements across files, run again
Commit: cd3e57d03e0011d95c5656249b32727965743172. Replaces the gate entry of 14:53. Each command in shape.md's table of that name gave the result stated for after the change. Raw logs, each with its commit, command, output and exit code: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/agreements-2/
- 1-node-suite.log: all passed.
- 2-registration-docs.log: 8 passed.
- 3-removal-scan.log: no output; exit 1 is git grep's "no match".
- 4-inventory.log: 2622 True.
- 5-budget.log: 17000000.
- 6-method-files.log: no output.
The build's raw proofs are in agent_sandbox/junit/: `task-<n>-first.xml` and `task-<n>-head.xml` for each task's two runs, and `task-<n>-post-<m>.xml` for task n's run after task m was merged. Task 4 is green-only, so it has no first run: the `task-4-first.xml` there is another item's, dated 2026-12-03.
The inventory's two lists are agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/inventory-before.txt and inventory-after.txt.

## 2026-12-23 19:36+08:00 run verify-change — finished
Session: 9988a166-361c-49a0-ab7f-5bbe6dab1648. Agents: 2. Tokens: 173999. Cycles: 0. Journal: ~/.claude/projects/…/subagents/workflows/wf_f6a8d208-bf4/journal.jsonl; both results in full: agent_sandbox/2026-12-23/2026-12-23-count-stop-gate-tokens-once/verify-run-2-results.json

## 2026-12-23 19:36+08:00 review verify — codex (fallback: no)
Verdict: approved, no findings. Commit: eaece4c4da0f7d0cdcda0a0439b32a2d0e303a6a.
Stage: production
It checked B1 to B8, every C1 to C13 mapping and assertion, the listed greens, the raw task proofs and the gate's raw logs. It ran its own fan-out and token-count probes. It read the suites' saved results and didn't rerun them, being read-only.

## 2026-12-23 19:36+08:00 qa
Commit: eaece4c4da0f7d0cdcda0a0439b32a2d0e303a6a
Ran: `bash scripts/test-all.sh` -> pass
Criteria gaps: B1: a response copied into another session's transcript is charged again, and if Claude Code renames either id, every repeated line counts again. B2, B3: the two misses shape.md accepts. B4, B5: agents were stubs, so how the live runtime signals a dead agent wasn't exercised. B6: an installed 9.1.0 keeps the guard until the release is installed. B7: only the exit code is read, so a pd-status that exits 0 with wrong output still looks like an empty project. B8: the checks read the skills' text, not a live run. The suite ran once (2622 passed in 2:13:25), so no flakes listed doesn't prove none exist.
- Q1 warning .claude/pd.local.md:19 — security signal on the word token, a usage count and not a credential.
- Q2 warning CHANGELOG.md:12 — security signal on the word token, a usage count and not a credential.
- Q3 warning plugins/pd/hooks/pd-stop-gate.sh:50 — security signal on the word token, a usage count and not a credential.
- Q4 warning plugins/pd/hooks/tests/test-pd-stop-gate.sh:118 — security signal on the word token, a usage count and not a credential.
- Q5 warning plugins/pd/skills/brainstorming/SKILL.md:27 — security signal on the word token, a usage count and not a credential.
- Q6 warning plugins/pd/skills/root-cause-analysis/SKILL.md:45 — security signal on the word token, a usage count and not a credential.
- Q7 warning plugins/pd/workflows/rca-fanout.js:47 — security signal on the word token, a usage count and not a credential.
- Q8 warning plugins/pd/workflows/research-fanout.js:32 — security signal on the word token, a usage count and not a credential.
- Q9 note plugins/pd/workflows/research-fanout.js:42 — No test pins the FanoutResult rule that the synthesizer isn't listed in unanswered when there are no findings. The code is right today, and the `all.length &&` guard is older than this change.
- Q10 note plugins/pd/hooks/tests/test-pd-session-start.sh:67 — C6 uses only a pd-status that exits 1, so it doesn't prove that the message carries the real exit code (B7). The code is right today.

## 2026-12-23 19:36+08:00 decision
Q: Does the Stop gate token-count change need the security risk tag? The risk scan flagged 8 lines for the word "token" (Q1 to Q8, each quoted in the question).
A (user, verbatim): "No tag (Recommended)"
Risk: none (security) — all 8 hits are LLM usage counts, not credentials. The security review still runs at finish.

## 2026-12-23 19:36+08:00 note
Q9 and Q10 go to the backlog. Both are notes on missing tests for code that is right, and a test change now would repeat the two-hour suite.

## 2026-12-23 19:40+08:00 phase verify -> finish
Codex approved the whole diff with no findings, the full suite passes on the reviewed commit, and the risk signals are settled.

## 2026-12-23 19:46+08:00 review finish — security-reviewer
Verdict: approved, no findings. Commit: f64660746ac9c79078f80e40fd2b0db0672b1f67.
It traced the transcript values, the session-start text and the removed hook's registrations, and searched the net diff for secrets. A scan of all 34 commits and their messages then found no key, address, home path or other project's name added.
An older gap, not made worse: a usage figure of Infinity in a transcript would end the gate with an error and let the stop through. It found no practical way for a repository to cause it.

## 2026-12-23 19:46+08:00 metrics
Mode: standard. Tokens: 14670680 (source: ~/.claude/pd/gate/35d90c4f9cf7bb47/2026-12-23-count-stop-gate-tokens-once.json).
Budget: workitem_token_budget=50000000
The installed 9.1.0 gate kept this total, so it's in the old count: more than twice the tokens really used.

## 2026-12-23 19:46+08:00 note
No retro trigger. The docs match the change: 9 hooks in hooks.json, in the table and in the count, and every user-visible change is in the changelog.
