---
from_shape: 20f9688603554dba968fe3c9e40d5a0cb4e93e9b
---
# Plan: Count Stop gate tokens once and stop hiding failures

## Plan

Terms every task shares:

- **No new or renamed pytest test id.** Each case goes inside a test that exists: a bash suite's own checks, or the node suite's `check`. The merger's proof then sees one wrapper test go red and green.
- **Drafts to read, not to apply blindly:** the audit's patches, `agent_sandbox/2026-12-22/harness-audit-opus-5-6/diffs/` in the main checkout (the first path `git worktree list` prints; a task's worktree doesn't have them): 01 Stop gate, 07 fan-outs, 08 Unicode guard, 09 session start. The contract wins where they differ. Patch 01 keeps `max(total, counted)`, which GateState rejects. Patch 09 puts lines between a comment and `summary=$(`, which StatusSummary forbids. Patch 08 must delete its files, not empty them.

### Wave 1

#### Task 1: the Stop gate counts each response once and follows the total [parallel-safe]
- contract: shape.md ## Design, ResponseUsage and GateState
- files: plugins/pd/hooks/pd-stop-gate.sh, plugins/pd/hooks/tests/test-pd-stop-gate.sh
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/hooks/tests/test_pd_stop_gate_goals.py --junitxml=agent_sandbox/junit/task-1.xml`
- junit: agent_sandbox/junit/task-1.xml
- test cases:
  - C1 [B1] (fixture: the suite's repo A, 200 tokens charged): given three lines of one response with input 10 and output 1, 5, 5, expect 215 charged in all, not 241 (every line) or 211 (the first line).
  - C2 [B1] (fixture: after C1): given one more line of that response with output 9, expect 219.
  - C3 [B2] (fixture: after C2): given the session's saved `counted` raised to 1,000,000, expect the stop to charge nothing and save the transcripts' real total; then given a new 30-token response, expect 249.
  - C4 [B3] (fixture: after C3): given the main transcript and its subagents folder moved away, expect the stop to charge nothing and leave `counted` as it was; then given them back unchanged, expect still 249.
  - C5 [B1] (fixture: after C4): given two identical usage lines of 7 tokens each that carry no message id, expect 263: each counts by itself.

#### Task 2: session start says when `pd-status` fails [parallel-safe]
- contract: shape.md ## Design, StatusSummary
- files: plugins/pd/hooks/pd-session-start.sh, plugins/pd/hooks/tests/test-pd-session-start.sh
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_pd_status_leftovers.py --junitxml=agent_sandbox/junit/task-2.xml`
- junit: agent_sandbox/junit/task-2.xml
- test cases:
  - C6 [B7] (fixture: a copy of the plugin whose `pd-status` exits 1): given an adopted project and source `compact`, expect the context to hold "pd-status failed (exit 1)", that items are unknown and not empty, how to see the error, `pd_artifacts_root` and `pd_base_branch`; expect no heading of items; expect the hook to exit 0.
  - C7 [B7] (fixture: the suite's adopted project with an active item): given the real `pd-status`, expect the active item in the context and no "pd-status failed".

#### Task 3: the fan-outs name agents that returned nothing [parallel-safe]
- contract: shape.md ## Design, FanoutResult
- files: plugins/pd/workflows/rca-fanout.js, plugins/pd/workflows/research-fanout.js, plugins/pd/references/workflow-results.md, plugins/pd/workflows/tests/test-workflows.mjs, plugins/pd/skills/root-cause-analysis/SKILL.md, plugins/pd/skills/root-cause-analysis/references/rca-report-template.md, plugins/pd/skills/brainstorming/SKILL.md
- uses: none
- command: `uv run --project plugins/pd pytest plugins/pd/workflows/tests/test_workflows_node.py --junitxml=agent_sandbox/junit/task-3.xml`
- junit: agent_sandbox/junit/task-3.xml
- test cases:
  - C8 [B4] (fake: the suite's stubbed agents): given `research-fanout` where `web` and `synthesize` return nothing and `skills` answers with an empty list, expect `unanswered` to hold exactly those two and `findings` to hold the other agents' raw claims; given every agent answering, expect `[]`.
  - C9 [B4] (fake: the suite's stubbed budget): given a cap that the three researchers use up, expect `stopped` "budget" and `unanswered` to hold `synthesize`, which never started.
  - C10 [B4, B5] (fake: the suite's stubbed agents): given `rca-fanout` with two hypotheses where `investigate:2` and `refute:1` return nothing, expect one finding, cause 1, with verdict `unchecked` and the investigator's evidence, and `unanswered` to hold both labels; given a cap that the investigators use up, expect every supported cause as `unchecked` and its `refute:<n>` in `unanswered`; given every agent answering, one hypothesis unsupported, expect `[]`.
  - C11 [B4, B5] (fixture: none): given each script's result, expect its fields to equal both its `RESULT` and the fan-out block in `workflow-results.md`, `unanswered` included, and that file to name all three verdicts.
  - C13 [B8] (fixture: none): given the two skills' files, expect the step that reads the result to say, in root-cause-analysis, that an `investigate:<n>` label means an untested hypothesis and a `refute:<n>` label an unchecked cause that isn't named as a root cause unless checked, with both words among the report template's verdicts; and in brainstorming, that a source or lens label means not covered and `synthesize` means findings not merged.

#### Task 4: remove the Unicode guard [parallel-safe]
- contract: shape.md ## Design, HookList and CiReference; the lines to change are in "Surfaces of the removal"
- files: plugins/pd/hooks/pre-edit-unicode-guard.sh, plugins/pd/hooks/pre-edit-unicode-guard.py, plugins/pd/hooks/tests/test_pre_edit_unicode_guard.py, plugins/pd/hooks/hooks.json, plugins/pd/README.md, README_FOR_DEV.md, docs/technical/architecture.md, docs/dev-guide/architecture-overview.md, docs/dev-guide/hook-development.md, scripts/ci_report.py
- uses: none
- proof: green-only (refactor)
- command: `uv run --project plugins/pd pytest plugins/pd/scripts/test_registration_docs.py --junitxml=agent_sandbox/junit/task-4.xml`
- junit: agent_sandbox/junit/task-4.xml
- test cases:
  - C12 [B6] (fixture: none): given `hooks.json`, expect the README's hook count to equal the number of distinct commands (`test_c5`), and the drift check to find every hook on disk registered and every registered hook on disk (`test_c7`). Both tests exist today. A document that still names the guard is caught by the removal scan at Verify, not here.

### Before Verify, by the conductor

Committed before QA, because an edit after QA makes the gate ask for another run.

1. **The budget** (contract TokenBudget): `.claude/pd.local.md`. Check: the budget command in shape.md's "Agreements across files" prints 17000000.
2. **`CHANGELOG.md`, `[Unreleased]`:** the token count, and that a budget set from the old count is now two to three and a half times as loose; the fan-out field and verdict; the session-start line; the guard's removal.

### Verify

1. **The battery:** `bash scripts/test-all.sh`, through `verify-change` as usual.
2. **The agreements across files:** each command in shape.md's table of that name gives the result it states for after the change.

### Undo

Every task is its own merge commit and none depends on data it changed. Reverting Task 1 leaves saved counts lower than the old rule's, so the next stop of a resumed session charges the difference once: raise that item's budget with a `decision` entry.
