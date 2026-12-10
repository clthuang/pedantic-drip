# Applying the workflow to a task

Use the supplied task record to decide what is ready, how much work it needs, and what proves
the result. At completion, an independent reviewer can match the task's observable outcomes
to evidence for the delivered version. The adjacent essay governs the method. Follow it when
guidance differs and use the principle numbers below to find the rule.
[Workflow principles](workflow-principles.md)

## Decide whether the task is ready

Read `## Why` first. Identify who needs the change, what they can do after it, and which part of
that change this task owns. Use those answers to distinguish the work it needs from adjacent
work that belongs to a different task.

Walk `## DoD` in order. Each line names an input or action and an observable outcome in the form
`input -> outcome`. Its position gives the case number used in `## Checks`. For each check, trace
its case numbers to the exact inputs and expected outcomes supplied by the parent. The task
contract identifies the work's boundary, the files it can touch, the accepted inputs, the observable
outputs and errors, and the conditions that must hold. Use the authoritative contract referenced by
the task record where it names one. A worked example follows a concrete input or action through the
relevant boundary to an observable outcome. Use the applicable principle and example to explain the
decision they support when recording its reason.

Ask the agent acting for the parent task for missing inputs or decisions. At a root, ask the person
who assigned the work for those cases and clarifications. Record any missing why, contract, measurable
outcome, applicable principle or example, file bounds, or required case. Obtain it before the executor
accepts the work, including when the planner is about to start execution. The parent authors the
acceptance cases. The executor translates those cases into test code and preserves their meaning.
Use this task contract as the hand-off when the same agent plans and executes. When different agents
fill those roles, send the executor the plan as a separate hand-off. Give the completed work to an
independent reviewer for the verdict. See principles 1, 3, 4, 7, and 10.

**Invented example.** A report operator needs to see which rows reached a total. The parent puts
these two observations in `## DoD`. They let the executor distinguish a correct count from a
report that silently loses a rejection.

```text
- count rows A, B, A -> total 2 and one duplicate rejection identifying row A
- count an empty input -> total 0 and no rejections
```

## Choose the size and depth

Decide from the uncertainty, responsibilities, and affected boundaries in the record. Keep a supplied
`size` while its basis still fits the evidence. If the basis is unclear or the current scope calls for
a change, give the parent the evidence and reconcile the size before relying on it. When setting or
changing the `size`, record the reason in a `decision` entry in `## Decision log`.

| Size | Use it when |
| --- | --- |
| `small` | A single local change follows a known example, stays inside an existing boundary, and has a direct observable check. |
| `medium` | One responsibility needs a new or changed boundary, a sequence of changes, or proof across several files. Its contract and cases can still be judged together. |
| `large` | The work has separable responsibilities or requires judging a broad combined outcome. Plan the boundaries and the parent's proof before dispatching children. |

Security work and schema or data migrations are at least `medium` and use all five stages. Use all
five stages for changes across many files, unfamiliar domains, and criteria that are hard to express
as observable outcomes. Trace the named files and consumers. Work that needs coordinated changes
across those parts and proof of their combined behavior is a signal for full depth. Check familiarity
by following a representative case through the current contract and an applicable example and
explaining the normal and error outcomes. When the evidence leaves a full-depth trigger uncertain,
use all five stages and take the uncertainty to the parent. Ask the parent for any missing observable
`## DoD` outcome before designing or building. Use the actual scope to choose between `medium` and
`large` when security work or a migration needs further decomposition.

For other work, inspect what the supplied evidence already answers. The planner records the objective
and the evidence that resolves it in a `decision` entry for each skipped stage, including one omitted
from the supplied record. When the evidence for an omission is missing, ask the parent for it and
include the stage if its objective is still open. For work eligible for reduced depth, consider the
design and plan in one pass when the evidence lets you settle both objectives. Record their objectives
and checks separately. See principles 1 and 2.

## Give every stage an objective and a check

Use the stage names in `## Stages`. State the uncertainty each objective must settle and link that
objective to its named check with `(proved by: <check name>)`. In `## Checks`, use `cases` to link
the check to the numbered `## DoD` lines it covers. Use the cases the parent supplied for that check.
A suitable case gives an input or action and a visible result that can settle the objective within
the assigned scope. If a case is absent or cannot do that, give the parent the gap and ask them to
supply or revise the case before proceeding.

| Stage | Objective to pin | Evidence to check |
| --- | --- | --- |
| `design` | Assign responsibilities and decide where input, output, and failures cross between them. | Walk the assigned normal and failure cases through those boundaries. Each step has an owner and each boundary has a contract. |
| `contracts` | Pin the allowed inputs, observable outputs, errors, and invariants at each boundary. | Read each assigned case against both sides. Both can derive the same outcome, including on the failure path. |
| `plan` | Order the work and bind each step to its contract, cases, and file scope. | Trace every required case to a step, and check that each step has its prerequisites before anyone executes it. |
| `implementation` | Change only the behavior and boundaries needed to satisfy the assigned contract and cases within the file bounds. | For changed behavior, run the parent-derived test on the earlier version and observe the intended failure. Keep that exact test for the after run. Compare changed files with the given bounds. |
| `review` | Decide independently whether the exact delivered work meets its criteria and works with its consumers. | Run the assigned checks on that version and record observed outcomes and any missing proof. |

Before code, a check can be an independent comparison of a case with the design, contract, or plan.
Save the exact failing test before implementation and run it again after the change. Where the work
uses version control, save it in a test-first commit. For unchanged behavior use the parent-supplied
equivalence cases and check that their expected passing results hold before and after the change.
Name any case already passing before the change so the independent reviewer can judge that control
alongside cases expected to fail on the earlier version.

In review, start at the parent case's input or action. Follow the affected interfaces to the consumers
identified in the contract and current sources, through to the output or failure the case observes.
Ask the parent to clarify any missing boundary or consumer that prevents judging the case. The
independent reviewer gives the verdict even when someone authorized to record it contributed to the
work. The person recording it names the reviewer and evidence checked. In `## Results` record `pass`
or `fail` for the named check and identify the version checked. For execution include what ran and
the output supporting the verdict. For a comparison cite the reviewed passage and what it showed.
A stage can exit once the uncertainty named in its objective is resolved or explicitly deferred.
See principles 1, 4, 7, 8, 9, and 10.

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
Record the accepted separation in a `split` entry and keep the parent contract and integration cases
in the parent record. The parent assembles the exact child work that received passing proof, runs
the `integration` check for the assembly, and runs QA on that combination against its own `## DoD`.
For a recorded integration result, use an independent reviewer whose identity is observed and who
is outside the set of executors in the checked subtree, including executors of the parent's own
work. Record the combined outcomes in `## Results` and the accepted combination in a `combine` entry.

A managed task has a project-designated writer that owns its accepted record and structural or status
changes. Use the writer identified for this task by the supplied record or assignment. If that binding
is unclear, ask the parent to identify who owns the record before making the change. Give the writer
the decisions and evidence for managed changes and read the accepted state back in the task record.

For a managed recorded integration result, ask the writer for the current basis of the named check
before the independent reviewer examines the assembly. In that check's `## Results` note, put exactly
one `basis=<digest>` as a separate word, using the digest the writer supplied. If the assembly or its
checked inputs change, obtain a fresh basis and fresh independent proof for the changed assembly.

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
- combined-output: fail - Independent reviewer Inez ran the combined-output QA check on assembly report-assembly-v2 for case 1 (rows A, B, A). The report returned total 2 and one duplicate rejection for row B. The case expected a duplicate rejection for row A.
```

## Decide what a failure changes

Start from the failed case and compare its actual outcome with its expected outcome. Locate the
earliest boundary whose behavior explains that difference. Look for other inputs that exercise
the same rule and ask the parent for cases that cover the class of failures. Fix that class at
the common boundary when it is in scope. When the class is outside the permitted scope, record
it and its follow-up in the backlog designated for the project in the task assignment or project
guidance. If no destination was supplied, give the evidence to the parent and ask where the project
records it. Ask the parent how to resolve the current acceptance case. See principles 3, 9, and 12.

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
use the writer's current tree state to find the pending cap's `task`, `check`, and `round`, the tree
`revision`, and the canonical branch the writer binds to that full task ID. Use the branch's full
current head. Ask the authorized writer for any missing binding or cap information, through the
parent if needed. Ask that writer to create the empty Git freeze commit on the canonical branch and
issue its receipt. Supply the pending `task` and `check`, the expected full current canonical head,
and the current tree `revision`.

Before dispatch, confirm the receipt names that task, check, round, and requested revision and that
its `issued_revision` matches the current tree revision. The receipt's full commit ID must be the
current canonical head, and the commit must preserve its parent's tree. If the freeze is absent or
stale, obtain a current registered freeze before dispatch. Include the commit and receipt in the
evidence for the assessor, and carry that same current commit into the request for any permitted
operation.

Give the conductor the task record, current evidence, and the limits on the work. The conductor
coordinates the work item and commissions an assessor who did not author the work that failed.
At a clarity cap the assessor examines scope and proposes one permitted breakdown when the
responsibilities can separate. At a pre-code review or post-code review or QA cap the assessor
examines scope, design, and approach.

Keep the cap record with the task's `## Decision log`. Record the assessment, its outcome, deferred
work, follow-up, decisions, and assumptions. For the proposed operation, use the invariants in the
task contract, the supplied project constraints, and any rules the authorized writer applies to the
operation. Check the permitted scope, depth, and decision authority. If an applicable rule is missing
or unclear, the conductor takes the question and evidence to the parent and holds the operation
until clarified. Apply exactly one permitted proposed operation autonomously when all its invariants
pass. A failed invariant or the absence of a permitted operation keeps the work stopped with the
reason recorded.

Use the supplied project constraints to identify decisions reserved for the owner and who holds that
authority. If either is unclear, the conductor asks the parent which decisions are reserved and who
can decide. When the assessment raises a reserved decision, the conductor sends the assessment and
outcome to that owner and waits for the decision before acting. Give resulting work its own independent
proof and review. See principles 11 and 13.

When the same task record caps again after its first assessment's operation was applied, the
agent acting for its parent obtains a fresh independent assessment at the parent level and
supplies the prior cap record. For a root with no parent, the conductor supplies that record
and commissions a fresh independent assessment for a full redesign. Apply exactly one permitted
proposal when its invariants pass, with the same owner decision boundary. Use the work item's
mechanically bounded allocation of agents, depth, and tokens supplied with the assignment by whoever
authorizes the run. If the limits are missing or unclear, the conductor obtains them from that person
before continuing. Charge each assessment and its resulting work to that same allocation. End the
run when the budget is spent.
