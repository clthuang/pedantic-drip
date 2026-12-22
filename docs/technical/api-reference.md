---
last-updated: '2026-12-15T13:13:13Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# API Reference

Run the commands in `plugins/pd/scripts/` from the target project, using the installed plugin's absolute path. Python commands need Python 3.14 or newer. Claude Code hooks use `python3` on the client's `PATH`. The [Codex skill](../../plugins/pd/codex/skills/secretary/SKILL.md) prefixes Secretary calls with a verified interpreter.

Of 16 `pd-*` entries under `scripts/`, 11 support `--self-test`. The exceptions are `pd-route`, `pd-continuation`, `pd-method-brief`, `pd-method-probes` and `pd-worktrees`. [The test battery](../../scripts/test-all.sh) includes their pytest suites and the separate `test-phase-gate.sh` suite.

## pd-route

```text
pd-route --installation SKILL.md
pd-route
```

[Installation mode](../../plugins/pd/scripts/pd-route) resolves the given skill path and checks the plugin marker, routing policy and matching skill. Success returns JSON with `version: 1` and the absolute `plugin` directory. With no arguments the script reads one version 1 JSON request on stdin. For example, a preview in a fresh Codex session can use the following shape with a fresh session ID.

```json
{"version":1,"intent":"resume","stopAfter":"inherit","preview":true,"host":{"client":"codex","session":"example-session"}}
```

The [selector](../../plugins/pd/scripts/secretary_route.py) supports `new`, `resume`, `inspect` and `unclear` intents. Only resume accepts `stopAfter: inherit`. `preference` selects `auto`, `native`, `dynamic` or `full`. Use `continuation` for a saved ID or `target` for a named project item. New work needs evidence of the goal and success criteria. Supply only independently verified host capabilities.

Selection is read-only. Inspect `outcome` even on exit 0. `answer`, `clarify`, `blocked` and `handoff` end local execution. A preview can say `ready` without granting authority. Invalid input or installation can return an error object and exit 2. Follow the [routing policy](../../plugins/pd/references/secretary-routing.md) before entering a receiver.

## pd-continuation

```text
pd-continuation begin
pd-continuation check
pd-continuation checkpoint
pd-continuation pause
pd-continuation close
```

Only the coordinator uses this [local writer](../../plugins/pd/scripts/secretary_state.py). Send one JSON object with `version: 1` on stdin. It never executes the requested operation.

| Action | Inputs and result |
| --- | --- |
| `begin` | Send the original non-preview `request` and selection `token` for an authorized action. The writer selects again and returns a claim containing `id`, `revision`, `operation`, `session` and a private `ownerKey`. |
| `check` | Send the exact `claim` immediately before the operation. Require `valid: true` and current permission. |
| `checkpoint` | Send `claim`, `result`, a short evidence reference as `receipt` and the `next` obligation. Check the new claim before proceeding. |
| `pause` | Supply the same fields, optionally naming the next `owner`. A settled pause ends the turn. `blocked` or `interrupted` leaves the operation active until the original workers and effects are reconciled. |
| `close` | Supply `claim`, `receipt` and a result of `passed` or `completed` only at the confirmed stopping point. The closed ID cannot resume. |

Keep the complete claim with the coordinator. Each checkpoint replaces the key. The saved continuation and read-only route expose only the four recovery fields of the claim. If the coordinator loses its claim, follow [reconciliation step 5](../../plugins/pd/references/secretary-routing.md#record-the-work) before handing off. A successor can use those four fields only for a `pause` with evidence that the original workers stopped and the outcome is known.

A refusal exits 2 with `error` and `reason`. Stop and inspect the last durable revision. Keep private continuation records in the same home and checkout. A saved record never renews YOLO or authorizes a merge.

## pd-new — create an item

```
pd-new <workitem|plan|brainstorm|rca> "<title>" [--from <path under the artifacts root | backlog#<id>>]
       [--mode standard|small|express] [--stage mvp|production]
pd-new workitem --plan <plan id or path> <slug> "<title>"     (fills that roadmap's `planned: <slug>`)
pd-new backlog "<title>" [--from workitems/<id>]
```

[`pd-new`](../../plugins/pd/scripts/pd-new) prints the created path relative to the repository root. IDs use the local date in `YYYY-MM-DD-slug`. Work-item titles have an 80-character limit. For work items, `--mode` selects depth (default `standard`) and `--stage` overrides the project's stage (default `production`). Express starts at `implement`, other modes at `specify`. The calling command creates the branch and commits the item.

With `tracker: github`, work items and plans can open an issue. During a goal run, `PD_GOAL_RUN=1` records `issue: pending` instead.

## pd-status — the repository's state

```
pd-status              # print the state
```

Read-only, caches nothing. Prints the items by status and phase (an active plan reads `done` once its roadmap is), each roadmap's progress and next ready item, open blockers, cap stops answered, open assumptions, on-behalf decisions and done work items owing a retro, and a `Leftover worktrees` section (task worktrees and branches left after a run, stray branches). Besides committed files it reads live git state (worktrees and branches). The only other form is `pd-status --self-test`.

## phase-gate.sh — a phase's exit check

```
phase-gate.sh <phase> <workitem-dir> [--express]
  phase ∈ specify|design|create-plan|implement|verify|finish|express
```

Checks artifacts, sections, the design's diagram and test strategy, duplicate contract blocks, and the `log.md` entries the phase owes. `express` is the mini-spec check (one task block in `shape.md` `## Requirements`), which replaces specify, design and create-plan for a `mode: express` work item. Exit 0 passes and prints `GATE PASS [<phase>] <workitem-dir>`; 1 prints each failure on its own line (`GATE FAIL [<phase>]: …`); 2 is a usage error.

At the current design, plan, Verify or Finish exit, [the gate](../../plugins/pd/scripts/phase-gate.sh) compares the latest recorded review `Stage:`, when present, with the item stage. Verify checks the latest QA battery, tested commit, changed paths, unresolved blockers and undeclared risks. Finish checks probe rulings, MVP hardening follow-ups and any retrospective due.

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

[`pd-proof`](../../plugins/pd/scripts/pd-proof) reads the task's command and JUnit path from the current plan or express mini-spec. It runs the command via `/bin/bash -c` at the requested commit. Supply `HEAD` for this checkout or a 7–40 character lowercase hexadecimal prefix identifying one commit. Before merging, use the task head hash. A different commit runs in a temporary worktree. Report copies are bare `.xml` filenames under `agent_sandbox/junit/`.

- Both modes reject missing, unreadable or empty reports and test errors. Duplicate test IDs keep the worst outcome.
- `first` reports passing tests in `greens` and skips in `skipped`. It does not require a failure. The reviewer checks that the tests demonstrate the intended change.
- `head` rejects failures. With `--first`, it also rejects missing tests and newly skipped tests. Green-only tasks omit the first run and comparison. After the merge the merger reruns each landed task at the integrated HEAD.

The JSON verdict uses the XML. It reports the command's exit code separately. Exit 0 means the proof check passed, 1 means it failed and 2 indicates a refusal or usage error.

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

The [Method command](../../plugins/pd/commands/method.md) requires the reviewer to submit their own result. Compare the observed executors with actual assignments, including descendants. A managed integration result must match the current basis before review and again at submission.

## pd-floor

The [Floor CLI](../../plugins/pd/floor/pd-floor) lives under `plugins/pd/floor/`. The active checkout selects the assignment. A supplied task ID must match. Success exits 0 and a refusal exits 1.

| Form | Effect |
| --- | --- |
| `pd-floor tree show` or `pd-floor tree show --record` | Read the managed tree as JSON or the exact current record projection. |
| `pd-floor tree basis CHECK` | Read the integration inputs and digest for a named check. |
| `pd-floor tree enable`, `tree init --max-depth N --record FILE`, `tree apply FILE` | Enroll a repository, initialize a root or submit a structural operation. Method entry never performs setup. |
| `pd-floor tree freeze CHECK --create --task ID --head COMMIT --revision N` | Request a freeze for the specified task, head and tree revision. `tree freeze CHECK COMMIT` registers an existing freeze. |
| `pd-floor result ID CHECK VERDICT [NOTE...]`, `pd-floor log ID KIND [TEXT...]` | Owner writes outside Claude Code. A verdict is `pass` or `fail`. |
| `pd-floor tokens [ID]` | Compute and report token use. Can update the task record. |
| `pd-floor done [ID]` | Check and complete the task. Full project gates remain in effect. |
| `pd-floor settings [DIR]` | Print hook configuration as JSON. |

## method_handoff.py

The [checkpoint reader](../../plugins/pd/scripts/method_handoff.py) takes one operation (`read`, `bind`, `check` or `prepare`) and a JSON object on stdin with `item`, `task`, `at`, `live` and `draft`. Use a full commit for `at`, a null draft for `read` and a checkpoint draft for `prepare`. It can propose README and log changes. Publication belongs to the conductor. Exit 0 means no issues, 1 means outstanding issues and 2 means invalid input or a read error.

## pd-method-probes

```text
pd-method-probes run --campaign DIR --spec JSON
pd-method-probes report --campaign DIR --set ID
```

The [campaign CLI](../../plugins/pd/scripts/pd-method-probes) uses the operator installation's work-item authority. `run` takes inline JSON with `source_commit` (a full lowercase commit ID) and `mode` (`stand-in` or `live`). Only diagnostics in stand-in mode can select a subset via `witnesses`. At a cap a live request can reference the approved `cap_disposition`. `report` accepts the retained set ID. Both print JSON and exit 0 for `status: pass` or 1 for other report statuses.

The 30 stand-ins yield 17 expected passes and 13 expected failures, with zero live credit. A complete live set requires three fresh passes per variant across 13 variants. Verify the retained qualification's `purpose` (`test-only` or `real-session`) before using `live_gate`. The [campaign guide](../dev-guide/commands-reference.md#method-probe-campaigns) covers the one-set prospective exception, current assembly checks and readout requirements.

## pd-review-prompt — the review call's prompt body

```
pd-review-prompt [--references] <skill> [<skill>] <work item dir>
pd-review-prompt --snapshot FULL_BASE verifying <work item dir>
```

Prints `Stage: <stage>`, each skill's `## Review checklist`, the stage's section of `references/stage-bars.md`, then the review call's JSON schema. For dispatch, `--references` keeps the stage line and replaces the bodies with ordered file paths, section headings and SHA-256 digests. Verify the digest of each complete file before reading the section. Exits 1 with `pd-review-prompt: <reason>` when a piece is missing.

For Contracts and Plan, commit the candidate before dispatch and check the full revision and file digests again before accepting a result. See [The review call](../../plugins/pd/references/review-call.md).

For [Verify](../../plugins/pd/skills/verifying/SKILL.md), commit the run marker first. Pin the full clean HEAD as `review_head`. Redirect `--snapshot` output to a fresh private file under ignored `agent_sandbox/` and pass its absolute path as `review_snapshot`. The snapshot includes checkout, full merge base, commit, references, open assumption IDs and the local diff. A reviewer limited to Read, Grep and Glob compares it with the supplied revision and references. Regenerate both pin and snapshot on resume or handoff error. Missing or mismatched first QA and an `R0` handoff blocker stop the run before fixes.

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
- **Refusals, in both modes:** a dirty tree, `sop: 1` already set, an existing `pd-adopt` branch, a gitignored `.claude/pd.local.md`, an `artifacts_root` or config path that leads out of the repository, or a submodule in the old layout.
- **`--apply` builds the branch in a throwaway worktree:** the project switches to it only when every step has passed, so a failure changes nothing. The project's commit hooks don't run on these commits.
- **Gitignored files in the old layout:** only pd's own state (`.meta.json`, `.review-history.md`, `.qa-gate*`, the generated `docs/backlog.md`) and Finder's `.DS_Store` are converted or cleared away, with the originals kept in `agent_sandbox/<date>/pd-adopt/originals/` (`pd-adopt-2` when that name is taken). Any other gitignored file may be private, and so may everything in a directory ignored as a whole: none of it is committed or moved, and a note lists it.
- **Statuses:** `superseded` becomes `abandoned`, with its reason in `log.md`. `archived` counts as no recorded status. One with no mapping is written as it is and listed as `MAP BY HAND`; `pd-lint` fails until the user maps it.
- **Unmerged branches:** files they add under the old directories are listed as `MOVE BY HAND`, with the command to run after merging `pd-adopt` into the branch.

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
