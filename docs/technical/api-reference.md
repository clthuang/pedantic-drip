---
last-updated: 2026-10-18T06:00:00Z
source-workitem: thin-pd (docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md)
---

# API Reference

The command-line interfaces of pd's scripts, in `plugins/pd/scripts/`. Each usage below is the script's own docstring, minus its `--self-test` line: every script except `phase-gate.sh` (tested by `test-phase-gate.sh`) takes `--self-test`. Skills call them as `${CLAUDE_PLUGIN_ROOT}/scripts/<name>`.

## pd-new — create an item

```
pd-new <workitem|plan|brainstorm|rca> "<title>" [--from <path under the artifacts root | backlog#<id>>]
       [--mode standard|small|express]                       (--mode: work items only)
pd-new workitem --plan <plan id or path> <slug> "<title>"     (fills that roadmap's `planned: <slug>`)
pd-new backlog "<title>" [--from workitems/<id>]
```

Ids are local `YYYY-MM-DD-slug`. Inside a goal run the conductor sets `PD_GOAL_RUN=1`, so a `tracker: github` item records `issue: pending` instead of publishing an issue.

## pd-status — the repository's state

```
pd-status              # print the state
```

Read-only, caches nothing. Prints the items by status and phase (an active plan reads `done` once its roadmap is), each roadmap's progress and next ready item, open blockers, cap stops answered, open assumptions, on-behalf decisions and done work items owing a retro, and a `Leftover worktrees` section (task worktrees and branches left after a run, stray branches). Besides committed files it reads live git state (worktrees and branches). Takes no other argument.

## phase-gate.sh — a phase's exit check

```
phase-gate.sh <phase> <workitem-dir> [--express]
  phase ∈ specify|design|create-plan|implement|verify|finish|express
```

Checks artifacts, sections, the design's diagram and test strategy, duplicate contract blocks, and the `log.md` entries the phase owes. `express` is the mini-spec check (one task block in `shape.md` `## Requirements`), which replaces specify, design and create-plan for a `mode: express` work item. Exit 0 passes and prints `GATE PASS [<phase>] <workitem-dir>`; 1 prints each failure on its own line (`GATE FAIL [<phase>]: …`); 2 is a usage error.

## pd-lint — the artifact checks

```
pd-lint [<path>…]            every item under the artifacts root, or only the items the paths touch
pd-lint --staged             the commit hook's mode: the items `git diff --cached` touches
pd-lint --isolation <range>  test isolation over a diff (source/test/fixture paths)
pd-lint --risk <range>       risk signals over a diff (references/risk-patterns.md); warns only
pd-lint --archive            move ticked backlog lines into backlog-archive.md
pd-lint --sweep              list agent_sandbox/ dirs to clean; never deletes
```

Errors print `pd-lint: ERROR <path>:<line>: <message>` and exit 1; warnings never change the exit.

- **Not adopted:** in an old-layout project (`docs/features/` without `sop: 1`), every mode except `--self-test` prints `pd-lint: not adopted: run /pd:adopt` and exits 0.
- **`--staged` and unstaged changes:** a staged item with unstaged or untracked changes is an error, so the lint checks exactly what will be committed.

## pd-worktrees — clean up a work item's worktrees

```
pd-worktrees <id> [--remove [--task <n>]...]   # list, or remove, <id>'s task worktrees and the stray branches
pd-worktrees --strays [--remove]               # only the stray branches; needs no work item
```

Lists by default and changes nothing. `--remove` runs `git worktree remove` (never forced) on each `clean` and `gone` task worktree, and deletes each stray branch that loses no commit; it never unlocks a worktree or deletes a task branch. Exits 0 when everything asked was removed, 1 when a worktree was kept or a run is in flight, 2 on a usage error, an unknown id or a git failure. Callers: `implementing` steps 5 and 6, `finishing-branch` step 9, `abandon-workitem` step 3.

## pd-proof — run a task's proving command and judge its JUnit XML

```
pd-proof run first <workitem id> <task n> <commit> <copy>
pd-proof run head <workitem id> <task n> <commit> <copy> [--first <first copy>]
```

`run` is the proving step: it reads task n's command and report path from the work item's plan (the express mini-spec in `shape.md`), runs the command with `/bin/bash -c` at `<commit>` (`HEAD` or a hex prefix; another commit runs in a temporary worktree), copies the report to `agent_sandbox/junit/<copy>` and judges the copy. The result gains `exit` (the command's return code, shown, never judged), `commit` (the full hash) and `command`. A refusal exits 2 with `pd-proof run: <argument>: <cause>` on stderr.

Prints one JSON result; exits 0 when ok, 1 when not, 2 on a usage error. Reads only the XML, never the console output. The `merger` agent is its caller.

## pd-review-filter — scope a re-review to the diff

```
pd-review-filter (--diff <file> | --range <A..B>) [<review.json>]    # the review from the file, or stdin
```

Prints the review JSON with `new_in_diff` cut to the findings whose file:line lies inside a hunk of the diff's new side, and names each dropped finding on stderr. Schema: `references/workflow-results.md`.

## pd-yolo — YOLO on or off for a session

```
pd-yolo on|off|status --session <sid>
```

State is the file `~/.claude/pd/gate/<sid>.yolo`; it exists while YOLO is on. A session id not matching `[\w.-]+` exits 2 and writes nothing.

## pd-method-brief

```
pd-method-brief [--review FULL_COMMIT]
```

Run in a checkout with Floor enabled and an open assignment. The JSON includes the branch, full commit and a record location with SHA-256. Direct records use a repository-relative path. Managed records use `pd-floor tree show --record`. Hash the complete output including the final newline. Review requires a clean current commit and listed checks. It adds the schema location, observed executors and, for managed work, versions and integration digests. Resolve the brief again before using the verdict. A refusal exits 1. The helper runs no task checks and grants no permission to mark work complete.

## pd-review-prompt — the review call's prompt body

```
pd-review-prompt [--references] <skill> [<skill>] <work item dir>
pd-review-prompt --snapshot FULL_BASE verifying <work item dir>
```

Prints `Stage: <stage>`, each skill's `## Review checklist`, the stage's section of `references/stage-bars.md`, then the review call's JSON schema. For dispatch, `--references` keeps the stage line and replaces the bodies with ordered file paths, section headings and SHA-256 digests. Verify the digest of each complete file before reading the section. Exits 1 with `pd-review-prompt: <reason>` when a piece is missing.

After the Verify run marker is committed, the conductor redirects `--snapshot` output to a fresh private file under the ignored `agent_sandbox/` directory. It includes the checkout, exact base and reviewed commit, checked references, open assumption IDs and full local diff. Send the reviewer its path only. The file lets a reviewer with Read, Grep and Glob inspect the result. Reject a failed command, a changed source or a stale commit. Keep the snapshot local.

## pd-pr-checks — wait for a pull request's checks

```
pd-pr-checks <pr> [--for <seconds>]   # polls gh every 30 s, 540 s by default
```

Prints the last poll's JSON list. Exits 0 when all pass or skip, 1 when some fail or cancel, 3 with no checks, 8 still pending when `--for` ran out, 2 when gh failed otherwise.

## pd-init — set a project up

```
pd-init [--force]          write .claude/pd.local.md, the artifacts root and three .gitignore lines,
                           then print the proposed .claude/settings.json diff without applying it
pd-init --apply-settings   write that proposed settings.json, once the user approved the diff
pd-init --decline          record this repository in ~/.claude/pd/init-declined ("never ask again")
```

Refuses an old-layout project (`docs/features/` without `sop: 1`): that one runs `pd-adopt`.

## pd-adopt — migrate an old-layout project, once

```
pd-adopt [--registry <path>] [--workspace <uuid>]          dry run: print the plan and the diff; change nothing
pd-adopt --apply [--registry <path>] [--workspace <uuid>]  on a new pd-adopt branch, one commit per step
```

Run it from the project root. The registry is opened once, read-only (`immutable=1`), to copy it into `agent_sandbox/<date>/pd-adopt/`; every later read uses the copy.

- **The registry:** `~/.claude/pd/entities/entities.db`, or `$ENTITY_DB_PATH`, unless `--registry` names one.
- **`--workspace`:** the registry workspace to read; by default, the one whose project root is this project.
- **A non-empty `-wal` file:** pd-adopt refuses to run, since `immutable=1` would skip it; checkpoint the registry first.
- **No registry:** pd-adopt takes the state from `.meta.json` alone.

## pd-html.py — markdown to HTML

```
uv run pd-html.py <file.md | dir> [--open]
uv run pd-html.py --all [--open]
```

Output goes to `<repo>/docs/_html/`, mirroring the source paths. Never commit it. `--all` renders `docs/user-guide/`, `docs/dev-guide/`, `docs/technical/` and every active item under the artifacts root (all of a work item's `.md` files; a plan, brainstorm or rca's one file).

## Shared formats

- **Log entries:** `plugins/pd/references/log-entries.md`.
- **Workflow results and the review schema:** `plugins/pd/references/workflow-results.md`.
- **The review call:** `plugins/pd/references/review-call.md`.
- **`.claude/pd.local.md` fields:** the proposed values `pd-init` writes come from its `render_config`; the read-time fallbacks for an unset field are `pd_common.CONFIG_DEFAULTS`.
