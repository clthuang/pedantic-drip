# Shape: pd-proof empty JUnit on the first post-merge run

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

Source: the cause in `note@2026-12-02 16:04+08:00` (log.md). The merger built proving commands through shell variables. Bash splits an unquoted `$a`, but zsh, the Bash tool's shell, doesn't. A command naming several test files therefore reached pytest as one missing path. Pytest wrote a report with no tests and exited 4; the merger had discarded the exit status, so it logged the run as a flake.

### Goals

- **A proving run collects what the plan's command names:** every test file a task's proving command names is collected on the first run, whatever shell the Bash tool uses.
- **An empty report says why:** a proving run that ran no test shows the command's exit status, so nobody logs it as a flake.

### Non-goals

- **No general command runner for other agents:** the implementer reads its own console (`plugins/pd/agents/implementer.md:34`). QA reports each `qa_battery` command verbatim, and verify-change matches it (`plugins/pd/workflows/verify-change.js:59`, `:76`).
- **No change to the Bash tool's shell:** that is the owner's Claude Code setting, and pd runs in every repo.

### User stories

- As the conductor reading an implement-tasks result, I see a proof fail only when the task's tests fail or are missing, so that I don't log false flakes.
- As the owner, I trust a `flakes` entry to mean the same command gave two results.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases.

B1: a task whose proving command names two or more test files (`uv run --project plugins/pd pytest a.py b.py --junitxml=R`), proved by the merger while the Bash tool runs zsh -> every proving run of it writes R with the tests of all the files it names, on the first run. That covers the first commit, HEAD and each post-merge re-run, and the count equals what `bash -c '<command>'` collects. Probe (zsh 5.9): `$ a="one two"; printf '[%s]\n' $a` → `[one two]`; under `bash -c` it prints `[one]` and `[two]`.
B2: a proving command that runs no test and exits non-zero (`$ uv run --project plugins/pd pytest missing.py --junitxml=R; echo $?` → `4`, R holds `tests="0"`) -> the proving run fails, and the failure it reports shows the command's exit status (4) beside `no tests in the report`.
B3: a proving command whose report file doesn't exist after it runs -> the proving run fails, and the failure shows the command's exit status beside pd-proof's `unreadable report` reason.
B4: an unexpected proving result that is re-run -> the re-run runs the same command text as the run it repeats. A result is listed under `flakes` only when one command text gave two different results.
B5: a proving command with shell quoting (`uv run --project plugins/pd pytest t.py -k "a or b" --junitxml=R`) -> pytest gets `a or b` as one argument, as `bash -c '<command>'` would pass it.
B6: a report with no testcase, judged by `pd-proof first` or `pd-proof head` -> `"ok": false` and exit 1, as now.

### Scope

- **In:** the merger's proving runs, at the first commit, at HEAD, after each merge and on a re-run. Also what the merger reports when a run collects no test.
- **In, lexical forms of a proving command:** words, quoting (`'…'`, `"…"`, `\`), and `&&` and `;` chains, read as bash reads them. Out: nothing changes how the plan's command text is written. A form bash rejects fails the run.
- **Out:** the implementer's and QA's runs (Non-goals); pd-proof's pass rule; the origin item's three flake notes, since log entries are append-only and this item's note records the correction.

### Edge cases and must-nots

- **A proving command exits 0 with a report of no tests** (e.g. a `-k` that selects nothing; pytest exits 5): the run fails as B6, with the exit status shown.
- **A run in a detached worktree:** the report it writes there is the one copied and judged, so the copy in this checkout never comes from another run.
- **bash on macOS is 3.2:** a proving command must mean the same under `/bin/bash` 3.2 as under a newer bash.
- **Must not let a zero-test report pass:** a proof that ran nothing would land unproven code.
- **Must not rewrite the plan's command text:** the proof must be the command the Plan review approved, and its case map names that command's tests.
- **Must not decide pass or fail from the console or the exit status:** pd-proof reads only the JUnit. The exit status is shown, never judged, so the merger's one source of truth stays the report.
