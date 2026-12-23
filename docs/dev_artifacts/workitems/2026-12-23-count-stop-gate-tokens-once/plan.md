---
from_shape: f6588bd3129f845ad3da57a241b4ff07b186caa6
---
# Plan: Count Stop gate tokens once and stop hiding failures

## Plan

**The problem.** Three places in pd mislead whoever reads them: the Stop gate counts one API response's tokens two to three and a half times, the research and root-cause runs drop agents that never answered, and session start hides a failed `pd-status`. A fourth, the Unicode guard, warns where nobody reads it. Each task fixes one.

Terms every task shares:

- **No new or renamed pytest test id.** Each case goes inside a test that exists: a bash suite's own checks, or the node suite's `check`. The merger's proof then sees one wrapper test go red and green, and the suite prints each failed case by name. Cases marked "holds today" guard behaviour today's code already has, so they needn't fail at the first commit (C4 and C5 do, but only through the totals earlier cases leave). Every other case must be among the failures there, and the report lists them.
- **Drafts to read, not to apply blindly:** the audit's patches, `agent_sandbox/2026-12-22/harness-audit-opus-5-6/diffs/` in the main checkout (the first path `git worktree list` prints; a task's worktree doesn't have them): 01 Stop gate, 07 fan-outs, 08 Unicode guard, 09 session start. The contract and the cases win where they differ. Known differences, not a full list: patch 01 keeps `max(total, counted)`, which GateState rejects. Patch 09 puts lines between a comment and `summary=$(`, which StatusSummary forbids, and keeps what a failed `pd-status` printed. Patch 07 has neither the report template nor the full reports. Patch 08 must delete its files, not empty them.

### Wave 1

#### Task 1: the Stop gate counts each response once and follows the total [parallel-safe]
- contract: shape.md ## Design, ResponseUsage and GateState
- files: plugins/pd/hooks/pd-stop-gate.sh, plugins/pd/hooks/tests/test-pd-stop-gate.sh
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/hooks/tests/test_pd_stop_gate_goals.py --junitxml=agent_sandbox/junit/task-1.xml`
- junit: agent_sandbox/junit/task-1.xml
- test cases:
  - C1 [B1] (fixture: the suite's repo A, 200 tokens charged): given one response, the same message id and request id, on three lines: input 10 and output 1 in the main transcript, input 4 and output 5 in the main transcript, input 4, output 5 and cache write 2 in the subagent's, expect 217 charged in all (10 + 5 + 2). Every line would give 231, a count per file 226, the largest single line 211.
  - C2 [B1] (fixture: after C1): given one more line of that response with input 10 and output 9, expect 221.
  - C3 [B2] (fixture: after C2): given the session's saved `counted` raised to 1,000,000, expect the stop to charge nothing and save the transcripts' real total; then given a new 30-token response, expect 251.
  - C4 [B3] (fixture: after C3; holds today): given the main transcript and its subagents folder moved away, expect the stop to charge nothing and leave `counted` as it was; then given them back unchanged, expect still 251.
  - C5 [B1] (fixture: after C4; holds today): given six lines of 7 tokens each: two identical ones with a request id and no message id, two identical ones with a message id and no request id, and two that share a message id and have different request ids, expect 293: each counts by itself.

#### Task 2: session start says when `pd-status` fails [parallel-safe]
- contract: shape.md ## Design, StatusSummary
- files: plugins/pd/hooks/pd-session-start.sh, plugins/pd/hooks/tests/test-pd-session-start.sh
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_pd_status_leftovers.py --junitxml=agent_sandbox/junit/task-2.xml`
- junit: agent_sandbox/junit/task-2.xml
- test cases:
  - C6 [B7] (fixture: a copy of the plugin's `hooks/` and `scripts/` whose `pd-status` prints an "Items" section with one active item, then exits 1): given an adopted project and source `compact`, expect the context to hold "pd-status failed (exit 1)", "unknown, not empty", the full path of that copy's `pd-status`, `pd_artifacts_root` and `pd_base_branch`; expect neither the printed item nor the "active and blocked items" heading; expect the hook to exit 0.
  - C7 [B7] (fixture: the suite's adopted project with an active item; holds today): given the real `pd-status`, expect the active item in the context and no "pd-status failed".

#### Task 3: the fan-outs name agents that returned nothing [parallel-safe]
- contract: shape.md ## Design, FanoutResult
- files: plugins/pd/workflows/rca-fanout.js, plugins/pd/workflows/research-fanout.js, plugins/pd/references/workflow-results.md, plugins/pd/workflows/tests/test-workflows.mjs, plugins/pd/skills/root-cause-analysis/SKILL.md, plugins/pd/skills/root-cause-analysis/references/rca-report-template.md, plugins/pd/skills/brainstorming/SKILL.md
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/workflows/tests/test_workflows_node.py --junitxml=agent_sandbox/junit/task-3.xml`
- junit: agent_sandbox/junit/task-3.xml
- test cases:
  - C8 [B4] (fake: the suite's stubbed agents): given `research-fanout` where `web` and `synthesize` return nothing and `skills` answers with an empty list, expect `unanswered` to hold exactly those two and `findings` to hold the other agents' raw claims; given every agent answering, expect `[]`.
  - C9 [B4] (fake: the suite's stubbed budget): given a cap that the three researchers use up, expect `stopped` "budget" and `unanswered` to hold `synthesize`, which never started.
  - C10 [B4, B5] (fake: the suite's stubbed agents): given `rca-fanout` with two hypotheses where `investigate:2` and `refute:1` return nothing, expect one finding, cause 1, with verdict `unchecked` and the investigator's evidence, and `unanswered` to hold exactly those two labels, not `refute:2`, which nobody needed; given a cap that the investigators use up, expect every supported cause as `unchecked` and its `refute:<n>` in `unanswered`; given every agent answering, one hypothesis unsupported, expect `[]`.
  - C11 [B4, B5] (fixture: none): given each script's result, expect its fields to equal both its `RESULT` and the fan-out block in `workflow-results.md`, `unanswered` included; given `rca-fanout`'s `RESULT`, expect its verdict enum to be exactly `survived`, `refuted`, `unchecked`, and the `verdict` bullet of `workflow-results.md` to name exactly those three.
  - C13 [B8] (fixture: none): given step 5 of the root-cause-analysis skill, expect it to name "hypotheses explored" as the place, one report per label, `investigate:<n>` with "untested", and `refute:<n>` with "unchecked", not also untested, and not a root cause unless checked; given the report template, expect "Untested" and "Unchecked" among its verdicts; given the "Around the run" bullet of the brainstorming skill, expect it to name the Research Summary as the place, one report per label, a source or lens label with "not covered", and `synthesize` with "not merged". Each check looks for the label and its word within that step or bullet only.

#### Task 4: remove the Unicode guard [parallel-safe]
- contract: shape.md ## Design, HookList; the lines to change are in "Surfaces of the removal"
- files: plugins/pd/hooks/pre-edit-unicode-guard.sh, plugins/pd/hooks/pre-edit-unicode-guard.py, plugins/pd/hooks/tests/test_pre_edit_unicode_guard.py, plugins/pd/hooks/hooks.json, plugins/pd/README.md, README_FOR_DEV.md, docs/technical/architecture.md, docs/dev-guide/architecture-overview.md, docs/dev-guide/hook-development.md
- uses: none
- proof: green-only (refactor)
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_registration_docs.py --junitxml=agent_sandbox/junit/task-4.xml`
- junit: agent_sandbox/junit/task-4.xml
- test cases:
  - C12 [B6] (fixture: none): given `hooks.json`, expect the README's hook count to equal the number of distinct commands (`test_c5`), and the drift check to find every hook on disk registered and every registered hook on disk (`test_c7`). Both tests exist today. Both hold today, so the task is proven done by the removal scan in shape.md: its author runs it before reporting and gives its empty output, and the conductor runs it again at Verify.

### Before Verify, by the conductor

Committed before QA, because an edit after QA makes the gate ask for another run.

1. **The test inventory** (contract CiReference): `scripts/ci_report.py`, the constant and its comment, once every task is merged. As `docs/dev-guide/ci-one-minute-trial.md` asks, first save the ending series' report beside the item's other local files, compare the two inventories by id (only the guard's 8 may be gone) and record both in `log.md`.
2. **`CHANGELOG.md`, `[Unreleased]`:** the token count, and that a budget set from the old count is now two to three and a half times as loose; this repository's own budget; the fan-out field, the new verdict and what the two skills report; the session-start line; the guard's removal.
3. **The budget** (contract TokenBudget), last: `.claude/pd.local.md`, the value and its comment. This item runs without a `goal:` line, so the installed gate's old count can't stop it.

### Verify

1. **The battery:** `bash scripts/test-all.sh`, through `verify-change` as usual.
2. **The agreements across files:** the conductor runs each command in shape.md's table of that name, and writes its result in a `gate` entry. Each must give the result stated for after the change.

### After finish

The owner is asked before the pull request, the merge and the release. The release must be installed before the next goal run, because the installed 9.1.0 gate would hold the old count against the new budget.

### Undo

Every task is its own merge commit and none depends on data it changed. Reverting Task 1 leaves saved counts lower than the old rule's, so the next stop of a resumed session charges the difference once. Revert the budget commit with it. An item that then reaches its budget asks the owner, and the gate's own message names the raise.
