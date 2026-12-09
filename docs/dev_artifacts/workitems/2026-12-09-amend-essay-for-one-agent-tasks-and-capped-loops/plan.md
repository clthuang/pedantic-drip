---
from_shape: 569a8081530a6ff5e5d8b282b0de63c7c66cec9c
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
  - C1 [B1] (fixture: none): read principle 1 and expect a single-agent hand-off clause that identifies the task contract, the parent's acceptance cases, faithful translation into test code and the independent verdict. A missing case pauses dispatch until the parent supplies it and the executor can accept the hand-off.
  - C2 [B2] (fixture: none): read principle 1 and expect the separate-agent condition and its separate plan hand-off in the same clause.

### Wave 2

#### Task 2: Put independent assessment before a cap response
- contract: shape.md ## Design, Essay provisions
- files: docs/workflow-principles.md, plugins/pd/scripts/test_workflow_principles.py
- uses: docs/workflow-principles.md, plugins/pd/scripts/test_workflow_principles.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k cap --junitxml=agent_sandbox/junit/essay-cap.xml`
- junit: agent_sandbox/junit/essay-cap.xml
- test cases:
  - C3 [B3] (fixture: none): read principle 11 and expect the three-cycle stop, assessor independence and a Calvin scope assessment leading to breakdown of a task with separable responsibilities. The changed work receives its own proof and review.
  - C4 [B4] (fixture: none): read principle 11 and expect the pre-code review and post-code review or QA routes to assess scope, design and approach. One allowed operation applies autonomously when the invariants pass, with proof and review of the resulting work. A failed invariant leaves work stopped.
  - C5 [B5] (fixture: none): read principle 11 and expect another cap on the same task record to lead to a new assessment at the parent level, citing the prior cap.
  - C6 [B6] (fixture: none): read principle 13 and expect the cap assessment from principle 11 and an assessment outcome accompanying an owner-reserved decision, followed by the owner's answer before acting. A merge conflict and an unmeasurable criterion remain examples of irreducible stops.
  - C7 [B7] (fixture: none): read principle 11 and expect a repeated cap on the same parentless root record to lead the conductor to commission an independent full-redesign assessment with that root's prior cap record. If the assessor proposes a permitted operation and its invariants pass, the workflow applies exactly that one operation. The wait for an owner-reserved decision in C6 applies.

### Verify

Run both proving commands on the combined revision. Have an independent reader apply B1–B7 to that exact essay and record their choice and evidence for each row.
