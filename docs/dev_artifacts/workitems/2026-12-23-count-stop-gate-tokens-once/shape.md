# Shape: Count Stop gate tokens once and stop hiding failures

## Requirements

First of two items cut from the harness audit of 2026-12-22. It holds the defects that test suites can prove. The second item (backlog `2026-12-23-agent-files-ds-review-commands`) holds the agent instructions, which need live model runs.

### Goals

- **Spend is counted once.** The Stop gate's token total means tokens, so the budget the owner set means what it says.
- **A failure never reads as "nothing found".** A lost agent and a failed status command each say so.
- **Dead code goes.** A hook whose warning nobody receives is removed.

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

Stop gate:

B1: a transcript repeats one API response's usage on several lines, then the session stops -> the work item is charged that response once, at its largest figures; a later line of the same response with a larger figure charges only the rise.
B2: a session stops with a saved count above its transcripts' total, and that total is above zero (the count was saved by the old rule, or some transcript files are gone) -> nothing is charged at that stop, and a response added after it is charged in full at the next one.
B3: a stop whose transcript can't be read at all -> nothing is charged, and the next readable stop charges only what is new since the last count. This holds today and must still hold.

Fan-out results:

B4: an agent in `research-fanout` or `rca-fanout` returns nothing, or never starts because of the output cap -> the result's `unanswered` holds that agent's label; when every agent answers, `unanswered` is `[]`.
B5: a refuter in `rca-fanout` returns nothing -> its cause stays in `findings` with verdict `unchecked`.

Hooks:

B6: Claude edits a file whose text holds a character above codepoint 127 -> no pd hook inspects it for Unicode. The plugin registers 9 hook commands, not 10, and every live document that lists hooks agrees.
B7: `pd-status` exits non-zero at session start -> the session's context says it failed, with the exit code, that active items are unknown rather than absent, and how to see the error; the config values still appear. When `pd-status` exits 0 that message is absent.

### Scope

- **In:** B1 to B7, and this repository's token budget, `workitem_token_budget: 17000000` in `.claude/pd.local.md` (the owner's ruling, `decision` entry of 2026-12-23).
- **Out, each with its reason:**
  - **The data-science review commands and four agent files:** the second item.
  - **Unreadable transcript lines are still skipped without a word,** the other half of the backlog line this item came from. None of the 154,264 lines in this project's saved transcripts is unparsable (2026-12-23). It has its own backlog line.
  - **`pd-read-budget` reports an invalid budget only on stderr with exit 0** (`plugins/pd/hooks/pd-read-budget.sh:40`), the Unicode guard's defect again. The fix changes its wrapper too. Backlog line.
  - **Three other Stop gate items on the backlog** (`2026-11-26-pd-stop-gate-finish-saves`, `2026-12-02-stop-gate-count-running-background`, `2026-12-08-stop-gate-stall-window-running`): separate defects in the same file.
  - **The audit's unmeasured suggestions.** One backlog line.

### Edge cases and must-nots

- **A usage line without a message id or request id** counts by itself, so nothing goes uncounted.
- **A session's total falls to zero below its saved count and the session goes on:** what it uses before its first stop with a total above zero goes uncharged, once. Accepted: the cap is loose.
- **Saved per-item totals aren't rewritten.** They would need a migration for one upgrade. Items in progress mix both units and may reach the budget early, which only asks the owner a question.
- **No test is added to or renamed in the pytest inventory;** only the Unicode guard's 8 tests go (2,630 to 2,622). The CI timing trial compares runs with one fixed inventory, so it restarts once, with this change, and not again.
- **No file the Workflow Method depends on changes** (`plugins/pd/references/workflow-method.md`, `workflow-principles.md`, `plugins/pd/floor/`): two items are still in Verify against it.
- **Nothing outside this repository changes.** Other projects set their own budgets; the changelog tells them a budget set from the old count is now about twice as loose.
