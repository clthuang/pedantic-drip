---
from_shape: ef02eb0e241258329f1c2191760dbea06bde24f8
---
# Plan: Amend the essay for one-agent tasks and capped loops

## Plan

The scoped text cases read the numbered principle and collapse line wrapping. The independent reader uses the cases in the Criteria to judge the prose.

### Wave 1

#### Task 1: State the hand-off for one agent and for separate agents
- contract: shape.md ## Design, Essay provisions
- files: docs/workflow-principles.md, plugins/pd/scripts/test_workflow_principles.py
- uses: none
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k handoff --junitxml=agent_sandbox/junit/essay-handoff.xml`
- junit: agent_sandbox/junit/essay-handoff.xml
- test cases:
  - C1 [B1] (fixture: none): read principle 1 and expect a single-agent hand-off clause that identifies the task contract, the parent's acceptance cases, the executor's test code and independent judgment.
  - C2 [B2] (fixture: none): read principle 1 and expect the separate-agent condition and its separate plan hand-off in the same clause.

### Wave 2

#### Task 2: Put independent assessment before a cap response
- contract: shape.md ## Design, Essay provisions
- files: docs/workflow-principles.md, plugins/pd/scripts/test_workflow_principles.py
- uses: docs/workflow-principles.md, plugins/pd/scripts/test_workflow_principles.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k cap --junitxml=agent_sandbox/junit/essay-cap.xml`
- junit: agent_sandbox/junit/essay-cap.xml
- test cases:
  - C3 [B3] (fixture: none): read principle 11 and expect the three-cycle stop, an assessor independent of the task's author, the Calvin scope assessment and one valid operation. A failed invariant keeps work stopped.
  - C4 [B4] (fixture: none): read principle 11 and expect pre-code review and post-code review or QA to assess scope, design and approach at the cap. The two loop descriptions direct the reader to assessment.
  - C5 [B5] (fixture: none): read principle 11 and expect another cap on the same task record to send the assessment to its parent.
  - C6 [B6] (fixture: none): read principle 13 and expect the cap assessment from principle 11, an assessment outcome accompanying an owner-reserved decision, a wait for the owner's answer, and the existing examples of irreducible stops.

### Verify

Run both proving commands on the combined revision. Have an independent reader apply B1–B6 to that exact essay and record their choice and evidence for each row.
