# Shape: Amend the essay for one-agent tasks and capped loops

## Requirements

### Goals

- Let one agent plan and execute a delegated task using its existing contract, with acceptance cases set by the parent.
- Replace immediate referral to the owner after an exhausted review loop with an independent assessment and one bounded response.

### Non-goals

- Choosing which work qualifies as a one-agent task or implementing the support for caps. The roadmap assigns sizing to Method and mechanical enforcement to task-tree Floor.

### User stories

- As the parent of a one-agent task, I can give the executor cases in the definition of done and have an independent check judge the outcome.
- As the owner, I can see who assesses an exhausted check and what action follows.

### Expectations

An independent reviewer who did not edit the essay reads principles 1, 11 and 13 and takes the independence rule from principle 7. The reviewer records the actors and action for each example. An example passes when those choices match its expected outcome.

The parent is the agent acting for the delegating task in these examples. The delegated contract carries the why, its definition of done and relevant constraints. The parent's definition of done sets the cases. The executor may write test code from them. The check follows [principle 7](../../../workflow-principles.md#7-a-task-is-dispatchable-only-when-it-is-objectively-verifiable), so the verdict comes from someone else or from the workflow executing the prescribed check itself.

For a named loop in principle 11, count each pre-code Calvin or review cycle that raises a blocker, or each post-code fix followed by a failed check, as one unsuccessful round. The third unsuccessful round reaches its cap and stops that loop. The conductor is the agent coordinating the work item. It calls an assessor who did not author the work that failed the check.

The closed set of changes and its invariants are owned by [task-tree Floor](../../plans/2026-12-02-principle-driven-problem-solving-every.md#order). The workflow applies one allowed change once its invariants pass. A rejected operation leaves the work stopped and exposes the failed invariant. The resulting task or tasks have their own proof and review.

B1: The parent delegates planning and execution to the same agent -> the task contract is the hand-off, the parent sets the cases, and the executor turns them into test code that preserves what the cases test. An incomplete hand-off pauses before dispatch. The parent supplies the missing case before the executor accepts the task.

B2: The parent delegates planning and execution to different agents -> the executor receives the plan as a separate hand-off.

B3: Calvin leaves a blocker after its third cycle on the criteria of a task with two separable responsibilities -> the current loop stops, an independent scope assessment leads to one permitted breakdown, and the resulting tasks receive their own proof and review.

B4: A pre-code review leaves a blocker after its third cycle, or post-code review or QA still fails after the third fix cycle -> the current loop stops and the assessor considers scope, design and approach. The workflow applies one allowed change when its invariants pass, with proof and review for the resulting work. A failed invariant keeps work stopped.

B5: A task with a parent reaches another cap under the same task record after the first assessment's operation was applied -> the agent acting for the parent task obtains a new independent assessment at that level, with the earlier cap recorded.

B6: An assessment surfaces a decision that belongs to the owner under the roadmap's one-way-door rule -> the conductor sends the owner the assessment and its outcome and waits for the owner's decision before applying it.

B7: A root task reaches another cap under the same task record and has no parent -> the conductor obtains an independent assessment for a full redesign and gives the assessor the earlier cap record. If the assessment proposes a permitted operation and its invariants pass, the workflow applies that one operation. A decision reserved for the owner follows B6.

### Scope

- **In:** principles 1, 11 and 13 of [the essay](../../../workflow-principles.md). The one-agent hand-off and case ownership come from the Method item's 2026-12-03 10:25 decisions at `2c2dd160`. Assessment, autonomous operation and escalation come from the [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision).
- **Out:** the Method's stage roles and the task-tree work item's list and mechanics of topology operations.

### Edge cases and must-nots

- An allowed, valid change following an assessment is applied autonomously. An owner-reserved decision follows B6.
- A missing acceptance case in a delegated task uses principle 7's existing clarification rule before dispatch.

## Design

### Architecture

```mermaid
flowchart LR
    Essay[Workflow principles] -->|Essay provisions| Reader[Independent reader]
    Essay -->|Essay provisions| Proof[Focused text tests]
    Proof -->|Proving report| JUnit[JUnit]
```

### Contracts

```text
modules: docs/workflow-principles.md
Essay provisions: the reader finds B1 and B2 in principle 1, B3 through B5 and B7 in principle 11, and B6 in principle 13.
Principle 7 remains the source of check independence. Principle 13 points to the cap assessment in principle 11.
The approved amendment edits only principles 1, 11 and 13.
```

```text
modules: plugins/pd/scripts/test_workflow_principles.py
Proving report: pytest emits one named test result for each plan case. The tests read the current checkout's essay. A missing rule or a retained conflicting hand-off or cap clause fails its case.
An independent reader also works through the acceptance cases to check the meaning of the prose.
```

### Decisions and risks

- Keep the cap sequence in principle 11 and link to it from principle 13. Two full copies would give the reader two places to resolve the same stop.
- Use section-scoped text checks for the changed clauses as part of the proving command. A broad markdown lint would also pass on the old essay. Use the independent worked cases for meaning and consistency.

| Risk | Evidence | Mitigation |
|---|---|---|
| The executor can choose its own proof after reading the new hand-off. | B1 and principle 7's independent check. | C1 checks the parent, executor and verdict clauses together. |
| A reader still sends an exhausted check straight to the owner. | The current immediate-human clauses in principles 11 and 13. | C3–C7 exercise both assessment routes, repeated caps at a child and the root, and the owner-decision boundary. |

### Test strategy

- Run the focused pytest file with `--junitxml`. The essay is the input. The tests read its requested sections in this checkout and use no fakes or network calls.
- Read the actual patch independently against B1–B7. The proving commands demonstrate the targeted text changes and the independent review verifies the choices those changes communicate.
