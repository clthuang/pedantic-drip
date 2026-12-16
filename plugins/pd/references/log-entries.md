# `log.md` entry shapes

One block per entry kind (plan Part B §6). A work item's entries go in its `log.md`; a single-file item's go under its `## Log` section, which is the file's last section. `pd-lint`, `pd-status` and `phase-gate.sh` parse these shapes; change them here first.

## The rules every entry follows

- **Heading:** `## <YYYY-MM-DD> <HH:MM±hh:mm> <kind>[-<n>][ <rest>]`, the local time with its UTC offset. The kind is from the closed list: `decision`, `phase`, `review`, `qa`, `gate`, `run`, `handoff`, `replan`, `metrics`, `defect`, `note`, `capped`.
- **Same kind, same minute:** the second entry's kind gets `-2` (`review-2`), the third `-3`.
- **Append-only.** An entry is never edited after its commit.
- **References** to an entry are `<kind>@<YYYY-MM-DD> <HH:MM±hh:mm>`, plus `#<item id>` for one issue, follow-up or assumption inside it: `review@2026-10-14 11:30+08:00#R1`, `review-2@2026-10-14 11:30+08:00#R1`, `capped@2026-10-14 16:00+08:00#A1`.
- **`Closes: <ref>[, <ref>…]`** in a later entry closes a blocker or an assumption. A `review` or `qa` entry reporting the fix, a `decision`, a `capped` entry, or a backward `phase` entry that replaced the artifact may close one. A blocker with a proposed rejection closes only through a `decision` whose answer is the user's.
- **Issue lines** in a `review` or `qa` entry: `- <id> <blocker|warning|note>[ harden-later] <file>:<line> — <claim>`. The ids are unique within the entry (`R1`, `Q1`). The optional ` harden-later` token marks an issue a stage-mvp work item defers.
- **Cited commits:** `Commit: <hash>` (or `Fixed by: <hash>` in a `defect`). `pd-lint` checks that each one exists.
- **Figures** come from a primary source, cited in the entry: a gate log, git, or the workflow run's `journal.jsonl`.
- **A converted legacy entry** carries a `Status: closed (legacy)` line; its blockers count as closed.

## The kinds

### decision
A ruling. The answer line is `A (user, verbatim): "<quote>"`, `A (conductor): <ruling>`, or `A (conductor, on the user's behalf): <ruling>` in a print-mode run. Criteria's sign-off asks exactly `Q: criteria signed off?`. A decision answering a cap stop adds `answers: capped@<YYYY-MM-DD> <HH:MM±hh:mm>`. A "continue" at the token cap raises the work item's budget with `Budget: workitem_token_budget=<n>` (the latest such line counts).

```markdown
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes, ship B1 to B4."
```

**Optional Method pilot.** For a new criteria ruling add one `Acceptance:` line with a JSON object containing `source`, `disposition` (`approved`, `declined` or `pending`), `actor` (`user` or `conductor`) and `authority`. The source and authority are pinned references as described under [handoff](#handoff). Retain the original answer and all applicable decision fields. Never add fields to a committed decision.

For this pilot `bind` recognizes an explicit “Yes” or “Approved” with optional final period or exclamation mark. A suffix such as “, ship B1 and B2” or “, approve B1 to B4” must name every distinct mapped outcome in order. Qualifiers, partial scope and other wording need clarification in a new decision. Use the applicable authority section in the project’s own records. `Owner: user` identifies the owner. `Delegate: SESSION until ISO_TIMESTAMP` names the delegated session and its timezone-aware expiry. `Reserved:` rules exclude delegation. A route exempt from sign-off references a rule with `Sign-off: exempt` and an applicable `Example: input -> outcome`. The conductor must independently confirm the rule, actor, scope and original answer. The helper grants no authority.

**Decision record.** A decision answered `A (conductor, on the user's behalf):` (YOLO, or print mode) carries one line starting with each of these labels, in this order. `pd-lint` errors on a missing one.

```markdown
## 2026-11-26 15:55+08:00 decision
Q: which name does the helper take?
A (conductor, on the user's behalf): parse_config
Session: <session id>
Stage: <mvp|production>
Pros/cons: <the options and what each costs>
Trade-off: <what the choice gives up>
Implications: <what follows from it>
Premortem: <how it fails, and the check that would show it>
```

**YOLO confirmation.** The first entry a YOLO session writes to each item's log:

```markdown
## 2026-11-26 15:50+08:00 decision
Q: Hard stop: turn YOLO on for this session?
A (user, verbatim): "Yes, turn YOLO on."
Session: <session id>
```

**Risk waiver.** A decision line `Risk: none (<tag>) — <reason>` waives that risk tag's signal at Verify.

**Probe ruling,** one per `B<n>: Probe:` expectation, asked through a `Hard stop:` AskUserQuestion with the options "Met" and "Missed":

```markdown
## 2026-11-26 17:00+08:00 decision
Q: Hard stop: <the probe's question>
A (user, verbatim): "<the chosen option, starting Met or Missed>"
Ruling: B<n>
Next: none (Met only) | phase <from> -> <to> (back) | backlog <id>
```

### phase
A phase transition. `(back)` marks a backward move, which names what it invalidates. Triage records each skipped stage, with the reason, in its own `phase triage -> <first stage>` entry.

```markdown
## 2026-10-14 15:40+08:00 phase verify -> design (back)
Reason: the contract named no error for an empty input.
Invalidates: plan.md.
Closes: review@2026-10-14 11:30+08:00#R2
```

### review
One review call's result: the reviewer, whether Codex fell back, the verdict, the commit reviewed and one issue line per finding. A proposed rejection is a `Rejects:` line with file:line evidence; it doesn't close the blocker. A review entry of a review call (not a calvin cycle) carries a `Stage: <stage>` line, copied from the reply's stage.

```markdown
## 2026-10-14 11:30+08:00 review M1 — codex (fallback: no)
Verdict: changes requested. Commit: 6ccfa3a5.
Stage: production
- R1 blocker src/pd/parse.py:41 — an empty input raises KeyError, not the contract's EmptyInput.
- R2 warning harden-later src/pd/parse.py:88 — the retry loop is unused.
Rejects: review@2026-10-13 10:05+08:00#R3 — src/pd/io.py:12 already closes the handle.
```

**Harden-later backlog line.** At finish, a stage-mvp work item's `harden-later` issues get one `backlog.md` line ending `(from: workitems/<id>)`, naming each issue by its reference, for example `review-2@2026-12-01 10:00+08:00#R3`.

### qa
One QA battery run: the commit it ran against, one `Ran:` line per `qa_battery` command, what passing each criterion would still allow, issue lines, a `Rejects:` line per proposed rejection of its own `Q` issues, and in Verify one `Fixed: <id> by <commit> — <test, or "removal">` line per fix, with a `Closes:` line naming the fixed review issues. Every `Rejects:` and `Closes:` ref names the entry that raised the issue.

```markdown
## 2026-10-14 12:30+08:00 qa
Commit: 6ccfa3a58696ad25adca245d2568a6233de347d2
Ran: `uv run pytest -q --junitxml=agent_sandbox/junit/qa.xml` -> pass
Ran: `./validate.sh` -> pass
Criteria gaps: B2 — passing it still allows an unsorted result.
- Q1 blocker tests/test_parse.py:10 — no test covers B3's empty input.
```

### gate
A mechanical gate's result, with its figures and the raw log's path.

```markdown
## 2026-10-14 12:05+08:00 gate implement — pass
G1 4920/2, G2 51/1, G3 0/0. Raw logs: agent_sandbox/2026-10-14/m1/.
```

### run
A workflow launched or finished. A finished `implement-tasks` run lists each task it landed (a resumed run, only the ones it ran), each followed by an indented `case_map:` line and a `runs:` line (the merger's account of each proving run); `phase-gate.sh implement` and Verify's reviewer read the task lines across every `run` entry, and a resumed run reads them back. A goal's first `run` entry records the original `workitem_token_budget` (or `unset`).

```markdown
## 2026-10-14 14:00+08:00 run implement-tasks — finished
Session: 0b5e…  Agents: 6. Tokens: 412000. Journal: ~/.claude/projects/…/journal.jsonl
Budget: workitem_token_budget=unset
- task 1: merged, proof pass, cycles 0, branch pd/2026-10-14-x/task-1
  case_map: C1=tests/test_parse.py::test_empty_input; greens: none; skipped: none
  runs: first 3f2a…: fail (agent_sandbox/junit/task-1-first.xml, NotImplementedError); head 6ccfa3a5: pass
- task 2: merged, proof pass, cycles 1, branch pd/2026-10-14-x/task-2
  case_map: C2=tests/test_io.py::test_round_trip; greens: none; skipped: none
```

### handoff
What the next session needs that `## Now` can't hold.

```markdown
## 2026-10-14 18:00+08:00 handoff
Next: run /pd:verify. Open: R1 waits on the user's ruling.
```

**Optional Method pilot.** Append one `Method:` line beneath `Next:`, containing the complete checkpoint as single-line JSON. See the closed field definitions [in the reader](../scripts/method_handoff.py). All references have `at` (full Git commit), `path` (literal repository-relative file), `select` and `sha256` (raw selected bytes). Select one `heading:## Requirements`, `entry:decision@2026-10-14 09:12+08:00` or historical `line:2`. Include the heading and all bytes up to the next peer or higher heading or end of file. Preserve line endings. Chain checkpoints by id in publication order. A handoff can describe an approval or observed outcome only by pointing to its original evidence.

When drafting a live checkpoint, copy the current `proofDue` strings into `open` and retain unresolved project questions. Compare them with `published.event.open` before submitting. A live review can satisfy a local check while its portable receipt is still due. In that case `prepare` lists the additional obligation. Resubmit the same id with that obligation included. Describe observations and failures in the live summary. Reserve pass claims for a subsequent delivery with a pinned receipt. The conductor must check the meaning of every claim.

### replan
At finish, for a work item listed in a roadmap: the plan still holds, or what changed (the roadmap edit lands in the same commit).

```markdown
## 2026-10-14 18:30+08:00 replan
Plan: plans/2026-10-14-thin-pd.md — still holds.
```

### metrics
Written once, at finish: the mode, and the `Stop` gate's token total and original budget for the work item. `retro_triggers` compares the two, so a cost overrun counts even when no goal run wrote a `run` entry's `Budget:` line.

```markdown
## 2026-10-14 19:00+08:00 metrics
Mode: standard. Tokens: 1210000 (source: ~/.claude/pd/gate/0b5e….json).
Budget: workitem_token_budget=unset
```

### defect
A defect found after the merge, naming the commit that fixed it. On a done work item, a retro is owed until `retro.md` exists.

```markdown
## 2026-10-20 10:00+08:00 defect
The parser accepted a trailing comma. Fixed by: 9f2c1a7e.
```

### note
Anything else worth keeping: a flaky test, a small work item's overrun, finish's no-retro note.

```markdown
## 2026-10-14 13:00+08:00 note
Flaky: tests/test_io.py::test_timeout failed once, passed twice.
```

### capped
A loop reached its cap. Four lists, each `none` or `- ` items. Every follow-up has its `backlog.md` line, with `(from: workitems/<id>)`. Assumptions get ids, for `Closes:`.

```markdown
## 2026-10-14 16:00+08:00 capped verify
Deferred:
- R4: the retry policy, left for a follow-up.
Follow-ups:
- 2026-10-14-retry-policy
Decisions: none
Assumptions:
- A1: callers never pass a negative timeout.
Closes: review@2026-10-14 11:30+08:00#R4
```
