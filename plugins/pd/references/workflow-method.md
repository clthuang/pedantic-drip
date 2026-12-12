# Applying the workflow to a task

Use the supplied task record to decide what is ready, how much work it needs, and what proves
the result. At completion, an independent reviewer can match the task's observable outcomes
to evidence for the delivered version. Use the principle numbers below to find the governing rule
in the adjacent essay. If following a step here would change the action or outcome the essay
requires, follow the essay.
[Workflow principles](workflow-principles.md)

## Decide whether the task is ready

Read `## Why` first. Identify who needs the change, what they can do after it, and which part of
that change this task owns. Use that section for the task's responsibility, permitted files, and
references to the applicable contract, principles, and example.

Walk `## DoD` in order. Each line names an input or action and an observable outcome in the form
`input -> outcome`. Its position gives the case number used in `## Checks`. For each check, trace
its case numbers to the parent's inputs and expected outcomes. The task contract is complete when
`## Why`, `## DoD`, and their references identify the owned boundary and file bounds, the accepted
inputs and observable outcomes, and the applicable errors, invariants, principles, and example.
The task contract requires a worked example for a case supplied by the parent. Find it in `## Why`
or follow the example reference named there. The example takes the case's input or action at the
interface it exercises and shows the observable outcome. When a `decision` entry relies on a
principle or an example, cite it in the reason and explain how it applies.

The parent is the assigning role for cases, clarifications, and decisions throughout this guide.
For a child it is the agent acting for its parent task. For a root it is the person who assigned it.
The conductor coordinates the work item, including assessments. The person authorizing the run sets
its limits. One person can hold more than one of these roles.

Name any missing why, contract, measurable outcome, applicable principle, required worked example,
file bounds, or required case in a `decision` entry in `## Decision log` and bring it to the parent. Get
the needed input before the executor accepts the work, including when the planner is about to start
execution. The parent authors the acceptance cases. The executor translates those cases into test
code and preserves their meaning. Use this task contract as the hand-off when the same agent plans
and executes. When different agents fill those roles, send the executor the plan as a separate
hand-off. Give the completed work to an independent reviewer for the verdict. See principles 1, 3,
4, 7, and 10.

**Invented example.** A report operator needs to see which rows reached a total. The parent puts
these two observations in `## DoD`. They let the executor distinguish a correct count from a
report that silently loses a rejection.

```text
- count rows A, B, A -> total 2 and one duplicate rejection identifying row A
- count an empty input -> total 0 and no rejections
```

## Choose the size and depth

Decide from the uncertainty, responsibilities, and affected boundaries in the record. Read a supplied
`size` with its reason in `## Decision log` and keep it while the reason fits the evidence. If the
reason is missing or the scope calls for a change, give the parent the evidence and reconcile the
size. Record the reason for setting or changing `size` in a `decision` entry.

| Size | Use it when |
| --- | --- |
| `small` | A single local change follows a known example, stays inside an existing boundary, and has a direct observable check. |
| `medium` | One responsibility needs a new or changed boundary, a sequence of changes, or proof across several files. Its contract and cases can still be judged together. |
| `large` | The work has separable responsibilities or requires judging a broad combined outcome. Plan the boundaries and the parent's proof before dispatching children. |

A policy boundary includes the rule that decides which inputs qualify for an action or receive a
lifecycle status. When a task revises those conditions, use `large` if the whole task meets the
table’s `large` criteria. Otherwise use `medium`, even for a change at one existing entry point. A local
correction to meet an unchanged rule, or a change in how the same outcome is displayed, can meet
the `small` criteria when the minimums below allow it.

Use all five stages for security work, schema or data migrations, changes across many files,
unfamiliar domains, or criteria that cannot be stated as observable outcomes. Use the named files
and their consumers to trace how far changes and combined proof must reach. Judge familiarity by
tracing a parent case through the contract and an applicable example and explaining its expected
outcome, including an error outcome where the case calls for one. Ask the parent for needed behavior
or observable `## DoD` outcomes that are missing before designing or building. If unsure whether
any condition applies, use all five stages and take the uncertainty to the parent. Security work and
schema or data migrations are at least `medium`. Use the actual scope to decide whether the work is
`large`.

For other work, inspect what the supplied evidence already answers. The planner records the objective
and the evidence that resolves it in a `decision` entry for each skipped stage, including one omitted
from the supplied record. When the evidence for an omission is missing, ask the parent for it and
include the stage if its objective is still open. When reduced depth is permitted and the evidence
supports both objectives, the planner may write the design and plan in one pass. Record their
objectives and checks separately. See principles 1 and 2.

## Give every stage an objective and a check

For a stage you are performing, read its objective in that stage's entry under `## Stages` in the
supplied task record. Ask the task's assigner to supply a missing objective before relying on it.

In `## Stages`, state the unanswered question about a named case or outcome that each stage must
settle. Link that objective to its check with `(proved by: <check name>)`. When an answer is already
supplied, record the omission under the depth rule above or check the answer if the stage is required.
If the objective gives you neither a question nor a supplied answer, ask the parent to clarify it
before proceeding.
In `## Checks`, use `cases` to link the check to the numbered `## DoD` lines it covers. Use the cases
the parent supplied for that check. A suitable case gives an input or action and a visible result
that can settle the objective within the assigned scope. Give the parent any gap and ask them to
supply or revise the case before proceeding.

| Stage | Objective to pin | Evidence to check |
| --- | --- | --- |
| `design` | Assign responsibilities and decide where input, output, and failures cross between them. | Walk the assigned normal and failure cases through those boundaries. Each step has an owner and each boundary has a contract. |
| `contracts` | Pin the allowed inputs, observable outputs, errors, and invariants at each boundary. | Read each assigned case against both sides. Both can derive the same outcome, including on the failure path. |
| `plan` | Order the work and bind each step to its contract, cases, and file scope. | Trace every required case to a step, and check that each step has its prerequisites before anyone executes it. |
| `implementation` | Change only the behavior and boundaries needed to satisfy the assigned contract and cases within the file bounds. | For changed behavior, run the parent-derived test on the earlier version and observe the intended failure. Keep that exact test for the after run. Compare changed files with the given bounds. |
| `review` | Decide independently whether the exact delivered work meets its criteria and works with its consumers. | Run the assigned checks on that version and record observed outcomes and any missing proof. |

For a code change, look for the assigned behavior in affected files, other readable files in their
directories, and relevant readable dependencies. Reuse an existing implementation for the part of
the assigned contract it meets when all edits needed to use it fit the permitted files. Implement
what remains within those files. In the implementation and review checks, trace the assigned case
through the reused implementation on the ordinary path.

Before code, a check can be an independent comparison of a case with the design, contract, or plan.
Save the exact failing test before implementation and run it again after the change. Where the work
uses version control, save it in a test-first commit. Equivalence cases are those the parent supplies
to check the same observable outcome before and after work that preserves behavior. Name every case
that passes before the change, including expected equivalence passes, so the independent reviewer
can judge each baseline result against its purpose.

In review, start at the parent case's input or action. Follow the affected interfaces to the consumers
named by the contract or that use those interfaces in the version being reviewed. Continue to the
output or failure the case observes. Ask the parent to clarify a missing boundary or consumer that
prevents judging the case. The independent reviewer gives the verdict even when someone authorized
to record it contributed to the work. The person recording it names the reviewer and evidence checked.
In `## Results` record `pass` or `fail` for the named check and identify the version checked. For
execution include what ran and the output supporting the verdict. For a comparison cite the reviewed
passage and what it showed.
A stage can exit once the uncertainty named in its objective is resolved or explicitly deferred.
See principles 1, 4, 7, 8, 9, and 10.

## Decide whether to split and how to combine

Stop splitting when a task owns one coherent responsibility, fits its stated bounds, and its
cases can be observed and judged on their own. If the work contains separable responsibilities,
name what each child owns and what crosses between them. Split only when each child can have its
own measurable definition of done and the parent can test the combined effect. Keep one home for
each shared contract and refer to it from the child records. See principles 4, 5, 7, and 8.

Before changing structure, status, or cap state, identify who accepts changes to the task record.
A managed task is bound to the project writer that owns its accepted record. Use the binding in the
record or assignment. If neither identifies the authority, ask the parent whether a writer owns the
task and how to reach it. For a directly maintained record, make the edits the assignment permits.
For a managed task, give the writer the decisions and evidence for a split, reopen, combine, status
change, or cap entry. Use its permitted editing path to propose changes to the why, cases, or checks
and to append results or `decision` entries. Read back the accepted record.

Compare the proposed child depth with the task's permitted maximum. Ask the parent when the current
depth or permitted maximum is missing. If that depth exceeds the limit or the split is refused
at the cap, stop that split. Record an `escalation` with the proposed split, the depth limit, and
the responsibility still too large. Use the recorded escalation if it already exists. Send it to
the parent. The conductor takes any further decision to the person who has authority to make it.

Give every accepted child its own task record with its why, scoped cases, size, stages, and checks.
Record the accepted separation in a `split` entry and keep the parent contract and integration cases
in the parent record. The parent assembles the exact child work that received passing proof, runs
the `integration` check for the assembly, and runs QA on that combination against its own `## DoD`.
For a recorded integration result, use an independent reviewer outside the set of executors in the
checked subtree, including executors of the parent's own work. Record the combined outcomes in
`## Results` and the accepted combination in a `combine` entry.

For a managed recorded integration result, ask the writer for the current basis of the named check
before the independent reviewer examines the assembly. Have that reviewer submit the result through
the authorized writer, which identifies the reviewer from the submission it observes. In the check's
`## Results` note, put exactly one `basis=<digest>` as a separate word, using the writer's digest.
If the assembly or its checked inputs change, obtain a fresh basis and fresh independent proof.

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
the common boundary when it is in scope. For an out-of-scope class, give the evidence to the parent
for a decision on the current acceptance case. Record the class and follow-up in the backlog named
by the project guidance or assignment. Ask the parent where to place the follow-up if no backlog
was supplied. See principles 3, 9, and 12.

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

Hold the failed work at the state the assessor will examine. Use the freeze steps when the managed
writer reports a pending cap for a named failed check. Read its `task`, `check`, and `round`, the tree
`revision`, and the canonical branch bound to that full task ID from the writer's current tree state.
Use the branch's full current head. Ask the writer for any missing binding or cap information, through
the parent if needed. Ask the writer to create the empty Git freeze commit on that branch and issue
its receipt. Supply the pending `task` and `check`, the expected full current canonical head, and
the current tree `revision`.

Before dispatch, confirm the receipt names that task, check, round, and requested revision and that
its `issued_revision` matches the current tree revision. The receipt's full commit ID must be the
current canonical head, and the commit must preserve its parent's tree. If the freeze or receipt is
absent or stale, repeat the writer's freeze and receipt steps with current inputs before dispatch.
Include the commit and receipt in the evidence for the assessor, and carry that same current commit
into the request for any permitted operation.

At every cap, give the conductor the task record, current evidence, and the limits on the work. The
conductor commissions an assessor who did not author the work that failed.
At a clarity cap the assessor examines scope and proposes one permitted breakdown when the
responsibilities can separate. At a pre-code review or post-code review or QA cap the assessor
examines scope, design, and approach.

Before recommending a stop because proof is missing, distinguish evidence needed to justify the
operation from proof due from the resulting work. Assess all in-scope responsibilities. If they
can have separate cases and owners, consider a split that gives each its own case and keeps the
shared case with its current owner. Recommend an operation only if its effect can be checked
independently against the frozen task contract. Name the owner of each remaining proof and keep
the affected result open. Record any proof the run's limits prevent collecting.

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

When the same task record caps again after its first assessment's operation was applied, the agent
acting for its parent task obtains a fresh independent assessment at the parent level and supplies
the prior cap record. For a root, the conductor supplies that record and commissions a fresh
independent assessment for a full redesign. Apply exactly one permitted proposal when its invariants
pass, with the same owner decision boundary. Use the work item's mechanically bounded allocation of
agents, depth, and tokens supplied with the assignment by the person authorizing the run. If the
limits are missing or unclear, the conductor obtains them from that person before continuing. Count
work from the start of the run, including the first and every repeat cap assessment and its resulting
work, against that same allocation. End the run when the budget is spent.
