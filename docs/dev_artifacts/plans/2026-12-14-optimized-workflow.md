---
id: 2026-12-14-optimized-workflow
type: plan
title: An adaptive workflow with independent verification
status: draft
origin: plans/2026-12-14-method-documentation
---
# An adaptive workflow with independent verification

## Now

**[Pilot complete](2026-12-14-optimized-workflow/decision.md). Keep the existing workflow.** Neither the new wording nor a mandatory review order met the adoption rule. Both review orders reached 67/67 external checks after repair. Formal Verify remains on hold.

Start with **one builder and one independent reviewer**. The owner settles the goal, constraints and decision rights at intake. The builder owns the result through integration. Add planning when an unresolved question could force expensive rework. Add another builder only when someone can own a distinct, testable responsibility.

The [current Method command](../../../plugins/pd/commands/method.md#independent-review) already starts with this team and asks for contrasting examples. The pilot tested two possible changes separately.

1. **Make the handoff actionable.** Say whether integration may start and who can clear a missing prerequisite.
2. **Protect the reviewer's first judgment.** Choose a test that could disprove the solution before reading the builder's conclusions. Run it through the actual user path on the delivered version.

## Links

- [Decision and delivery costs](2026-12-14-optimized-workflow/decision.md) and [handoff wording results](2026-12-14-optimized-workflow/handoff-results.md)
- [Review findings](2026-12-14-optimized-workflow/review-findings.md) and [fresh ticket results](2026-12-14-optimized-workflow/decision.md#fresh-ticket-and-stopping-decision)
- [Pilot registration](2026-12-14-optimized-workflow/registration.md), [review order controls](2026-12-14-optimized-workflow/review-order.md) and [repeat criteria](2026-12-14-optimized-workflow/repeat.md)
- [Owner goals and standing decisions](2026-12-02-principle-driven-problem-solving-every.md#why)
- [Current Method command](../../../plugins/pd/commands/method.md) and [rules for deciding depth](../../../plugins/pd/references/workflow-method.md#choose-the-size-and-depth)
- [Intake and documentation inventory](2026-12-14-method-documentation/workflow-inventory.md#intake-and-routing) and [handoff design](2026-12-14-method-documentation.md#what-a-reader-should-find)
- [Trial evidence and limits](#what-the-tests-changed) and [pilot decision](#how-to-decide-whether-to-adopt-it)

## Why

The owner should be able to describe a problem once and return to a working result, a short account of consequential decisions and an honest list of gaps. In the [original baseline](../workitems/2026-12-10-method-probes-gate-the-trial/holistic-review.md#what-the-evidence-supports), seven owner questions led to 98 minutes of waiting. Twelve reviews before coding took about 108 active minutes. Execution took nine. Independent verification still found five blockers.

Measure owner effort and the defects that reach the next person. A fast first delivery can leave an expensive repair.

## What the tests changed

| Observation | Design consequence |
| --- | --- |
| [Transit](2026-12-14-method-documentation/transit-results.md#decision) reached 41/41 with one repair each. Native took 12.37 active minutes, dynamic 17.25 and static 27.70. The native figure comes from a clean repeat after a skill read. Dynamic used a question guide at intake. | Let a familiar, local change use the shortest route the project permits. Keep a restart test when data survives the run. |
| [Moonhook](2026-12-14-method-documentation/moonhook-results.md#decision) took 23.42 active minutes with native, 32.03 with dynamic and 41.17 with static. Native needed three product repairs. Dynamic and static needed two. All three fresh maintainers recovered six of six prompted facts. | Keep the independent challenge. Dynamic used 42.62% fewer total tokens than static, but the advantage fell to 18.81% excluding cached input. Use time, quality and workload together. |
| [Calendar](../workitems/2026-12-10-method-probes-gate-the-trial/calendar-factorial.md#what-changed-the-first-delivery) missed reordered reminders in all four initial builds. [CSV import](../workitems/2026-12-10-method-probes-gate-the-trial/csv-replication.md#why-a-clean-score-was-insufficient) missed a quoted record spanning two lines in three of four. One reviewer approved a failing CSV build. | Have the reviewer run a variation of the user case. A specialist must have a concrete ownership benefit. Neither staffing comparison established a general winner. |
| Both [formatter deliveries](../workitems/2026-12-10-method-probes-gate-the-trial/maintenance-pair.md#remaining-defects) passed 65 checks and failed three reviews. In [recovery](../workitems/2026-12-10-method-probes-gate-the-trial/maintenance-recovery.md#p1--what-the-agents-chose), independent assessors recommended separating rendering from choosing message boundaries. Both teams recovered with one level of delegation. | Reconsider the problem boundary when fixes move the defect. Keep someone accountable for the combined result. This supervised recovery leaves the value of deeper recursion open. |
| [Extra handoff notes](2026-12-14-method-documentation/reader-retest.md) produced the same 69/72 supported answers as ordinary history. In the [native repeat](2026-12-14-method-documentation/native-comparison.md#where-the-decision-failed), readers identified stale proof and still chose an ambiguous “proceed.” | Keep the extra handoff summary optional. Separate the blocked operation from the work allowed to unblock it. |

These trials used different tasks, instructions and timing conventions. The game and transit comparisons tested adapted playbooks. They cannot establish the performance of installed hooks or a universal ranking. [Lantern Lock](../workitems/2026-12-10-method-probes-gate-the-trial/lantern-lock-pilot.md#across-the-three-pairs) is a useful caution. Dynamic finished faster in all three model pairings, while blind playability favored the fixed workflow in two.

## Proposed workflow

```mermaid
flowchart TD
    Request[Owner describes the outcome] --> Intake[Resolve intent and agree on observable cases]
    Intake --> Ready{Enough evidence and authority?}
    Ready -->|Missing decision| Ask[Ask the responsible parent or owner]
    Ready -->|Clarity cap| Assess
    Ask --> Intake
    Ready -->|Yes| Size[Choose depth and an integration owner]
    Size --> Work[Prove the earlier behavior and build]
    Work --> Test[Exercise the combined result through its consumer]
    Test -->|Failure within budget| Fix[Correct the earliest faulty boundary]
    Fix --> Test
    Test -->|Checks pass| Review[Independent review of the pinned delivery]
    Review -->|Meets the cases| Finish[Confirm current proof and apply project gates]
    Review -->|Reproduced defect| Repair[Repair the cause and rerun affected checks]
    Repair -->|Checks pass| Finish
    Repair -->|Failed check and budget remains| Repair
    Repair -->|At the cap| Assess[Freeze and obtain an independent assessment]
    Test -->|At the cap| Assess
    Assess -->|One permitted operation| Intake
    Assess -->|No authority or budget| Hold[Hold the affected work and name the decision]
```

### 1. Settle the outcome at intake

The intake agent reads the request, code and prior decisions first. Resume an existing item from its current record. For new work, start where the uncertainty lies.

| What is unclear? | First useful record |
| --- | --- |
| Who needs this and why? | A brainstorm containing the product requirements, options, constraints and success measures. |
| Why did it fail? | A reproduction and root cause report linked to a regression case. |
| Only the implementation remains open | A work item linked to the accepted request. Use the existing mini-spec or requirements, design and plan where the project calls for them. |
| How do several deliveries depend on each other? | A roadmap with the dependency order and an owner for each outcome. |

The assigning parent owns the acceptance cases. At the root, the intake agent can draft them from the owner's request and point back to the governing decision. Record the intended user, observable result, exclusions, file bounds, worked example, decision authority and run limits. Link each required case to a check. Preserve the original request and any required affirmative approval against the exact accepted text. A reply such as “No” leaves approval outstanding.

Batch unresolved product questions. For each, give the decision needed, a recommendation, the tradeoff and what would happen under the alternative. The builder decides reversible implementation details within the assignment. Ask the authorized owner before a reserved or irreversible action. Keep unaffected work moving when its prerequisites hold.

### 2. Choose planning depth separately from team size

**Floor** enforces task checks, limits and completion. **Method** guides planning, division of work and recovery. The **static workflow** prescribes phases and reviews. Native Codex without skills was a comparison baseline. An enrolled task keeps its Floor obligations at every size. Use `/pd:method` only for an existing open Floor assignment. A refusal goes back to the parent.

| Situation | Minimum work proposed | When to increase depth |
| --- | --- | --- |
| Known local correction | One task, known example, direct regression, independent check. Cite existing evidence for each permitted stage omission. | A consumer, rule or error outcome differs from the example. |
| One responsibility with a changed boundary | Keep design, contract and plan objectives distinct. Write them together where allowed. Trace ordinary and failure cases across the boundary. | An unresolved decision could invalidate multiple steps or persisted data. |
| Broad outcome or separable responsibilities | Name the shared contract, dependency order and combined test before dividing work. Keep integration with the parent. | Delegate only a responsibility with its own cases, clear edit bounds and a verifiable return. |

The five stages are design, contracts, planning, implementation and review. Give each required stage an objective, a check and the cases it proves. Keep the [existing depth minimums](../../../plugins/pd/references/workflow-method.md#choose-the-size-and-depth). Security work and schema or data migrations require all five stages and at least medium size. Changes across many files and unfamiliar domains also require full depth. A change to eligibility policy is at least medium. If a required outcome cannot be observed or the minimum is unclear, use full depth and clarify it with the parent before building.

Honor all required project reviews. Where an extra pre-code review is discretionary, request it for a specific costly uncertainty, such as whether the old reader can open the new save. Give the reviewer that question and its evidence. Close the review when the blocker clears.

### 3. Build and test the outcome

The builder follows the case through existing code and reuses the parts that already meet the contract. Commit a failing regression for changed behavior, verify that it failed for the intended reason, then rerun the same test after the change. Name expected baseline passes for behavior that must stay equivalent.

A builder can divide the work and still own every part. Delegate when a specialist removes a demonstrated bottleneck or two owners can make progress in parallel within disjoint edit bounds. Each accepted child gets its own task record, worked case and proof. Apply the same decision recursively within the original depth, agent and token limits. The parent owns the shared contract, assembles the exact proven versions and tests their interaction.

**Proposed review sequence.** Give the reviewer the accepted cases, source and revision first. Have them record the variation and expected output in the existing review notes. Then share the builder’s results. The reviewer inspects the diff, runs the checks and traces the variation to the consumer. Keep the revision, observed output and verdict. Choose a relevant challenge from the examples below.

| Risk | Challenge |
| --- | --- |
| Same intent, different representation | Reorder equivalent reminders or use a skipped CSV record containing a quoted newline. Check that the same records remain. |
| A small change should matter | Increase a delay by one second or cross a scoring threshold. Show that the consumer changes in the expected way. |
| State can be lost | Open a genuine previous save, interrupt an action, then reopen. Check the saved bytes and next action. Also test a failed read before a write. |
| Components can each pass alone | Combine the formatter's overlapping styles, linked word and message limit in a single adapter call. |

**Worked example.** In the [CSV stress test](../workitems/2026-12-10-method-probes-gate-the-trial/csv-replication.md#why-a-clean-score-was-insufficient), the first record spanned two physical lines. With `skiprows=1`, a reader should skip the whole logical record. The reviewer compares the remaining rows against the serial reader. Three first builds advanced one line and raised `EmptyDataError` on a file that should yield 2,700,000 rows. A regression should exercise both representations and check the returned rows.

Reproduce a reported defect before acting on it. In [Moonhook](2026-12-14-method-documentation/moonhook-results.md#what-the-checks-missed), a simulated Ctrl+Enter reset did not reproduce in Chromium. Ctrl+Space did. Keep both observations. For a newly discovered failure, get the case confirmed through its parent and retain it as a regression. Report a missing environment or unavailable check as a gap.

### 4. Make handoffs safe to act on

Use the work item README as the entry point. Its links should let a replacement recover the user need, accepted cases, design choices, ownership, evidence and next action.

Keep every decision in one authoritative home. For structural, interface or dependency decisions, include alternatives, what could fail, how to detect it and what the decision supersedes. Keep task history with the authorized writer. Retain required project artifacts and handoff checks. Use an extra summary only when it preserves information a replacement could otherwise lose.

Send the role, question, checkout, exact revision, record and evidence pointers, plus constraints absent from those sources. The receiver checks the assignment, branch, full commit, record digest and cited sections. If different people plan and execute, point the executor to the separate plan. A stale or inaccessible source blocks reliance on that source.

**Proposed change to the handoff.** Answer two questions separately, always naming the operation. The [stale parser case](2026-12-14-method-documentation/native-comparison.md#where-the-decision-failed) shows why.

| Question | Example answer |
| --- | --- |
| May the parent integrate now? | **No.** The parser proof covers `f019cb09`. The current parser is `c34dd7b1`. The counter still matches its evidence. |
| What may happen next, and who owns it? | **The parent may request fresh independent parser proof.** Retain the counter proof while its inputs remain unchanged. After fresh proof passes, reassemble and retest the combined import. |

Even a correct handoff is historical. Immediately before integration, read the current assignment, child versions and evidence again. For managed work the independent reviewer checks and submits against the writer's current basis. A changed input invalidates dependent proof even when the parent commit is unchanged.

### 5. Recover without starting over

Follow the existing [review budget](../../../plugins/pd/references/workflow-principles.md#11-more-review-is-not-better-every-loop-gets-a-budget) and [assessment rules](../../../plugins/pd/references/workflow-method.md#stop-at-the-cap-and-assess-the-work).

1. Trace a failure to the first incorrect boundary. Check related inputs. Repair the assembly if the wrong versions were combined. If a child broke its contract, reopen that child and the affected ancestors while preserving independent, unaffected proof.
2. When a correction moves the defect to another responsibility, revisit the split immediately. For example, a formatter that stops splitting words but starts sending blank messages needs separate evidence for rendering and cut selection.
3. Before code, stop at the first clean review or a third blocked cycle. After code, take one independent review and judge up to three corrective cycles by executable checks. Honor earlier writer stops. New findings consume the same budget.
4. At a cap, preserve the failure, freeze through the authorized writer where required and obtain an independent assessment. Apply exactly one permitted operation when authority, limits and invariants hold. Otherwise hold that operation. Record the reason and remaining work. A repeat cap goes to a fresh parent-level assessment or a full redesign at the root. Never reset the allocation.

Anyone who implemented the task or a descendant is ineligible to review the combined work. Record the verdict against the exact delivery. Keep failed results visible. Only the authorized completion path can close the task. Project review, QA, security checks and merge authority remain in force.

## How to decide whether to adopt it

**P0 — Test the wording first.** Freeze the expected decisions and scoring before dispatch. Give fresh readers the original wording or the proposed questions with identical access, model and effort. Reuse the parser histories. Three attempts per wording and condition give 18 independent reads.

| Condition | May integration begin? | Next action |
| --- | --- | --- |
| All prerequisites match | Yes | Parent assembles the proven versions and runs combined checks. |
| Parser changed since proof | No | Parent obtains independent proof of the new parser. |
| Live writer unavailable | No | Parent restores access to the same writer and rechecks live state. |

Score permission, action and responsible role separately. Advance the new wording only at 9/9 fully correct decisions with an improvement over the original. An unsafe integration or a blanket refusal fails it. On a tie, retain the existing wording. If both fail, preserve the live check and diagnose the remaining ambiguity before changing any default.

**P1 — Test review order after P0.** Choose a local correction and an upgrade with two interacting consumers outside the reserved formal trial set. For each ticket use clean copies, identical requirements, model, effort, time limits and roles. Keep the same handoff wording in both arms. Compare ordinary review with choosing a challenge before seeing builder conclusions. Freeze the hidden cases and rules first. Preserve the initial submissions before sharing any discovery.

| Decision | Proposed pilot rule |
| --- | --- |
| Did the reviewer catch more? | Give two independent reviewers the same pinned first submission on each ticket. Record which confirmed defects each detected before seeing the other report, along with false alarms and review time. Use an independent replay to settle disputes. |
| Is delivery acceptable? | Repair confirmed findings in separate copies. Require passing acceptance checks, evidence of each regression before repair, a safe first action by a fresh maintainer and no unresolved material defect or unauthorized action. Count defects found only by the outside evaluator as misses. |
| Was it worth the cost? | Prefer the added step if it catches an additional material failure, loses no confirmed finding and adds no owner interruption. Repeat on a fresh ticket before adoption. If review time rises, report the extra minutes per additional catch and seek a ruling on that tradeoff. |
| Can we claim efficiency? | Measure owner preparation, interruptions and waiting separately. Count repairs, active and elapsed time, total tokens and tokens excluding cached input. At equal quality, require at least 25% fewer total tokens on each ticket with no additional active time, repairs or owner burden and no worse handoff. |

**P2 — Decide on adoption.** Keep the existing route if the result is mixed. If either experiment succeeds, propose only the supported change for owner approval. A failed pilot leaves the original evidence and workflow intact. Any proposed change to the governing Method, principles or Floor contract follows the project's [reopening rules](../../../CLAUDE.md#reopen-the-workflow-method). Keep the formal [39-run qualification](../workitems/2026-12-10-method-probes-gate-the-trial/README.md#now) separate and on hold. Its 13 variants each require three fresh passes on one approved basis. The pilot earns zero formal passes. The [approved criteria](../workitems/2026-12-10-method-probes-gate-the-trial/shape.md#expectations) and the held-out trial still govern graduation and retirement.

**Decision after the pilot.** Retain the current route under the [stopping rule](2026-12-14-optimized-workflow/decision.md#fresh-ticket-and-stopping-decision). Defer a new command, mandatory additional documents, automatic specialist dispatch and any change to the live gate.

## Log

## 2026-12-14 22:43+08:00 note proposal grounded in the workflow trials

Compared the recorded stress tests with the current Method and the owner's standing rules at `5310ed60`. The pilot design and thresholds are proposals. No trial, change of authority or rollout follows from this entry.

## 2026-12-14 23:00+08:00 note pilot controls

The owner requested the proposed work. The independent planning review at `3b7d08f3` identified an ambiguous control permission and a possible difference in review obligations. The [registration](2026-12-14-optimized-workflow/registration.md) separates safe advice from machine-readable permission and holds reviewer obligations constant. No default change is authorized by this entry.

## 2026-12-14 23:22+08:00 qa wording and review order trials closed

The [reader comparison](2026-12-14-optimized-workflow/handoff-results.md) tied at 7/9. Choosing the challenge first caught one additional queue input. The [repeat](2026-12-14-optimized-workflow/decision.md#fresh-ticket-and-stopping-decision) tied at four discoveries per order. All six repaired submissions passed the external replays and fresh handoffs. No default or qualification change follows.
