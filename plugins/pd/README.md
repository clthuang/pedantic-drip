# pd Plugin

Use **Full pd** in Claude Code to take a work item through requirements, planning, implementation and review. Use **Dynamic Method** when you already have an open Floor assignment. **Native Codex** handles a bounded edit with a known check. See the [workflow diagram](../../README.md#workflow).

To preview local recovery, use `/pd:secretary --explain continue` in Claude Code or `$secretary --explain continue` after [linking the Codex entry](../../docs/user-guide/installation.md#optional-secretary-pilot). The preview stops before changing anything. A plain Claude Code request keeps Full intake.

- [Workflow Method](references/workflow-method.md)
- [Workflow Principles](references/workflow-principles.md)

## Components

| Type | Count |
|------|-------|
| Skills | 20 |
| Agents | 21 |
| Commands | 23 |
| Hooks | 10 |

The optional [Codex Secretary entry](codex/skills/secretary/SKILL.md) sits outside these Claude registrations. Keep the complete plugin together so both clients resolve the [same routing policy](references/secretary-routing.md) and helpers. Start with a [read-only preview](../../docs/user-guide/usage.md#resume-with-secretary).

## Commands

### Start or pick up an assignment

| Command | Description |
|---------|-------------|
| `/pd:init` | Set up a new project for Full pd and review its proposed settings. |
| `/pd:adopt` | Migrate an older pd project on a review branch. |
| `/pd:brainstorm [topic]` | Explore an idea into an evidence-backed PRD |
| `/pd:create-workitem <title>` | Create the item with `pd-new`, then branch and commit it. Express starts implementation with a mini-spec. |
| [`/pd:method`](commands/method.md) | Use the active Floor assignment. One builder owns integration and a separate reviewer checks it. |

The Method command is opt-in. Run it in the assigned checkout with Floor hooks installed, `floor_checks: on` and an open task record. It accepts directly maintained and managed assignments. Handoffs point to the current record, revision and evidence. A split can stay with one builder. The command leaves existing work-item phases and merge checks in place.

### Full work-item phases

| Command | Output |
|---------|--------|
| `/pd:specify [--workitem=ID]` | `shape.md` — `## Requirements`, calvin, your sign-off |
| `/pd:design` | `shape.md` — `## Design` (+ the review call) |
| `/pd:create-plan` | `plan.md` — `## Plan` (task blocks with test cases, + the test-case review) |
| `/pd:implement` | Code changes: the `implement-tasks` workflow, one task per worktree |
| `/pd:verify` | The code review beside QA, then fix cycles (`verify-change`) |
| `/pd:finish-workitem` | Security review if required, documentation, metrics, any retrospective due and authorized merge |

### Other commands

| Command | Purpose |
|---------|---------|
| `/pd:wrap-up` | End the session with a commit, `## Now` and a handoff entry. |
| `/pd:abandon-workitem` | Record why the work item was abandoned. |
| `/pd:retrospect` | Capture lessons from a work item. |
| `/pd:add-to-backlog <idea>` | Capture ideas for later |
| `/pd:secretary` | Triage Full intake or opt in to preview and resume with `--explain`, `--resume` or `--workflow` |
| `/pd:root-cause-analysis` | Investigate bugs and failures to find all root causes |
| `/pd:create-specialist-team` | Create ephemeral specialist teams for complex tasks |
| `/pd:init-ds-project <name>` | Scaffold a new data science project |
| `/pd:review-ds-analysis <file>` | Review data analysis for statistical pitfalls |
| `/pd:review-ds-code <file>` | Review DS Python code for anti-patterns |
| `/pd:generate-docs` | Generate three-tier documentation scaffold or update existing docs |
| `/pd:subagent-ras` | Research, analyze, and summarize any topic using parallel agents |

## Quality Gates for Full pd

- **Exit checks:** `scripts/phase-gate.sh <phase> <work item dir>` checks what each phase must hand down; one line per failure.
- **Commit checks:** the `pd-commit-lint` hook runs `pd-lint --staged` before each `git commit` in a Bash command Claude runs (one inside a script file, an `eval` or an alias isn't seen); an error blocks it. Commits typed in a terminal aren't checked.
- **The review call** at Contracts, Plan and Verify (`references/review-call.md`): Codex first with one retry unless CLAUDE.md disables it, else the stage's Claude reviewer. One pass, then up to three fix cycles against runnable checks, then you.
- **The merger** lands each task only if its tests load at the test commit (one already green there is named for Verify) and pass at HEAD, untouched since (`scripts/pd-proof`); a task marked `proof: green-only` only has to pass.
- **QA** (`pd:qa-executor`) runs `qa_battery` beside the code review at Verify; it returns the results to the conductor. A separate fixer handles corrections.
- **Security review** (`pd:security-reviewer`) runs at finish, on Anthropic models, mandatory for `risk: security`.
- **Express** (`/pd:create-workitem "<title>" --mode express`) starts implementation from a mini-spec. Verify still requires proof and QA. Record the reason for skipping code review.

## Agents

| Agent | Purpose |
|-------|---------|
| advisor | Applies strategic/domain advisory lens to brainstorm problems |
| calvin-runner | Runs the calvin skill on a work item's criteria and writes the ledger to one named path |
| ds-analysis-reviewer | Reviews data analysis for statistical pitfalls and methodology |
| code-quality-reviewer | Reviews implementation quality by severity |
| codebase-explorer | Analyzes codebase for patterns and constraints, asking CodeGraph first when it's available |
| design-reviewer | Challenges design assumptions and finds gaps (skeptic) |
| documentation-researcher | Researches documentation state and identifies update needs |
| documentation-writer | Writes and updates documentation |
| ds-code-reviewer | Reviews DS Python code for anti-patterns and best practices |
| generic-worker | General-purpose implementation agent |
| implementer | Task implementation with TDD and self-review |
| internet-researcher | Searches web for best practices and standards |
| investigation-agent | Read-only research before implementation |
| merger | Checks a task's proof with pd-proof and lands its branch on the work item's branch |
| plan-reviewer | Skeptical plan reviewer for failure modes and TDD compliance |
| qa-executor | Execution-grounded QA — runs suites and drives affected flows, returning evidence |
| ras-synthesizer | Synthesizes multi-source research findings into thematic analysis with confidence calibration |
| rca-investigator | Finds all root causes through 6-phase systematic investigation |
| retro-facilitator | Runs data-driven AORTA retrospective with full intermediate context |
| security-reviewer | Reviews implementation for security vulnerabilities |
| skill-searcher | Finds relevant existing skills |

## Installation

Use Python 3.14 or newer as `python3` on Claude Code's `PATH`. The Floor hook needs it to locate the target project for `Write`, `Edit` and `NotebookEdit`, including in projects with Floor disabled.

In a Claude Code session (`#stable` follows releases):

```bash
/plugin marketplace add clthuang/pedantic-drip#stable
/plugin install pd@pedantic-drip-marketplace
```

For Full pd, run `/pd:init` once per new project. It writes `.claude/pd.local.md` (paths, `qa_battery`, the budgets) and proposes, as a diff you approve, these `.claude/settings.json` entries:

- **`worktree.baseRef: "head"`:** without it, each task's worktree starts from the default branch instead of the work item's branch.
- **The env cap** `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`: agents can't spawn agents.
- **Allow rules** for `git merge`, `git worktree` and the `qa_battery` commands, so an unattended goal run isn't stopped by a permission prompt.

An old-layout pd project (`docs/features/` without `sop: 1` in `.claude/pd.local.md`) runs `/pd:adopt` instead. The budgets in `.claude/pd.local.md`: `workflow_output_cap` (output tokens per workflow run, default 2,000,000), `workitem_token_budget` (tokens per work item, unset by default) and `budget_increment`.
