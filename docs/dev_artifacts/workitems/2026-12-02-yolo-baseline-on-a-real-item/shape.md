# Shape: pd-proof empty JUnit on the first post-merge run

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

Source: the evidence in `note@2026-12-02 16:04+08:00` and `note@2026-12-02 16:08+08:00` (log.md). The merger types each proving run as its own shell line, and the Bash tool here runs zsh (`$SHELL` is zsh 5.9), which doesn't split an unquoted `$a` the way bash does. Each of the origin item's three "flaky" notes was a merger line such as `pytest $a` or `pytest $T`. A command naming several test files reached pytest as one missing path, and pytest wrote a report with no tests and exited 4. The merger sent the console to `/dev/null` (`>/dev/null 2>&1`) and never read the exit status (the loop's next command was `echo task$n; $P/pd-proof head …`, `note@2026-12-02 16:23+08:00`), so it saw only pd-proof's `no tests in the report`. It then re-ran with the paths typed out, got a pass, and its rule ("if the two runs disagree, a third decides … lists it under `flakes`", `plugins/pd/agents/merger.md:34`) called the difference a flake. The same habit broke task 10's worktree runs: after `set -- $pair`, the report copy was named `task-10-first a73c7d29.xml`, so `$1` held both words and the commit argument `$2` was empty. A typed line can point a proof at the wrong commit as easily as at the wrong paths, and the proof is pd's mechanical floor.

### Definitions

- **Proving command:** the backticked `- command:` value of task n's block in the work item's `plan.md` in this checkout, the plan the Plan review approved (the mini-spec's block in `shape.md` for an express item), byte for byte. The value is the code span's content as CommonMark reads it, so a command holding a backtick sits in a double-backtick span.
- **Report path (R):** the same block's `- junit:` value, resolved in the checkout the command runs in. The implementing skill derives the `command` it passes implement-tasks from the same value (`plugins/pd/skills/implementing/SKILL.md:16`).
- **Proving run:** one run of a proving command at one commit, ending in a judged copy of its report in this checkout: the task's first commit, its HEAD, or the work item's branch after a merge (a post-merge run).
- **Proving step:** the one runnable step the merger calls for every proving run. It takes the work item, the task number, the commit, pd-proof's mode and the copy's name. The mode is `first` at the first commit, `head --first <first copy>` at HEAD, and `head` with no `--first` for a post-merge run. It reads the proving command and R itself, never takes their text, prints the run's result, and exits 0 when `ok`, 1 when not, and 2 on a usage error, as pd-proof does.
- **bash:** `/bin/bash`, the bash every macOS host has (3.2.57 here). A proving command means what `/bin/bash -c '<command>'` makes of it.
- **Result:** the JSON pd-proof prints for the copy (its `reason` is the result's `reason`), plus the command's exit status (`exit`), the commit the run used (`commit`) and the command it ran (`command`).
- **Rewrite:** any change to a proving command's bytes before it runs.
- **Flake:** two proving runs of one proving command at one commit whose results differ in `ok`.

### Goals

- **A proving run means what the plan's command means:** the result is the same whether the merger's Bash tool runs zsh or bash, because the command never passes through the merger's shell line.
- **An empty or missing report shows why:** the result carries the command's exit status, and the merger's own result `reason` quotes it (B8), so whoever reads the result sees a usage error (pytest exit 4) apart from failing tests (exit 1). The exit status explains; it never decides pass or fail. What stops a false flake is the first goal: a repeat runs the same bytes.

### Non-goals

- **Other agents keep their runs:** the implementer reads its own console (`plugins/pd/agents/implementer.md:34`). A path pytest can't find prints `ERROR: file or directory not found` there. QA reports each `qa_battery` command verbatim, and verify-change matches it (`plugins/pd/workflows/verify-change.js:59`, `:76`).
- **No change to the Bash tool's shell:** that is the owner's Claude Code setting, and pd runs in every repo.

### User stories

- As the conductor reading an implement-tasks result, I see a proof fail only for the task's own reasons: at the first commit, a load error or no test; at HEAD, a failing, missing or newly skipped test; after a merge, a failing or erroring test of a merged task, or no test. Then I don't log false flakes.
- As the owner, I can trust that a `flakes` entry means one command at one commit gave two results.

### Expectations

Each one observable, with a unique id. Plan turns them into test cases. Every expectation holds on macOS, the owner's hosts and CI's test battery host (`.github/workflows/ci.yml:11`, `:26`), where `/bin/bash` and `/bin/zsh` exist. Fixture: test files a.py (2 tests, `test_one` and `test_two`) and b.py (1 test, `test_three`), and a task whose proving command is `F="a.py b.py"; uv run --project plugins/pd pytest $F --junitxml=R`. That is the defect's construct: `$ zsh -c 'F="a b"; printf "[%s]\n" $F'` → `[a b]`, and `/bin/bash -c` prints `[a]` and `[b]`.

B1: the proving step for the fixture task at HEAD in `head` mode, started once from `/bin/zsh -c` with `SHELL=/bin/zsh` and once from `/bin/bash -c` -> both results show `"ok": true`, `"tests": 3` and `"exit": 0`. A step that let zsh, the caller or `$SHELL`, read the command would show `"tests": 0` and `"exit": 4`.
B2: the proving step for a task whose command names a missing file (`$ uv run --project plugins/pd pytest missing.py --junitxml=R; echo $?` → `4`, and R holds `tests="0"`) -> `"ok": false`, a reason containing `no tests in the report`, and `"exit": 4`.
B3: a post-merge run, in this checkout, of a task whose command exits 0 and writes no report (`true`), while R still holds the previous post-merge run's report -> `"ok": false`, a reason containing `unreadable report`, and `"exit": 0`. The previous report is not judged.
B4: the proving step at a task's first commit, where every test fails (pytest exits 1) -> judged by the report alone: `"ok": true` in first mode, and `"exit": 1` shown.
B5: the proving step for a task whose command carries quoting (`uv run --project plugins/pd pytest a.py b.py -k "one or two" --junitxml=R`) -> `"tests": 2` (a.py's `test_one` and `test_two`), the count `/bin/bash -c` gives for the same command.
B6: the proving step at a named commit -> the result's `commit` is that commit's full hash, and the work item's checkout keeps its HEAD and its `git status --porcelain --untracked-files=no` output.
B7: a post-merge run, in this checkout, of a task whose proving command bash rejects (`$ bash -c 'echo "unclosed'; echo $?` → `2`), while R holds the previous post-merge run's report -> `"ok": false`, a reason containing `unreadable report`, and `"exit": 2`. The earlier report is not judged.
B8: `plugins/pd/agents/merger.md` -> its check steps 2, 3 and 5 and its re-run rule each name the proving step, and its Result section says `reason` quotes each run's `exit`. No line, its example included, names a runner invocation (`pytest`, `uv run`, `npm`, `jest`) or tells the merger to run a proving command itself.
B9: the proving step for any task -> the result's `command` equals the task's proving command (plan.md's value, or the express mini-spec's in shape.md), byte for byte.
B10: the proving step with an empty commit argument, or one that names no commit (`git rev-parse --verify <arg>^{commit}` fails) -> exit 2, a message naming the argument, no command run and no copy written.

### Scope

- **In:** the merger's proving runs (first commit, HEAD, post-merge, and the repeat of an unexpected result), the proving step, and the merger's instructions for using it. implement-tasks' merger prompt (`plugins/pd/workflows/implement-tasks.js:58-60`) is In only as far as the step needs; the command text it shows may stay, as information.
- **In, lexical forms:** the proving step never parses a command; bash reads all of it. Every form bash accepts is In, and a form bash rejects ends the run as B7.
- **In, runners:** any runner whose command writes JUnit. The expectations use pytest; jest's report shape is already in pd-proof's self-test.
- **Out:** the implementer's and QA's runs (Non-goals); pd-proof's pass rule; editing the origin item's three flake notes. Log entries are append-only, and `note@2026-12-02 16:08+08:00` records that none was a flake.

### Edge cases and must-nots

- **A command exits 5 with a report of no tests** (a `-k` that selects nothing: pytest exits 5, `tests="0"`): fails as B2, with `"exit": 5`.
- **A command exits non-zero and its report holds tests:** judged by the report alone, as B4.
- **bash on macOS is 3.2.57** (`/bin/bash --version`): B1-B9 hold with it, the repo's bash floor (CLAUDE.md "Bash 3.2 / macOS BSD portability").
- **A command that means one thing to the implementer's zsh and another to bash:** the proving step's result stands, and its `command` and `exit` show what bash ran. The fix cycles can't rewrite the command, so the task reaches the cap and goes to the user, whose remedy is a plan change.
- **A valid commit that isn't the task's:** the result's `commit` names the full hash it ran (B6), and the merger's `reason` quotes it; the step doesn't check which commit a task should use.
- **Must not let a zero-test report pass:** a proof that ran nothing would land unproven code (B2, B3).
- **Must not rewrite a proving command:** the proof must be the command the Plan review approved, whose case map names its tests.
- **Must not judge by the console or the exit status:** pd-proof reads only the report, and `exit` is shown, never judged, so the report stays the one source of truth.
- **Must not let the merger type a proving command:** that typed line is the defect (B8).
