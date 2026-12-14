---
name: planning
description: The Plan stage's playbook — plan.md's waves of tasks, each with its contract, files, uses:, proving command and test cases, reviewed by the test-case review. Use when a work item is in phase create-plan, or when writing or reviewing `## Plan`.
---

# Planning

The Plan stage (`phase: create-plan`) removes one unknown: in what order, and how is each step proven? It hands down `plan.md`, whose tasks become the `implement-tasks` workflow's args. The conductor writes every test case; executors never do. Shared mechanics: the `workflow-transitions` skill.

## Steps

1. **Phase entry** per `workflow-transitions`.
2. **Write `plan.md`** beside `shape.md`, using `${CLAUDE_PLUGIN_ROOT}/templates/plan.md`, with `from_shape:` set to `git hash-object shape.md`. The bar is the checklist below.
3. **Check it mechanically:** `pd-lint <work item dir>` (expectation coverage, task fields, JUnit paths, wave bases, disjoint `[parallel-safe]` file sets, `from_shape:`). Fix every error before the review.
4. **The test-case review:** the review call per `${CLAUDE_PLUGIN_ROOT}/references/review-call.md`, with a versioned pointer to this skill's `## Review checklist` and references to `shape.md`, `plan.md` and read access to the code. Commit the draft and each revision before dispatch, including joint reviews. Pin that commit. Up to three review-revise cycles:
   - **revise** for each blocker; a finding you can refute at file:line gets a `Rejects:` line instead, and only the user accepts it;
   - **re-review scoped** to the earlier findings and the edit that answered them (`pd-review-filter --range <reviewed commit>..HEAD`);
   - **the loop ends** at the first pass with no blocker. Still open after the third: a `capped` entry, then ask the user.
5. **Exit check:** first run any gate the owner requires between plan and execution (calvin on `plan.md`, a simplification review) and apply its answers here, since one run after `create-plan -> implement` costs a `(back)` move. Then `bash ${CLAUDE_PLUGIN_ROOT}/scripts/phase-gate.sh create-plan <work item dir>`, and `pd-lint` clean. Then phase exit per `workflow-transitions` (`phase create-plan -> implement`), and offer a goal run: ask through AskUserQuestion whether to run the work item to `finish` as a goal run; on yes, start it per `workflow-transitions` "Goal runs". Skip the offer in print mode, or when this session's `goal:` line is already in `## Now`.

**Entries this stage writes:** `review` (one per review call), `decision` (each user ruling, each accepted rejection, a re-confirmed plan), `capped` (at the cap), `note` (a small work item's overrun), `phase`.

**Small mode:** the joint review made at the end of the `designing` skill covers this plan too; don't make a second call. When the plan has more tasks than `small_workitem_tasks`, `pd-lint` warns: record the overrun as a `note` entry and carry on with the single review.

**Re-entering after a backward move:** `shape.md` has changed, so `from_shape:` is stale and `pd-lint` fails. Regenerate the plan, or re-confirm it by updating `from_shape:` only when the move changed nothing the plan cites (no contract or expectation it names), and only after a scoped test-case review or the user's ruling, recorded as a `review` or `decision` entry. Tasks whose contract or test cases changed re-run.

## The task block

```markdown
### Wave 1

#### Task 1: <what it delivers> [parallel-safe]
- contract: shape.md ## Design, <module>
- files: <every path the task may touch, tests included>
- uses: <modules its tests or code import, or none>
- command: `<runner> <test files> --junitxml=agent_sandbox/junit/task-1.xml`
- junit: agent_sandbox/junit/task-1.xml
- test cases:
  - C1 [B1, B2] (fixture: <path> | fake: <name> | fixture: none): given <input>, expect <outcome>.
```

Terms several tasks' cases share (fixture names, a line-counting rule) go once under `## Plan`, above `### Wave 1`: each executor reads that part, then its own block.

Add `- proof: green-only (refactor|infra|fixture)` only for a task whose tests can't be red first; the merger then skips the red check, and the review sees the mark. `proof: green-only (mvp)` at stage mvp lets a task skip the red check for that stage's trade-off.

## Review checklist

- **Faithful cases:** each test case cites the expectation ids it covers, and expects that expectation's stated outcome, not a weaker one ("raises" where the expectation names the error; "returns a list" where it names the list).
- **Coverage:** every `B<n>` is covered by at least one case; edge cases and must-nots from `## Requirements` have their cases.
- **The contract surface, never internals:** cases call what the contract block exposes; none reaches into private names or implementation details. Each names its fixture or fake, or `fixture: none`.
- **Semantic, not code:** cases are plain words or pseudo code, specific enough that two executors would write equivalent tests.
- **Non-vacuity:** a case for a new path beside an existing fallback asserts a fact true only on the new path.
- **Dispatchable tasks:** each has its contract pointer, file set, `uses:`, and a proving command that writes its `junit:` path; a task no command can prove is split or sharpened.
- **Order:** waves in dependency order; a task's `uses:` modules exist at its wave's base. `[parallel-safe]` only when the task's file set is disjoint from every other parallel task in its wave, and it is big enough for running in parallel to pay.
- **Shared config:** a task that changes a repo-wide value (a version floor, a pin, a default path) lists every consumer of the old value across the repository (CI, scripts, docs), not only those in the work item's diff.
- **Absence claims are proven:** a case or task that asserts something is absent or unused (no caller left, no remaining reference) names the search that would find a counterexample, and that search's scope.
- **Renames and store moves list their surfaces:** a rename or a store move (a file, config key or table moving where its state lives) lists every surface it touches, from a call-graph query of the changed symbol (`codegraph_explore`, or `codegraph explore` from a shell, when `.codegraph/` exists) plus a grep for each old name; the artifact records the query and grep commands with their hits (file:line), each marked a surface to change or history left as it is (a released CHANGELOG section, a done or abandoned work item, a retro, an archive; anything else, the open backlog and `[Unreleased]` included, is a surface). The reviewer re-runs the greps, and the query where its tools allow, and checks each recorded hit at file:line; a surface in its output that the list lacks is a blocker, and a disputed mark is a finding like any other.
- **`green-only` is earned:** the reason is `refactor` (existing tests prove it), `infra` or `fixture`, and true of the task; `mvp` only at stage mvp.

A blocker is an item above that the plan fails, or a `B<n>`, edge case or must-not with no faithful case, shown by the case, task or `B<n>` at fault. A "what if" that names none of these is a note. Every finding cites file:line.
