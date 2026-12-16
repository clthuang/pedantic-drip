# Developer Guide

All work lands on `main` through pull requests. A script opens each release as a PR; CI publishes it once merged and green.

## Branch Structure

| Branch | Purpose |
|--------|---------|
| `main` | Trunk and GitHub's default; every change lands here through a PR, merged as a merge commit |
| `stable` | Release channel that installs follow; only CI's publish job moves it, fast-forward only |
| `workitem/<id>` | A work item's branch, created by `/pd:create-workitem` (`<id>` is `YYYY-MM-DD-slug`) |
| `pd/<id>/task-<n>` | One plan task's branch inside `implement-tasks` |
| `release/vX.Y.Z` | A release PR's branch, opened by `scripts/release-pr.sh` |

GitHub rulesets protect them:
- **`main`:** PR required (0 approvals, merge commits only); the `validate` check must pass and be up to date with `main`; no force push or deletion.
- **`stable`:** no force push or deletion.
- **`v*` tags:** no update or deletion.

The rulesets don't stop a fast-forward of `stable` or a new `v*` tag. In Claude Code sessions in this repository, the project hook `.claude/hooks/protect-release-refs.py` refuses a `git push`, `gh release create` (or its alias `new`), `gh release edit` (`--tag`, or publishing a draft) or `gh api` call on `git/refs` that would write either (with `--verify-tag`, for a tag CI already published, the two `gh release` forms are allowed). Other API endpoints, such as `releases`, aren't checked.

All plugin code lives in `plugins/pd/`.

## Development Workflow

1. Create a feature branch from `main`
2. Add your entries under `## [Unreleased]` in `CHANGELOG.md`
3. Open a PR into `main` (or run `/pd:finish-workitem`) and merge once CI passes
4. Release when ready using the release script

[docs/dev-guide/contributing.md](docs/dev-guide/contributing.md) covers the checks a change must pass and where new components go.

### Continuous integration

GitHub runs CI on Ubuntu with Python 3.14. You can run the same tests on a Mac.

Every PR runs the common checks. Only edits confined to [listed guides](scripts/ci.py) can finish there. Release PRs and every push to `main` always run the full battery. For a full run, four independent jobs divide the remaining Python tests. Each job checks the same collection and group assignments before running its share.

The required `validate` check waits for the selected jobs and rejects incomplete results. New PR commits supersede older runs of that PR. Pushes to `main` remain independent so release publication can finish. See [local commands](docs/dev-guide/commands-reference.md#tests-and-checks) and the [timing and coverage targets](docs/dev-guide/ci-benchmark.md).

## Version

One version: `version` in `plugins/pd/.claude-plugin/plugin.json`, plain `X.Y.Z`. `marketplace.json` carries none. Between releases `main` keeps the last released version.

The maintainer chooses the bump at release time (patch, minor or major) by semver: new features are minor. The script has no default, and nothing computes it from change volume or commit prefixes.

`validate.sh` checks the version through `scripts/check-version.sh`: it is `X.Y.Z`, at least the highest `v*` tag, a new version has its `CHANGELOG.md` section, and `marketplace.json` has no version.

Released `CHANGELOG.md` sections are frozen: `scripts/check-changelog.sh` fails a PR that changes them. A forgotten entry goes in the next release.

## Release Process

There is one path.

1. On a clean `main` equal to `origin/main`, with `gh` and `jq` installed:

   ```bash
   scripts/release-pr.sh minor   # required: the bump by semver, patch, minor or major
   ```

   It bumps `plugin.json`, promotes `[Unreleased]` to `[X.Y.Z] - date`, and opens a PR from `release/vX.Y.Z` into `main`. It refuses when:
   - **CI hasn't passed** on that `main` commit;
   - **the previous version isn't published yet** (its tag and `stable`);
   - **`[Unreleased]` is empty** in `CHANGELOG.md`.
2. Merge the PR once CI passes.
3. Once CI's `validate` job passes on the merge commit, its `publish` job runs `scripts/publish-release.sh`: it tags `vX.Y.Z` on the merge commit and fast-forwards `stable`. If `validate` fails there, the release waits: a re-run, or the next push to `main` whose `validate` passes, publishes it.
4. Installs pick up the release on their next marketplace update ([Update](docs/user-guide/installation.md#update)).

## Local Development Setup

Clone the repository, then install the released plugin as [Installation](docs/user-guide/installation.md) describes:

```bash
git clone https://github.com/clthuang/pedantic-drip.git
cd pedantic-drip
claude
```

To try plugin changes, start a session with this checkout's plugin in place of the installed one, for that session only:

```bash
claude --plugin-dir plugins/pd
```

The installed copy changes only through a release, which reaches installs through `stable`.

## Key Files

| File | Purpose |
|------|---------|
| `validate.sh` | Validates every component, the version and the docs; the battery's first step |
| `scripts/test-all.sh` | Runs the complete Verify battery by default. CI starts with `--checks`. |
| `scripts/ci.py` | Selects the PR scope, assigns each Python test to one job and evaluates the required result |
| `scripts/release-pr.sh` | Opens the release PR: bumps the version and promotes the CHANGELOG |
| `scripts/publish-release.sh` | Tags `vX.Y.Z` and fast-forwards `stable`; run by CI's `publish` job |
| `scripts/check-version.sh` | The version rules above; run by `validate.sh` |
| `scripts/check-changelog.sh` | Fails a PR that changes a released CHANGELOG section |
| `scripts/check-doc-drift.sh` | Checks the component counts in `README.md` and `plugins/pd/README.md`, and the hooks table below, against the filesystem; fails on retired terms in the living docs; run by `validate.sh` |
| `scripts/test-release.sh` | Tests the release scripts and `protect-release-refs.py`; run by `test-all.sh` |
| `.github/workflows/ci.yml` | The `validate` check on PRs into and pushes to `main`; then, on a push, the `publish` job |
| `.claude/hooks/protect-release-refs.py` | Project hook: refuses a `git push`, `gh release create`/`edit` or `gh api` `git/refs` write to `stable` or a `v*` tag in Claude Code sessions here |
| `.github/workflows/claude-review.yml` | Claude Code reviews each same-repo PR into `main` and posts a PR comment. It skips fork PRs and PRs that change only `docs/`, and does nothing until the `CLAUDE_CODE_OAUTH_TOKEN` secret (from `claude setup-token`) is set |
| `.claude-plugin/marketplace.json` | Marketplace configuration |
| `plugins/pd/.claude-plugin/plugin.json` | Plugin manifest with version |

---

## Architecture

Choose an entry based on who can perform the next operation. Direct commands remain available. A plain Claude Code `/pd:secretary` request uses Full intake. An explicit preview, workflow preference or resume uses the [shared routing policy](plugins/pd/references/secretary-routing.md).

```mermaid
flowchart TD
    C["Codex skill or Claude Code pilot"] --> R["pd-route · inspect current evidence"]
    R -->|Preview, question, refusal or handoff| S["Report the next step and stop"]
    R -->|Ready and authorized| B["Coordinator · pd-continuation begin then check"]
    B -->|Native| N["Codex · edit or run the pending check"]
    B -->|Dynamic| D["Assigned builder · pd-method-brief"]
    B -->|Full| F["Claude Code conductor · phase skill"]
    M["Direct /pd:method"] --> D
    W["Direct phase command or Full intake"] --> F
    D --> A["Independent reviewer · current Floor result"]
    F --> P["Review calls, workflow scripts and gates"]
    P --> G["Versioned work item and log"]
```

The pilot coordinator checkpoints, pauses or closes a local operation. The underlying workflow still owns its result. Closing a request to draft criteria can leave a Full item in Specify. A completed integration check can leave a Floor task open for its owner.

[Architecture overview](docs/dev-guide/architecture-overview.md) · [Data flows and interfaces](docs/technical/architecture.md) · [Hook registrations](#hooks)

## Skills

Skills are instructions Claude follows. Each lives in `plugins/pd/skills/{name}/SKILL.md`; its frontmatter `description` is the canonical summary.

### Stage playbooks
| Skill | Purpose |
|-------|---------|
| `brainstorming` | Clarify for an idea: the brainstorm item, the Clarify questions, the optional `research-fanout`, the PRD, and promotion at Criteria |
| `root-cause-analysis` | Clarify for a bug: the rca item, reproduction, 3+ hypotheses, the `rca-fanout` workflow with its refuters, the causal DAG and the RCA report, then the fix's entry depth |
| `specifying` | Criteria: B-numbered expectations in `shape.md`, calvin cycles, the user's sign-off; also an express work item's mini-spec |
| `designing` | Contracts: `shape.md` `## Design` with its diagram, contracts and test strategy, then the review call |
| `planning` | Plan: `plan.md` task blocks with test cases, then the test-case review |
| `implementing` | Execute: launches `implement-tasks` from `plan.md` and records each task's merge and proof |
| `verifying` | Verify: launches `verify-change` (the code review beside QA, then fix cycles) and records the review and QA entries |
| `finishing-branch` | Finish: security review, docs, metrics, the retro check, replan, merge and cleanup |
| `retrospecting` | On a retro trigger: one `retro-facilitator` dispatch over `log.md` and git, written to `retro.md`, each lesson landing where it acts |
| `workflow-transitions` | The conductor's shared contract: where state lives, phase entry and exit, the review call, caps, workflow and goal runs |

### Other skills
| Skill | Purpose |
|-------|---------|
| `systematic-debugging` | Four-phase root cause investigation |
| `researching` | The dispatch contract for research subagents: one narrow question each, pointers back |
| `updating-docs` | The doc-sync checklist for component changes, publishing artifacts to the human docs, and the doc-writer dispatch |
| `writing-skills` | A test-first approach to writing skills |
| `creating-specialist-teams` | Ephemeral specialist teams through template injection into `generic-worker` |
| `data-science-analysis` | A standalone data science assessment of a concept; brainstorming's `data-science` advisor reads the same reference |
| `writing-ds-python`, `structuring-ds-projects`, `spotting-ds-analysis-pitfalls`, `choosing-ds-modeling-approach` | Data science practice: code, project layout, statistical pitfalls, modeling choice |

### Secretary pilot

The optional [Codex skill](plugins/pd/codex/skills/secretary/SKILL.md) lives outside the Claude skill count. Both clients call the read-only `plugins/pd/scripts/pd-route` from the target repository. Only the coordinator uses `pd-continuation` to save the goal, proof references, limits and current operation in the local home. The writer checks the decision again at claim time. A separate check verifies the claim against the checkout just before dispatch. A saved note cannot grant approval.

Run `plugins/pd/.venv/bin/python -B -m pytest -q plugins/pd/scripts/test_secretary_*.py` from the repository root. The [live client protocol](docs/dev_artifacts/plans/2026-12-14-secretary-workflow-routing/implementation.md#separate-opt-in-host-trial) uses disposable projects in a separate opt-in run. See the [trial results](docs/dev_artifacts/plans/2026-12-14-secretary-workflow-routing/trials.md) for the limits on automatic routing.

## Commands

Commands are the user's entry points, in `plugins/pd/commands/{name}.md`. Each stage command is a thin wrapper that invokes its stage skill. The full list is in [README.md](README.md#commands).

[`/pd:method`](plugins/pd/commands/method.md) works on an open Floor assignment. `pd-method-brief` locates the authoritative task record. The caller builds and integrates, a separate reviewer checks the pinned result, and a split can stay with the caller.

## Agents

Agents are subagents, in `plugins/pd/agents/{name}.md`, dispatched by a command, a skill or a workflow script. The full list with descriptions is in [plugins/pd/README.md](plugins/pd/README.md#agents). The groups:

- **Reviewers:** `design-reviewer`, `plan-reviewer` and `code-quality-reviewer` are the Claude fallback for the review call at Contracts, Plan and Verify (Codex goes first unless CLAUDE.md disables it); each preloads its stage skill's `## Review checklist`. `security-reviewer` is dispatched directly at Finish with the `Agent` tool, on Anthropic models, never routed to Codex. `ds-analysis-reviewer` and `ds-code-reviewer` serve the DS commands.
- **Workers:** `implementer` (one plan task in its own worktree, tests first; also the fixer in fix cycles), `qa-executor` (runs the QA battery and drives affected flows; fixes nothing), `documentation-writer`, `generic-worker`, `ras-synthesizer`.
- **Researchers:** `codebase-explorer`, `internet-researcher`, `skill-searcher`, `investigation-agent`, `documentation-researcher`, and `rca-investigator` (in `rca-fanout`, it investigates one hypothesis or tries to refute one cause).
- **Advisory:** `advisor` applies one advisory lens inside `research-fanout`.
- **Orchestration:** `merger` (checks a task's proof with `pd-proof` and lands its branch; no Write or Edit), `calvin-runner` (runs the calvin skill on a work item's criteria; writes only its ledger path), `retro-facilitator`.

### Advisors

Brainstorming's research step (§3) may start the `research-fanout` workflow. Its `lenses` arg carries one `{name, brief}` per advisor, the brief being the text of `plugins/pd/skills/brainstorming/references/advisors/<name>.advisor.md` plus the Clarify answers. Each lens runs as one `pd:advisor` agent beside the codebase, web and skill researchers.

- **Default pair:** `pre-mortem` and `opportunity-cost`.
- **The rest:** 9 more templates sit in that folder.
- **To add an advisor:** add its `.advisor.md` file and name it in brainstorming's `SKILL.md` §3.

## Hooks

Hooks run automatically, registered in `plugins/pd/hooks/hooks.json`. `scripts/check-doc-drift.sh` checks this table against that file.

| Hook | Trigger | Purpose |
|------|---------|---------|
| `cleanup-stale-versions` | SessionStart (startup\|resume\|clear) | Deletes cached pd plugin versions other than the active one, except one a running session still uses (Claude Code's `.in_use/<pid>` marker) |
| `pre-commit-guard` | PreToolUse (Bash) | Reminders only, never a permission decision: on a `git commit` that lands on `main`/`master` (after any checkout or switch earlier in the command), or when the project has test files, it adds a reminder to Claude's context; every other Bash call passes through silently |
| `pd-commit-lint` | PreToolUse (Bash) | Runs `pd-lint --staged` before a `git commit` Claude runs; a lint error blocks the commit (exit 2) |
| `pre-edit-unicode-guard` | PreToolUse (Write\|Edit) | Non-blocking warning for risky Unicode codepoints in edits |
| `pd-agent-write-guard` | PreToolUse (Write\|Edit) | QA writes only under `agent_sandbox/`; `calvin-runner` writes only its recorded ledger path (exit 2 otherwise) |
| `pd-session-start` | SessionStart (startup\|resume\|clear\|compact) | The project's active and blocked items, next ready items, retros owed and leftover worktrees; offers `/pd:init` or `/pd:adopt`. Firing on `compact` keeps the summary after compaction |
| `pd-yolo-guard` | PreToolUse (AskUserQuestion\|Bash) | While YOLO is on for the session (`pd-yolo on`), refuses a question that isn't a "Hard stop:" and a destructive command (exit 2) |
| `pd-read-budget` | PreToolUse (Read\|Grep\|Bash\|WebFetch\|WebSearch\|codegraph_explore), UserPromptSubmit | With `main_read_budget` set, refuses the main session's read calls past the budget in a turn and points at `pd:codebase-explorer`; subagents are never limited |
| `floor-guard` | SessionStart (startup\|resume\|clear\|compact), PreToolUse, PostToolUse and PostToolUseFailure (Write\|Edit\|NotebookEdit\|Bash) | Wrapper for `plugins/pd/floor/floor-guard.sh`: in a project with `floor_checks: on`, refuses work on a task whose record, checks or bounds aren't met (exit 2), and records edits, results and token use |
| `pd-stop-gate` | Stop | Holds a goal run until its target is reached with no open blocker and `pd-lint` passing; yields to background workflows; the per-work-item token cap |

`pre-edit-unicode-guard.sh` delegates to `pre-edit-unicode-guard.py`, a worker the wrapper calls; it isn't registered on its own. Writing a hook: [docs/dev-guide/hook-development.md](docs/dev-guide/hook-development.md).

### Managed Floor task trees

Set `floor_checks: on` in the repository's `.claude/pd.local.md`. The owner runs `pd-floor tree enable` from a terminal outside Claude Code. From a `workitem/<id>` branch, `pd-floor tree init --max-depth N --record FILE` imports an open task record. Each child uses a `floor/<root>/<child>` branch.

The CLI lives at `plugins/pd/floor/pd-floor`. Use `tree show --record` to export the current editable projection and `tree apply FILE` to submit a structural decision against a specific tree revision. `tree basis CHECK` shows which parent commit and completed children an integration result must cover. `tokens` reports separate own, live-subtree and spent totals and identifies measurement gaps.

The task's independent checks and clean commit establish its completion. A base merge of a managed root also requires current descendant proof and the review, QA and security checks. The task-tree design documents how to record a freeze for a capped check and how Floor validates the merge's exact commit. [Task-tree contracts](docs/dev_artifacts/workitems/2026-12-09-floor-checks-across-the-task-tree/shape.md#contracts)

## Workflow Mechanics

Native uses ordinary Codex tools for a bounded change. Dynamic works from a direct or managed Floor record. The following lifecycle applies to **Full pd**.

Each phase command in `plugins/pd/commands/` is a thin entry point: it invokes its stage skill, which is the conductor's playbook for that stage. `workflow-transitions` is the contract every playbook shares. The design is `docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md`.

- **State lives in committed files:** a work item is a folder holding `README.md` (frontmatter and `## Now`), `log.md` (append-only history), `shape.md`, `plan.md` (none in express mode) and, on a trigger, `retro.md`; a plan, brainstorm or rca item is one Markdown file with its own `## Log`. [docs/technical/workflow-artifacts.md](docs/technical/workflow-artifacts.md) gives each file's contents.
- **Everything else is computed** for the Full status report. `plugins/pd/scripts/pd-status` shows progress, next ready items, open blockers and assumptions, retrospectives due and leftover worktrees.
- **The scripts** in `plugins/pd/scripts/` (`pd-new`, `phase-gate.sh`, `pd-lint`, `pd-status`, `pd-proof`, `pd-review-filter`, `pd-worktrees`, `pd-html.py`, `pd-init`, `pd-adopt`, `pd-yolo`, `pd-route`, `pd-continuation`, `pd-method-brief`, `pd-method-probes`, `pd-review-prompt`, `pd-pr-checks`, and the shared `pd_common.py`) are documented in [docs/technical/api-reference.md](docs/technical/api-reference.md).
- **The workflows** (`plugins/pd/workflows/`) coordinate Full work:
  - **`implement-tasks`:** one implementer per task in its own worktree, the merger landing each wave's parallel-safe tasks, then its sequential ones; up to three fix cycles;
  - **`verify-change`:** the review call beside QA, then up to three fixer cycles;
  - **`research-fanout` and `rca-fanout`:** the Clarify fan-outs.

  Each pins its result schema, restated in `plugins/pd/references/workflow-results.md`; the conductor writes `log.md` from them.
- **Reviews:** one review call per stage that has one (`plugins/pd/references/review-call.md`). Codex goes first with one retry unless CLAUDE.md says `**Codex reviewer: DISABLED**`, else the stage's Claude reviewer. One pass, then up to three fix cycles against runnable checks, then the user. The security review at finish is dispatched directly, on Anthropic models.
- **Long runs:** a goal run drives a work item. The Stop gate (`pd-stop-gate.sh`) holds each stop until the goal is met, and caps tokens per work item (`workitem_token_budget`).

## Knowledge Bank

`docs/dev_artifacts/knowledge-bank/` is a frozen, read-only archive of lessons from before thin pd; no stage reads or writes it (`/pd:adopt` moves it and rewrites its links). New lessons land where they act: a check, a line in CLAUDE.md, or a skill edit.

- **constitution.md:** core principles (KISS, YAGNI, etc.)
- **patterns.md:** approaches that worked
- **anti-patterns.md:** things to avoid
- **heuristics.md:** decision guides

## Creating Components

All components live in `plugins/pd/`:

- **Skills:** `plugins/pd/skills/{name}/SKILL.md`, instructions Claude follows
- **Agents:** `plugins/pd/agents/{name}.md`, subagents with a specific focus
- **Commands:** `plugins/pd/commands/{name}.md`, user-invocable entry points
- **Hooks:** `plugins/pd/hooks/{name}.sh`, registered in `hooks.json`, with shared code in `hooks/lib/`

The [Component Authoring Guide](docs/dev-guide/component-authoring.md) gives each component's frontmatter and the rules `validate.sh` enforces.

## Validation

`./validate.sh` checks every component. The full list of checks CI runs, and how to run them locally, is [docs/dev-guide/commands-reference.md](docs/dev-guide/commands-reference.md).

## References

- [Component Authoring Guide](docs/dev-guide/component-authoring.md)
- [Hook Development Guide](docs/dev-guide/hook-development.md)
- [Commands Reference](docs/dev-guide/commands-reference.md)
- [Contributing](docs/dev-guide/contributing.md)
