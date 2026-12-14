# How work enters pd and where its history lives

Review of the original workflow at `e66601401e16981aca1e168e9b2d4b3cc03c50e7`. Paths in the inventory start at the configured `artifacts_root`, normally `docs/dev_artifacts/`. A work item directory is `workitems/<id>/`. The original workflow has fixed phases once an item enters delivery. Its intake, depth and exit vary.

## Findings in order of impact

1. **High · An answer can be mistaken for approval.** The [Criteria rule](../../../../plugins/pd/skills/specifying/SKILL.md#L16) calls for sign-off. The [gate](../../../../plugins/pd/scripts/phase-gate.sh#L87) accepts the presence of a user answer, including “No.” It also has no comparison to the current requirements revision. A replacement agent could start work after a refusal or a rewrite. Require an affirmative ruling with authority and the exact criteria it covers.
2. **Medium · Promotion can hide the original request.** [Backlog promotion](../../../../plugins/pd/scripts/pd-new#L102) replaces the whole line, including its description and any `(from: …)` reference. A reader of the latest files can lose the connection to the earlier item or finding. Preserve an address for the original line at its committed revision. A [roadmap promotion](../../../../plugins/pd/scripts/pd-new#L152) updates membership, while the new item needs a separate link back to find the plan easily.
3. **Medium · A green link check can lead to the wrong evidence.** [Link checking](../../../../plugins/pd/scripts/pd-lint#L190) drops fragments and checks local file existence in `## Links`. A deleted section, a revised decision and an unavailable receipt in a prose paragraph can pass unnoticed. Resolve the named section and revision when a decision or proof relies on it.

The [fixture results](#what-was-checked) establish these boundaries. They do not establish that a real delivery was approved in error.

## Intake and routing

```mermaid
flowchart TD
    Request["Request or direct command"] --> Route{"What is already known?"}
    Route -->|Question or review| Advice["Investigation or specialist reply"]
    Route -->|Idea| Idea["Brainstorm with PRD"]
    Route -->|Unexplained bug| Cause["Root cause report"]
    Route -->|Later| Backlog["Backlog line"]
    Route -->|Feature or known fix| Create["Create work item"]
    Route -->|Existing item| Resume["Read status and resume"]
    Idea -->|Several deliveries| Roadmap["Roadmap with dependencies"]
    Idea -->|One delivery| Create
    Idea -->|Park or drop| Stop["Record outcome"]
    Cause -->|Fix| Create
    Cause -->|Defer| Backlog
    Backlog -->|Promote| Create
    Roadmap -->|Ready item| Create
    Create --> Depth{"Work item depth"}
    Depth -->|Standard or small| Shape["Requirements, design and plan"]
    Depth -->|Express| Mini["Mini-spec with one task"]
    Shape --> Work["Implement"]
    Mini --> Work
    Work --> Verify["Verify"]
    Verify --> Finish["Finish and record follow-ups"]
    Finish -->|Further work| Backlog
```

[Secretary](../../../../plugins/pd/commands/secretary.md#L12) classifies requests. Direct commands enter at their own step. The diagram shows the forward path. A resumed item continues at its recorded phase. A failed assumption can send it back.

| Incoming work | First durable record and owner | Disposition and evidence |
| --- | --- | --- |
| Unclear idea | The conductor creates `brainstorms/<id>.md`, asks about problem, user, measurable success, constraints and prior attempts. Research is optional. | The **PRD is the body**. It covers goals, stories, boundaries, evidence, assumptions and open questions. Promote one item, create a multi-item roadmap, park with a reopening condition, or abandon with a ruling. [Brainstorm](../../../../plugins/pd/skills/brainstorming/SKILL.md#L14) |
| Bug with unknown cause | The conductor opens `rca/<id>.md`. Record symptoms, reproduction, hypotheses, investigation and refutation, causes and recommendations. | Promote a fix at the appropriate depth or defer recommendations to backlog. Record the destination and close the report. These two clarification routes have item lint and no phase exit gate. [Root cause](../../../../plugins/pd/skills/root-cause-analysis/SKILL.md#L32) |
| Feature or known fix | [Create work item](../../../../plugins/pd/commands/create-workitem.md#L8) runs `pd-new workitem`. A long request gets a short title and a quoted first log note. | Commit README and log on the item branch. A direct request entering Specify still gets problem and success questions. A known fix can enter express or standard. [Specify](../../../../plugins/pd/skills/specifying/SKILL.md#L12) |
| Later work or follow-up | [Backlog](../../../../plugins/pd/commands/add-to-backlog.md#L8) commits a dated line in `backlog.md` with an optional source item. | `--from backlog#<id>` ticks it and sets the destination's origin. [Archive](../../../../plugins/pd/scripts/pd-lint#L639) moves ticked lines to `backlog-archive.md`. |
| Several deliveries | The conductor creates `plans/<id>.md` with the source and reasoning, then fills the [roadmap](../../../../plugins/pd/templates/plan-roadmap.md#L6). | `--plan` replaces a planned slug with a work item. Keep `after` dependencies, drop with a reason, replan at finish. [Lint](../../../../plugins/pd/scripts/pd-lint#L477) checks membership and cycles. [Status](../../../../plugins/pd/scripts/pd-status#L43) computes progress and flags dependencies on dropped work. |
| Existing item | Resolve the explicit id, then the checked-out item branch, then active items. Read README, next step and blockers. | Continue on its branch. Ambiguity goes to the owner. [Phase entry](../../../../plugins/pd/skills/workflow-transitions/SKILL.md#L17) |
| Question, investigation or specialist review | Secretary can route directly to a specialist or ask an investigator before deciding. | A reply can end the request without a work item. Findings that become work need an explicit capture or promotion. [Direct routes](../../../../plugins/pd/commands/secretary.md#L33) |

**Three independent choices affect the record.**

- **Depth** controls how much is written. Standard has distinct design and plan reviews. Small normally means at most three tasks, retains both artifacts and records both phases after [one joint review](../../../../plugins/pd/skills/designing/SKILL.md#L23). Express cites a known example and embeds one task and proof command in the [mini-spec](../../../../plugins/pd/skills/specifying/SKILL.md#L41). It starts at Implement, skips Criteria sign-off, and can omit code review with a logged reason. QA remains.
- **Stage** sets the review standard. [Triage](../../../../plugins/pd/commands/secretary.md#L19) names security and migrations as the mandatory standard-depth triggers at MVP. Production also names broad changes, unfamiliar areas and hard-to-state outcomes. MVP can name [deferred edge cases](../../../../plugins/pd/skills/specifying/SKILL.md#L53) for later tracking. A newly discovered risk can force a [backward move](../../../../plugins/pd/skills/verifying/SKILL.md#L33).
- **Authority and session** determine who may decide. A goal or pending run lives in `## Now`. In [YOLO or print mode](../../../../plugins/pd/skills/workflow-transitions/SKILL.md#L43), delegated decisions record session, stage, pros and cons, trade-off, implications and premortem. Hard stops retain their own rules. Promotion moves the current goal by instruction. [Creation](../../../../plugins/pd/scripts/pd-new#L160) alone writes the initial files and optional tracker reference.

## Documentation inventory

The [conductor](../../../../plugins/pd/skills/workflow-transitions/SKILL.md#L8) writes the shared state. Workers return evidence. A local report, temporary branch or session marker alone cannot tell another clone what happened.

| Information | Authoritative location and update event | Reader and check |
| --- | --- | --- |
| Configuration | `.claude/pd.local.md` selects paths, stage, QA and budgets. [Init](../../../../plugins/pd/commands/init.md#L16) confirms proposals. | Commands resolve project paths. Optional [GitHub tracking](../../../../plugins/pd/scripts/pd-new#L67) applies to plans and work items. Goal runs can leave the issue pending. |
| Current position | Work item `README.md` frontmatter owns status, phase, mode, stage, branch and risks as applicable. Replace `## Now` and maintain `## Links`. Single-file items keep their own frontmatter, body, Now and final Log. | [Lint](../../../../plugins/pd/scripts/pd-lint#L209) restricts the work item README to those two sections. [Session start](../../../../plugins/pd/hooks/pd-session-start.sh#L43) selects a subset of [computed status](../../../../plugins/pd/scripts/pd-status#L128). |
| History and authority | Append to `log.md` or the single file's `## Log`. [Entries](../../../../plugins/pd/references/log-entries.md#L5) have dated references. Quote user answers. Link later closures to findings. | [Lint](../../../../plugins/pd/scripts/pd-lint#L388) checks kinds, disambiguation, delegated answer fields and cited commits. Append-only history is also an authoring rule. |
| Acceptance | `shape.md` under `## Requirements` holds scope, observable `B<n>` expectations and deferrals. The log records clarification review outcomes and the ruling. [Review ledger](../../../../plugins/pd/skills/specifying/SKILL.md#L23) lives in local scratch space. | [Specify gate](../../../../plugins/pd/scripts/phase-gate.sh#L217) checks syntax and the decision form. Express uses its own check. |
| Design | [Design](../../../../plugins/pd/skills/designing/SKILL.md#L14) appends `## Design` to the same shape. Architecture points to contracts, tests and risks. Record the review in the log. | [Gate](../../../../plugins/pd/scripts/phase-gate.sh#L241) checks sections, a Mermaid block, test strategy and duplicate blocks. Review judges the substance. |
| Execution plan | [Planning](../../../../plugins/pd/skills/planning/SKILL.md#L13) writes `plan.md` with waves, dependencies, files, cases and proving commands. It records `from_shape`. | [Lint](../../../../plugins/pd/scripts/pd-lint#L284) checks shape freshness, case coverage, task fields and parallel conflicts. A roadmap orders items. This plan orders tasks within one item. |
| Delivery | Commit the in-flight marker before a run. Append merged task results, branch, case-to-test map, initial passes, skips, runs and cost. Clear the marker and commit. | [Implementation](../../../../plugins/pd/skills/implementing/SKILL.md#L14) resumes from branches and recorded results. [Gate](../../../../plugins/pd/scripts/phase-gate.sh#L116) checks merged proof lines. Verify consumes the case maps. |
| Review and QA | [Verify](../../../../plugins/pd/skills/verifying/SKILL.md#L21) records version, review, QA commands, gaps, issues, fixes, rejected findings and closures. | [Gate](../../../../plugins/pd/scripts/phase-gate.sh#L179) checks the latest QA against configured commands and affected files, open blockers and risk signals. A previous pass can become stale. |
| Interruptions and corrections | [Wrap-up](../../../../plugins/pd/commands/wrap-up.md#L11) updates Now and appends a handoff. Backward moves name the reason and invalidated work. [Caps](../../../../plugins/pd/references/log-entries.md#L162) preserve deferred work, follow-ups, decisions and assumptions. | The next conductor recovers from files, resolves pending decisions and rechecks affected evidence. [Abandonment](../../../../plugins/pd/commands/abandon-workitem.md#L10) records a reason and updates roadmap membership. |
| Completion and learning | [Finish](../../../../plugins/pd/skills/finishing-branch/SKILL.md#L14) records applicable security review, metrics, probe rulings, MVP backlog references, replan and a triggered `retro.md` or finish note. Close the item before merge. | [Finish gate](../../../../plugins/pd/scripts/phase-gate.sh#L226) and [done lint](../../../../plugins/pd/scripts/pd-lint#L428) check different obligations. A later defect can trigger a [post-merge retro](../../../../plugins/pd/skills/retrospecting/SKILL.md#L10). |
| Durable reference material | [Documentation sync](../../../../plugins/pd/skills/updating-docs/SKILL.md#L19) publishes lasting decisions or architecture to technical docs linked to the artifact. [Project guides](../../../../plugins/pd/commands/generate-docs.md#L7) are a separate surface. | [Markdown](../../../../plugins/pd/references/doc-format.md#L5) is versioned. Generated HTML is disposable. Raw QA reports and session files need a durable finding or result in the item. |

At phase exit the conductor runs the gate, updates state and history, then commits them with the artifacts. The [Claude commit hook](../../../../plugins/pd/hooks/pd-commit-lint.sh#L16) invokes staged lint for recognised commits. [Lint](../../../../plugins/pd/scripts/pd-lint#L366) reruns earlier phase checks with exceptions for express and closed work. This is narrower than a guarantee that every client ran every gate.

## What was checked

**Real chain.** Read the [original brainstorm's promotion](../../brainstorms/2026-12-01-recursive-goal-aligned-problem-solving.md#L440), [roadmap membership](../../plans/2026-12-02-principle-driven-problem-solving-every.md#L25), [work item links](../../workitems/2026-12-10-method-probes-gate-the-trial/README.md#links), [requirements](../../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#requirements), [plan](../../workitems/2026-12-10-method-probes-gate-the-trial/plan.md#plan) and [event history](../../workitems/2026-12-10-method-probes-gate-the-trial/log.md). At the reviewed revision `pd-status` lists this item in Verify. The roadmap's computed next ready item is `principles-method-for-every-task`. Its [reopened README](../../workitems/2026-12-02-principles-method-for-every-task/README.md#L5) explains why a historical merge alone cannot determine current readiness.

**Observed drift.** Linting that unchanged [work item](../../workitems/2026-12-10-method-probes-gate-the-trial/README.md) produced ten errors. The [plan](../../workitems/2026-12-10-method-probes-gate-the-trial/plan.md#L2) names shape blob `f0f59205` while Git reports `207541b9`. The [log](../../workitems/2026-12-10-method-probes-gate-the-trial/log.md#L335) has three invalid suffixes, four duplicate minute references and two decision-format errors. These findings show why a reader should inspect the reference and its target before using a prior result. The review left both files unchanged.

**Isolated observations.** Used a disposable local repository with tracking publication disabled. Each row describes a reproducible comparison using the scripts at the review revision.

| Exercise | Observed result |
| --- | --- |
| Create a brainstorm and a plan with `--from`, add a planned slug, then create the item with `--plan` | The plan retained its source and gained the item. The item started with README and log, no origin and no task record. |
| Capture a backlog line with `--from workitems/<id>`, then promote by backlog id | The new line named the destination. The old title and source disappeared from that line. |
| Add a link to `log.md#missing-heading` under Links, then change the destination to a missing file | `pd-lint` returned 0 for the absent heading and 1 for the absent file. |
| Give Specify one valid expectation, first without a ruling, then with a user answer of “No.” | `phase-gate.sh specify` refused the first and passed the second. This is a gate result only. |

Fresh local checks passed for `pd-new --self-test` (32), `pd-status --self-test` (18), `pd-lint --self-test` (96) and `test-phase-gate.sh` (39 phase fixtures). No live Method qualification sessions were involved.
