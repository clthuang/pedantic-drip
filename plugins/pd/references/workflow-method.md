# Applying the workflow to a task

Keep the supplied task record in view as you work. Use the principle numbers below with the
adjacent essay. [Workflow principles](workflow-principles.md)

## Decide whether the task is ready

Read `## Why` first. Identify who needs the change, what they can do after it, and which part of
that change this task owns. Use those answers to distinguish the work it needs from adjacent
work that belongs to a different task.

Walk `## DoD` in order. Each line names an input or action and an observable outcome in the form
`input -> outcome`. Its position gives the case number used in `## Checks`. For each check, trace
its case numbers to the exact inputs and expected outcomes supplied by the parent. Make sure the
parent has named the contract, the files the task can touch, the applicable essay principles, and
a worked example that grounds the task. Match each principle and example to the decision it supports.

If the why, a measurable outcome, an applicable principle or example, the file bounds, or a
required case is missing, record the missing item and ask the parent to supply it before dispatch.
For a root assignment, return that question to the person who assigned the work. The parent
authors the acceptance cases. The executor translates those cases into test code and preserves
their meaning. Use the task contract as the hand-off when the same agent plans and executes.
When different agents fill those roles, send the executor the plan as a separate hand-off.
Give the completed work to an independent verifier for the verdict. See principles 1, 3, 7, and 10.

**Invented example.** A report operator needs to see which rows reached a total. The parent puts
these two observations in `## DoD`. They let the executor distinguish a correct count from a
report that silently loses a rejection.

```text
- count rows A, B, A -> total 2 and one duplicate rejection identifying row A
- count an empty input -> total 0 and no rejections
```

## Choose the size and depth

Decide from the uncertainty, responsibilities, and affected boundaries in the record. Set its
`size` field and record the reason in a `decision` entry in `## Decision log`.

| Size | Use it when |
| --- | --- |
| `small` | A single local change follows a known example, stays inside an existing boundary, and has a direct observable check. |
| `medium` | One responsibility needs a new or changed boundary, a sequence of changes, or proof across several files. Its contract and cases can still be judged together. |
| `large` | The work has separable responsibilities or requires judging a broad combined outcome. Plan the boundaries and the parent's proof before dispatching children. |

Security work and schema or data migrations are at least `medium` and use all five stages.
Use all five stages for changes across many files, unfamiliar domains, and criteria that are
hard to express as observable outcomes. Clear the missing outcomes with the parent before
designing or building. Use the actual scope to choose between `medium` and `large` when a
security change or migration needs further decomposition. Use all five stages when the task
record leaves a full-depth trigger uncertain.

For other work, inspect what the supplied evidence already answers. When you skip a stage, name
its objective and the evidence that already resolves it in a `decision` entry. A known design
and a short plan can be considered in one pass with their objectives and checks recorded
separately. See principles 1 and 2.

## Give every stage an objective and a check

Use the stage names in `## Stages` and link each objective to its named check with
`(proved by: <check name>)`. In `## Checks`, use `cases` to link that check to the numbered
`## DoD` lines it covers. For every stage, select the cases supplied by the parent for that check.
Return a missing or unsuitable case to the parent before proceeding.

| Stage | Objective to pin | Evidence to check |
| --- | --- | --- |
| `design` | Assign responsibilities and decide where input, output, and failures cross between them. | Walk the assigned normal and failure cases through those boundaries. Each step has an owner and each boundary has a contract. |
| `contracts` | Pin the allowed inputs, observable outputs, errors, and invariants at each boundary. | Read each assigned case against both sides. Both can derive the same outcome, including on the failure path. |
| `plan` | Order the work and bind each step to its contract, cases, and file scope. | Trace every required case to a step, and check that each step has its prerequisites before anyone executes it. |
| `implementation` | Make the smallest change that satisfies the assigned contract. | For changed behavior, first run the parent-derived test against the earlier version and see the intended failure. Save that test version before the change and run the same test after it. Compare changed files with the given bounds. |
| `review` | Decide independently whether the exact delivered work meets its criteria and works with its consumers. | Run the assigned checks on that version, exercise the affected path end to end, and record observed outcomes and any missing proof. |

Before code, a check can be an independent comparison of a case with the design, contract, or
plan. During implementation, commit the failing test first when working in version control.
For an unchanged-behavior task use the parent-supplied equivalence cases. A passing control
before the change belongs in the evidence alongside the failures. An independent reviewer gives
the verdict, including when the owner contributed to the work. The owner may record that verdict
with the reviewer's identity and the evidence checked. Use `## Results` for `pass` or `fail`
against the named check and keep the observed output or revision with the verdict. A stage can
exit once its named uncertainty is resolved or explicitly deferred. See principles 1, 4, 7, 9, and 10.

## Decide whether to split and how to combine

Stop splitting when a task owns one coherent responsibility, fits its stated bounds, and its
cases can be observed and judged on their own. If the work contains separable responsibilities,
name what each child owns and what crosses between them. Split only when each child can have its
own measurable definition of done and the parent can test the combined effect. Keep one home for
each shared contract and refer to it from the child records. See principles 4, 5, 7, and 8.

Compare the proposed child depth with the task's permitted maximum. Ask upward when the current
depth or permitted maximum is missing. If that depth exceeds the limit or the split is refused
at the cap, stop that split. Record an `escalation` with the proposed split, the depth limit, and
the responsibility still too large. Use the recorded escalation if it already exists. Send it
to the parent or, at the root, the person coordinating the work.

Give every accepted child its own task record with its why, scoped cases, size, stages, and checks.
Record the accepted separation in a `split` entry and keep the parent contract and integration
cases in the parent record. The parent assembles the exact child work that received passing proof,
runs the `integration` check for the assembly, and runs QA on that combination against its own
`## DoD`. For a recorded integration result, use an observed reviewer outside the set of
executors in the checked subtree, including executors of the parent's own work.
Record the combined outcomes in `## Results` and the accepted combination in a `combine` entry.
Where a managed writer owns structural entries and status changes, give it the underlying decisions
and evidence and read the resulting state in the task record.

If combined work fails, the parent first checks which child versions were assembled and traces
the failed case across the parent and child contracts to locate the fault. If the parent assembled
the wrong version or wired the parts incorrectly, correct the assembly and rerun the affected
parent checks with the current child proofs. If the evidence shows a child contract failed, give
that child the expected and observed outcomes and the affected case. Reopen that child and each
ancestor whose completion depended on its changed work to `open`. Archive their prior proof
and keep the current proofs of unaffected work.
Ask the child for corrected work and fresh independent proof, then assemble that exact version
and repeat the affected parent checks. See principles 8, 10, and 12.

If correct child work and assembly still fail the parent's `## DoD`, compare the shared contract
with the expected outcome. When the shared contract causes the mismatch, take the evidence to the
parent who owns it. That parent revises the contract in its authoritative record and supplies any
changed cases. Name each child check and proved version invalidated by that change. Reopen the
affected records to `open`, archive their invalidated proof, and keep unaffected proof. Obtain fresh
independent proof for each affected child, assemble the proved versions, and rerun the parent's
integration and QA checks against its `## DoD`.

**Invented example using the report cases above.** One child counts accepted rows and another
lists rejected rows. The parent uses the same input on the two assembled parts and checks the
reported count and rejection together. A correct total paired with a rejection for a different
row fails the combined case. If the rejection part emits row A and the assembly reports row B,
the parent corrects the assembly and keeps the two child proofs. If the rejection part emits row
B for the supplied case, the parent sends that evidence to the child that owns rejection identity.

```text
## Checks
- combined-path (integration): cases 1, 2
- combined-output (qa): cases 1, 2

## Results
- combined-output: fail - expected duplicate row A, reported row B
```

## Decide what a failure changes

Start from the failed case and compare its actual outcome with its expected outcome. Locate the
earliest boundary whose behavior explains that difference. Look for other inputs that exercise
the same rule and ask the parent for cases that cover the class of failures. Fix that class at
the common boundary when it is in scope. When the class is outside the permitted scope, record
it and its follow-up in the backlog and ask the parent how to resolve the current acceptance case.
See principles 3, 9, and 12.

Size the scope the failure exposed using the same sizing rules. Repeated attempts that leave the
same unresolved question, or moves between two responsibilities that can be checked separately,
are a signal to reassess the split. If the revealed scope exceeds the chosen size, split within
the permitted bounds when the responsibilities can separate. Give each its own record and cases.
Honor a depth refusal by stopping that split and recording the escalation. If the evidence
overturns an earlier decision, return to that stage and name the downstream evidence it invalidates.

**Invented example.** A report accepts duplicate rows whenever the identifier has trailing
spaces. Check where identifiers become comparable and ask the parent for cases that cover
whitespace variants and the intended treatment of distinct identifiers. Apply the fix at the
boundary where the comparison is defined, or record that class of work for the parent to place.

## Stop at the cap and assess the work

Count cycles for the whole review loop on this task record. Carry that count forward when findings
close or new blockers surface. Before code, recheck the earlier findings and the changes that
answer them. Close the loop on the first cycle without a blocker. Stop on the third clarity or
review cycle that still has a blocker. After code, take one independent review and judge up to
three fix cycles by running the checks. Stop when the third fix cycle still fails. If a finding
has no check, take the missing case from the finder through the parent, and show the new proof
failing before the fix and passing after it. See principle 11.

Hold the failed work at the state the assessor will examine. At a managed task's failed-check cap,
create an empty Git freeze commit on its canonical branch and obtain the authorized writer's
registration before dispatching an assessor. Use the pending cap's `task`, `check`, and `round`
and the tree `revision` being frozen. Confirm the commit preserves its parent's tree and the
writer's receipt still binds its full commit ID to the capped task's current canonical head
and tree state. If the freeze is absent or stale, obtain a current registered freeze before
dispatch. Include the commit and receipt in the evidence for the assessor, and carry that same
current commit into the request for any permitted operation.

Give the conductor the task record, current evidence, and the limits on the work. The conductor
coordinates the work item and commissions an assessor who did not author the work that failed.
At a clarity cap the assessor examines scope and proposes one permitted breakdown when the
responsibilities can separate. At a pre-code review or post-code review or QA cap the assessor
examines scope, design, and approach.

Keep the cap record with the task's `## Decision log`. Record the assessment, its outcome,
deferred work, follow-up, decisions, and assumptions. Apply exactly one permitted proposed operation
autonomously when its invariants pass, including the scope and depth limits and the authority to
decide. A failed invariant or the absence of a permitted operation keeps the work stopped with
the reason recorded. When the assessment raises a decision reserved for the owner, the conductor
sends the assessment and its outcome to the owner and waits before acting on that decision.
Give resulting work its own independent proof and review. See principles 11 and 13.

When the same task record caps again after its first assessment's operation was applied, the
agent acting for its parent obtains a fresh independent assessment at the parent level and
supplies the prior cap record. For a root with no parent, the conductor supplies that record
and commissions a fresh independent assessment for a full redesign. Apply exactly one permitted
proposal when its invariants pass, with the same owner decision boundary. Charge assessments
and resulting work to the same mechanically bounded allocation of agents, depth, and tokens for
the work item. End the run when that budget is spent.
