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
