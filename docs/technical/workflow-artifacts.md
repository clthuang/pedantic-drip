---
last-updated: '2026-12-15T13:12:06Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Workflow Artifacts

Full pd commits project decisions and phase history. Native uses the checkout and an existing check. Dynamic uses the assigned Floor record and versioned evidence. A [Secretary continuation](../../plugins/pd/references/secretary-routing.md) preserves the requested limit and next step independently of these records.

## Per-Work-Item Directory

`{pd_artifacts_root}/workitems/<id>/` (default root `docs/dev_artifacts`), where `<id>` is `YYYY-MM-DD-slug`. The [templates](../../plugins/pd/templates/README.md) and [entry formats](../../plugins/pd/references/log-entries.md) describe Full work items.

| File | Written by | Holds |
|------|-----------|-------|
| `README.md` | `pd-new`, then every stage | Frontmatter (`id`, `type`, `title`, `status`, `phase`, `mode`, `stage`, `origin`, `branch`, `risk`, `issue`) and `## Now`, overwritten, never appended |
| `log.md` | every stage | Append-only entries: `decision`, `phase`, `review`, `qa`, `gate`, `run`, `handoff`, `replan`, `metrics`, `defect`, `note`, `capped` |
| `shape.md` | specify (`## Requirements`), design (`## Design`) | B-numbered expectations; then the architecture diagram, contracts pinned once, decisions, risks and test strategy. Express: a mini-spec with one task block |
| `plan.md` | create-plan (standard and small) | `from_shape:` frontmatter (`git hash-object shape.md` when the plan was derived; `pd-lint` fails a stale one), then `## Plan`: waves of task blocks, each with its contract, files, `uses:`, proving command, JUnit path and test cases |
| `retro.md` | retrospecting (finish) | Only when `log.md` records a retro trigger |

The conductor commits `goal:` and `run in flight:` markers in `## Now` when applicable. For Verify, the reviewed commit follows the run marker. The latest `qa` entry names the tested commit, which can advance after fixes. On resumed execution, read every `run implement-tasks` entry for the task evidence.

An optional Method handoff adds a single-line `Method:` JSON checkpoint below `Next:` in a `handoff` entry. The [checkpoint reader](../../plugins/pd/scripts/method_handoff.py) can propose linked README and log changes. The conductor verifies the pre-write commit and both file digests before publishing. A checkpoint links to the original proof and decisions.

## Other Items

| Path | Made by | Holds |
|------|---------|-------|
| `plans/<id>.md` | `pd-new plan` | A multi-item plan: `pd-new` writes the frontmatter, `## Now`, `## Links` and `## Log`; the `roadmap:` frontmatter follows `templates/plan-roadmap.md` |
| `brainstorms/<id>.md` | `pd-new brainstorm` | A PRD, with its `## Log` |
| `rca/<id>.md` | `pd-new rca` | A root-cause report, with its `## Log` |
| `backlog.md` | `pd-new backlog` | One line per idea; `pd-lint --archive` moves ticked lines to `backlog-archive.md` |

## Task and continuation records

| Location | Ownership and lifetime |
| --- | --- |
| `{pd_artifacts_root}/workitems/<task-id>/task.md` | Direct Floor assignment record. For managed tasks the editable file is a projection. Use `pd-floor tree show --record` for current bytes. |
| `~/.claude/pd/floor/<key>/` | Floor observations in `facts.jsonl`, pending receipts and the managed registry in `task-trees.json`. An independent reviewer submits their own result against the current inputs. |
| `~/.claude/pd/secretary/v1/<key>/<id>.json` | Only the coordinator updates the private continuation. It keeps the goal, scope, stopping point, operation and recent evidence references. Closing leaves a closed ID. |
| `~/.claude/pd/gate/` | Local session controls, including YOLO and read counts, plus per-work-item token totals. These permissions do not travel with a continuation. |

Floor and Secretary derive `<key>` from the first 16 hexadecimal digits of the SHA-256 of the absolute Git common directory path. A continuation also checks checkout and branch identity. A different home or clone can inspect project evidence only. Keep private state out of committed handoffs.

## Checks

- **`phase-gate.sh <phase> <work item dir> [--express]`** — what each phase hands down: artifacts, sections, the design's diagram and test strategy, duplicate contract blocks, and the `log.md` entries the phase owes. Runs no agent.
- **`pd-lint`** — the artifact rules, run on staged items by the commit hook; it re-runs the gates for every phase a work item has passed, except the verify gate on a done or abandoned work item. An express work item runs the mini-spec check in place of the specify, design and create-plan gates.

## Generated, Never Committed

- `docs/_html/` — `pd-html.py` renders.
- `agent_sandbox/` — private Verify snapshots, QA output, JUnit copies under `junit/` and scratch work.
- `.claude/worktrees/` — task worktrees; `pd-worktrees` removes them after each run, and `pd-status` lists any left over.

Work items from before thin pd keep their original layouts until `/pd:adopt` migrates the project.
