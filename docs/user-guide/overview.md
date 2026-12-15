---
last-updated: '2026-12-15T13:03:07Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# pd Plugin — Overview

Choose a workflow by what you need to deliver. A one-file correction with a known test can stay in Codex. An assigned Method task gets an independent review. A change that needs sign-off, project QA and a merge belongs in a Full work item.

## What pd Does

| If you need to… | Use | Where to start |
| --- | --- | --- |
| Make a small, reversible edit that follows an existing example | **Native Codex** | Tell Codex the file, expected result, check and stopping point. Use `$secretary` to save a pause. |
| Deliver an assigned outcome that needs investigation or integration | **Dynamic Method** | In the assigned checkout, use `/pd:method` in Claude Code or ask Secretary to resume the assignment on a capable client. |
| Explore an idea, diagnose a bug or take a change through project review and delivery | **Full pd** | In Claude Code, use `/pd:secretary` for triage or start with a [direct command](usage.md#quick-start). |

The optional [Secretary pilot](installation.md#optional-secretary-pilot) can preview a route or recover a pause. Try `$secretary --explain continue` in Codex or `/pd:secretary --explain continue` in Claude Code. Direct commands work without the pilot.

## How the Workflow Fits Together

**Native** ends at your requested result. Codex can leave an edit uncommitted, then run its check in a later session. If the Secretary pilot uncovers a migration or a security change, it stops and explains how to move to Full.

**Dynamic** starts with an open task. Floor enforces the assignment and controls who can record results. One builder owns the outcome, even when the task splits into parts. The builder checks the parts together and an independent reviewer checks the delivered version. A linked Full work item still needs its project reviews, QA and merge decision.

**Full** can start with a brainstorm or root-cause analysis. Once you create a work item, pd tracks it on its own branch. Standard work goes through Criteria, Contracts, Plan, Execute, Verify and Finish. [Small and express](usage.md#the-standard-workflow) shorten that sequence. Each phase has an exit check and a committed record.

## Key Features

The following tools are part of Full pd.

### Tests first, proven per task

Each implementation task gets its own worktree. The merger runs the planned test at the first and latest task commits. At the first commit the tests must load. The reviewer sees which tests already passed or were skipped. At the latest commit, failures, errors, missing tests and new skips block the merge. A task marked `proof: green-only`, such as a refactor, needs the final run only.

### Review and QA in parallel

In standard Verify, a reviewer checks the branch while QA runs the project's `qa_battery`. After one review and up to three rounds of fixes and checks, unresolved blockers come back to you.

### Goal runs

A goal run keeps the main session working toward a target phase. It pauses for decisions, including whether to continue at the token budget.

### Security review at finish

A separate Claude reviewer checks items tagged `risk: security` and changes to sensitive areas such as permissions, data deletion and dependencies. A blocker sends the item back to Verify.

### Retros on a trigger

Full runs a retrospective when the log shows a trigger such as a second backward move, a review limit reached, a cost overrun or a post-merge defect. Otherwise Finish records a note.

### Domain Knowledge

For a data science review without a work item, try `/pd:review-ds-analysis` for methodology or `/pd:review-ds-code` for code.
