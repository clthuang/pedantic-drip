# Workflow results and the review's issue schema

The structured output of pd's workflows and of the review call (plan §A4). Each workflow script pins its `schema`; this file restates it in one place. The conductor writes `log.md` entries from these results (`references/log-entries.md`).

## Every workflow result

```json
{
  "stopped": null,
  "agents_used": 6,
  "tokens": 412000
}
```

- **`stopped`:** `null`, or `"budget"` when `workflow_output_cap` ended the run early. A stopped run's other fields are partial.
- **`agents_used`:** the agents the run launched.
- **`tokens`:** output tokens the run spent, from `budget.spent()`.

## `implement-tasks`

```json
{
  "tasks": [
    {
      "id": 1,
      "branch": "pd/2026-10-14-x/task-1",
      "head": "6ccfa3a5",
      "case_map": {"C1": "tests/test_parse.py::test_empty_input"},
      "proof": {"first": "fail", "head": "pass", "greens": [], "skipped": []},
      "cycles": 0,
      "flakes": [],
      "reason": "first 3f2a…: fail (agent_sandbox/junit/task-1-first.xml, NotImplementedError); head 6ccfa3a5: pass (task-1-head.xml)",
      "status": "merged"
    }
  ]
}
```

- **`case_map`:** each plan test case id mapped to the test that encodes it.
- **`proof`:** `pd-proof`'s verdict at the first commit and at HEAD. `greens` and `skipped` name tests already green, or skipped, at the first commit, for the Verify reviewer.
- **`cycles`:** fix cycles spent; the first run is not a cycle.
- **`flakes`:** tests whose runs disagreed, each `{test, runs}`; the conductor writes one `note` per flake.
- **`reason`:** the merger's account of each proving run (commit, JUnit copy, result, first failure message), or the implementer's report when no merge ran.
- **`status`:** `merged`, `failed` or `wrong-test` (a wrong test case sends the task back to Plan).

## `verify-change`

```json
{
  "stage": "production",
  "review": {"approved": false, "stage": "production", "issues": [], "summary": ""},
  "reviewed_by": "codex (fallback: no)",
  "qa": {"commit": "9f2c1a7e58e1ac682ca774aacd6e8009dff1c846", "ran": [{"command": "pytest", "result": "pass"}], "gaps": [], "issues": []},
  "fixes": [{"issue": "R1", "commit": "9f2c1a7e", "test": "tests/test_parse.py::test_empty_input"}],
  "rejections": [{"issue": "R2", "evidence": "src/pd/io.py:12"}],
  "cycles": 1,
  "flakes": []
}
```

- **`stage`:** the work item's stage, echoed from `args.stage`, and on the review as the review call returns it.
- **`reviewed_by`:** who made the review call, as the `review` entry's heading names it: `codex (fallback: no)`, `<Claude reviewer> (fallback: yes)` or `<Claude reviewer> (codex off)`; `null` when no usable review came back.
- **No usable review** (every reviewer failed, not a cap stop): `review.issues` holds one blocker, `{"id": "R0", "severity": "blocker", "category": "review", "file": <args.shape>, "line": 1, "claim": "no usable review: Codex and the Claude reviewer both failed", "evidence": ""}`. The fix cycles skip it; only a re-run review or the user's `decision` closes it.
- **QA revision.** Set `qa.commit` to the full output of `git rev-parse HEAD` at the tested revision. In a review by reference, the first QA run must match `review_head` exactly. After a fix, record the full commit tested by the rerun.
- **QA results.** Only `qa_battery` commands go in `qa.ran`. Report failures in `qa.issues` at `shape.md:1`. A failed battery command is a blocker, `QB<n>`, numbered by its position in the battery. Other failed checks are warnings, `QX<n>`.
- **A removal fix** (unneeded code deleted: see verifying's blocker bar) has an empty `test`: QA checks its commit deletes the code at the finding's file:line (plan §A2).
- **A budget stop's unstarted tasks** aren't listed: the conductor derives them from `plan.md` and the `pd/<id>/task-*` branches.

## `research-fanout` and `rca-fanout`

```json
{
  "findings": [
    {"claim": "", "evidence": "", "source": "", "verdict": "survived"}
  ],
  "unanswered": ["investigate:2"]
}
```

- **`verdict`:** `rca-fanout` only: `survived` or `refuted`, from the refuter; `unchecked` when the refuter returned nothing or never started, with the investigator's evidence.
- **`unanswered`:** the labels of the agents that returned nothing or that the cap kept from starting: `codebase`, `web`, `skills`, `advisor:<lens>`, `synthesize`, `investigate:<n>`, `refute:<n>` (n counts `hypotheses` from 1). An agent nobody needed isn't listed.

## The review call

The JSON Schema of a review call's reply. `verify-change.js` restates it as `REVIEW`; `test-workflows.mjs` compares the two.

```json
{
  "type": "object",
  "required": ["approved", "stage", "issues", "summary"],
  "properties": {
    "approved": {"type": "boolean"},
    "stage": {"enum": ["mvp", "production"]},
    "issues": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["id", "severity", "category", "file", "line", "claim", "evidence"],
        "properties": {
          "id": {"type": "string"},
          "severity": {"enum": ["blocker", "warning", "note"]},
          "category": {"type": "string"},
          "file": {"type": "string"},
          "line": {"type": "integer"},
          "claim": {"type": "string"},
          "evidence": {"type": "string"}
        }
      }
    },
    "summary": {"type": "string"}
  }
}
```

- **`stage`:** echoes the prompt's first line, `Stage: <stage>`. `category` is `harden-later` for a finding the mvp bar demotes (`references/stage-bars.md`).
- **Issue fields:** `id severity category file line claim evidence`. `severity` is `blocker`, `warning` or `note`. `approved` is true only with no blocker.
- **A scoped re-review** returns `{"findings": [{"id", "status": "resolved | open | regressed", "evidence"}], "new_in_diff": [<issues>]}`. The conductor drops any new finding whose file and line fall outside the diff's hunks.
