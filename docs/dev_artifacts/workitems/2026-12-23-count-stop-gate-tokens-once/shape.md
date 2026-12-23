# Shape: Count Stop gate tokens once and stop hiding failures

## Requirements

First of two items cut from the harness audit of 2026-12-22: the defects that test suites can prove. The second item (backlog `2026-12-23-agent-files-ds-review-commands`) changes the data-science review commands and four agent files, whose effect shows only in live model runs.

### Goals

- **Spend is counted once.** The Stop gate's total counts each API response's tokens (input, output and cache writes; cache reads stay out, as today) once, apart from the misses accepted under "Edge cases". The budget is then a figure in real tokens.
- **Two failures stop reading as "nothing found".** The conductor is told about an agent lost in a fan-out and about a failed `pd-status` at session start.
- **Dead code goes.** The Unicode guard warned that an edit might miss text holding look-alike characters. Nobody receives the warning, and the systematic-debugging skill's "Tooling Friction Escape Hatches" table already covers the problem.

### What today's version does

Measured on 2026-12-23 with pd 9.1.0.

| Behaviour | Today |
|---|---|
| Stop gate token count | 2.20 times too high over six sessions, 2.03 to 3.49 per session, because Claude Code repeats one response's usage on several transcript lines |
| A refuter in `rca-fanout` returns nothing | its cause disappears from the result (`plugins/pd/workflows/rca-fanout.js:38-40`) |
| `pd-status` fails at session start | the session's context reads as a project with no items |
| Unicode guard | prints to stderr with exit 0, where neither Claude nor the user reads it |

### Non-goals

- New checks, gates, phases, modes or config keys.
- Exact accounting. The token budget is a loose cap that only asks a question.

### Expectations

Terms: a *response* is one pair of `message.id` and `requestId`. A session's *total* covers its transcript and its subagents' transcripts.

Stop gate:

B1: a session's transcripts repeat one response's usage on several lines, then the session stops -> the work item is charged that response once across all those files, each of its three token figures at that figure's own largest value; a later line of the same response with a larger figure charges only the rise.
B2: a session stops with a saved count above its total, and that total is above zero -> nothing is charged at that stop, and a response added after it is charged in full at the next one.
B3: a stop that can read none of the session's transcripts -> nothing is charged, and the next stop that can read them charges only what is new since the last count. This holds today and must still hold.

Fan-out results. An agent *returns nothing* when the workflow gets no reply from it (it died, or its reply never fitted the schema). A reply with an empty list is an answer.

B4: an agent in `research-fanout` or `rca-fanout` returns nothing, or never starts because of the output cap -> the result's `unanswered` holds that agent's label; when every agent that was needed answers, `unanswered` is `[]`. A label names the agent's part: a source (`codebase`, `web`, `skills`), an advisor's lens (`advisor:<name>`), the merging step (`synthesize`), or a hypothesis counted from 1 in the run's `hypotheses` (`investigate:<n>`, `refute:<n>`).
B5: a refuter in `rca-fanout` returns nothing, or never starts because of the output cap -> its cause stays in `findings` with verdict `unchecked` and the investigator's evidence.
B8: the step of the `root-cause-analysis` and `brainstorming` skills that reads the result -> its text gives the conductor one report per lost agent, in the RCA report's "hypotheses explored" or the PRD's Research Summary, never as refuted or as nothing found:
  - `investigate:<n>`: that hypothesis is untested. The report template's verdict column offers "Untested" and "Unchecked" beside today's three values.
  - `refute:<n>`: its cause is unchecked. The hypothesis itself was tested, so it isn't also listed as untested. An unchecked cause isn't named as a root cause unless the conductor checks it first.
  - a source or lens: not covered.
  - `synthesize`: the findings are the researchers' own, not merged.

Hooks:

B6: Claude edits a file whose text holds a character above codepoint 127 -> no pd hook inspects it for Unicode. `hooks.json` names 9 different scripts, not 10, and `git grep -niE 'unicode[-_ ]guard' -- . ':!docs/dev_artifacts' ':!CHANGELOG.md'` prints nothing. The two excluded paths hold history and this work item. Today every other mention of "unicode" in the repository is a Python exception name.
B7: `pd-status` exits non-zero at session start -> the session's context gives its exit code, says that items are unknown rather than absent, and names the command that shows the error; the config values still appear. When `pd-status` exits 0 that message is absent.

### Scope

- **In:**
  - B1 to B8.
  - This repository's token budget, `workitem_token_budget: 17000000` in `.claude/pd.local.md` (the owner's ruling, `decision` entry of 2026-12-23). The old 50,000,000 was about twice one reference session's 25.4M line-counted tokens. Counted once, that session used 8.27M, and twice that is 16.5M. The 2.20 average isn't used: it would keep the old number's effect and drop its basis. The comment above the key is rewritten to say this.
  - The changelog lines for all of it, with the note that a budget set from the old count is now looser, two to three and a half times in the sessions measured here.
- **Out, each with its reason:**
  - **The data-science review commands and four agent files:** the second item.
  - **Unreadable transcript lines are still skipped without a word,** the other half of the backlog line this item came from. None of the 154,264 lines in this project's saved transcripts is unparsable (2026-12-23); other projects weren't measured, and there it stays as it is today. It has its own backlog line.
  - **`pd-read-budget` reports an invalid budget only on stderr with exit 0** (`plugins/pd/hooks/pd-read-budget.sh:40`), the Unicode guard's defect again. The fix changes its wrapper too. Backlog line.
  - **Three other Stop gate items on the backlog** (`2026-11-26-pd-stop-gate-finish-saves`, `2026-12-02-stop-gate-count-running-background`, `2026-12-08-stop-gate-stall-window-running`): separate defects in the same file.
  - **A `pd-status` that never exits.** Claude Code's own hook timeout ends it, as today.
  - **The audit's unmeasured suggestions.** One backlog line.

### Edge cases and must-nots

- **A usage line missing either id** counts by itself, so nothing goes uncounted. Of 20,554 usage lines in this project, one lacks a request id, with zero tokens, and no response appears in two files or two sessions (2026-12-23).
- **Misses, one per occurrence and never growing with later stops, accepted because the budget is a loose cap that only asks:**
  - A saved count that is too high (saved by the old rule, or transcript files gone since) hides what the session used between that count and its next stop, once, up to the excess. If the total falls to zero, that lasts until the first stop with a total above zero.
  - When one of several transcript files can't be read at a stop and can at the next, that file's whole total is charged again. The gate doesn't tell it from a deleted one. When none can be read, B3 holds and nothing is charged twice.
- **Saved per-item totals and original budgets aren't rewritten.** They would need a migration for one upgrade. An item in progress mixes both units and may reach 17M early, which only asks the owner a question. At finish its metrics may compare old units with an old budget, as today. A raise in a `decision` entry still wins over the config; no unfinished item has one.
- **No test is added to or renamed in the pytest inventory;** only the Unicode guard's 8 tests go (2,630 to 2,622). New cases go inside the bash and node suites, which three existing pytest tests run whole. The CI timing trial compares runs with one fixed inventory, so this change restarts it once.
- **No file the Workflow Method depends on changes** (CLAUDE.md, "Reopen the Workflow Method", names them: the Method file `plugins/pd/references/workflow-method.md`, the essay `plugins/pd/references/workflow-principles.md`, and Floor's record values in `plugins/pd/floor/`): two items are still in Verify against it.
- **No file in another project is edited.** The installed gate counts the new way wherever pd is enabled, and its saved counts under `~/.claude/pd/gate/` follow at each session's next stop.

## Design

### Architecture

```mermaid
flowchart LR
    T[session transcripts] -->|contract: ResponseUsage| G[pd-stop-gate.sh]
    C[.claude/pd.local.md] -->|contract: TokenBudget| G
    F["~/.claude/pd/gate/SESSION.json"] -->|contract: GateState, read then written back| G
    W[research-fanout and rca-fanout] -->|contract: FanoutResult| P[brainstorming and root-cause-analysis skills]
    H[hooks.json] -->|contract: HookList| CC[Claude Code and the hook documents]
    PS[pd-status] -->|contract: StatusSummary| S[pd-session-start.sh]
    PT[pytest inventory] -->|contract: CiReference| CR[ci_report.py]
```

### Contracts

#### ResponseUsage, GateState

```text
modules: plugins/pd/hooks/pd-stop-gate.sh, plugins/pd/hooks/tests/test-pd-stop-gate.sh
ResponseUsage: usage(transcript) -> int
  tokens  = input_tokens + output_tokens + cache_creation_input_tokens   (cache reads excluded, as today)
  files   = the session transcript and every subagents/**/agent-*.jsonl   (as today)
  a response is (message.id, requestId); over all its lines, each of the three figures counts once, at its largest
  a usage line missing either id counts by itself; the key spans all of the session's files
GateState: ~/.claude/pd/gate/<session id>.json, key `counted`
  charge  = max(total - counted, 0)
  counted = total, or the old value when total is 0
  no new key, no version mark; the per-item files, which finish's metrics read, don't change shape
```

#### TokenBudget

```text
modules: .claude/pd.local.md
workitem_token_budget: 17000000
its comment gives: the owner's ruling it stands for, the unit (each API response once, cache reads excluded),
  and the basis (twice the 8.27M that ruling's reference session had used by then)
```

#### FanoutResult

```text
modules: plugins/pd/workflows/{rca-fanout,research-fanout}.js, plugins/pd/references/workflow-results.md,
  plugins/pd/workflows/tests/test-workflows.mjs, plugins/pd/skills/{root-cause-analysis,brainstorming}/SKILL.md,
  plugins/pd/skills/root-cause-analysis/references/rca-report-template.md
both results gain    unanswered: [string]   labels of agents that returned nothing or were never started at the cap;
                       an agent nobody needed isn't listed: the refuter of an unsupported or unanswered hypothesis, or the
                       synthesizer when there are no findings
rca-fanout verdict:  survived | refuted | unchecked, the same three in RESULT's enum and workflow-results.md   (unchecked: the refuter returned nothing or never started; evidence is the investigator's)
the labels are the ones the scripts already pass: codebase, web, skills, advisor:<lens>, synthesize, investigate:<n>, refute:<n>
root-cause-analysis step 5, for step 7's "hypotheses explored": `investigate:<n>` -> that hypothesis is untested;
  `refute:<n>` -> its cause is unchecked, not also untested, and not named a root cause unless the conductor checks it
brainstorming "Around the run", for the PRD's Research Summary: a source or lens label -> not covered;
  `synthesize` -> the findings are the researchers' own, not merged
one report per label, never as refuted or as nothing found
rca-report-template: the verdict column's values are Confirmed/Rejected/Partial/Untested/Unchecked
```

#### HookList

```text
modules: plugins/pd/hooks/hooks.json, README_FOR_DEV.md, plugins/pd/README.md, docs/technical/architecture.md,
  docs/dev-guide/architecture-overview.md, docs/dev-guide/hook-development.md
removed: plugins/pd/hooks/pre-edit-unicode-guard.sh, plugins/pd/hooks/pre-edit-unicode-guard.py,
  plugins/pd/hooks/tests/test_pre_edit_unicode_guard.py, and the hooks.json entry
9 distinct hook commands registered, in 14 entries; the five documents name no other
```

#### StatusSummary

```text
modules: plugins/pd/hooks/pd-session-start.sh, plugins/pd/hooks/tests/test-pd-session-start.sh
pd-status exits 0        -> context as today
pd-status exits N, not 0 -> config values, then one line; whatever pd-status printed is dropped. The line holds
  "pd-status failed (exit N)", "unknown, not empty", and the full path of the pd-status it ran, as the command that shows the error
the hook itself still exits 0
invariant: the comment naming the kept sections stays on the line above `summary=$(` (test_c28 reads it there)
```

#### CiReference

```text
modules: scripts/ci_report.py
REFERENCE_PARTITION = 8c9117124b2c737b44a6c116592618d7c0c89b5e9ce14108542f2540c0e97c5a
  the digest of v9.1.0's 2,630 test ids less the guard's 8; if any other id changes, this value is wrong
the comment above it names that basis instead of v9.0.1
```

### Decisions

1. **A response counts once, at its largest figures** (DRY: Floor already counts "largest per response", `plugins/pd/floor/tokens.py`, `_read_file`).
   - *Rejected:* skipping a line that repeats the previous line's response, the backlog's wording. Both rules give 75,516,245 on this project's 10,276 saved responses, but one repository shouldn't hold two rules for one number.
   - *Rejected:* calling Floor's reader. It writes gap and cursor records to a task store (`tokens.py`, `add_gap`), and most work items have no Floor task.
2. **The saved count follows the total down** (KISS). `counted` becomes the total whenever the total isn't zero.
   - *Rejected:* a new key or version mark for the old units. That is migration code kept forever for one upgrade. Saved session files heal the first time each session stops.
   - *Rejected:* keeping `max(total, counted)` (`pd-stop-gate.sh:94`). A resumed session would go uncharged until its true total passed the inflated one: 67 million tokens for the largest live case (session 7532aef4, 57.7M against a saved 124.7M).
3. **Budget 17,000,000** (the owner's ruling, log.md, 2026-12-23). The earlier ruling was "something like 1/2 week" of the subscription, set as twice one session's use. That session's 25,416,720 was 8,271,809 when counted once, so twice is 16.5M.
   - *Rejected:* keeping 50M, now about three of those half-weeks.
4. **A lost agent is named in the result; the run still completes** (single responsibility: the script reports, the conductor decides).
   - *Rejected:* failing the run. The other agents' findings are paid for and usable.
   - *Rejected:* relying on `log()`. The conductor reads the result.
5. **Remove the Unicode guard** (YAGNI; the owner's ruling, log.md, 2026-12-23). It warns on any character above codepoint 127, and pd's own documents use `—`, `→` and `§` throughout.
   - *Rejected:* sending its warning to Claude through `additionalContext`. It would fire on most document edits. The systematic-debugging skill's "Tooling Friction Escape Hatches" table covers the case when it happens.
6. **`REFERENCE_PARTITION` changes with the guard** (the constant has one reader, `scripts/ci_report.py:137`).
   - *Rejected:* leaving the old value. That line would then mark every later run as missing evidence.

### Surfaces of the removal

The scan reads tracked files outside `docs/dev_artifacts/` and `CHANGELOG.md`, which hold history and this work item's own documents. It must print nothing once the change is built.

`git grep -niE 'unicode[-_ ]guard' -- . ':!docs/dev_artifacts' ':!CHANGELOG.md'`

- **Delete:** `plugins/pd/hooks/pre-edit-unicode-guard.sh`, `plugins/pd/hooks/pre-edit-unicode-guard.py`, `plugins/pd/hooks/tests/test_pre_edit_unicode_guard.py`.
- **Change:** `plugins/pd/hooks/hooks.json:64` (the whole entry), `README_FOR_DEV.md:199` and `:207`, `docs/dev-guide/architecture-overview.md:35`, `docs/dev-guide/hook-development.md:142` (the name, and the `{"continue": true}` reply that only the guard gave), `docs/technical/architecture.md:114` and `:116`. The scan can't see the hook count in `plugins/pd/README.md`'s Hooks row; `test_c5` checks it.
- **History, left as it is:** `CHANGELOG.md:819` and `:827`, the thin-pd plan and its `inventory.md` (`docs/dev_artifacts/plans/2026-10-14-thin-pd*`), work items `099-retro-prevention-batch` and `107-fix-sessionstart-broken-pipe`.

`50000000` has one live consumer, `.claude/pd.local.md:20`. The other hit, line 438 of `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, is the dated decision entry the old value came from: history.

### Risks

| Risk | Blast radius | Evidence | Mitigation |
|---|---|---|---|
| The new budget meets the old count: an installed 9.1.0 gate reads 17M from the checkout and still counts about 2.2 times too high | a goal run is asked "continue or stop?" at about 8M real tokens, until the release is installed | the gate reads the config at every stop (`pd-stop-gate.sh:147`) | the budget lands last, not with the count; install the release before the next goal run |
| Work items already in progress keep totals in the old units | such an item reaches 17M early and the owner is asked | the gate adds new charges to the saved total (`pd-stop-gate.sh:103`) and compares it with today's config (`:147-150`) | the largest unfinished item holds 6.98M and none has a raise in a `decision` entry, so none starts over the cap; an early question is answered with the usual `decision` raise |
| Part of a transcript can't be read at one stop, so the total dips and the next stop charges the difference again | one work item over-counted by that file's share, once | `usage()` skips a file it can't open (`pd-stop-gate.sh:58-61`) | accepted: the cap is loose, and it only asks. B3 covers a fully unreadable transcript |
| The changed hooks and workflows are never exercised by the pipeline that builds them, because it runs the installed copy | a broken script ships with green tests | backlog item `2026-12-02-pd-item-changes-agent-skill` | the wrapped suites run the checkout's own files: each builds its path from the test file |
| The session-start edit separates a comment from the line a test ties it to | the suite fails | happened with the audit's patch: `test_c28_comment_and_hook_test` | the invariant in StatusSummary |
| Removing the guard restarts the CI trial's timing series | the 8 completed comparisons since 18 December stop counting toward its 30 | `docs/dev-guide/ci-one-minute-trial.md`, "ends this timing series" | accepted by the owner; the constant moves in the same change |

### Agreements across files

Each holds after the change, and its command proves it. All were run on 2026-12-23 before the change: each passed or, where marked, printed today's value.

| Agreement | Command |
|---|---|
| Each fan-out script's result, its `RESULT` schema and the fan-out block in `workflow-results.md` have the same fields and verdicts, and the two skills and the report template use the same words | `node plugins/pd/workflows/tests/test-workflows.mjs` (compares the fields today; the verdicts and the skills' words are new checks) |
| `hooks.json`, the hook files on disk and the README's hook count match | `uv run --project plugins/pd pytest plugins/pd/scripts/test_registration_docs.py` |
| No live file names the removed guard | the scan in "Surfaces of the removal" prints nothing (12 lines today) |
| `REFERENCE_PARTITION` is the digest of the collected tests | the command below prints `2622 True` (today: `2630 True`, against the old value) |
| The gate reads the new budget | `python3 -c 'import sys; sys.path.insert(0, "plugins/pd/scripts"); import pd_common as p; from pathlib import Path; print(p.load_config(Path("."))[p.BUDGET_KEY])'` prints `17000000` (today: 50000000) |
| No file the Workflow Method depends on changed | `git diff --name-only main... -- plugins/pd/references/workflow-method.md plugins/pd/references/workflow-principles.md plugins/pd/floor` prints nothing |

```bash
uv run --project plugins/pd pytest plugins/pd --collect-only -q 2>/dev/null | grep '::' | python3 -I -c 'import sys; sys.path.insert(0, "scripts"); import ci, ci_evidence, ci_report; ids = sys.stdin.read().split("\n")[:-1]; print(len(ids), ci_evidence.digest(ci.partition(ids)) == ci_report.REFERENCE_PARTITION)'
```

### Test strategy

- **Runner and JUnit option:** pytest with `--junitxml=PATH`. The bash and node suites run through the pytest tests that already wrap them: `test_c6_existing_stop_gate_suite_passes`, `test_c28_comment_and_hook_test` and `test_c11_workflow_stubs_pass`.
- **Fixtures live in:** the suites' own temporary directories. The session-start case copies the plugin and replaces `pd-status` with a script that exits 1.
- **Fakes:** the node suite's stubbed `agent()` and `budget` stand in for the workflow runtime.
- **Real resources tests may touch:** none.
- **Assertions that fail on today's code,** because each new path sits beside one that already completes without error:
  - *Fan-outs* (`research-fanout.js:35-39` already falls back to raw findings, `rca-fanout.js:38-40` already drops a lost refuter): the exact labels in `unanswered`, the kept cause with verdict `unchecked` and the investigator's own evidence. An agent that answers with an empty list must not be in `unanswered`.
  - *Skills:* the reading step names each label's report, as B8 lists them.
  - *Stop gate:* exact charged totals, and the saved `counted` after a stop with a lower total.
  - *Session start* (a failed `pd-status` already leaves an ordinary-looking context): the exit code, "unknown", the command, and no item even when `pd-status` printed one before failing.
