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

An independent reviewer who did not edit the essay reads the named principles and records the actors and action for each example. An example passes when those choices match its expected outcome.

The parent is the agent acting for the delegating task in these examples. The delegated contract carries the why, its definition of done and relevant constraints. The parent's definition of done sets the cases. The executor may write test code from them. The check follows [principle 7](../../../workflow-principles.md#7-a-task-is-dispatchable-only-when-it-is-objectively-verifiable), so the verdict comes from someone else or from the workflow executing the prescribed check itself.

Here a cap is the third unsuccessful round of a named loop in principle 11: a Calvin or pre-code review cycle, or a post-code review or QA fix cycle judged by its check. The closed set of changes and its invariants are owned by [task-tree Floor](../../plans/2026-12-02-principle-driven-problem-solving-every.md#order). The workflow applies one allowed change once its invariants pass. The assessor did not author the task being assessed. The exhausted loop stops. Resulting work starts from an assessed scope with its own proof and review.

B1: The parent delegates planning and execution to the same agent, with a definition of done -> the task contract is the hand-off, the parent sets the cases, and the executor can turn them into test code for the independent check.

B2: The parent delegates planning and execution to different agents -> the executor receives the plan as a separate hand-off.

B3: Calvin leaves a blocker after its third cycle on a task's criteria -> the current loop stops and the assessor considers scope, leading to one allowed task change if its invariants hold.

B4: A pre-code review leaves a blocker after its third cycle, or post-code review or QA still fails after the third fix cycle -> the current loop stops and the assessor considers scope, design and approach, leading to one allowed task change if its invariants hold.

B5: The same task reaches another cap after the first cap was assessed and its operation was applied -> the assessment passes to its parent task, with the prior cap recorded.

B6: An assessment surfaces a decision that belongs to the owner under the roadmap's one-way-door rule -> send the owner the assessment and its outcome before applying that decision.

### Scope

- **In:** principles 1, 11 and 13 of [the essay](../../../workflow-principles.md). The one-agent hand-off and case ownership come from the Method item's 2026-12-03 10:25 decisions at `2c2dd160`. Assessment, autonomous operation and escalation come from the [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision).
- **Out:** the Method's stage roles and the task-tree work item's list and mechanics of topology operations.

### Edge cases and must-nots

- An allowed, valid change following an assessment is applied autonomously. An owner-reserved decision follows B6.
- A missing acceptance case in a delegated task uses principle 7's existing clarification rule before dispatch.
