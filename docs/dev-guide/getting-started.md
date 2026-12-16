---
last-updated: '2026-12-15T13:08:25Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Getting Started

A guide for contributors who want to set up the development environment and run the test suite.

## Prerequisites

For the local test battery, use macOS or Linux with Git, `jq`, Node.js, [uv](https://github.com/astral-sh/uv) and Python 3.14 or newer. The proof tests run both `/bin/bash` and `/bin/zsh`.

GitHub uses Ubuntu and Python 3.14. To match it on a Mac, select Python 3.14 in your shell with a tool such as `pyenv` and check `python3 --version` on the same `PATH` that runs the hooks. Use `uv` for project dependencies and `uv run` for `pd-html.py`. The project virtual environment alone does not select the shell's `python3`.

For interactive tests, follow the [prerequisites for your client](../user-guide/installation.md#prerequisites). The Claude Code Floor guard needs the compatible `python3` even when Floor is disabled.

## Repository Setup

```bash
git clone https://github.com/clthuang/pedantic-drip.git
cd pedantic-drip
cd plugins/pd && uv sync && cd ../..
```

## Installing the Plugin Locally

Install the released plugin as [Installation](../user-guide/installation.md#install) shows.

To try plugin changes, start a session with this checkout's plugin in place of the installed one, for that session only:

```bash
claude --plugin-dir plugins/pd
```

The installed copy changes only through a release, which reaches installs through `stable` ([Update](../user-guide/installation.md#update)).

## Project Configuration

`/pd:init` writes `.claude/pd.local.md` for Full projects. A Native pilot only needs a Git project with the [linked Codex skill](../user-guide/installation.md#optional-secretary-pilot). To exercise Dynamic, use an existing open Floor assignment with active hooks, its designated writer and an independent reviewer.

| Field | Default | Purpose |
|-------|---------|---------|
| `artifacts_root` | `docs/dev_artifacts` | Root for work items, plans, brainstorms, rca items and the backlog |
| `base_branch` | `auto` | Merge target: origin's HEAD, else `main` |
| `qa_battery` | none | The QA commands Verify requires; `phase-gate.sh verify` fails without it |
| `workflow_output_cap` | none (`/pd:init` writes `2000000`) | Output tokens per workflow run |
| `stage` | `production` | `mvp` or `production`: the bar a work item's reviews hold it to; `/pd:secretary --stage` sets a new item's |
| `floor_checks` | `off` when absent | `on` activates Floor checks in the target project. Initialization does not enroll a managed task tree. |
| `main_read_budget` | unset | Counted read calls per turn the main session may make before the read-budget hook points it at `pd:codebase-explorer` |
| `workitem_token_budget` | unset | Tokens per work item, checked by the Stop hook |

## Running Tests

The test commands are in [commands-reference.md](commands-reference.md). Run them in a throwaway shell, as that page shows (a fresh `HOME`, `ENTITY_DB_PATH` unset), so no test touches your real `~/.claude`.
