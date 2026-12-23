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
