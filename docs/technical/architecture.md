---
last-updated: '2026-12-15T13:12:06Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Architecture

## Overview

The Claude Code plugin supplies phase commands, agents, workflows, hooks and local tools. The optional Codex skill shares Secretary's routing policy. The entry point determines which records can authorize the next action.

## Component Map

| Component | Entry | Responsibility |
| --- | --- | --- |
| Secretary pilot | [Codex skill](../../plugins/pd/codex/skills/secretary/SKILL.md) or [Claude Code command](../../plugins/pd/commands/secretary.md) | Select the workflow and next allowed operation from the request and observed state. |
| Native Codex | Codex tools after a ready Native selection | Make the authorized local edit and run its existing check without creating a Full work item. |
| Dynamic Method | [Method command](../../plugins/pd/commands/method.md) and [Floor](../../plugins/pd/floor/pd-floor) | Deliver an open assignment with independent review and current proof. |
| Full pd | `plugins/pd/commands/`, `skills/`, `workflows/` and `agents/` | Triage or take a work item through the applicable reviews, QA and delivery. |
| Claude Code hooks | [hooks.json](../../plugins/pd/hooks/hooks.json) | Observe sessions and tool outcomes, check calls and manage goal runs. |

In Full, the **conductor** is the main Claude Code session. It owns user decisions, work-item controls and phase commits. Implementers commit on task branches. The merger and Verify fixer work on the work item's branch. The conductor records workflow results in `log.md`. [Workflow Artifacts](workflow-artifacts.md) distinguishes committed state from local records.

## Key Data Flows

### Routing and recovery

Plain Claude Code triage outside the pilot and direct commands keep their existing entry points. For a requested workflow, new or resume selector, explanation, continuation or registered trial, follow the [Secretary routing policy](../../plugins/pd/references/secretary-routing.md).

1. [`pd-route`](../../plugins/pd/scripts/pd-route) inspects the checkout and saved work without dispatching. Preview, status and advice stop here. A handoff leaves execution to the named client or owner.
2. Only the coordinator claims a non-preview, authorized `ready` operation. [`pd-continuation`](../../plugins/pd/scripts/pd-continuation) rechecks the selection at `begin`. Its `check` must confirm the exact claim against the current evidence immediately before the receiver acts.
3. A checkpoint settles the operation and issues the next claim. A clean pause ends the turn. Blocked or interrupted effects retain ownership until reconciled. Closing confirms the requested stopping point. Resume preserves limits and requires current authorization for any further work.

### An assigned Method task

[`pd-method-brief`](../../plugins/pd/scripts/pd-method-brief) binds the assignment to a branch, commit, record digest and writer. A direct task uses `task.md`. A managed task uses the current Floor projection. A missing assignment goes to the assigning parent. Neither entry creates one.

One builder owns integration even when another specialist takes a child task. On the assembled version, the parent runs the combined cases. The independent reviewer must be outside the executor set for the work and its descendants. They confirm the review brief, check the version and submit their own evidence through the authorized writer. For managed integration, compare the current `pd-floor tree basis CHECK` before review and submission. Changed inputs require fresh proof.

At a cap, preserve the failed work for independent assessment within the original allocation. Only `pd-floor done` can complete the assignment. A linked Full item keeps its work-item gates, including review and QA, and needs separate merge authority.

### A phase, start to finish

The following flow belongs to **Full pd**. Standard work proceeds through Criteria (`specify`), Contracts (`design`), Plan (`create-plan`), Execute (`implement`), Verify (`verify`) and Finish (`finish`). Small combines design and plan review. Express uses one mini-spec task and starts at implementation.

1. A phase command invokes its skill. The [shared transitions](../../plugins/pd/skills/workflow-transitions/SKILL.md) resolve the work item, its branch, `## Now` and open blockers.
2. The conductor writes the phase artifact. Before a Contracts or Plan review it commits the candidate and pins the full clean commit, including for joint reviews and revisions. `pd-review-prompt --references` supplies the checklist, stage bar and schema locations with file digests. A scoped review also needs the previous findings and the saved diff from that reviewed commit.
3. The conductor checks the references again before accepting a review. After `phase-gate.sh <phase> <dir>` passes, it updates the item and log and commits. The Claude Code commit hook checks staged artifacts with `pd-lint --staged`. The Finish command is `/pd:finish-workitem`.

### Execute: `implement-tasks`

1. The conductor derives the tasks from `plan.md` or the express mini-spec in `shape.md`. It commits `run in flight:` in `## Now` before launch.
2. Each task runs as one `implementer` in a Claude Code worktree (base: the work item's branch HEAD, via `worktree.baseRef: "head"`), committing its tests first on `pd/<id>/task-<n>`.
3. The `merger` lands each task ([merger.md](../../plugins/pd/agents/merger.md)):
   - **First commit:** holds only test files, plus source additions; `pd-lint --isolation` passes over it.
   - **At the first commit**, `pd-proof run first` requires a readable, nonempty JUnit report with no errors. It reports already passing and skipped tests for Verify. A successful invocation alone does not establish a failing baseline.
   - **At the task head**, the merger passes the task's commit hash to `pd-proof run head` with the saved first report. Failures, errors, missing tests and newly skipped tests fail the comparison. The merger also checks that the original tests stayed unchanged.
   - **Merge:** `git merge --no-ff` onto the work item's branch; per wave, the parallel-safe tasks land first in plan order, then each sequential task, started from HEAD once the one before it landed. A conflict aborts the merge and stops the run for the user.
   - **After the merge:** every merged task's proving command and `pd-lint` re-run; a break fails the task just merged.
   - **`proof: green-only` tasks** (refactor, infra, fixture): skip the first-commit checks and the test-file check; the rest stays.
4. A failed task gets up to three fix cycles (cycles 2 and 3 on opus), reusing its branch; still failing, the run stops for the user.
5. The conductor appends a `run` entry with one `task <n>: merged, proof pass, …` line per task, which `phase-gate.sh implement` reads.
6. The conductor runs `pd-worktrees <id> --remove`: the clean and gone task worktrees go, and each stray `worktree-wf_*` branch that loses no commit; a dirty worktree goes to the user; the task branches stay until Finish.

### Verify: `verify-change`

The [Verify skill](../../plugins/pd/skills/verifying/SKILL.md) commits the run marker before pinning the full clean `review_head`. It saves a fresh private snapshot of the merge-base diff, open assumption references and versioned review sources. Both review providers use the same revision. A resume or handoff error requires a fresh pin and snapshot. Through Secretary, reconcile pending runs and remaining attempts first.

[`verify-change`](../../plugins/pd/workflows/verify-change.js) stops before fixes if the first QA result is missing, its commit differs from `review_head` or the review reports an `R0` handoff blocker. Recheck source digests before crediting the review.

- **The review call** ([review-call.md](../../plugins/pd/references/review-call.md)): Codex with one retry unless CLAUDE.md disables it, else `code-quality-reviewer`. It runs beside `qa-executor`.
- **QA:** `qa-executor` runs the `qa_battery`, and on its first run `pd-lint --risk` and `pd-lint --isolation` over the branch diff.
- **Fix cycles:** open blockers or a failing battery start up to three cycles of a separate fixer and a QA re-run.
- **Exit:** the conductor writes the `review` and `qa` entries. `phase-gate.sh verify` passes when the latest `qa` entry has a passing `Ran:` line for every `qa_battery` command and a `Commit:` hash that exists, no source, test or fixture file changed since that commit, no blocker is open, risk signals are accounted for and the latest recorded review stage, if present, matches the current stage.

### Goal runs and the Stop gate

`pd-stop-gate.sh` fires on every stop:

- **Charge:** it adds the session's new token usage to the checked-out work item.
- **Arm:** it acts only while a work item's `## Now` holds this session's `goal:` line.
- **Yield:** it lets the stop through while a background workflow or subagent is running.
- **Block** (exit 2, one reason on stderr), checked in this order:
  - **budget:** the work item has used its `workitem_token_budget` (or the latest raise recorded in a `decision` entry): ask the user to continue or stop.
  - **stuck:** no commit on the work item's branch and no change to `log.md` or the README since the last block: ask the user.
  - **unmet:** an open blocker, a `pd-lint` failure, or the target phase not reached: keep working.
  - **met:** clear the `goal:` line from `## Now`, commit, then stop.

State, outside git:
- `~/.claude/pd/gate/<session id>.json` — the progress snapshot and `calvin_ledger` (the one path `calvin-runner` may write, enforced by `pd-agent-write-guard.sh`).
- `~/.claude/pd/gate/<repo key>/<id>.json` — the running token total and the original budget. `<repo key>` is the first 16 hex characters of the sha256 of the origin URL, or of the repository path when there is no origin.

## Module Interfaces

- **`scripts/pd_common.py`** provides configuration, work-item and log readers. Its [`worktrees`](../../plugins/pd/scripts/pd_common.py#L299) helper lists live Git worktrees. [`run_in_flight`](../../plugins/pd/scripts/pd_common.py#L324) reads the active run marker before cleanup.
- [`secretary_route.py`](../../plugins/pd/scripts/secretary_route.py) selects a step using [checkout observations](../../plugins/pd/scripts/secretary_observation.py). [`secretary_state.py`](../../plugins/pd/scripts/secretary_state.py) validates and updates private continuations.
- [Floor facts](../../plugins/pd/floor/facts.py) resolve the active task. [Managed trees](../../plugins/pd/floor/tree.py) bind child versions and integration evidence to that task.
- **Session and review scripts** — `pd-yolo` (the YOLO marker), `pd-review-prompt` (the review call's prompt) and `pd-pr-checks` (a pull request's checks).
- **The scripts' CLIs** — [api-reference.md](api-reference.md).
- **Workflow results** — each workflow script pins its own `RESULT` schema, `plugins/pd/references/workflow-results.md` restates it, and `test-workflows.mjs` checks that the two agree.
- **Log entries** — pinned once in `plugins/pd/references/log-entries.md`; `pd-lint` checks each entry's shape.

## Hooks

The hooks, their events and their purpose: [README_FOR_DEV.md's hooks table](../../README_FOR_DEV.md#hooks). Which ones block, and how:

- **Block with exit 2, the reason on stderr:**
  - **`floor-guard`** checks Bash and file tools before use. The guard needs `python3` 3.14+ to resolve file targets even with Floor disabled. SessionStart registers Floor sessions for token accounting. PostToolUse and PostToolUseFailure observe effects and reconcile pending receipts.
  - **`pd-commit-lint`** (PreToolUse Bash): a `git commit` whose staged artifacts fail `pd-lint --staged`. A linter crash or usage error is reported and never blocks.
  - **`pd-agent-write-guard`** (PreToolUse Write|Edit): a `qa-executor` write outside `agent_sandbox/`, or a `calvin-runner` write anywhere but its recorded ledger path. It fails closed: when its own check fails, the write is refused.
  - **`pd-yolo-guard`** (PreToolUse AskUserQuestion, Bash): while YOLO is on, a question that isn't a "Hard stop:" and a destructive command.
  - **`pd-read-budget`** (PreToolUse reads, UserPromptSubmit): a main-session read call past `main_read_budget` in a turn, and WebFetch and WebSearch at once.
  - **`pd-stop-gate`** (Stop): the stop, for the reasons in [Goal runs and the Stop gate](#goal-runs-and-the-stop-gate).
- **Never block:** `cleanup-stale-versions`, `pd-session-start`, `pre-commit-guard` (its reminders reach Claude as `additionalContext`) and `pre-edit-unicode-guard` (it warns on stderr).

**Broken-pipe rule:** a hook that writes JSON keeps `trap '' PIPE` and writes through `safe_emit_hook_json` (`hooks/lib/session-start-helpers.sh`). `pre-edit-unicode-guard.sh` doesn't follow it yet. See [hook-development.md](../dev-guide/hook-development.md).
