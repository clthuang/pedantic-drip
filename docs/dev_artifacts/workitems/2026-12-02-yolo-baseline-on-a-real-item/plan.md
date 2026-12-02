---
from_shape: 07c24e1ee9c9de67a7880e7007de07b01cec96e4
---
# Plan: pd-proof empty JUnit on the first post-merge run

<!-- from_shape is `git hash-object shape.md` when this plan was derived. Format: plugins/pd/references/doc-format.md. -->

## Plan

Shared terms for both tasks:
- **The item fixture:** a `pd_repo` (`plugins/pd/scripts/conftest.py:72`) whose work item gets a `plan.md` with one `#### Task 1` block per case. Its `- command:` holds the case's command in backticks, and its `- junit:` is `out/r.xml` (R). The repo commits `a.py` (`test_one`, `test_two`, both passing) and `b.py` (`test_three`, passing). `PY` is `sys.executable` as a quoted absolute path, so `PY -m pytest` stands in for `uv run --project plugins/pd pytest`.
- **The step:** `pd-proof run <mode> <id> 1 <commit> <copy> [--first <first copy>]`, run as a subprocess with `cwd` at the repo root, through `/bin/bash -c` unless a case says otherwise. "The result" is its stdout parsed as JSON. "Exit" is the result's `exit` key; "rc" is the step's own return code.
- **Copies** live in `<repo>/agent_sandbox/junit/`.

### Wave 1

#### Task 1: `pd-proof run`, the proving step [parallel-safe]
- contract: shape.md ## Design, plugins/pd/scripts/pd-proof (ProvingStepCLI, TaskBlock, ProofCheckout, ProvingCommand, Judgement)
- files: plugins/pd/scripts/pd-proof, plugins/pd/scripts/test_pd_proof_run.py, docs/technical/api-reference.md
- uses: plugins/pd/scripts/pd_common.py, plugins/pd/scripts/conftest.py
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_pd_proof_run.py --junitxml=agent_sandbox/junit/task-1.xml`
- junit: agent_sandbox/junit/task-1.xml
- test cases:
  - C1 [B1] (fixture: the item fixture): given the command `F="a.py b.py"; PY -m pytest $F --junitxml=out/r.xml` and `run head` at HEAD, started once as `/bin/zsh -c '<step>'` with `SHELL=/bin/zsh` and once as `/bin/bash -c '<step>'`, expect each result to have `"ok": true`, `"tests": 3` and `"exit": 0`, and rc 0.
  - C2 [B2] (fixture: the item fixture): given the command `PY -m pytest missing.py --junitxml=out/r.xml` and `run head` at HEAD, expect `"ok": false`, a `reason` containing `no tests in the report`, `"exit": 4`, and rc 1.
  - C3 [B3] (fixture: the item fixture): given the command `true` and `run head` at HEAD, with `out/r.xml` and the copy both already holding a passing 3-test report, expect `"ok": false`, a `reason` containing `unreadable report`, `"exit": 0`, rc 1, and neither old report left in place.
  - C4 [B4] (fixture: the item fixture): given a first commit whose `a.py` tests both fail and the command `PY -m pytest a.py --junitxml=out/r.xml`, `run first` at that commit, expect `"ok": true`, `"tests": 2`, `"failures": 2` and `"exit": 1`.
  - C19 [B4, B6] (fixture: the item fixture): given a first copy from `run first` at a commit where a.py's `test_one` and `test_two` both fail, then a later commit where a.py holds only a passing `test_one`, `run head` at that commit with `--first <first copy>` and the command `PY -m pytest a.py --junitxml=out/r.xml`, expect `"ok": false`, `"missing"` equal to `["a::test_two"]`, a `reason` containing `missing`, and rc 1; the same run without `--first` gives `"ok": true`.
  - C20 [B4] (fixture: the item fixture): given a commit where a.py's `test_one` fails and `test_two` passes, `run head` with the command `PY -m pytest a.py --junitxml=out/r.xml`, expect `"ok": false`, `"failures": 1`, a `reason` containing `failed`, `"exit": 1`, and rc 1 (the same report in `run first` gives `"ok": true`).
  - C5 [B5] (fixture: the item fixture): given the command `PY -m pytest a.py b.py -k "one or two" --junitxml=out/r.xml` and `run head` at HEAD, expect `"tests": 2`, the count `/bin/bash -c` gives running the same command directly in the repo.
  - C6 [B6] (fixture: the item fixture): given an older commit holding `a.py` and `b.py` and a HEAD that deletes `b.py`, with the command `PY -m pytest a.py b.py --junitxml=out/r.xml`, `run head` at the older commit's short hash, expect `"tests": 3` (run at HEAD it would fail on the missing b.py), `commit` equal to the older commit's full hash, and this checkout's `git rev-parse HEAD`, `git status --porcelain --untracked-files=no` and `git worktree list --porcelain` unchanged after the run.
  - C7 [B7] (fixture: the item fixture): given the command `echo "unclosed` and `run head` at HEAD, with `out/r.xml` already holding a passing report, expect `"ok": false`, a `reason` containing `unreadable report`, `"exit": 2`, and rc 1.
  - C8 [B9] (fixture: the item fixture): given the C1 command in `plan.md`, expect the result's `command` to equal that backticked value without its backticks, byte for byte. Given an express item (README `mode: express`) whose `shape.md` `## Requirements` holds the task block with `PY -m pytest a.py --junitxml=out/r.xml`, and whose `plan.md` holds a different command (`PY -m pytest b.py --junitxml=out/r.xml`), expect `command` to equal the shape.md value and `"tests": 2` (a.py's, not b.py's).
  - C9 [B10] (fixture: the item fixture): given the command `touch ran.marker; PY -m pytest a.py --junitxml=out/r.xml`, with `out/r.xml` and the copy already holding a report, and the commit arguments `""`, `nosuchref`, `main` (a name, refused even though it resolves) and `deadbeef` (hex that names no commit), expect rc 2 for each, stderr naming the argument, no stdout, no `ran.marker` in the repo (no command ran), and both reports' bytes unchanged (nothing removed or written).
  - C17 [B6] (fixture: the item fixture): given a branch named after the older commit's 7-digit short hash but pointing at HEAD, `run head` at that short hash, expect `commit` to be the older commit's full hash and `"tests": 3` (the older commit's tests, not HEAD's).
  - C10 [B6] (fixture: the item fixture): each of these is refused with rc 2, and the named file's bytes and `git status --porcelain --untracked-files=no` are unchanged afterwards: (a) `--first task-1.xml` where the copy is also `task-1.xml`; (b) `--first base.xml` where the junit is `agent_sandbox/junit/base.xml`, so the first copy is R; (c) a junit path git tracks (`out/r.xml` committed); (d) a copy name `t.xml` where `agent_sandbox/junit/t.xml` is committed; (e) `GIT_GLOB_PATHSPECS=1` in the step's environment with an untracked R (a failed lookup refuses). Given a junit `out/r?.xml` (a literal name) while `out/r1.xml` is tracked, expect the run not refused (rc 0 or 1, never 2).
  - C11 [B3] (fixture: the item fixture): given a copy named `r.xml` and the junit `agent_sandbox/junit/r.xml`, so the copy is R itself, and the command `PY -m pytest a.py --junitxml=agent_sandbox/junit/r.xml` at HEAD, expect `"ok": true`, `"tests": 2` and rc 0 (no same-file crash).
  - C12 [B2] (fixture: the item fixture): given the command `PY -m pytest a.py -k nothing_matches --junitxml=out/r.xml` at HEAD, expect `"ok": false`, a `reason` containing `no tests in the report`, `"exit": 5`, and rc 1.
  - C18 [B9] (fixture: none): given `plugins/pd/scripts/pd-proof`'s docstring and `docs/technical/api-reference.md`'s pd-proof section, expect both to list the same two `pd-proof run first|head <workitem id> <task n> <commit> <copy>` forms, the head form with `[--first <first copy>]`.
  - C13 [B10] (fixture: the item fixture): given the copy names `../task.xml`, `sub/task.xml` and `task.txt`, a task number absent from plan.md, a command value without backticks, and a junit value that is absolute, expect rc 2 for each and no copy file created. Given the copy name `task..xml` (a bare name the pattern allows), expect the run not refused (rc 0 or 1).

#### Task 2: the merger proves only through the step [parallel-safe]
- contract: shape.md ## Design, plugins/pd/agents/merger.md (MergerInstructions, MergerResult) and plugins/pd/workflows/implement-tasks.js (MergePrompt)
- files: plugins/pd/agents/merger.md, plugins/pd/workflows/implement-tasks.js, plugins/pd/workflows/tests/test-workflows.mjs, plugins/pd/scripts/test_merger_proving_step.py, CHANGELOG.md
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_merger_proving_step.py plugins/pd/workflows/tests/test_workflows_node.py --junitxml=agent_sandbox/junit/task-2.xml`
- junit: agent_sandbox/junit/task-2.xml
- test cases:
  - C14 [B8] (fixture: none): given `plugins/pd/agents/merger.md`, expect no line to match `\b(pytest|uv run|npm|jest)\b`, the example line at the top included; and every line holding the words `proving command` also to hold `pd-proof run` or `information only`, so no line tells the merger to run a proving command itself (today's merger.md:22 "Run each proving command yourself" fails this).
  - C15 [B8] (fixture: none): given `plugins/pd/agents/merger.md`, expect the first-commit step, the HEAD step, the after-merge step, the green-only paragraph and the re-run rule each to contain `pd-proof run`, each `pd-proof run` to be followed by `first` or `head` and four arguments, and the Result section to say `reason` names each run's `exit`. Also expect a line saying the prompt's proving command is information only and never typed.
  - C16 [B8] (fixture: none): given the implement-tasks MERGE prompt for a green-only task (test-workflows.mjs's stub run), expect it to contain `pd-proof run head` and `without --first`, and not `run pd-proof head`.
