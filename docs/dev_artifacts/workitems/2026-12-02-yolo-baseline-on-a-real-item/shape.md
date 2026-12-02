# Shape: pd-proof empty JUnit on the first post-merge run

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

Source: the evidence in `note@2026-12-02 16:04+08:00` and `note@2026-12-02 16:08+08:00` (log.md). The merger types each proving run as its own shell line, and the Bash tool here runs zsh (`$SHELL` is zsh 5.9), which doesn't split an unquoted `$a` the way bash does. Each of the origin item's three "flaky" notes was a merger line such as `pytest $a` or `pytest $T`. A command naming several test files reached pytest as one missing path, and pytest wrote a report with no tests and exited 4. The merger sent the console to `/dev/null` (`>/dev/null 2>&1`) and never read the exit status (the loop's next command was `echo task$n; $P/pd-proof head …`, `note@2026-12-02 16:23+08:00`), so it saw only pd-proof's `no tests in the report`. It then re-ran with the paths typed out, got a pass, and its rule ("if the two runs disagree, a third decides … lists it under `flakes`", `plugins/pd/agents/merger.md:34`) called the difference a flake. The same habit broke task 10's worktree runs: after `set -- $pair`, the report copy was named `task-10-first a73c7d29.xml`, so `$1` held both words and the commit argument `$2` was empty. A typed line can point a proof at the wrong commit as easily as at the wrong paths, and the proof is pd's mechanical floor.

### Definitions

- **Proving command:** the backticked `- command:` value of task n's block in the work item's `plan.md` in this checkout, the plan the Plan review approved (the mini-spec's block in `shape.md` for an express item), byte for byte. pd-lint already requires the value to be one single-backtick span with no backtick inside (`plugins/pd/scripts/pd-lint:329`), so the command is that span's content.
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

## Design

### Architecture

The proving step is a new `run` mode of `pd-proof`. The merger calls it once per proving run, and it reads the command from the plan itself. The implement-tasks prompt already names the work item id, task number, HEAD and first commit (`plugins/pd/workflows/implement-tasks.js:58-60`); only its green-only sentence changes (D8).

```mermaid
flowchart LR
    W["implement-tasks.js"] -->|contract: MergePrompt| M["merger agent"]
    I["merger.md"] -->|contract: MergerInstructions| M
    M -->|contract: ProvingStepCLI| R["pd-proof run"]
    R -->|contract: TaskBlock| P["plan.md or the express mini-spec, via pd_common.parse_tasks"]
    R -->|contract: ProofCheckout| G["git: rev-parse, worktree add and remove"]
    R -->|contract: ProvingCommand| B["/bin/bash -c"]
    R -->|contract: Judgement| J["pd-proof judge"]
    M -->|contract: MergerResult| W
```

### Contracts

```text
modules: plugins/pd/scripts/pd-proof
ProvingStepCLI
  pd-proof run first <workitem id> <task n> <commit> <copy>
  pd-proof run head  <workitem id> <task n> <commit> <copy> [--first <first copy>]
  <copy>, <first copy>: bare file names matching [\w.-]+\.xml, under <repo root>/agent_sandbox/junit/.
  stdout: one JSON object, judge()'s keys (mode, ok, tests, failures, errors, skipped, greens,
    missing, newly_skipped, reason) plus
    exit: int     the command's return code (a negative number for a signal), shown, never judged
    commit: str   the full hash the command ran at
    command: str  the proving command it ran, byte for byte
  exit: 0 when ok, 1 when not ok, 2 when the run can't start. On 2, nothing is run, removed or
    written, and stderr's first line is `pd-proof run: <argument>: <cause>`, <argument> being the
    one at fault: usage (count or mode), workitem, task, command, junit, copy, --first or commit
    (a failed `git worktree add` included); a tracked R is junit, a tracked copy is copy:
    - a wrong argument count or mode; a copy name that doesn't match the pattern;
    - <first copy> resolving to the same path as <copy> or as R (it would be removed before the
      comparison), or naming no file;
    - a work item id with no README.md; task n absent; a command value that isn't one backticked span;
    - a junit value that is empty, absolute or holds `..`;
    - R or the copy may be tracked: `git --literal-pathspecs ls-files --error-unmatch -- <path>` exits
      anything but 1 in the run's checkout or this one (0 is tracked; any other code is a failed
      lookup, which never counts as untracked);
    - a commit argument that isn't `HEAD` or 7 to 40 lowercase hex digits, or a hex prefix matching
      no commit or more than one; `git worktree add` failing.
TaskBlock (read, never written)
  The item dir is artifacts_dir(root, load_config(root)) / TYPE_DIRS[WORKITEM] / <id>.
  Its README frontmatter `mode: express` selects sections(shape.md)["Requirements"], else plan.md,
  both in this checkout. parse_tasks(text) gives the block with n == <task n>.
  command = fields["command"] with its one backtick pair stripped; R = fields["junit"].
ProofCheckout
  commit = for `HEAD`, the one line `git rev-parse --verify HEAD^{commit}` prints; for hex, the one
  line of `git rev-parse --disambiguate=<hex>` whose `git cat-file -t` is `commit`. --disambiguate
  lists objects only, never refs: with a branch named `42456a5` pointing at another commit,
  `git rev-parse --verify '42456a5^{commit}'` warns "refname '42456a5' is ambiguous" and prints the
  branch's commit, while `git rev-parse --disambiguate=42456a5` prints only the object 42456a5…;
  an unmatched prefix (deadbeef) prints nothing and exits 0. Probed with git 2.54.0
  (Apple Git-157), 2026-12-02: HEAD, a short hash (56c84b57), HEAD~1, a branch holding `/`
  (workitem/2026-12-02-yolo-baseline-on-a-real-item) and a lightweight tag (v8.2.0) each print one
  40-hex line; an empty argument and an unknown name exit 128 with `fatal: Needed a single revision`.
  A name shared by a tag and a branch (`release`) prints `warning: refname 'release' is ambiguous.`
  on stderr, exits 0 and resolves to the tag; a symbolic ref chain (alias2 -> alias -> release)
  resolves to its last branch's commit. So the step takes only `HEAD` or a hex prefix, and no
  name reaches git's ref lookup.
  The tracked check reads its path literally: `git ls-files --error-unmatch -- 'README.m?'` exits 0
  (the pathspec matches README.md), `git --literal-pathspecs ls-files --error-unmatch -- 'README.m?'`
  exits 1, and the literal form exits 0 for README.md itself; with `GIT_GLOB_PATHSPECS=1` set,
  the literal form exits 128 (git 2.54.0, 2026-12-02).
  When commit equals this checkout's `git rev-parse HEAD`, the command runs here (a post-merge run).
  Otherwise `git worktree add --detach agent_sandbox/proof-<n>-<pid> <commit>` creates the checkout,
  and `git worktree remove --force` takes it away in a finally, so the worktree list after a run
  equals the list before it.
ProvingCommand
  subprocess.run(["/bin/bash", "-c", command], cwd=<checkout>, stdin, stdout and stderr all DEVNULL).
  Environment inherited; nothing passes through the caller's shell or $SHELL.
Judgement
  Before the command: R (in the run's checkout) and the copy are removed if present.
  After: R is copied to the copy when it exists and isn't the copy itself (same resolved path:
  no copy). Then judge(mode, copy, first copy or None), as `pd-proof first|head` does today.
Invariants
  - The step never judges a report the run didn't write (B3, B7), and never removes its baseline
    (the first copy) or a tracked file (B6).
  - The command bytes come only from the task block; no argument carries command text (B9).
  - This checkout's HEAD and tracked files are unchanged by the step itself (B6).
```

```text
modules: plugins/pd/agents/merger.md
MergerInstructions
  Check steps 2 (first commit), 3 (HEAD), 5 (after the merge), the green-only paragraph and the
  re-run rule each call `pd-proof run` with the work item id, task number, commit and copy name. The
  step makes and removes the worktree, so the merger no longer does.
  Copies keep today's names: task-<n>-first.xml, task-<n>-head.xml, a post-merge copy per merge,
  a re-run as -2, -3.
  The prompt's proving command is information only; the merger never types it.
  The example (merger.md:14) names no runner invocation.
MergerResult
  The JSON shape at merger.md:40 is unchanged; `reason` names each proving run's commit, copy,
  pass or fail, first failure message, and its `exit`.
Invariant
  No line of merger.md matches \b(pytest|uv run|npm|jest)\b (B8).
```

```text
modules: plugins/pd/workflows/implement-tasks.js
MergePrompt (implement-tasks.js:58-61; only the green-only sentence changes)
  Names the work item id, task n, branch, HEAD, first commit, the proving command (information
  only), JUnit, and the landed tasks as [{task, command, junit}].
  A green-only task: "skip steps 1 and 2 and step 3's test-file check; run `pd-proof run head`
  without --first."
```

### Decisions

- **D1, a `run` mode of pd-proof:** pd-proof already owns judging and the merger is its only caller (`docs/technical/api-reference.md:70`), so `run` calls `judge()` in-process. Rejected: a new script, which would import or copy judge (DRY); and a merger.md rule alone (decision@2026-12-02 16:10+08:00). Principle: single responsibility, the proof in one tool.
- **D2, `/bin/bash -c`:** decision@2026-12-02 16:16+08:00. Rejected: `$SHELL`, which is zsh here and is the defect (note@2026-12-02 16:04+08:00); and `sh`, which is POSIX and would reject bash forms a plan may use.
- **D3, a post-merge run happens in this checkout:** merger.md step 5 already runs there (`plugins/pd/agents/merger.md:28`). A fresh worktree would build a fresh `.venv` for every `uv run --project plugins/pd` command, since `.venv/` is untracked (`.gitignore:31`). Rejected: always a worktree. That would also make B3's stale report impossible, but it costs one venv build per task per merge. Principle: KISS, keep today's locations.
- **D4, the command from `parse_tasks` with one backtick pair stripped:** reuses `plugins/pd/scripts/pd_common.py:385`, and pd-lint already refuses a value with a backtick inside (`plugins/pd/scripts/pd-lint:329`). Rejected: CommonMark span parsing via `code_spans` (`plugins/pd/scripts/pd-html.py:93`). It lives in a non-importable file and covers a case pd-lint forbids (YAGNI). The Requirements Definition was aligned to pd-lint (decision@2026-12-02 18:06+08:00).
- **D5, copy names are bare file names under `agent_sandbox/junit/`:** the merger types them, so a `/` or `..` could write anywhere. A pattern check at the boundary costs one regex. Rejected: free paths, which is how merger.md works today (`:25`).
- **D6, remove R and the copy before the run, but only untracked files, and never the first copy:** that is the only way B3 and B7 can't judge an old report. A tracked R would make the removal itself break B6 (review@2026-12-02 18:29+08:00#R3), and a first copy named like the copy would be judged against itself (#R1). Rejected: comparing modification times, which needs a clock and a finer filesystem timestamp than "same second" (first principles).
- **D7, the command's console goes to DEVNULL:** the merger reads only the report (`plugins/pd/agents/merger.md:22`), and `exit` now explains an empty report. Rejected: passing the console to stderr, which would put a test run's console into the merger's context, the cost the merger avoided with `>/dev/null 2>&1`.
- **D8, implement-tasks.js changes only its green-only sentence:** the MERGE prompt already names the work item id, `t.n`, `s.head` and `s.first_commit` (`plugins/pd/workflows/implement-tasks.js:58-60`). Its green-only sentence says "run pd-proof head without --first" (`:59`), which bypasses the step; it becomes `pd-proof run head` without --first. `test-workflows.mjs:80` keeps its "without --first" check and gains `pd-proof run head`. Rejected: dropping the command text from the prompt, which the merger's `reason` and the conductor's log quote (Scope keeps it as information).

### Risks

| Risk | Blast radius | Mitigation |
|---|---|---|
| The merger keeps typing runner lines beside the step (MergerInstructions). Evidence: three typed `pytest $a`/`$T` loops in one run (note@2026-12-02 16:08+08:00). | False flakes again, and a proof at a wrong commit. | B8 removes every runner line from merger.md; backlog 2026-12-02-merger-bash-guard-refuse-merger for a hook. |
| The MERGE prompt still shows the command (`implement-tasks.js:59`), inviting a retype (MergePrompt). | Same as above. | merger.md says the prompt's command is information only (MergerInstructions); B8. |
| The copy is the report itself. A plan's junit is `agent_sandbox/junit/task-<n>.xml` (`plugins/pd/scripts/pd-lint:770-771`), and a post-merge copy named `task-<n>.xml` is the same file, so `shutil.copyfile` raises `SameFileError` (Judgement). | The step crashes on a post-merge run. | Judgement's same-path rule, with a test case for a copy named like R. |
| B8's grep collides with merger.md text. merger.md:14 has `uv run pytest`, and a sentence explaining exit 4 would say "pytest" (MergerInstructions invariant). | The B8 test fails on the merger.md edit. | Run B8's regex over the edited merger.md before its commit; the test is that check. |
| A run at a non-HEAD commit is faked by running here and reporting the requested hash (ProofCheckout). Input: B6 at an older commit whose tests differ from HEAD's. | A proof judges the wrong code while its `commit` says otherwise. | The test strategy's two-commit case asserts the older commit's own test count. |

Note, without evidence: a killed step leaves `agent_sandbox/proof-<n>-<pid>` as a detached worktree. pd-status lists only `pd/<id>/task-<n>` worktrees (`plugins/pd/scripts/pd-status:102-105`), so it doesn't show this one; `git worktree list` does, and `git worktree remove --force <path>` clears it.

Note, without evidence: a post-merge run in this checkout sees uncommitted files the conductor left; implement-tasks runs while the conductor waits, so none are expected.

Cross-file invariants:
- **merger.md names `pd-proof run` in ProvingStepCLI's argument order:** the B8 test checks that each `pd-proof run` in merger.md is followed by `first` or `head` and four arguments (work item id, task number, commit, copy).
- **implement-tasks.js's green-only sentence names `pd-proof run head`:** `node plugins/pd/workflows/tests/test-workflows.mjs` asserts it.
- **docs/technical/api-reference.md's pd-proof usage matches pd-proof's docstring:** `grep -n "pd-proof run" plugins/pd/scripts/pd-proof docs/technical/api-reference.md` shows the same two forms.

### Test strategy

- **Runner and JUnit option:** pytest with `--junitxml=PATH`, run as `uv run --project plugins/pd pytest plugins/pd/scripts/test_pd_proof_run.py --junitxml=agent_sandbox/junit/<task>.xml`; the workflow prompt check runs in `plugins/pd/workflows/tests/test-workflows.mjs`, which `test_workflows_node.py` runs under pytest.
- **New test file:** `plugins/pd/scripts/test_pd_proof_run.py`. No pytest file covers pd-proof today; `test_pd_common_stage.py:119` only lists it among scripts, and its subject is stage.
- **Fixtures live in:** `plugins/pd/scripts/conftest.py` (`pd_repo`, :72-90). The test file writes the item's `plan.md` (or an express README and `shape.md`) and the files `a.py` (`test_one`, `test_two`) and `b.py` (`test_three`), and commits them.
- **The non-HEAD path:** an older commit holds a.py and b.py (3 tests); HEAD then deletes b.py. The step at the older commit must report `"tests": 3`; run here, the missing b.py would leave no tests and exit 4. After the run, `git worktree list --porcelain` equals the list before it.
- **Fakes:** none. The fixture command runs the venv's own interpreter, `<sys.executable> -m pytest`, standing in for `uv run --project plugins/pd pytest`; the temp repo has no `plugins/pd` project. Each command still carries the shapes the expectations name (`F="a.py b.py"; … $F`, `-k "one or two"`, a missing path, `true`, `echo "unclosed`).
- **Refusal cases:** a `--first` naming the copy (the first copy's bytes unchanged afterwards), and a tracked R (`git status --porcelain --untracked-files=no` unchanged).
- **Real resources tests may touch:** git, `/bin/bash`, `/bin/zsh` (B1; CI's test host is macOS, `.github/workflows/ci.yml:11`), and pytest subprocesses inside `tmp_path`.

Surfaces outside the contracts: `docs/technical/api-reference.md:63-70` lists the two run forms and the three added keys; `CHANGELOG.md` `[Unreleased]` gains one Fixed line.
