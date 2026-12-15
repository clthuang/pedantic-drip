---
last-updated: '2026-12-15T13:08:25Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Architecture Overview

Start with the entry point and the record that controls the next action. A saved request cannot override an existing project or task obligation.

## Top-Level Model

| Entry | Who acts | Authoritative state |
| --- | --- | --- |
| Native Codex via `$secretary` | Codex edits a bounded set of files and runs the agreed check. | The user's request, checkout, current edit and test result. No Full intake or implicit commit. |
| Dynamic Method via `/pd:method` or an eligible Secretary client | The assigned builder integrates the work. An independent reviewer submits their own verdict. | The active Floor assignment, its direct or managed writer, the delivered version and current proof. Only `pd-floor done` completes the task. |
| Full pd via Claude Code | The main session (conductor) handles triage, decisions, phase transitions and commits. Agents return results for the conductor to record. | Committed work-item files under `{pd_artifacts_root}` (default `docs/dev_artifacts/`). `pd-status` derives progress and blockers. |

Outside the opt-in pilot, `/pd:secretary` triages Full requests or refers a specialist. Direct phase commands and `/pd:method` enter their own playbooks. The pilot adds a shared [routing policy](../../plugins/pd/references/secretary-routing.md) for the Codex skill and Claude Code command.

1. `pd-route` reads the checkout and selects a next step. Preview, status and advice end here. A handoff names the owner without starting another client.
2. Only the coordinator can claim a ready action with `pd-continuation begin`, then `check` immediately before acting. It records progress with `checkpoint`, `pause` or `close`. Private continuations live under `~/.claude/pd/secretary/v1/`.
3. On resume, recheck the checkout, limits and current evidence. Reconcile any pending operation before another attempt. A continuation cannot grant approval, increase a budget or renew YOLO.

For Dynamic, `pd-method-brief` identifies the open assignment and writer. A managed record comes from `pd-floor tree show --record`. The parent checks the exact child versions together and keeps valid sibling proof if one part changes. A linked Full item still follows its project gates.

## Component Locations

| Component | Location | Notes |
|-----------|----------|-------|
| Skills | `plugins/pd/skills/{name}/SKILL.md` | |
| Agents | `plugins/pd/agents/{name}.md` | |
| Commands | `plugins/pd/commands/{name}.md` | |
| Codex entry | `plugins/pd/codex/skills/secretary/SKILL.md` | Separate from the Claude skill count |
| Floor | `plugins/pd/floor/` | Task records, checks, hooks and the `pd-floor` CLI |
| Hooks | `plugins/pd/hooks/` | each `.sh` is registered in `hooks.json`; `pre-edit-unicode-guard.py` is a worker its `.sh` wrapper runs |
| Workflows | `plugins/pd/workflows/*.js` | listed under [Workflows](#workflows) |
| Scripts | `plugins/pd/scripts/` | see [api-reference.md](../technical/api-reference.md) |
| References | `plugins/pd/references/` | entry shapes, result schemas, the review call |
| Templates | `plugins/pd/templates/` | README, log, shape, plan, roadmap, retro, and `doc.css` (the stylesheet `pd-html.py` embeds) |

The component counts live in [plugins/pd/README.md](../../plugins/pd/README.md#components), checked by `scripts/check-doc-drift.sh`.

## Stages and Phases

The following phases belong to **Full pd**. Standard uses the full sequence, small combines design and plan review, and express goes from a mini-spec to implementation. Full depth differs from Method task size (`small`, `medium`, `large`). Project stage (`mvp` or `production`) sets the review standard.

```
Clarify (brainstorm | rca) → specify → design → create-plan → implement → verify → finish
```

A work item's README frontmatter holds `phase:`, one of `specify`, `design`, `create-plan`, `implement`, `verify`, `finish`. Clarify happens on a brainstorm or rca item, before the work item exists.

`workflow-transitions` is the contract every stage skill shares:

- **Phase entry:** resolve the work item (argument, branch, or `pd-status`), check out its branch, read the README, `## Now` and the open blockers.
- **Phase exit:** `phase-gate.sh <phase> <work item dir>` passes; set `phase:` to the next phase, append a `phase <from> -> <to>` entry, overwrite `## Now`, commit `<phase>: <summary>`.
- **Backward move:** set `phase:` back and append `phase <from> -> <to> (back)` with `Reason:` and `Invalidates:`.
- **Review call** (`references/review-call.md`): Codex first with one retry unless the user's CLAUDE.md says `**Codex reviewer: DISABLED**`, else the stage's Claude reviewer; one pass, up to three fix cycles against runnable checks, then the user.
- **Workflow runs:** write `run in flight:` to `## Now` before launching; append the `run`, `review`, `qa` and `gate` entries from the result.
- **Goal runs:** `goal: <id> target <phase> session <id>` in `## Now`; the Stop hook decides when the run may stop.

## Workflows

These four Claude Code scripts run within Full pd. The conductor calls them through the relevant stage skill.

| Workflow | Stage | What it does |
|----------|-------|--------------|
| `implement-tasks` | Execute | One `implementer` per plan task in its own worktree; the `merger` lands each after `pd-proof`, per wave the parallel-safe tasks first, then the sequential ones; up to three fix cycles |
| `verify-change` | Verify | The review call beside `qa-executor`, then up to three cycles of a separate fixer and a QA re-run |
| `research-fanout` | Clarify | Researchers, one `advisor` per lens, then `ras-synthesizer` |
| `rca-fanout` | Clarify | One investigator per hypothesis, then a refuter for each supported one |

Each checks `workflow_output_cap` before every agent and returns `stopped: "budget"` with partial results at the cap. Each script pins its result schema, and `references/workflow-results.md` restates it; `test-workflows.mjs` checks they agree.

## Agents

- **Reviewers:** `design-reviewer`, `plan-reviewer`, `code-quality-reviewer` (each preloads its stage skill's `## Review checklist`), `security-reviewer` (finish), `ds-analysis-reviewer`, `ds-code-reviewer`.
- **Workers:** `implementer`, `qa-executor`, `generic-worker`, `documentation-writer`, `ras-synthesizer`.
- **Researchers:** `codebase-explorer`, `documentation-researcher`, `internet-researcher`, `investigation-agent`, `skill-searcher`, `rca-investigator` (the investigator and refuter `rca-fanout` runs).
- **Advisory:** `advisor`.
- **Orchestration:** `merger`, `calvin-runner`, `retro-facilitator`.

Each agent's frontmatter sets its `model:` and `tools:` (and `effort:` where its role requires one); `validate.sh` checks the roles' limits.

## Hooks

Each hook, its trigger and what it does: [README_FOR_DEV.md](../../README_FOR_DEV.md#hooks). They are registered in `plugins/pd/hooks/hooks.json`.

## Design Principles

| Principle | Meaning |
|-----------|---------|
| Clear ownership | Commands and skills guide the caller. Scripts also write records, verify proof and enforce transitions. |
| Check the current record | Compare saved progress with the checkout and the responsible writer before resuming. |
| Checks over prose | Full uses `phase-gate.sh` and `pd-lint`. Floor validates task checks, integration and completion. |
| Bounded recovery | A Full review cap goes to the user. Method preserves failed work for independent assessment. |
| No backward compatibility | Private tooling — delete old code, no shims |
