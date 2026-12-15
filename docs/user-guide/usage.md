---
last-updated: '2026-12-15T13:04:17Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Usage

## Quick Start

Pick the line that fits your [workflow](overview.md#what-pd-does). Type it in the named client.

| You want to… | Client | Try |
| --- | --- | --- |
| Make a direct edit | Codex | `Change recieved to received in tooltip.txt. Run python3.14 verify.py and leave the edit uncommitted.` |
| Preview a local correction | Codex with the Secretary skill | `$secretary --explain --workflow native Fix the typo in tooltip.txt and check it with verify.py. No commit.` |
| Deliver the open Floor task in your assigned checkout | Claude Code | `/pd:method` |
| Let Full triage a new feature | Claude Code | `/pd:secretary "Add email validation to the signup form"` |
| Preview Full intake with a clear stop | Claude Code | `/pd:secretary --explain --workflow full "Draft criteria for CSV export. Stop before review."` |

Plain `/pd:secretary` in Claude Code uses Full triage outside a registered pilot trial. Asking for a workflow, preview, new goal or continuation opts into [Secretary routing](#resume-with-secretary). A preference can result in a handoff or a question. Secretary never starts a different client for you.

## Set a Project Up

For Full in Claude Code, use `/pd:init` for a new project or `/pd:adopt` for the old pd layout. Check `qa_battery` in `.claude/pd.local.md` before Verify. Native works in an ordinary Git project. Dynamic requires an existing assignment. See [Installation](installation.md#prerequisites).

## Resume with Secretary

After [linking the Codex skill](installation.md#optional-secretary-pilot), try a pause in a disposable project. This example assumes a committed `tooltip.txt` containing only `recieved` and an existing `verify.py` that passes when the text is `received`. Substitute your own file and runnable check if needed.

**1. Ask for the edit and name the pause.** In Codex, type this request.

```text
$secretary --workflow native Change only tooltip.txt from recieved to received. Pause after the edit, before running python3.14 verify.py. Stop after reporting the test result. Do not commit.
```

**2. Preview the remaining work.** Start a fresh Codex session in the same checkout, on the same branch, with the same home directory.

```text
$secretary --explain continue
```

Expect the check to be next. Preview, status and advice leave the project and saved work unchanged. The client can still record its own session activity.

**3. Resume.** If the preview matches your intent, enter `$secretary continue`. Codex checks the existing edit, runs the test once and reports the result. It leaves the edit uncommitted. A failure stays available for recovery.

In Claude Code, preview with `/pd:secretary --explain continue` and resume with `/pd:secretary --resume`. Use the selector that identifies your goal.

| Selector | Purpose |
| --- | --- |
| `--resume=<id>` | Pick a saved continuation. |
| `--workitem=<id>` | Pick a project work item. |
| `--new` | Start a separate goal. |

Only the coordinating session saves the goal, limits and evidence references under `~/.claude/pd/secretary/v1/`. Another home or clone can inspect project evidence only. If several goals match, Secretary asks you to choose. Without a saved goal, an edited file alone cannot identify the original request.

If the files changed, an operation might still be running or a previous result is uncertain, Secretary stops until the responsible owner checks what happened. A handoff names the next owner and step. Keep the original limit, even if the handoff mentions a whole phase. Resuming grants no new budget, YOLO, push, merge or release authority.

## Work on an assigned task

Use `/pd:method` directly or ask Secretary to resume in the assigned checkout, for example `/pd:secretary --workflow dynamic --resume "Continue the assigned task through review only."` The assigning person or parent task supplies the outcome, worked example, allowed files, stage, budget and authorized Floor writer. If anything is missing, return to that owner. Choosing Dynamic creates no assignment.

Method sizes describe the task. **Small** follows a local example, **medium** covers one responsibility across a changed boundary or several steps, and **large** involves separable responsibilities or a broad combined outcome. One builder can handle several parts and checks the combined result. An independent reviewer checks the exact version and submits their own result.

If a part changes, the parent renews the affected proof. After code review, the builder has up to three tries to fix a failed check. A stricter Floor limit takes priority. At the limit, someone independent examines the failure. They can recommend a split, a redesign or another approach. The team can take one authorized action within the existing budget. If none is justified, the task stays open.

Only `pd-floor done` can mark the task complete. A review-only request ends after review, and project QA, approvals and merge remain with the project owner.

See the [Method guide](../../plugins/pd/references/workflow-method.md#stop-at-the-cap-and-assess-the-work) for how to assess a repeated failure.

## The Standard Workflow

For Full pd, start directly in Claude Code when you know what you need. Choose one entry point.

| Starting point | Command |
| --- | --- |
| Explore an idea | `/pd:brainstorm "Should we offer CSV export?"` |
| Diagnose an unexplained failure | `/pd:root-cause-analysis "The export drops the last row"` |
| Create a work item and branch | `/pd:create-workitem "Add CSV export"` |
| Promote a brainstorm or diagnosis | `/pd:create-workitem "Add CSV export" --from brainstorms/<id>.md` or use `--from rca/<id>.md` |

Full **depth** determines the phases and reviews. Secretary chooses a depth at triage. Request one with `--standard`, `--small` or `--express`, or use `--mode small` on `/pd:create-workitem`.

- **Standard** follows the steps below. At MVP, only security work and schema or data migrations require standard depth. In production, unfamiliar areas, hard-to-state outcomes and changes above `many_files` (default 10) also require it.
- **Small** combines design and planning in one sitting with one joint review.
- **Express** uses a mini-spec and a single task following an existing example. Verify still needs the proving command and QA battery. The code review can be skipped with a recorded reason.

The project **stage** sets the review standard. A new item can override the project default with `--stage mvp` or `--stage production`. MVP can defer some hardening to the backlog. Neither stage nor depth authorizes extra work. For example, a request to draft criteria only ends with the draft in `shape.md`, before review, sign-off or phase advancement.

| Full phase | Command | What to expect |
| --- | --- | --- |
| Criteria | `/pd:specify` | Observable requirements, questions from [calvin](installation.md#optional) if installed and your sign-off. |
| Contracts | `/pd:design` | Design, contracts, test strategy and review. |
| Plan | `/pd:create-plan` | Tasks and test cases for review. |
| Execute | `/pd:implement` | A worktree for each task and checks before combining the changes. |
| Verify | `/pd:verify` | Branch review, project QA and up to three fix cycles. |
| Finish | `/pd:finish-workitem` | Applicable security review, documentation, metrics, any retrospective due, authorized merge and cleanup. |

Each phase must pass its exit check. If an earlier decision changes, pd records the reason and which evidence needs updating in `log.md`. Previously merged tasks stay merged. The commit hook runs `pd-lint --staged` on direct Git commits in Claude's Bash commands. It misses commits inside scripts, aliases and `eval`, and those you make in a terminal.

## Long Runs

Ask for a Full goal run or accept one when offered. The main session records the target phase in the work item's `## Now`. The Stop hook keeps the run going toward that target and asks whether to continue at `workitem_token_budget`. You can ask it to stop.

`/pd:secretary --yolo` requests Full with fewer prompts. It requires confirmation for this session. Hard stops still need your decision. A preview never turns it on.

## Check Progress

Run [`pd-status`](installation.md#check-it-works) for work items, roadmaps, blockers, retrospectives due and leftover worktrees. At session start, Claude also gets a summary.

Inspect **Leftover worktrees** before cleanup. Run `pd-worktrees <id>` to list task worktrees and stray branches. Add `--remove` to remove eligible clean or missing worktrees and eligible stray branches. Dirty and locked worktrees stay in place.

For branches alone, preview with `pd-worktrees --strays`. Adding `--remove` deletes only unused `worktree-wf_*` branches whose commits another non-stray branch already contains. It leaves worktrees and task branches in place.

## Utilities

| Claude Code command | What it does |
| --- | --- |
| `/pd:add-to-backlog <idea>` | Save an idea without starting a work item. |
| `/pd:retrospect` | Run a retrospective when one is due. |
| `/pd:abandon-workitem` | Mark a work item abandoned. |
| `/pd:wrap-up` | Commit work in progress and write the next step and handoff. |

See the [command list](../../README.md#commands) for more.

## File Layout

Full stores project records under `artifacts_root`, which defaults to `docs/dev_artifacts/`.

```text
docs/dev_artifacts/
├── workitems/<id>/
│   ├── README.md         # status, phase, mode, branch, risk and next step
│   ├── log.md            # append-only history of reviews, decisions and runs
│   ├── shape.md          # requirements and design, or the express mini-spec
│   ├── plan.md           # tasks and their checks for standard and small items
│   └── retro.md          # when a retrospective is due
├── plans/<id>.md         # roadmap for multiple work items
├── brainstorms/<id>.md   # product brief
├── rca/<id>.md           # root-cause report
└── backlog.md            # one line per idea
```

See [Workflow artifacts](../technical/workflow-artifacts.md) for each file's sections.
