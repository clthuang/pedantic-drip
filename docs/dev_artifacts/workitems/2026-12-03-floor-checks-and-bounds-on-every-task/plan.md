---
from_shape: 5a52b2d89a5d376c7af9c12263626783827910a1
---
# Plan: floor checks and bounds on every task

<!-- from_shape is `git hash-object shape.md` when this plan was derived. Format: plugins/pd/references/doc-format.md. -->

## Plan

Six waves, in import order: shared fixtures, then the three leaf modules, then `tokens.py`, `checks.py`, the hook and the CLI, and last pd's registration beside the end-to-end scenarios. Every task's tests live in `plugins/pd/floor/tests/`.

Shared terms for every task:
- **Test files:** each is named `test_floor_*.py`, since pytest collects all of `plugins/pd` in one run and needs unique basenames. `conftest.py` puts `plugins/pd/floor/` first on `sys.path`, so tests `import record, facts, tokens, shell, checks`.
- **Fixtures** (Task 1, `plugins/pd/floor/tests/conftest.py`):
  - **`repo`:** a temporary git repository (user name and email set). On `main`, one commit holds:
    - `.claude/pd.local.md`, with frontmatter `floor_checks: on` and `base_branch: main`;
    - `.gitignore`, listing `__pycache__/` and `.pytest_cache/`;
    - `a.py`.
    - **Checked out:** branch `workitem/2026-01-01-alpha`.
    - **`repo.record_path(id)`:** `<repo>/docs/dev_artifacts/workitems/<id>/task.md`.
    - **`repo.worktree(branch)`:** adds a linked worktree on a new branch, outside the repository, and returns its path.
    - **No origin:** the repository has no remote, so the store's key comes from its common git directory (facts.py).
  - **`make_record(**parts)`:** returns `task.md` text in the TaskRecord format.
    - **Defaults:** status `open`; size `small`; why `Ship alpha.`; one DoD line `- a call -> a result`; one stage `- implementation: build it (proved by: unit)`; one check `- unit (test): cases 1; command: \`true\``; empty `## Results`, `## Decision log` and `## Token use`.
    - **Overrides:** each keyword replaces its part; `extra_frontmatter` adds frontmatter lines.
  - **`frontmatter`** (parametrized, B7 and the must-not on phase, mode and stage fields): every case that builds a record through `make_record` runs twice. The first run uses the record as is. The second adds `phase: implement`, `mode: standard` and `stage: mvp` to the frontmatter and replaces `## Stages` with `- design: shape it (proved by: unit)` and `- review: a fresh look (proved by: unit)`. Both runs expect the same outcome.
  - **`home`:** a temporary HOME and TMPDIR, set for the test and for every subprocess a fixture starts.
    - **The store:** `<home>/.claude/pd/floor/<repo_key>/facts.jsonl`.
    - **The fallback gaps:** `<TMPDIR>/pd-floor-gaps.jsonl`.
  - **`add_facts(repo, *facts)`:** appends fixture facts through `facts.append`. Each fact names its agent: the Terms let fixtures supply observed facts directly.
  - **`transcript(dir, session)`:** writes a Claude Code JSONL transcript at `<dir>/<session>.jsonl`.
    - **`.usage(branch, input, output, cache_creation, cache_read, msg_id, request_id, ts)`:** appends one assistant line carrying `message.usage` with Claude Code's four keys, `message.id`, `requestId`, `timestamp`, and `gitBranch` set to `branch`, omitted when `branch` is None.
    - **`.repeat()`:** appends the previous usage line again, byte for byte.
    - **`.raw(text)`:** appends `text` as one line.
    - **`.partial(text)`:** appends `text` with no newline.
    - **`.agent(agent_id, subdir="")`:** returns the same builder for `<dir>/<session>/subagents/<subdir>/agent-<agent_id>.jsonl`.
  - **Registration:** which commands the hook fixtures run, chosen by the environment variable `FLOOR_REGISTRATION`:
    - **unset:** `[<floor dir>/floor-guard.sh]`;
    - **`pd` ("through pd"):** every command `plugins/pd/hooks/hooks.json` registers for the event and the tool's matcher, in file order, with `${CLAUDE_PLUGIN_ROOT}` expanded to the absolute `plugins/pd` and `CLAUDE_PLUGIN_ROOT` set in their environment. pd's own hooks run too, as Claude Code would run them. HOME is the `home` fixture's, so `cleanup-stale-versions.sh`, which deletes under `$HOME/.claude/plugins/cache` (its lines 4-5 and 42), only ever sees the temporary HOME;
    - **`settings:<dir>`:** the commands `<dir>/pd-floor settings <dir>` prints for the event and matcher (B8).
  - **`hook(event, payload, commands=None)`:** pipes HookInput JSON into each command in `commands`, in order.
    - **The JSON:** `hook_event_name`, `session_id` (`s1` unless given), `transcript_path`, `cwd`, and the payload.
    - **Default commands:** the Registration's.
    - **Returns:** (exit, stderr) of the first command that exits non-zero, else (0, "").
  - **`bash_call(command, cwd, agent_id=None, commands=None)`:** Claude Code's Bash call, simulated.
    - **Pre:** `hook` PreToolUse, with `tool_name` Bash, `tool_input.command` and a fresh `tool_use_id`.
    - **Run:** if allowed, runs `bash -c <command>` in `cwd` with the fixture environment plus `CLAUDECODE=1`.
    - **Post:** `hook` PostToolUse with the same `tool_use_id`.
    - **Returns:** a result with `pre_exit` and `pre_stderr`; `ran`, true when the command ran; the command's `exit`, `stdout` and `stderr`; and `post_exit` and `post_stderr`. A refused command never runs.
  - **`write_call(path, content, cwd, agent_id=None, commands=None)` and `edit_call(path, old, new, cwd, ...)`:** the same for Write and Edit. The file changes only when PreToolUse allows it.
  - **`floor_cli(*args, claudecode=False, cwd=<repo>)`:** runs `<floor dir>/pd-floor <args>` in `cwd` with the fixture environment, with `CLAUDECODE=1` only when `claudecode` is true. Returns (exit, stdout, stderr).
  - **`fake_gh`:** a directory first on PATH for `bash_call`, holding an executable `gh` that appends its arguments to `<repo>/gh-ran`.
- **Tasks and installation:**
  - **`fresh`:** the task `2026-01-02-fresh`, whose branch `workitem/2026-01-02-fresh` a case creates after the store's first fact, so it carries no installation gap.
  - **`other`:** `2026-01-03-other`, made the same way.
  - **`alpha`:** its branch exists at the first fact, so it always carries the gap "before installation" (tokens.py step 5).
- **"Refused, naming X":**
  - **The exit:** 2 for a hook, 1 for `pd-floor`.
  - **The message** (checks.py's Verdict): starts `floor: <task id | no task>: ` and contains X. Every refusal case asserts X, never only the exit.
- **Line numbers in messages:** `DoD line <n>` counts DoD lines from 1. `checks line <n>` and `decision log line <n>` give the 1-based line number in `task.md`.
- **A path's tree** is the tree of its nearest existing ancestor directory, since a Write may create directories. This is how `is_record` and the guard read "path's parent" and "the target file's tree" (shape.md, facts.py and guard.py).
- **Agents:**
  - **`agent_id` given:** the call is that subagent's (`w1` an executor, `rev` a reviewer).
  - **No `agent_id`:** the writer is `main:s1`.
  - **The owner:** `floor_cli` with `claudecode` false.
- **"An edit fact for T by W at P":** `facts.read()` holds `{kind: edit, task: T, agent: W}` whose path ends in P. **"No edit fact …"** means `facts.read()` holds none matching. That read is the search for a counterexample, and its scope is the whole store.
- **Times in token cases:** `hh:mm` stands for `2026-01-02Thh:mm:00Z`.
- **Token figures:** "total" is input + output + cache creation and "cache" is cache reads, as tokens.py's Readout defines them. Usage lines are written as (input, output, cache creation, cache read).
- **Where the review counterexamples land:** the three design reviews' behavioral findings (log.md, review entries at 14:02, 14:16 and 14:24 on 2026-12-03) map to hook-driven cases, tagged in each case's text as `(R<n>)` or `(N<n>)`:
  - **Wave 5:** Task 7 for R1-R5, R8, R12 (cycle 2), N1 and N4.
  - **Wave 6:** Task 9 for R4-R6, R9-R13, N2, N3 and N5, with successful paths beside the refusals.
  - **Wave 7:** Task 10 replays Tasks 7 and 9 through pd's registration (B9), and Task 11 through the standalone settings block (B8).
  - **Not behavioral:** R7 and R14 are contract findings, covered at the unit level (Task 3 C5-C6, Task 6 C2). R15-R17 were diagram, rationale and probe findings. R18 is Task 10.

### Wave 1

#### Task 1: shared test fixtures
- contract: shape.md ## Design, Test strategy (fixtures and fakes)
- files: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/tests/test_floor_fixtures.py
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_fixtures.py --junitxml=agent_sandbox/junit/task-1.xml`
- junit: agent_sandbox/junit/task-1.xml
- proof: green-only (fixture)
- test cases:
  - C1 [B3] (fixture: repo): expect `git symbolic-ref -q HEAD` in the repository to print `refs/heads/workitem/2026-01-01-alpha`; `main` to hold `.claude/pd.local.md` with `floor_checks: on` and `base_branch: main`, `.gitignore` and `a.py`; and `repo.worktree("workitem/2026-01-01-beta")` to return a linked worktree whose `git symbolic-ref -q HEAD` prints `refs/heads/workitem/2026-01-01-beta`.
  - C2 [B7] (fixture: make_record, frontmatter): expect `make_record()` under the second `frontmatter` parameter to equal the first with exactly three lines added inside the frontmatter (`phase: implement`, `mode: standard`, `stage: mvp`) and `## Stages` holding `- design: shape it (proved by: unit)` and `- review: a fresh look (proved by: unit)` in place of the default stage line, every other line identical.
  - C3 [B10] (fixture: transcript): given `.usage("workitem/2026-01-02-fresh", 10, 5, 3, 7, "m1", "r1", "2026-01-02T00:00:00Z")`, `.repeat()`, `.raw("not json")`, `.usage(None, 1, 1, 1, 1, "m2", "r2", "2026-01-02T00:01:00Z")` and `.partial("{\"half\"")`, expect five lines, the last with no trailing newline. The first two are identical JSON objects carrying `message.usage` = {input_tokens 10, output_tokens 5, cache_creation_input_tokens 3, cache_read_input_tokens 7}, `message.id` m1, `requestId` r1 and that `gitBranch`. The third is `not json`. The fourth has no `gitBranch` key. `.agent("a1", "workflows/run1")` writes to `<dir>/s1/subagents/workflows/run1/agent-a1.jsonl`.
  - C4 [B9] (fixture: repo, home): with `FLOOR_REGISTRATION` unset, expect `hook`'s commands to be `[<floor dir>/floor-guard.sh]` for every event. (The `pd` selection needs pd's hooks.json, so Task 10 C5 proves it, outside the standalone copy.)
  - C5 [B3] (fixture: repo, home): with `commands` a stub script that exits 0, expect `bash_call("echo hi; exit 3", repo)` to give `ran` true, `exit` 3, `stdout` `hi\n` and `pre_exit` 0. With a stub that prints `no` to stderr and exits 2, expect `ran` false, `pre_exit` 2, `pre_stderr` `no`, and the command unrun.

### Wave 2

#### Task 2: the task record, `record.py` [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/record.py (TaskRecord)
- files: plugins/pd/floor/record.py, plugins/pd/floor/tests/test_floor_record.py
- uses: plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_record.py --junitxml=agent_sandbox/junit/task-2.xml`
- junit: agent_sandbox/junit/task-2.xml
- test cases:
  - C1 [B1] (fixture: make_record, frontmatter): given records with `## Why` absent, empty, and holding only two spaces and a tab, expect `start_problems(parse(text))` to contain `why` for each; given the default record, expect `[]`.
  - C2 [B2] (fixture: make_record, frontmatter): given a record with no DoD line, expect `start_problems` to contain `DoD`. Given DoD line 1 as each of `- a call returns`, `- -> a result` and `- a call ->   `, expect it to contain `DoD line 1`. Given DoD lines `- a -> b` and `- c ->`, expect exactly `["DoD line 2"]`.
  - C3 [B12] (fixture: make_record): given a decision log with one valid entry of each kind (`- 2026-01-01 10:00+08:00 decision: chose x`, and likewise `split`, `escalation`, `combine` and `assessment`, the last with offset `-05:00`), plus a line indented under the first entry, expect `log_problems` to return `[]` and `parse` to give five entries with their time, kind, text and line. Then add, one at a time, `- decision: no time`, `- 2026-01-01 10:00 decision: no offset`, `- 2026-01-01 10:00+08:00 chose x`, `- 2026-01-01 10:00+08:00 verdict: x` and `- 2026-01-01 10:00+08:00 decision:`, and an indented line as the section's first line. Expect each to give exactly `["decision log line <n>"]`, with that line's number.
  - C4 [B4] (fixture: make_record): given Checks lines `- unit (test): cases 1; command: \`pytest -q\`` and `- rev (review): cases 1`, expect `parse` to give Check(unit, test, [1], "pytest -q") and Check(rev, review, [1], None), and `check_problems` to return `[]`. Given, one at a time, `- Unit (test): cases 1`, `- unit (lint): cases 1`, `- unit (test): cases` and `- unit (test): cases 9` (the record has one DoD line), expect `["checks line <n>"]` with that line's number.
  - C5 [B4] (fixture: make_record): given Results lines `- unit: pass` and `- unit: fail - flaky`, expect `parse` to give two results, in order, with verdicts pass and fail and notes "" and `flaky`. Given `- unit: maybe`, expect it in `malformed` with its section and line, and absent from `results`.
  - C6 [B7] (fixture: make_record, frontmatter): expect `parse` of the default record to give equal Records under both `frontmatter` parameters, and an unknown section `## Notes` and key `owner: x` not to change the Record. Given a frontmatter line `oops`, expect `parse` to raise Unreadable.
  - C7 [B12] (fixture: make_record): expect: **Write:** `apply_edit(current, "Write", {"content": "x"})` returns `x`. **Edit:** with `old_string` occurring twice, it replaces the first occurrence, and with `replace_all` true, both. **Missing text:** an `old_string` absent from the file raises Unreadable. **Status:** `set_status(text, "done")` changes only the `status:` line.

#### Task 3: reading Bash command lines, `shell.py` [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/shell.py (CommandReading)
- files: plugins/pd/floor/shell.py, plugins/pd/floor/tests/test_floor_shell.py
- uses: plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_shell.py --junitxml=agent_sandbox/junit/task-3.xml`
- junit: agent_sandbox/junit/task-3.xml
- test cases:
  - C1 [B3] (fixture: none): expect `read_only` to be true for each of `ls -la`, `git status --porcelain`, `git log --oneline -3`, `cat a | grep x`, `git diff HEAD > /dev/null`, `find . -name x`, `pd-floor tokens`, `/abs/dir/pd-floor done`, `git switch workitem/x`, `git checkout -b workitem/x`, `git worktree add ../w -b workitem/x` and `cd sub && ls`.
  - C2 [B3] (fixture: none): expect `read_only` to be false for each of: **Writes the allowlist excludes (R2):** `sort -o out in`, `sed -n 'w out' in`, `git diff --output=out HEAD`. **Redirection and file commands:** `echo x > f`, `echo x >> f`, `find . -delete`, `find . -exec rm {} \;`, `rg --pre cat x`, `git branch -D x`, `python3 x.py`, `touch f`. **Forms `simple_commands` reads as None:** `cat $(echo f)`, `` ls `pwd` ``, `diff <(ls) f`, an unterminated `echo "x`. **A nested shell:** `bash -c 'ls'`, since `bash` isn't in READ_ONLY.
  - C3 [B3] (fixture: none): expect `simple_commands("bash -c 'git switch b && python3 e.py'")` to include `["git", "switch", "b"]` and `["python3", "e.py"]`, and `simple_commands("eval 'touch f'")` to include `["touch", "f"]`.
  - C4 [B3] (fixture: none): expect `changes_task` to be true for `cd ../b`, `git switch x`, `git checkout x`, `git symbolic-ref HEAD refs/heads/x`, `git branch -m pd/2026-01-01-alpha/task-1`, `bash -c 'git switch x'`, `sh -c "cd /tmp"`, `zsh -c 'popd'` and `eval 'pushd /tmp'`; and false for `git symbolic-ref HEAD`, `git status` and `ls`. Expect `read_only` true for `git branch -m pd/2026-01-01-alpha/task-1` and false for `git branch -m a b`.
  - C5 [B6] (fixture: repo): in the repository on `workitem/2026-01-01-alpha`, with base `main`, expect `merges` to return: **The branch named:** `["workitem/2026-01-01-alpha"]` for `gh pr merge workitem/2026-01-01-alpha --squash`. **No argument, so cwd's branch:** the same for `gh pr merge`. **A number or URL:** Refused(`merge: name the branch: gh pr merge <branch>`) for `gh pr merge 42` and for `gh pr merge https://github.com/o/r/pull/42`. **Another repository:** Refused(`merge: another repository`) for `gh -R o/r pr merge b` and for `gh pr merge b --repo o/r`. **Unread forms:** Refused(`merge: unreadable form`) for `bash -c "gh pr merge x"` and for `echo "git merge x"`. **Nothing to read:** `[]` for `ls`.
  - C6 [B6] (fixture: repo): with `main` checked out, expect `merges` to return `["workitem/x"]` for `git merge workitem/x` and for `git -C <repo> merge origin/main workitem/x`. With `workitem/2026-01-01-alpha` checked out, expect `[]` for `git merge main`.

#### Task 4: configuration, the active task and the facts store, `facts.py` [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/facts.py (FactsStore, active, active_task, is_record, is_observed)
- files: plugins/pd/floor/facts.py, plugins/pd/floor/tests/test_floor_facts.py
- uses: plugins/pd/floor/tests/conftest.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_facts.py --junitxml=agent_sandbox/junit/task-4.xml`
- junit: agent_sandbox/junit/task-4.xml
- test cases:
  - C1 [B3, B9] (fixture: repo): expect `active(root)` to give: **The fixture's config:** on true, artifacts_root `docs/dev_artifacts`, base `main`. **Off or absent:** on false for `floor_checks: off`, for no `pd.local.md`, and for a `pd.local.md` without the key. **Unreadable:** Unreadable for `floor_checks: maybe`, and for a `pd.local.md` made unreadable with `chmod 000`. **artifacts_root:** `artifacts_root: docs/x` gives `docs/x`. **base, from origin/HEAD:** with `base_branch` absent and no `refs/remotes/origin/HEAD`, base `main`. With `base_branch: auto` and `refs/remotes/origin/HEAD` pointing at `refs/remotes/origin/trunk` (set by `git symbolic-ref`), base `trunk`.
  - C2 [B3] (fixture: repo): expect `active_task(dir, "docs/dev_artifacts")` to give id `2026-01-01-alpha`, record_path `repo.record_path("2026-01-01-alpha")` and the repository's root: **The plain branch:** from the root and from a subdirectory. **Pinned variants:** with a tag `workitem/2026-01-01-alpha` beside the branch, and with HEAD → `alias2` → `alias` → `workitem/2026-01-01-alpha` set by `git symbolic-ref`. **A task branch:** on `pd/2026-01-01-alpha/task-3`. Expect None on `main`, on a detached HEAD, and on `workitem/Not_An_Id`. In `repo.worktree("workitem/2026-01-01-beta")`, expect id `2026-01-01-beta` with that worktree's root.
  - C3 [B3] (fixture: repo): **A record (N4):** `is_record` is true for alpha's record path in alpha's tree, including before its directory exists (the nearest existing ancestor). **Not a record:** false for `docs/dev_artifacts/workitems/2026-01-01-beta/task.md` in alpha's tree, and for any path while `main` is checked out. **No repository:** a path in a temporary directory outside any git repository raises Unreadable.
  - C4 [B5] (fixture: repo): expect `is_observed(path, root)` to be true for the tracked `a.py` and an untracked new `b.py`. Expect false for `__pycache__/c.pyc` (ignored), `.git/config`, a path outside the root, and alpha's record path.
  - C5 [B10] (fixture: repo, home): given branches `workitem/2026-01-01-beta`, `pd/2026-01-01-gamma/task-1` and `workitemx/2026-01-01-delta` beside alpha, expect: **The first append** to an empty store to write an `installed` fact first, with tasks exactly {alpha, beta, gamma}, then the appended fact. **A second append** not to write another `installed`. **`read()`** to return the facts in writing order, each with `ts` and `kind`. **The store path** to be the same from `repo.worktree(...)` as from the main tree. **A non-JSON line** appended by hand to `facts.jsonl` to make `read()` raise Unreadable.
  - C6 [B10] (fixture: repo, home): given two processes that each append 200 facts through `append`, expect `facts.jsonl` to hold 401 lines (the `installed` fact and 400 others), each a JSON object.

### Wave 3

#### Task 5: token measurement, `tokens.py`
- contract: shape.md ## Design, plugins/pd/floor/tokens.py (Transcript, register, Measurement, Readout, write_record)
- files: plugins/pd/floor/tokens.py, plugins/pd/floor/tests/test_floor_tokens.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/facts.py, plugins/pd/floor/record.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_tokens.py --junitxml=agent_sandbox/junit/task-5.xml`
- junit: agent_sandbox/junit/task-5.xml
- test cases:
  - C1 [B10] (fixture: repo, home, transcript): `register` a session, then create `fresh`'s branch. Give the session's transcript three lines on `fresh`'s branch: `(10, 5, 3, 7)` m1 r1 at 10:00, its `.repeat()`, and `(1, 1, 1, 1)` m2 r2 at 10:05. Expect `token_use("2026-01-02-fresh")` to give total 21, cache 8, from 10:00, to 10:05 and no gaps. Then append a `.repeat()` of the m2 line and read again: expect total 21, so a repeat that spans two catch-ups is counted once.
  - C2 [B10] (fixture: repo, home, transcript): given one session's lines `(1, 0, 0, 0)` at 10:00 on `fresh`'s branch, `(2, 0, 0, 0)` at 10:01 on `main`, `(4, 0, 0, 0)` at 10:02 on `workitem/2026-01-03-other` and `(8, 0, 0, 0)` at 10:03 on `pd/2026-01-02-fresh/task-2`, each with its own message id, expect: fresh total 9, from 10:00 to 10:03; other 4, from and to 10:02; `unattributed` 2, from and to 10:01. The `main` line adds no gap.
  - C3 [B10] (fixture: repo, home, transcript): (R10, N3) given a main transcript with `(1, 0, 0, 0)` on fresh, and subagent files `.agent("a1")` and `.agent("a2", "workflows/run1")`, each with `(10, 0, 0, 0)` on other timestamped between the main transcript's lines, then a main line `(100, 0, 0, 0)` on other, expect fresh 1 and other 120. Each line counts by its own `gitBranch`, and subagent files are found at any depth.
  - C4 [B10] (fixture: repo, home, transcript): given a session with `(1, 0, 0, 0)` at 10:00 on fresh and `(2, 0, 0, 0)` at 10:01 with no `gitBranch`, expect `unattributed` total 2, from and to 10:01, and a gap `{from 10:01, to 10:01, reason no gitBranch}` in `unattributed`'s gaps and in fresh's, since fresh has usage in that session, so fresh's readout is incomplete. `token_use` for other, which has no usage in the session, shows no gap.
  - C5 [B10] (fixture: repo, home, transcript): given a session with `(1, 0, 0, 0)` at 10:00 on fresh in the main file, and an agent file holding `(2, 0, 0, 0)` at 10:01 on fresh made unreadable with `chmod 000`, expect total 1 and a gap `{from unknown, to null, reason unreadable}`. Restore the mode and read again: expect total 3, to 10:01, and the gap closed.
  - C6 [B10] (fixture: repo, home, transcript): given lines `(1, 0, 0, 0)` at 10:00 on fresh, `.raw("not json")` and `(2, 0, 0, 0)` at 10:02 on fresh, expect total 3 and a gap `{from 10:00, to 10:00, reason unparsable line}` that stays open after a second read.
  - C7 [B10] (fixture: repo, home, transcript): (R13) with `alpha`'s branch existing at the first fact, `register` a session (as a session resumed after installation would be) whose transcript holds `(5, 0, 0, 0)` at 08:00 on alpha's branch. Expect total 5 from 08:00: the old line establishes its own usage and attribution. Expect also a gap from `unknown` to the `installed` fact's ts with reason `before installation`, and an incomplete readout, since nothing covers the gap's unknown start.
  - C8 [B10] (fixture: repo, home, transcript): (R12, N5) make the store's directory unwritable, then `register` a session. Expect no exception, and one line in `<TMPDIR>/pd-floor-gaps.jsonl` holding the session, its transcript, a `from` time and reason `store unreadable`. While the store stays unwritable, expect `token_use` to raise StoreUnreadable. Then restore it, with the transcript holding `(1, 0, 0, 0)` at 10:00 on fresh, `(2, 0, 0, 0)` at 10:01 on other and `(4, 0, 0, 0)` at 10:02 on fresh. Expect fresh 5 from 10:00 to 10:02, other 2, and the fallback gap closed.
  - C9 [B10] (fixture: repo, home, transcript): (R9) given a transcript of 500 lines, each `(1, 0, 0, 0)` on fresh, expect two processes running `token_use("2026-01-02-fresh")` at once to leave total 500. The store's points for that file have byte ranges that don't overlap.
  - C10 [B10] (fixture: repo, home, transcript, make_record): given fresh's record and C1's lines, expect `write_record` to make `## Token use` exactly `- total: 21 tokens (input + output + cache creation); cache reads: 8; from 2026-01-02T10:00:00Z to 2026-01-02T10:05:00Z`, then `- complete`, leaving every other byte of the record unchanged. With C4's unattributed line added, expect `- gap: 2026-01-02T10:01:00Z to 2026-01-02T10:01:00Z: no gitBranch` in place of `- complete`.
  - C11 [B10] (fixture: repo, home, transcript): given `(1, 0, 0, 0)` at 10:00 on fresh and then `.partial(...)` of a usage line `(2, 0, 0, 0)` at 10:01, expect total 1 and a gap `{from 10:00, to null, reason unfinished line}`. Complete the line, then read again: expect total 3, counted once, and the gap closed. If the line is never completed, as after a crash, the gap stays open.
  - C12 [B10] (fixture: repo, home, transcript): `register` two sessions, `s1` with `(1, 0, 0, 0)` at 10:00 and `(2, 0, 0, 0)` at 10:02 on fresh, and `s2` with `(4, 0, 0, 0)` at 10:01 on fresh and a subagent file holding `(8, 0, 0, 0)` at 10:03 on fresh. Expect fresh total 15 from 10:00 to 10:03, and the same on a second `token_use`.
  - C13 [B10] (fixture: repo, home, transcript, make_record): given C1's session and fresh's record, make the store's directory unreadable. Expect `token_use` to raise StoreUnreadable, and `write_record` to leave `## Token use` as `- total: unknown` and `- gap: <now> to now: facts store unreadable`, appending `{task 2026-01-02-fresh, from <now>, to null, reason store unreadable}` to `<TMPDIR>/pd-floor-gaps.jsonl`. Restore the store, then call `write_record` again: expect total 21 and `- complete`, the readout fallback gap now closed.
  - C14 [B10] (fixture: repo, home, transcript, make_record): given C1's session and fresh's record made unreadable with `chmod 000`, expect `write_record` to raise RecordUnreadable carrying the section with total 21, and the store to hold the catch-up's point: after restoring the record, `token_use` gives total 21, not 42.

### Wave 4

#### Task 6: the judgements, `checks.py`
- contract: shape.md ## Design, plugins/pd/floor/checks.py (Judgement, start, done, merge, record_write)
- files: plugins/pd/floor/checks.py, plugins/pd/floor/tests/test_floor_checks.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/record.py, plugins/pd/floor/facts.py, plugins/pd/floor/tokens.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_checks.py --junitxml=agent_sandbox/junit/task-6.xml`
- junit: agent_sandbox/junit/task-6.xml
- test cases:
  - C1 [B1, B2, B3] (fixture: repo, home, make_record, frontmatter): expect `start(None)` to be refused, naming `no task`; `start` on alpha with no record file to be refused, naming `record`; on a record without a why to be refused, naming `why`; on one without DoD lines, naming `DoD`; and on the default record to be ok.
  - C2 [B4, B12] (fixture: repo, home, make_record, frontmatter): expect `done` on alpha to be refused, naming `checks: none listed` for a record with no check line; naming `checks line <n>` for one with a malformed Checks line beside a valid one (R14); naming `decision log line <n>` for one with a malformed decision-log entry; and naming `why` for one without a why; in each case the record keeps `status: open` and its `## Token use` unchanged, and `facts.read()` holds no status fact (a refused done never reads out, D9).
  - C3 [B4] (fixture: repo, home, make_record): given the check `- unit (test): cases 1; command: \`exit 3\``, expect `done` refused naming `unit: exit 3` and a run fact {task alpha, check unit, exit 3}; given `command: \`test -f marker\`` with `marker` at the task's root, expect `done` ok, the record's status `done`, a run fact with exit 0, a status fact {task alpha, to done, by done-check}, and the record's `## Token use` written.
  - C4 [B4] (fixture: repo, home, make_record, add_facts): given the check `- rev (review): cases 1` and no result, expect `done` refused naming `rev: no result since the last edit`; with a counting result write fact {writer rev, check rev, verdict pass} followed by an edit fact for alpha by w1, the same refusal; with the latest counting result `fail` by rev after the edit, refused naming `rev: fail`; with `pass` by rev after the edit, ok.
  - C5 [B4] (fixture: repo, home, make_record, add_facts): given a status fact {to done, by done-check}, then a counting pass result by rev, then a status fact {to reopened}, expect `done` refused naming `rev: no result since the last edit`; after a new counting pass by rev, ok.
  - C6 [B5] (fixture: repo, home, make_record, add_facts): given an edit fact for alpha by w1 and a counting pass result by w1 for `rev`, expect `done` refused naming `rev: independence`; with the pass written by `owner` instead, ok; with it written by `rev2`, an agent seen in the facts with no edit fact, ok; given only an edit fact by `unattributed` and a pass by w1, ok, since `unattributed` makes no one an executor; given a `- rev: pass` line in the record with no write fact behind it, refused naming `rev: no result since the last edit`.
  - C7 [B11] (fixture: repo, home, make_record, add_facts): given `unit` with `command: \`touch ran; exit 1\`` and three run facts {check unit, exit 1}, expect `done` refused naming `unit: cap: three failed rounds, no independent assessment since`, and no `ran` file, so the command didn't run; after a counting write fact for an `assessment` entry by `owner`, expect `done` to run it (a fourth run fact, `ran` present); an `assessment` entry written by an executor (w1, with an edit fact) leaves the cap in place. Given both `unit` capped this way and `rev` (no command) capped by three counting fail results, expect one counting `assessment` entry by `owner` to lift both: `done` runs `unit`'s command, and `record_write` accepts a new `- rev: fail`.
  - C8 [B11, B12] (fixture: repo, home, make_record, add_facts): expect `record_write(alpha, before, after, writer)` refused naming `decision log line <n>` when `after` adds `- 2026-01-01 10:00+08:00 verdict: x`; refused naming `only` and a path ending in `/pd-floor` when `after` sets `status: done`; refused naming `cap` when `after` adds `- rev: fail` to a check without a command whose last three counting results failed; ok when `after` adds a valid entry or a `- rev: pass` to an uncapped check.
  - C9 [B6] (fixture: repo, home, make_record, add_facts): expect `merge(branch)` refused naming `no task` for `feature/x`; naming `done` while alpha is open, and while the record says `done` with no status fact by done-check; naming `edit since done` with an edit fact after the done status fact; naming `security` when the record lists review and qa checks but no security check; and ok when it lists all three and alpha is done with no edit since.
  - C10 [B7] (fixture: repo, home, make_record, frontmatter, add_facts): expect C3 to C9's verdicts unchanged under the second `frontmatter` parameter; each case above runs under both.

### Wave 5

#### Task 7: the hook, `floor-guard.sh` and `guard.py` [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/floor-guard.sh and plugins/pd/floor/guard.py (HookInput, GuardDecision; Registration is Task 9's and pd-floor's)
- files: plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py, plugins/pd/floor/tests/test_floor_guard.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/record.py, plugins/pd/floor/facts.py, plugins/pd/floor/tokens.py, plugins/pd/floor/shell.py, plugins/pd/floor/checks.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_guard.py --junitxml=agent_sandbox/junit/task-7.xml`
- junit: agent_sandbox/junit/task-7.xml
- test cases:
  - C1 [B9] (fixture: repo, home): with `floor_checks` removed from `pd.local.md`, expect SessionStart and `bash_call("echo x > f")` to exit 0, `f` written, and no `<home>/.claude/pd/floor` directory afterwards, a fact true only on the fast path.
  - C2 [B3, B10] (fixture: repo, home, transcript): (R1, N2) with `pd.local.md` made unreadable by `chmod 000`, expect `bash_call("echo x > f")` refused naming `config` and `f` absent, and SessionStart to exit 0 with a session fact for `s1` in the store.
  - C3 [B3] (fixture: repo, home, make_record): on `main`, expect `write_call` of `x.py` refused naming `no task`, `bash_call("ls")` allowed, and `bash_call("git switch -c workitem/2026-01-02-fresh")` allowed; then `write_call` of fresh's record with `make_record()` allowed, as a record write, and `write_call` of `x.py` allowed, with an edit fact for fresh by main:s1 at `x.py` (the remedy's order, shape.md Risks).
  - C4 [B1, B2, B3] (fixture: repo, home, make_record, frontmatter): with alpha's record lacking a why, expect `write_call` and `edit_call` of `a.py` refused naming `why` and `a.py` unchanged; lacking DoD lines, refused naming `DoD`; with the default record, allowed, and an edit fact for alpha by main:s1 at `a.py`.
  - C5 [B3] (fixture: repo, home, make_record): (N1) with alpha's record lacking a why and `cwd` set to another temporary git repository without `floor_checks`, expect `write_call` of `<repo>/a.py` refused naming `why`.
  - C6 [B3] (fixture: repo, home, make_record): (N4) in alpha's tree with alpha's record lacking a why, expect `write_call` of `docs/dev_artifacts/workitems/2026-01-01-beta/task.md` refused naming `why`; with alpha's record valid, allowed, with an edit fact for alpha at that path.
  - C7 [B3] (fixture: repo, home): (R2) on `main`, expect `bash_call` of `sort -o out in`, `sed -n 'w out' in` and `git diff --output=out HEAD` each refused naming `no task`, with `out` absent after each.
  - C8 [B3] (fixture: repo, home, make_record): (R3) with alpha's record valid and branch `workitem/2026-01-01-beta` present, expect `bash_call("git switch workitem/2026-01-01-beta && python3 -c \"open('e','w')\"")` refused naming `one task per call`, the branch still alpha's and `e` absent; the same command inside `bash -c '...'` refused the same way.
  - C9 [B4, B5] (fixture: repo, home, make_record): (R5) with alpha's record valid, expect `bash_call("echo x > b.py", agent_id="w1")` to leave an edit fact for alpha by w1 at `b.py`; `bash_call("echo y > c.py && git add c.py && git commit -qm c", agent_id="w1")` an edit fact by w1 at `c.py`; and `bash_call("mkdir -p __pycache__ && echo z > __pycache__/d.pyc && mkdir -p .pytest_cache && echo z > .pytest_cache/v", agent_id="rev")` no edit fact by rev.
  - C10 [B4] (fixture: repo, home, make_record): with alpha's record valid, after one `bash_call("ls")`, write `a.py` directly from the test, then `bash_call("ls", agent_id="rev")`: expect an edit fact for alpha by `unattributed` at `a.py` and no edit fact by rev.
  - C11 [B11, B12] (fixture: repo, home, make_record, add_facts): on alpha's valid record, expect `edit_call` adding `- 2026-01-01 10:00+08:00 verdict: x` refused naming `decision log line <n>`, the file unchanged; `edit_call` setting `status: done` refused naming `only` and a path ending in `/pd-floor`; with three counting fail results for `rev` in the facts, `edit_call` adding `- rev: fail` refused naming `cap`; and `edit_call` adding `- rev: pass` by agent rev on an uncapped record allowed, leaving a counting write fact {writer rev, what result, check rev, verdict pass}.
  - C12 [B4, B12] (fixture: repo, home, make_record, add_facts): (R4) on alpha's record set done with a done-check status fact, expect `bash_call` of a `python3 -c` that rewrites `status: done` to `status: open` to leave a status fact {task alpha, to open}; a `bash_call` appending `- 2026-01-01 10:00+08:00 verdict: x` to the decision log to give post exit 2 naming `decision log line <n>`; a `bash_call` appending `- rev: pass` to leave a write fact with counts false; and, with beta's worktree from `repo.worktree`, a `bash_call` in alpha's tree that rewrites beta's done record to open by absolute path leaves no status fact for beta until the next `bash_call("ls")` in beta's tree, which leaves one.
  - C13 [B10] (fixture: repo, home, make_record): (R12, cycle 2) with alpha's record valid and the store's directory made unwritable, expect SessionStart to exit 0 and add a line to `<TMPDIR>/pd-floor-gaps.jsonl`, and `write_call` of `a.py` refused naming `facts store`, not token use.
  - C14 [B6] (fixture: repo, home, make_record, add_facts, fake_gh): (R8) expect `bash_call("gh pr merge 42")` refused naming `name the branch` and `bash_call("gh -R o/r pr merge b")` refused naming `another repository`, `gh-ran` absent after both; `bash_call("gh pr merge workitem/2026-01-01-alpha")` refused naming `done` while alpha is open; with alpha's record listing review, qa and security checks, set done with a done-check status fact and no edit since, allowed, with `gh-ran` holding `pr merge workitem/2026-01-01-alpha`.
  - C15 [B3] (fixture: repo, home, make_record): with alpha's record lacking a why, expect `bash_call("git status")` allowed and `bash_call("touch f")` refused naming `why`, `f` absent.
  - C16 [B10] (fixture: repo, home, make_record, transcript): (must-not: no stop for token use) with alpha's record valid and the store healthy, register `s1`, whose transcript holds usage lines on alpha totalling 60,000,000 tokens and an agent file made unreadable, and `s2`, whose transcript path doesn't exist. Expect `write_call` of `a.py` allowed and the file written, and `bash_call("echo ok")` to give `ran` true and `stdout` `ok\n`.
  - C17 [B3] (fixture: repo, home, make_record): with alpha's valid record committed on alpha's branch and `repo.worktree("worktree-wf-1")` made from it, expect `write_call` of `<worktree>/b.py` refused naming `no task`. Then expect `bash_call("git branch -m pd/2026-01-01-alpha/task-1", <worktree>)` allowed (implement-tasks.js:49), and after it `write_call` of `<worktree>/b.py` allowed, with an edit fact for alpha at `b.py`.

#### Task 8: the CLI, `pd-floor` [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/pd-floor (CommandLine)
- files: plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_cli.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/record.py, plugins/pd/floor/facts.py, plugins/pd/floor/tokens.py, plugins/pd/floor/checks.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_cli.py --junitxml=agent_sandbox/junit/task-8.xml`
- junit: agent_sandbox/junit/task-8.xml
- test cases:
  - C1 [B4] (fixture: repo, home, make_record, frontmatter): with alpha's default record (`command: \`true\``), expect `floor_cli("done")` to exit 0, the record's status `done` and a status fact by done-check; with `command: \`exit 4\``, exit 1, stderr naming `unit: exit 4`, status `open`; `floor_cli("done", "2026-01-01-alpha", cwd=<a subdirectory of the repository>)` exits 0 on the default record, as `floor_cli("done")` does.
  - C2 [B5, B11, B12] (fixture: repo, home, make_record, add_facts): expect `floor_cli("result", "2026-01-01-alpha", "rev", "pass", claudecode=True)` to exit 1 with the record unchanged; without CLAUDECODE, exit 0, `- rev: pass` appended to `## Results` and a counting write fact with writer `owner`; with three counting fail results for `rev`, exit 1 naming `cap`, the record unchanged; `floor_cli("log", "2026-01-01-alpha", "assessment", "re-scoped")` appends an entry with the current time and offset and a counting write fact {writer owner, what entry, entry_kind assessment}, after which the next `result` for `rev` exits 0; `floor_cli("log", "2026-01-01-alpha", "verdict", "x")` exits 1 naming `decision log line`.
  - C3 [B10] (fixture: repo, home, make_record, transcript): with a session registered through `tokens.register` whose transcript holds Task 5 C1's lines on fresh, and fresh's record written, expect `floor_cli("tokens", "2026-01-02-fresh")` to exit 0, print `- total: 21 tokens (input + output + cache creation); cache reads: 8; from 2026-01-02T10:00:00Z to 2026-01-02T10:05:00Z` and `- complete`, and leave the record's `## Token use` equal to those two lines. With the store's directory made unreadable, expect exit 1, `- total: unknown` and `- gap: <now> to now: facts store unreadable` both printed and written to the record, and a gap for fresh in `<TMPDIR>/pd-floor-gaps.jsonl`. With fresh's record made unreadable instead, expect exit 1 naming `record`, with the section printed.
  - C4 [B8] (fixture: none): expect `floor_cli("settings", "<floor dir>")` to print a JSON object whose `hooks` has exactly SessionStart (matcher `startup|resume|clear|compact`), PreToolUse and PostToolUse (matcher `Write|Edit|NotebookEdit|Bash`), each running `<floor dir>/floor-guard.sh`, and no other event.

### Wave 6

#### Task 9: end-to-end scenarios through the hook
- contract: shape.md ## Design, Test strategy (only-on-this-path assertions)
- files: plugins/pd/floor/tests/test_floor_scenarios.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_scenarios.py --junitxml=agent_sandbox/junit/task-9.xml`
- junit: agent_sandbox/junit/task-9.xml
- test cases:
  - C1 [B4, B5, B6] (fixture: repo, home, make_record, fake_gh): (R5, R6) on alpha's record listing `unit (test)` with `command: \`test -f t.py\``, `review (review)`, `qa (qa)` and `security (security)`: w1 writes `t.py` and `a.py` with `bash_call`; rev runs `bash_call("mkdir -p .pytest_cache && echo x > .pytest_cache/v && cat t.py", agent_id="rev")`, as a test run writing its ignored cache, and writes the three passes with `edit_call`. Expect `bash_call` of `<floor dir>/pd-floor done` by main to give `exit` 0, the store to hold no edit fact by rev and no edit fact after the done status fact, and `bash_call("gh pr merge workitem/2026-01-01-alpha")` allowed, with `gh-ran` written.
  - C2 [B5] (fixture: repo, home, make_record): (R5) on alpha's record with `review (review)` only: w1 runs `bash_call("echo y > c.py && git add c.py && git commit -qm c", agent_id="w1")`, then writes `- review: pass` with `edit_call` as w1. Expect `bash_call` of `pd-floor done` to give `exit` 1 and `stderr` naming `review: independence`; after rev writes `- review: pass`, `exit` 0.
  - C3 [B4, B6] (fixture: repo, home, make_record, fake_gh): on C1's record after a successful done, w1 edits `a.py` with `bash_call`. Expect the merge `bash_call` refused naming `edit since done`, then `pd-floor done` to give `exit` 1 naming `review: no result since the last edit`. After rev writes the review, qa and security passes again, expect `pd-floor done` to give `exit` 0 and the merge allowed.
  - C4 [B11] (fixture: repo, home, make_record): on alpha's record whose `unit` command appends a line to `runs` and exits 1, expect three `pd-floor done` runs through `bash_call` to give `exit` 1 naming `unit: exit 1`, and the fourth `exit` 1 naming `cap` with `runs` still three lines. After `floor_cli("log", "2026-01-01-alpha", "assessment", "split the task")` by the owner, the next run makes `runs` four lines.
  - C5 [B11] (fixture: repo, home, make_record): (Edge cases: an executor's run isn't a round) on C4's record, w1 runs the `unit` command itself through `bash_call` five times, each giving `exit` 1. Expect the next `pd-floor done` through `bash_call` to run it (`runs` grows by one) and give `exit` 1 naming `unit: exit 1`, not `cap`.
  - C6 [B10] (fixture: repo, home, make_record, transcript): (R11, N2) with `pd.local.md` made unreadable, SessionStart for `s1`. Then restore the config, create `fresh`'s branch, and give `s1`'s transcript only usage lines on fresh, `(3, 2, 1, 9)` at 10:00 and `(4, 0, 0, 0)` at 10:01, as a session that used no tool and ended. Expect `floor_cli("tokens", "2026-01-02-fresh")` to print total 10, cache reads 9, from 10:00 to 10:01, and `complete`.
  - C7 [B10] (fixture: repo, home, make_record, transcript): (N3, R10) SessionStart for `s1`, then: `s1`'s main transcript gets `(1, 0, 0, 0)` at 10:00 on fresh; `bash_call("git switch workitem/2026-01-03-other")`; the main transcript gets `(100, 0, 0, 0)` at 10:02 on other, while `.agent("a1")` holds `(10, 0, 0, 0)` at 10:01 on fresh. Expect `floor_cli("tokens", ...)` to give fresh 11 and other 100, both complete. fresh, other and unattributed add up to 111, the deduplicated sum of every usage line.
  - C8 [B10] (fixture: repo, home, make_record, transcript): (R12, N5) with the store's directory unwritable, SessionStart for `s1` adds a fallback gap; then the store is restored. `s1`'s transcript holds `(1, 0, 0, 0)` at 10:00 on fresh, `(2, 0, 0, 0)` at 10:01 on other and `(4, 0, 0, 0)` at 10:02 on fresh. Expect `floor_cli("tokens", "2026-01-02-fresh")` to print total 5 and `complete`, and `floor_cli("tokens", "2026-01-03-other")` total 2 and `complete`.
  - C9 [B10] (fixture: repo, home, make_record, transcript): (R13) SessionStart for `s1` with alpha's branch present, and `s1`'s transcript holding `(5, 0, 0, 0)` at 10:00 on alpha's branch. Expect `floor_cli("tokens", "2026-01-01-alpha")` to print total 5, a line `- gap: unknown to <the installed fact's ts>: before installation`, and no `- complete`.
  - C10 [B4, B12] (fixture: repo, home, make_record, fake_gh): (R4) on C1's record after a successful done, a `bash_call` of a `python3 -c` that rewrites `status: done` to `status: open`. Expect the merge `bash_call` refused naming `done`. A `bash_call` appending `- review: pass` leaves `pd-floor done` refused naming `review: no result since the last edit` until rev writes the pass with `edit_call`.
  - C11 [B4, B6] (fixture: repo, home, make_record, fake_gh): through `bash_call`, expect each refusal, with `exit` 1 for `pd-floor done` and a refused hook for the merge: `pd-floor done` on a record with no check line names `checks: none listed`; on one with a malformed Checks line beside a valid one, `checks line <n>`; on one whose latest independent `review` result, written by rev with `edit_call` after the last edit, is `- review: fail`, `review: fail`; and `gh pr merge workitem/2026-01-01-alpha` on a done record that lists review and qa but no security check is refused naming `security`, with `gh-ran` absent.
  - C12 [B10] (fixture: repo, home, make_record, transcript): SessionStart for `s1`, whose transcript holds `(1, 0, 0, 0)` at 10:00 on fresh and then `.partial(...)` of `(2, 0, 0, 0)` at 10:01. Expect `bash_call` of `<floor dir>/pd-floor tokens 2026-01-02-fresh` to print total 1 and `- gap: 2026-01-02T10:00:00Z to now: unfinished line`. After the line is completed, the same call prints total 3 and `- complete`.

### Wave 7

#### Task 10: pd registers the floor [parallel-safe]
- contract: shape.md ## Design, plugins/pd/floor/floor-guard.sh and plugins/pd/floor/guard.py (Registration); D1
- files: plugins/pd/hooks/floor-guard.sh, plugins/pd/hooks/hooks.json, README_FOR_DEV.md, CHANGELOG.md, plugins/pd/floor/tests/test_floor_installed_pd.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_guard.py, plugins/pd/floor/tests/test_floor_scenarios.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_installed_pd.py --junitxml=agent_sandbox/junit/task-10.xml`
- junit: agent_sandbox/junit/task-10.xml
- test cases:
  - C1 [B8, B9] (fixture: none): expect `hooks.json` to run `${CLAUDE_PLUGIN_ROOT}/hooks/floor-guard.sh` on exactly SessionStart (matcher `startup|resume|clear|compact`), PreToolUse and PostToolUse (matcher `Write|Edit|NotebookEdit|Bash`), the events and matchers `floor_cli("settings", "<floor dir>")` prints. Expect no Stop or SubagentStop entry to run it, both `plugins/pd/hooks/floor-guard.sh` and `plugins/pd/floor/floor-guard.sh` to be executable, and `README_FOR_DEV.md`'s hooks table to hold a `floor-guard` row.
  - C2 [B1, B2, B3, B4, B5, B6, B10, B11, B12, B9] (fixture: none): (R18) run `<python> -m pytest plugins/pd/floor/tests/test_floor_guard.py plugins/pd/floor/tests/test_floor_scenarios.py -q -p no:cacheprovider --junitxml=<tmp>/r.xml` with `FLOOR_REGISTRATION=pd`, `<python>` being the interpreter that runs this suite. Expect exit 0, the report's errors and skipped both 0, and its test count equal to the number of items `pytest --collect-only -q` lists for the same files. Every hook-driven case of B1-B6 and B10-B12 then holds beside pd's own hooks.
  - C3 [B9, B12] (fixture: repo, home, make_record): through pd, given branch `workitem/2026-01-01-old` holding a `README.md` and a `log.md` but no `task.md`, expect `write_call` of `a.py` refused naming `record`. After `write_call` of its record with `make_record()`, `a.py` is allowed. With that record's check `command: \`true\`` and a `log.md` holding `## not an entry`, `bash_call` of `<floor dir>/pd-floor done` gives `exit` 0, since `log.md` isn't its decision log.
  - C4 [B9] (fixture: none): (today's checks and tests unchanged) expect each of `./validate.sh`, `bash plugins/pd/hooks/tests/test-hooks.sh`, `bash <each of plugins/pd/hooks/tests/test-pd-*.sh>`, `bash plugins/pd/scripts/test-phase-gate.sh` and `<python> -m pytest -q -p no:cacheprovider plugins/pd/hooks plugins/pd/scripts`, run from the repository root, to exit 0. Expect `git diff --quiet $(git merge-base HEAD main) -- plugins/pd scripts validate.sh ':(exclude)plugins/pd/floor' ':(exclude)plugins/pd/hooks/hooks.json' ':(exclude)plugins/pd/hooks/floor-guard.sh'` to exit 0: nothing of pd's or the repository's checks and tests changed except the floor's own directory, the registration and its wrapper (shape.md, cross-file invariants). This doesn't run `scripts/test-all.sh`, whose `pytest plugins/pd` would collect this file again.
  - C5 [B9] (fixture: repo, home): with `FLOOR_REGISTRATION=pd`, expect `hook`'s commands for PreToolUse with `tool_name` Write to equal, in order, every command `plugins/pd/hooks/hooks.json` registers under PreToolUse whose matcher matches `Write`, `${CLAUDE_PLUGIN_ROOT}` expanded to the absolute `plugins/pd`, `floor-guard.sh` among them.

#### Task 11: the standalone copy [parallel-safe]
- contract: shape.md ## Design, Test strategy (B8)
- files: plugins/pd/floor/tests/test_floor_standalone.py
- uses: plugins/pd/floor/tests/conftest.py, plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py, plugins/pd/floor/pd-floor, plugins/pd/floor/tests/test_floor_scenarios.py
- command: `uv run --project plugins/pd pytest plugins/pd/floor/tests/test_floor_standalone.py --junitxml=agent_sandbox/junit/task-11.xml`
- junit: agent_sandbox/junit/task-11.xml
- test cases:
  - C1 [B8] (fixture: none): copy `plugins/pd/floor/` alone into a temporary directory. Run `<python> -m pytest <copy>/tests -q -p no:cacheprovider --ignore=<copy>/tests/test_floor_installed_pd.py --ignore=<copy>/tests/test_floor_standalone.py --junitxml=<tmp>/r.xml` with: cwd the temporary directory; `FLOOR_REGISTRATION=settings:<copy>`, so every hook case runs through the block `pd-floor settings` prints; `CLAUDE_PLUGIN_ROOT` and `PYTHONPATH` removed from its environment. Expect exit 0, the report's errors and skipped both 0, and its test count equal to the number of items `pytest --collect-only -q` lists for the same files in place. An import from outside the copy fails collection.