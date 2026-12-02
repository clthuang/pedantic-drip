# Shape: pd-proof empty JUnit on the first post-merge run

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

Source: the evidence in `note@2026-12-02 16:04+08:00` and `note@2026-12-02 16:08+08:00` (log.md). The merger types each proving run as its own shell line, and the Bash tool here runs zsh (`$SHELL` is zsh 5.9), which doesn't split an unquoted `$a` the way bash does. Each of the origin item's three "flaky" notes was a merger line such as `pytest $a` or `pytest $T`. A command naming several test files reached pytest as one missing path, and pytest wrote a report with no tests and exited 4. The merger had sent the console and the exit status to `/dev/null`, so it saw only pd-proof's `no tests in the report`. It then re-ran with the paths typed out, got a pass, and its rule ("if the two runs disagree, a third decides … lists it under `flakes`", `plugins/pd/agents/merger.md:34`) called the difference a flake. The same habit built task 10's worktrees at the wrong commit (`set -- $pair`). A proof at the wrong commit can also pass wrongly, and the proof is pd's mechanical floor.

### Definitions

- **Proving command:** a task's `command:` value as implement-tasks passes it to the merger (`plugins/pd/workflows/implement-tasks.js:59-60`), byte for byte.
- **Proving run:** one run of a proving command at one commit, ending in a judged copy of its report in this checkout: the task's first commit, its HEAD, or the work item's branch after a merge (a post-merge run).
- **Proving step:** the one runnable step the merger calls for every proving run. It takes the task and the commit, never the command's text, and prints the run's result.
- **Result:** the JSON pd-proof prints for the copy, plus the command's exit status (`exit`) and the commit the run used (`commit`).
- **Rewrite:** any change to a proving command's bytes before it runs.
- **Flake:** two proving runs of one proving command at one commit whose results differ in `ok`.

### Goals

- **A proving run means what the plan's command means:** the result is the same whether the merger's Bash tool runs zsh or bash, because the command never passes through the merger's shell line.
- **An empty or missing report shows why:** the result carries the command's exit status, so a usage error (pytest exit 4) is not read as a flake.

### Non-goals

- **Other agents keep their runs:** the implementer reads its own console (`plugins/pd/agents/implementer.md:34`). A path pytest can't find prints `ERROR: file or directory not found` there. QA reports each `qa_battery` command verbatim, and verify-change matches it (`plugins/pd/workflows/verify-change.js:59`, `:76`).
- **No change to the Bash tool's shell:** that is the owner's Claude Code setting, and pd runs in every repo.

### User stories

- As the conductor reading an implement-tasks result, I see a proof fail only for the task's own reasons: at the first commit, a load error or no test; at HEAD, a failing, missing or newly skipped test. Then I don't log false flakes.
- As the owner, I can trust that a `flakes` entry means one command at one commit gave two results.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases. Fixture: a task whose proving command is `uv run --project plugins/pd pytest a.py b.py --junitxml=R`, where a.py holds 2 tests and b.py holds 1.

B1: the proving step for the fixture task at HEAD, started once from `zsh -c` and once from `bash -c` -> both results show `"tests": 3` and the same `ok`.
B2: the proving step for a task whose command names a missing file (`$ uv run --project plugins/pd pytest missing.py --junitxml=R; echo $?` → `4`, and R holds `tests="0"`) -> `"ok": false`, a reason containing `no tests in the report`, and `"exit": 4`.
B3: the proving step for a task whose command exits 0 and writes no report (`true`), with a report already at R from an earlier run -> `"ok": false`, a reason containing `unreadable report`, and `"exit": 0`. The earlier report is not judged.
B4: the proving step at a task's first commit, where every test fails (pytest exits 1) -> judged by the report alone: `"ok": true` in first mode, and `"exit": 1` shown.
B5: the proving step for a task whose command carries quoting (`… pytest a.py -k "one or two" --junitxml=R`, matching 2 of a.py's tests) -> `"tests": 2`, the count `bash -c` gives for the same command.
B6: the proving step at a named commit -> the result's `commit` is that commit's full hash, and the work item's checkout keeps its HEAD and `git status --porcelain` output.
B7: a proving command bash rejects (`$ bash -c 'echo "unclosed'; echo $?` → `2`) -> `"ok": false` and `"exit": 2`.
B8: `plugins/pd/agents/merger.md` -> its check steps 2, 3 and 5 and its re-run rule send every proving run through the proving step, and no line tells the merger to type a proving command.

### Scope

- **In:** the merger's proving runs (first commit, HEAD, post-merge, and the repeat of an unexpected result), the proving step, and the merger's instructions for using it.
- **In, lexical forms:** the proving step never parses a command; bash reads all of it. Every form bash accepts is In, and a form bash rejects ends the run as B7.
- **In, runners:** any runner whose command writes JUnit. The expectations use pytest; jest's report shape is already in pd-proof's self-test.
- **Out:** the implementer's and QA's runs (Non-goals); pd-proof's pass rule; editing the origin item's three flake notes. Log entries are append-only, and `note@2026-12-02 16:08+08:00` records that none was a flake.

### Edge cases and must-nots

- **A command exits 5 with a report of no tests** (a `-k` that selects nothing: pytest exits 5, `tests="0"`): fails as B2, with `"exit": 5`.
- **A command exits non-zero and its report holds tests:** judged by the report alone, as B4.
- **bash on macOS is 3.2.57** (`/bin/bash --version`): the proving step works with it, the repo's bash floor (CLAUDE.md "Bash 3.2 / macOS BSD portability").
- **Must not let a zero-test report pass:** a proof that ran nothing would land unproven code (B2, B3).
- **Must not rewrite a proving command:** the proof must be the command the Plan review approved, whose case map names its tests.
- **Must not judge by the console or the exit status:** pd-proof reads only the report, and `exit` is shown, never judged, so the report stays the one source of truth.
- **Must not let the merger type a proving command:** that typed line is the defect (B8).
