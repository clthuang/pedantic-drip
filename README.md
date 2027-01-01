# pd Plugin

pd helps you decide how much process a change needs, check the result and pick up where you left off. Start directly or ask Secretary for a recommendation.

## What It Does

| If you need to… | Choose | Start here |
| --- | --- | --- |
| Fix a typo in one file and run a known check | **Native Codex** | Work directly in Codex. For saved progress, use the optional [Secretary skill](docs/user-guide/installation.md#optional-secretary-pilot). |
| Deliver an assigned task and decide whether to split it | **Dynamic Method** | Run [`/pd:method`](plugins/pd/commands/method.md) in Claude Code on an open Floor assignment. |
| Agree on requirements, review a plan and take a change through merge | **Full pd** | In Claude Code, use `/pd:secretary` for intake or start with `/pd:create-workitem`. |

**Secretary is optional.** In Claude Code, a plain `/pd:secretary` request starts Full triage. Ask for a preview, a new goal, a specific workflow or a continuation to try the routing pilot. If the current client lacks the right tools or authority, Secretary tells you who can continue.

**Floor** is the set of checks that enforces a task's allowed files, acceptance cases and completion rules. Dynamic Method uses it. Enabling Floor is a separate project decision. [See how checks and task records work](README_FOR_DEV.md#hooks).

## Installation

For the Claude Code plugin, install Git, `jq`, `uv` and **Python 3.14 or newer**. If a project pins an older version, pd's hooks use the `python3` from Homebrew, `/usr/local/bin` or `/usr/bin` when that one is new enough. If the Floor guard cannot start, Claude Code blocks `Write`, `Edit` and `NotebookEdit` even with Floor disabled. The [installation guide](docs/user-guide/installation.md) also covers updates, optional tools and the separate Codex setup.

In Claude Code, install from the release channel.

```text
/plugin marketplace add clthuang/pedantic-drip#stable
/plugin install pd@pedantic-drip-marketplace
```

For a new Full project, run `/pd:init` once. Review the proposed settings, including `worktree.baseRef: "head"`, and set `qa_battery` before Verify. Projects using the old `docs/features/` layout should use `/pd:adopt`. [Check the setup](docs/user-guide/installation.md#check-it-works).

## Try Secretary in a fresh session

Ask for a preview from the same checkout and home directory where you paused.

| Client | Preview only | Resume |
| --- | --- | --- |
| Codex with the linked skill | `$secretary --explain continue` | `$secretary continue` |
| Claude Code with pd | `/pd:secretary --explain continue` | `/pd:secretary --resume` |

A preview leaves the project and saved work unchanged. A resume checks the current files, outstanding operations and earlier limits before acting. It never renews YOLO or grants merge permission. See [how to pause and resume](docs/user-guide/usage.md#resume-with-secretary).

## Quick Start

For a new Full work item in Claude Code, choose **one** entry.

```text
/pd:secretary "add email validation to the signup form"
```

Or create the item directly with `/pd:create-workitem "add email validation"`. The standard path starts at Criteria. If the problem still needs investigation, start with `/pd:brainstorm` or `/pd:root-cause-analysis` and promote its result with `/pd:create-workitem "<title>" --from <source>`.

## Workflow

```mermaid
flowchart TD
    S{"Optional Secretary routing"} -->|Local edit| N["Native Codex · edit and check"]
    S -->|Assigned task| D["Dynamic Method · inspect Floor record"]
    S -->|Formal work| F["Full pd · find or create work item"]
    S -->|Missing authority or evidence| H["Stop or hand off"]
    D --> P{"Independent responsibilities?"}
    P -->|If useful and permitted| C["Split and check the combined result"]
    P -->|Otherwise| B["Keep one task"]
    C --> R["Independent review on the delivered revision"]
    B --> R
    F -->|Standard depth| W["Criteria → Contracts → Plan"]
    W --> V["Execute → Verify → Finish"]
```

A preview ends after the explanation. Only an authorized request can start work. Resume returns to the next permitted step, and direct commands stay available.

### Native Codex

For a known correction, name the file, expected change, test and stopping point. For example, ask Codex to fix a label, run the existing UI test and leave the change uncommitted. The [pause and resume example](docs/user-guide/usage.md#resume-with-secretary) shows how to split that work across two sessions.

### Dynamic Method

The builder checks the agreed outcome, example, allowed files and budget with the parent. One builder owns integration. A separate reviewer checks the exact delivery. Split only when the parts can be checked independently and the parent can also verify their interaction. Add a specialist when that responsibility needs a separate owner.

After code review, the builder can try up to three fixes against the checks, unless the task rules stop work sooner. At the limit, an independent assessor considers a split, redesign or change of approach. Only one permitted action can proceed, without resetting the budget. Finishing a Floor task leaves project review and merge rules in place. [Method guide](plugins/pd/references/workflow-method.md)

### Full pd

Full has three **depths**. These are separate from the choice of workflow and from the project's `mvp` or `production` stage.

- **Standard** follows the stages below. Security and migration work require standard depth. At production, triage also chooses standard for unfamiliar areas, hard-to-state outcomes and changes above `many_files` (default 10).
- **Small** combines design and planning in one sitting with a joint review. The default estimate is at most three tasks.
- **Express** uses an existing pattern and a single proving command. A mini-spec replaces Criteria, Contracts and Plan. Verify still runs the proof and project QA. Skipping the optional code review requires a recorded reason.

| Stage | Settles | Writes |
|-------|---------|--------|
| 1 · Clarify (if needed) | Is this the right problem? | a brainstorm PRD or an RCA report |
| 2 · Criteria | What counts as done | `shape.md` `## Requirements` |
| 3 · Contracts | What crosses each module boundary | `shape.md` `## Design` |
| 4 · Plan | Task order, and what proves each task | `plan.md` `## Plan` |
| 5 · Execute | Does the code meet each contract? | code, one branch per task, merged wave by wave |
| 6 · Verify | Does the whole change hold together? | review and QA entries in `log.md` |
| 7 · Finish | Is the work ready to merge? | documentation, metrics and a retrospective when triggered |

At Contracts, Plan and Verify, the review call gets one pass and up to three rounds of fixes against checks. Any remaining blocker goes back to you.

[Detailed workflow diagram](docs/workflow-canonical.mmd) · [Running each phase](docs/user-guide/usage.md#the-standard-workflow)

## Commands

### Workflow commands

| Command | Purpose |
|---------|---------|
| `/pd:secretary` | Triage a request. Use `--explain` for a preview, `--resume` to recover work or `--workflow` with `native`, `dynamic` or `full` for a preference. `--stage mvp\|production` selects the stage for a new item. `--yolo` requires confirmation. |
| `/pd:brainstorm [topic]` | Explore an idea into an evidence-backed PRD |
| `/pd:root-cause-analysis` | Find all root causes of a bug or failure |
| `/pd:create-workitem <title>` | Create a work item and its branch, or promote a brainstorm, RCA or backlog item |
| `/pd:specify` | Write the criteria in `shape.md`, then sign them off |
| `/pd:design` | Write the contracts and architecture in `shape.md` |
| `/pd:create-plan` | Write the ordered tasks and test cases in `plan.md` |
| `/pd:implement` | Run the plan, one task per worktree |
| [`/pd:method`](plugins/pd/commands/method.md) | Deliver an assigned Floor task with one builder and an independent reviewer. Add specialists as needed. |
| `/pd:verify` | Review the whole change beside QA, then fix |
| `/pd:finish-workitem` | Security review if needed, docs, metrics, retro if triggered, merge into the base branch |
| `/pd:abandon-workitem` | Mark a work item abandoned, with your reason, and offer to delete its branch |
| `/pd:wrap-up` | Commit work in progress and write a handoff before ending the session |

### Setup and upkeep

| Command | Purpose |
|---------|---------|
| `/pd:init` | Set a project up for pd |
| `/pd:adopt` | Migrate a project from an older pd |
| `/pd:add-to-backlog <idea>` | Add a line to the backlog |
| `/pd:retrospect` | Run a retrospective for a work item |
| `/pd:generate-docs` | Scaffold or update `docs/user-guide/`, `docs/dev-guide/` and `docs/technical/` |

### Tools you can use independently

| Command | Purpose |
|---------|---------|
| `/pd:create-specialist-team` | Assemble a temporary team of specialist agents for a complex task |
| `/pd:subagent-ras` | Research, analyze and summarize a topic with parallel agents |
| `/pd:init-ds-project <name>` | Scaffold a data science project |
| `/pd:review-ds-analysis <file>` | Review a data analysis for statistical pitfalls |
| `/pd:review-ds-code <file>` | Review data science Python for anti-patterns |

## Where State Lives

Secretary saves private continuation records in `~/.claude/pd/secretary/v1/`. Dynamic work uses the assigned Floor record. Full keeps project history in Git. A private pause never substitutes for a project approval. [Records and their owners](docs/technical/workflow-artifacts.md)

```
docs/dev_artifacts/            # artifacts_root in .claude/pd.local.md, set by /pd:init
├── workitems/<id>/            # id: <date>-<slug>
│   ├── README.md              # status, phase, mode (the depth), and ## Now: the work in progress
│   ├── log.md                 # history: decisions, reviews, QA, metrics; added to, never rewritten
│   ├── shape.md               # ## Requirements, then ## Design
│   ├── plan.md                # ## Plan
│   └── retro.md               # only when log.md records a retro trigger
├── brainstorms/               # from /pd:brainstorm
├── rca/                       # from /pd:root-cause-analysis
├── plans/                     # multi-item plans and their roadmaps
└── backlog.md                 # one line per idea
```

## Reference

The Claude plugin includes 23 commands, 20 skills and 21 agents. Commands and agents load these skills. The optional Codex Secretary skill is installed separately.
- **Stage playbooks:** brainstorming, root-cause-analysis, specifying, designing, planning, implementing, verifying, finishing-branch, retrospecting, and workflow-transitions, the contract they share.
- **Other skills:** systematic-debugging, researching, updating-docs, writing-skills, creating-specialist-teams, and domain knowledge for data science.
- **Agents:** listed in [plugins/pd/README.md](plugins/pd/README.md#agents).

## For Developers

See [README_FOR_DEV.md](./README_FOR_DEV.md) for component authoring, architecture, validation and releases.
