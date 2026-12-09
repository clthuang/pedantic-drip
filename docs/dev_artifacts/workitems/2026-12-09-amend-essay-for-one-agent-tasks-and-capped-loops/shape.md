# Shape: Amend the essay for one-agent tasks and capped loops

## Requirements

### Goals

- Give an agent following the essay a clear hand-off for a small task and a bounded response when a check reaches its cap.

### Non-goals

- Implementing the task tree, cap enforcement, or the probe harness. Their roadmap work items own those checks.

### User stories

- As the parent of a one-agent task, I can give the executor cases in the definition of done and have an independent check judge the outcome.
- As the owner, I can see how a check that reaches its cap leads to an assessment or escalation before another round.

### Expectations

Reviewers apply the revised principles to the cases below and record the choice the text leads them to.

B1: One agent plans and executes a small task with a parent-authored definition of done -> the task contract is the hand-off, the executor turns the parent's cases into tests, and the verdict is independent of the executor.

B2: The planner and executor are different agents -> the plan reaches the executor as a separate hand-off.

B3: A Calvin check still fails after its third cycle -> the task stops the loop and an independent assessor considers scope before one permitted, invariant-valid change is applied.

B4: Review or QA checks still fail after the third fix cycle -> the task stops the loop and an independent assessor considers scope, design and approach before one permitted, invariant-valid change is applied.

B5: A task reaches a second cap after its first assessment -> the new assessment moves one level up. A decision reserved for the owner goes to the owner with the assessment and its outcome.

### Scope

- **In:** principles 1, 11 and 13 of [the essay](../../../workflow-principles.md). The one-agent hand-off and case ownership come from the Method item's 2026-12-03 10:25 decisions at `2c2dd160`. Assessment, autonomous operation and escalation come from the [roadmap's 12:07 decisions](../../plans/2026-12-02-principle-driven-problem-solving-every.md#2026-12-03-12070800-decision).
- **Out:** the Method's stage roles and the task-tree work item's list and mechanics of topology operations.

### Edge cases and must-nots

- A cap cannot justify a fourth round, a self-assessment, or an additional owner approval for an operation already allowed by the invariants.
- Keep the essay's escalation for unresolved decisions with a real owner choice.
