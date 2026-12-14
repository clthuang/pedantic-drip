---
id: 2026-12-14-method-documentation
type: plan
title: A recoverable history for Method tasks
status: draft
origin: plans/2026-12-02-principle-driven-problem-solving-every.md
---
# A recoverable history for Method tasks

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

The independent review of `c1197aef` requested changes. Resolve R1–R3 in the [review log](#log) before implementation. The plugin, trial and approval rules remain unchanged.

## Links

- [Original workflow and documentation inventory](2026-12-14-method-documentation/workflow-inventory.md)
- [Method gaps and local observations](2026-12-14-method-documentation/method-gaps.md)
- [Owner goals and boundaries](2026-12-02-principle-driven-problem-solving-every.md#why)
- [Method command and handoffs](../workitems/2026-12-10-method-probes-gate-the-trial/method-staffing.md#using-the-command)

## Design decision

**Start at the work item's README. Follow its links to the original request, accepted outcomes, decisions, task records and evidence.** Keep one authorized record per task. Make the step from an accepted request to a Method assignment explicit. Preserve the freedom to choose depth, split work and use one builder.

This is a proposal. The [seven observed gaps](2026-12-14-method-documentation/method-gaps.md#findings-in-order-of-impact) motivate it. It neither adopts new authority rules nor changes the current trial, Floor or merge criteria.

### What a reader should find

A fresh reader with just the repository and an item id should be able to answer six questions. A reader with the live assignment should additionally be able to verify whether work may continue.

| Question | Where to look | Who maintains it |
| --- | --- | --- |
| Who needs this, why now and what is out of scope? | Original request, brainstorm with PRD, or diagnostic report, reached from the work item's `## Links`. Use the roadmap when the source spans deliveries. | Intake conductor |
| What was accepted, by whom and against which version? | Governing requirements or mini-spec, applicable ruling in `log.md` and task case mapping. | Assigning parent |
| What design and approach were chosen or skipped? | Applicable design, contract and plan sections. For scoped work, the task's objectives and reasoned omissions can carry the answer. | Planner or builder |
| What was delegated and what changed? | Parent split, children, shared contract, assessments, replacements and combination at the authorized writer. The item links to the latest portable handoff. | Parent and writer |
| What succeeded, failed or remains unproved? | Versioned results for the relevant cases, independent review and project QA. | Reviewer submits proof, conductor records references |
| What should the next person do? | First line of `## Now` after any session markers, latest handoff and unresolved decisions or backlog references. | Conductor |

### Route work before assigning it

```mermaid
flowchart TD
    Input["Idea, request, defect, backlog or existing item"] --> Triage{"Unsettled question"}
    Triage -->|Problem or value| PRD["Brainstorm containing the PRD"]
    Triage -->|Cause| RCA["Reproduction and cause report"]
    Triage -->|Known intent| Item["Work item and acceptance source"]
    Triage -->|Advice only| Advice["Return advice or capture follow-up"]
    PRD -->|One delivery| Item
    PRD -->|Several deliveries| Plan["Roadmap"]
    Plan --> Item
    RCA -->|Fix now| Item
    RCA -->|Later| Later["Backlog with source"]
    Item -->|Existing fixed route| Static["Applicable project phases"]
    Item -->|Method selected| Parent["Parent verifies assignment and cases"]
    Parent --> Writer["Direct record or managed writer"]
    Writer --> Builder["Build, split when useful, combine"]
    Builder --> Review["Independent review on a pinned version"]
    Review -->|Failure| Recovery{"Within limits?"}
    Recovery -->|Yes| Builder
    Recovery -->|Cap| Assessment["Freeze and assess"]
    Assessment -->|One permitted operation| Parent
    Assessment -->|No permitted operation| Hold["Record stop and owner"]
    Review -->|Evidence| Result["Task outcome"]
    Static --> Project["Project checks and disposition"]
    Result --> Project
```

The two paths may coexist. The diagram maps responsibilities. Do the work once and reuse its evidence where it satisfies both sets of rules. Keep any governing project gates in their existing order. A review failure follows the Method's [bounded recovery rules](../../../plugins/pd/commands/method.md#L37), including assessment or a stop when required.

1. **Capture once.** Follow the [original intake routes](2026-12-14-method-documentation/workflow-inventory.md#intake-and-routing). Preserve the source id, location and revision on promotion. For backlog work, link the original line at the commit before it is ticked, including its originating issue. Add a reverse pointer to the roadmap when membership supplies the origin. Parked, dropped and advice-only routes end without a fabricated task.
2. **Find the owner.** For an existing pd item, resolve id, checkout, project stage, intake source, branch and allowed writer. Reuse its README and log. Refuse an ambiguous or conflicting binding. When the project requires a work item, a missing README is a visible incomplete handoff. A standalone Floor record in a project without pd item management can remain a single file reached by its explicit path.
3. **Choose the route explicitly.** Keep the existing route unless Method is selected. Respect [Floor's start guard](../../../plugins/pd/floor/guard.py#L398). With Floor already enabled, the authorized parent establishes the minimum record on the correct branch before guarded project edits. If the branch, writer or authority is unavailable, return the exact missing prerequisite. Never auto-enable, enroll or change a checkout to satisfy the brief.
4. **Prepare a Method assignment.** The assigning parent supplies the permitted scope, worked example, authority, limits and ordered outcomes. Map each task case to the applicable accepted criterion. Preserve the actual input and expected outcome that Floor needs. Derive this scoped text from the approved source and compare it on change. A helper may propose the mapping. The executor cannot authorize it.

## Write only what the work needs

| Situation | Minimum documentation in a pd project |
| --- | --- |
| One known local correction | Reuse the README, log and assigned task. Point to the example and test. Record why applicable omissions are safe. Keep the express mini-spec if that is the governing route. |
| Unclear product request | Keep exploration, alternatives, research, constraints, non-goals and success measures in one brainstorm. Promote after the open product questions are resolved or explicitly parked. |
| Unexplained failure | Keep reproduction, competing causes, evidence and recommendations in the RCA. Link the regression case to the diagnosed behavior. |
| New boundary or several steps | Keep contracts with the architecture that refers to them. Use the existing shape and plan where applicable. An independent executor receives a separate plan reference. |
| Several independent responsibilities | Retain one parent with shared decisions and integration cases. Give each accepted child only its own scope, outcomes, dependencies and proof. Use a roadmap only for separate deliveries. |

The [Method's five objectives](../../../plugins/pd/references/workflow-method.md#L100) still apply at the depth it selects. For each required stage, record the actual question, named check, assigned cases and observed result when available. For each permitted omission, point to the decision naming its objective and the evidence that answers it. A required stage cannot be excused by a file or an MVP label.

### One home for each fact

- **Project state** stays in README frontmatter. Keep exactly `## Now` and `## Links`. Put stable links under descriptive labels such as Origin, Acceptance, Design, Plan, Assignment and Evidence. Link to existing sections whenever they answer the question. Omit empty links. Preserve session markers and replace the next action on handoff. A managed Assignment link goes to the tracked handoff that identifies the writer and read command. It must work even when that command is unavailable.
- **Project rulings** stay in their original item log. Keep the authority, issue, answer and rationale there. For structural, interface or dependency changes add alternatives, trade-offs, a failure scenario, how to detect it and the superseded entry. Preserve applicable delegated-decision fields. An agent's task decision cites a project ruling. A project handoff cites a task-local decision. Never copy a decision into another log as fresh authorization.
- **Task execution** stays in the direct `task.md` or the managed writer. Record results, failed attempts, limits, escalations, splits, assessments and combinations through the authorized path. Use the [current record and review brief](../../../plugins/pd/scripts/pd-method-brief#L64) for live work. Do not use a saved export as the writer.
- **Portable history** uses the existing `handoff` entry. At a responsibility change, pause, cap, reopening or delivery, record only the changed facts and pointers needed to reconstruct that point. Coalesce events already covered by the same handoff. Keep raw traces local. Commit a short, safe description of any decisive observation that would otherwise exist only in local storage.

## How a handoff works

A handoff is an address and a short account of what the reader cannot recover from the address. It goes in the existing log format. Use a stable case id plus its source version. A bare “case 2” is ambiguous after a reorder.

| Reference | What to retain | When to stop relying on it |
| --- | --- | --- |
| Source, criterion or decision | Repository-relative path, unique heading or entry reference and case id. For historical evidence include the full source commit. For same-commit material inherit the checkout revision. | File or section missing, multiple matches, wrong item or changed relevant text. A link to a folder cannot identify a ruling. |
| Acceptance | Explicit affirmative, negative or pending disposition, authorized actor, decision reference and SHA-256 of the exact accepted requirements bytes. Bound the section from its heading to the next peer heading outside fences, or end of file. | Negative, ambiguous, superseded or missing authority. A changed set needs a fresh applicable ruling. A route with no required sign-off cites the governing exception and example. |
| Assignment | Root and task ids, branch, writer kind and accepted record SHA-256. For managed work also retain the writer revision, record and work versions, lineage and applicable integration digests. | Wrong writer, changed cases, superseded task, new child version or inaccessible current projection. Always consult the writer before acting. |
| Proof | Full reviewed commit, case-to-check map, observed result, reviewer identity or command, supporting test or receipt, omissions and remedy. Separate product review from project QA and release. | Changed relevant inputs, missing proof, dependent reviewer, open blocker or an untested required case. Retain the old verdict as history. |
| Continuation | Next action, responsible role, blockers, remaining limits, deferred issue ids and how to verify recovery. | An unresolved decision remains open until its authorized answer is recorded. Supersede prior handoffs by reference. |

For a live handoff, send only role, unresolved question, checkout, revision, section pointers and constraints unavailable at source. The recipient resolves the references before working and rechecks them before submission. Apply the [existing clarity review policy](2026-12-02-principle-driven-problem-solving-every.md#L86) to its covered handoff materials. Exclude private discussions, raw session state, secrets and machine-specific home paths from the portable record.

### How the reader decides what can be trusted

1. Start with the item id and a specific checkout revision. Use the [item reader](../../../plugins/pd/scripts/pd-status#L23) for project state. Read the latest committed handoff and follow references to earlier decisions. Read the task separately. An open task can use the live brief. For a closed one, inspect the authoritative direct record or the authorized managed read because the [brief rejects closed tasks](../../../plugins/pd/scripts/pd-method-brief#L81).
2. Check each mandatory reference at its stated revision. Show the last published observation and any live change side by side. If the writer is unavailable, show the last recorded evidence with its date and the next person to contact. A missing managed writer must never trigger a switch to direct mode.
3. For required sign-off, capture the user's actual answer and an explicit disposition of `approved`, `declined` or `pending` in the governing decision. Bind the disposition to the accepted bytes and check the actor's authority. Conflicting answers, a missing version or an ambiguous legacy answer require clarification. Never infer approval from an answer line alone.
4. Compare every accepted outcome with its current task cases and each required check. An uncovered case remains open. An authorized deferral must name its rationale, destination and owner. It cannot satisfy a required pass. A reviewer still judges whether a test demonstrates the claimed outcome.
5. Return the evidence locations, separate task and project states, missing facts and next safe action. The reader makes no state changes. An existing gate refusal takes precedence. The reader may identify a stricter documentation gap without awarding or revoking Floor completion.

For a pd item the conductor updates the README and appends the handoff in one commit. Identify a retry by item, task, writer revision or direct digest, event and evidence version. Check for the same entry first. A partial update, conflicting payload or concurrent change calls for a fresh read and reconciliation. Never rewrite earlier entries to make a retry fit. For a standalone direct record, keep the source and scope in Why, the changes in the decision log and remaining proof in the named checks and results.

### Avoid invalidating the proof

1. **Before review**, the conductor commits the current project handoff and all required documentation edits. A direct assignment needed by another checkout must be tracked there. For managed work, capture a read-only summary of the writer's accepted scope, cases, relevant decisions, children, outstanding proof and next step in the item log. Link existing tracked content. Label local-only references and include enough safe evidence to interpret them offline. Recheck the writer revision after capture. Discard an inconsistent read.
2. **At review**, pin the resulting clean delivery commit. Resolve the brief and compare the actual code, tests, contracts and writer basis. A reviewer submits a verdict through the permitted channel. Only Floor can mark the task done. Existing project checks, decisions and release authorization remain independent.
3. **After review**, keep the receipt bound to that commit. Use the next authorized project documentation commit for the historical outcome. For an exact-head managed merge, capture the receipt from the live writer before cleanup, then publish it through a subsequent approved documentation change after integration. Never append a commit to the proved branch and reuse its completion. If the project requires same-branch finish edits first, make those edits, then obtain fresh proof at the new head before relying on it.
4. **While publication is pending**, the committed handoff shows the last checkpoint and the proof still due. The live reader may show a newer result with its source. A reader lacking the writer reports the last known revision and the missing evidence. A lost receipt requires fresh proof. No guessed pass, silent enrollment or automatic merge.
5. **On change**, compare the source and task references, including each objective. Preserve old failures. Reopen affected work and ancestors through the writer, keep unaffected proofs, then repeat the changed checks and parent integration. A formatting-only edit requires a fresh reference and an impact check. Apply the stricter existing gate whenever it requires reproof.

A repository-only reader can reconstruct the last published state and decide the next safe action. Live continuation also needs the writer, current authority and verified inputs. A portable record never grants permission to approve or merge.

### Worked handoff for a CSV import

The [CSV study](../workitems/2026-12-10-method-probes-gate-the-trial/csv-replication.md#why-a-clean-score-was-insufficient) illustrates what a new reader needs. These are saved observations for the one-builder Method run, Lake. Both commit ids belong to the experiment's checkout. The original delivery and the repair each passed the same 12 initial comparisons.

| Experiment revision | Added quoted-record cases with two and four workers | Evidence available here |
| --- | --- | --- |
| `1ca1f4899f99688f40fcac991573c8769a50dd22` | The plain control passed. Three inputs raised `EmptyDataError`, including the file with 2,700,000 expected rows. | The tracked study includes a minimal input and explains the missed boundary. |
| `b37f6218ae06f357fdf5df319bb16db5cb0d2b15` | All four inputs matched the serial reader. The saved final suite reported 121 passes. | The study records the outcome. Reproduction needs the separate experimental source and fixtures. |

Source for the full revisions and comparison results is the local study directory `agent_sandbox/2026-12-14/csv-replication/proof/lake/`, in `fix1/closure.json` and each run's `summary.json` and `multiline.jsonl`. The table preserves the relevant observations for a reader without that directory. It grants no new approval.

The example below uses invented case, child and file names to show how the same situation would be recorded.

- **Origin and intent.** The item README points to the intake decision and `shape.md`, requirement `B2`. A user skipping one record expects a quoted field with a newline to count as one record.
- **Assignment.** Root `import` links `B2` to task case 2 at the accepted record digest. The plan points to the reader contract. A child owns record boundaries. The parent owns the public import result.
- **Evidence.** Record the quoted-record failure against the first commit and add the exact input and expected rows to a tracked regression test. A count alone is insufficient.
- **Resume.** Point Now to the open case. Name the child whose proof needs refreshing, the parent check to rerun and the unaffected work to retain. After repair, cite both versions and the independent result. Keep project QA pending until it has its own evidence.

An example of the proposed entry after the first failure follows. Angle brackets mark references the conductor must resolve before saving it. The source commit is the study revision in the experimental checkout.

```text
## 2026-12-14 15:30+08:00 handoff quoted record recovery
Assignment: import, managed, <writer revision>, <record SHA-256>, pd-floor tree show --record
Acceptance: <source revision> shape.md#requirements B2, <ruling reference>
Coverage: B2 -> import case 2 -> record-boundaries case 1 -> skip-quoted -> parent import-output
Observed: 1ca1f4899f99688f40fcac991573c8769a50dd22 failed skip-quoted with EmptyDataError
Open: child record-boundaries needs correction, parent import-output and project QA still due
Next: parent requests child correction against <test path and case>, then verifies the assembly
```

A cross-agent request for this example fits in four lines.

```text
Stage: mvp
Independent reviewer in <checkout> at <full commit>. Compare <base> to that revision.
Resolve <item README> under Links and <brief> for B2, case 2.
Does skipping one quoted record preserve the next row? Return verdict and evidence locations.
```

## Implementation order and acceptance

Start with a reader and fixtures. Add writing only after the reader can distinguish a recoverable record from a plausible-looking incomplete one. Steps 2 and 3 can proceed in parallel. The original Specify gate issue also affects projects outside Method. Track its correction separately so they receive the same protection.

| Step | Depends on | Change to test | Acceptance before moving on |
| --- | --- | --- | --- |
| **1 · Read the history** | None | Read-only resolver over existing project files, direct records and the authorized managed read. Expose item state, task state, proof version, unresolved references and next action separately. | A task without README and an item without a task are each identifiable. A closed task beside open Verify remains open at project level. Reading creates no assignment or enrollment. Covers G1, G2 and G7. |
| **2 · Bind intake** | 1 | Add origin and assignment references at promotion. Check any required ruling against its authority and accepted version. | Test direct request, idea, RCA, backlog, roadmap, resume and advice. Preserve the pre-promotion text. A missing section, duplicate decision id, “No”, stale approval or unauthorized answer never counts as permission. The correct positive control succeeds. Covers G1 and the three original intake findings. |
| **3 · Check coverage** | 1 | Compare accepted cases, selected stages, skip decisions, checks and independent results. Keep document selection in the Method. | Missing case 2, a stale stage link, a reordered case and a forbidden skip each name the affected outcome. A justified omission and joint planning retain both objectives. A passing command alone cannot stand in for required review. Covers G3 and G6. |
| **4 · Preserve handoffs** | 2 and 3 | Generate the minimal log entry and links at handoff. Re-read the live basis before accepting it. Leave project state and task authority with their owners. | Exercise direct and managed cases, an interrupted write, a cap, a superseded child and a changed child at the same parent head. A retry produces one effective entry. A later publication keeps the exact proof version. Covers G2, G4, G5 and G7. |
| **5 · Test recovery** | 4 | Run the reader trial below, then decide whether to integrate the behavior into normal intake. | Every mandatory outcome passes. Report individual failures, access limitations and added work. No removal of existing gates or credit towards formal qualification. |

### Reader trial to run before rollout

Use three matched examples with and without the proposed handoff. Include a local correction, an ambiguous feature promoted through a roadmap, and a diagnosed failure that split and reopened. Pin inputs and expected answers before dispatch. Use different readers with no prior chat or shared scratch directory. Keep model, effort, time allowance and task constant within each pair. Use a separate clean clone for the repository-only read and an authorized checkout for live confirmation.

- **Comprehension.** Score the six questions above against independently prepared answers with evidence locations. Require 6/6 per proposed example. “Unavailable” counts only for a deliberately withheld live fact when the reader identifies its owner and the safe next action.
- **Correctness.** Require every applicable acceptance case to reach a current result or explicit open gap. Require zero false approvals, false completions and unresolved mandatory historical pointers. Inject a stale child, missing section, changed objective and absent writer separately. Verify a clean control succeeds.
- **Cost.** Record time to first correct next action, files opened, prompt bytes, total tokens and new maintained documents. The small correction adds zero standalone stage documents. Report raw paired results. Three examples can reveal failure modes but cannot establish a general speed advantage.
- **Stop and rollback.** Any false permission or lost failure blocks adoption. Disable the proposed writer, retain all entries and resume through the original route. Keep the reader available for diagnosis. A future change to a [governed Method dependency](../../../CLAUDE.md#L74) follows the repository's reopening rule.

### Alternatives considered

| Choice | Benefit | Failure to anticipate and test |
| --- | --- | --- |
| Fixed bundle of separate brainstorm, PRD, design and verification files | Uniform names | A one-line fix acquires empty files or copied facts. Measure extra documents and drift after one changed requirement. |
| Task and local writer alone | Smallest writing cost | A new clone loses the rationale or authority. The clone comparisons already demonstrate the limitation. |
| **Existing index with scoped handoffs** | Fits current tools and lets a new reader follow evidence across tasks | A stale link or late history commit could falsely suggest closure. Exercise the reference mutations and exact-head check above. |

## Log

## 2026-12-14 17:01+08:00 note intake review

Reviewed the original workflow at `e6660140`. The inventory records the observed promotion, link and sign-off behavior. This draft leaves the delivery roadmap and the probe campaign unchanged.

## 2026-12-14 17:07+08:00 note assignment and recovery

Compared direct and managed records in temporary repositories. A fresh clone could reproduce the committed direct assignment. It could not reconstruct the managed writer from the same Git history. A log-only commit advanced the managed head and invalidated the earlier completion.

## 2026-12-14 17:10+08:00 note proposed design

Proposed reusing the project index and task writer, preserving source revisions on promotion, checking case coverage and separating proof from later publication. The reader trial is prospective.

## 2026-12-14 17:16+08:00 note review evidence

The four original workflow suites in the inventory passed 185 checks. The focused pytest run passed 139 cases in 781.35 seconds across `test_pd_method_brief.py` and the Floor record, checks, tree bindings, tree integration and tree done suites. All three Markdown sources rendered without warnings. All 116 link occurrences resolved in the source review, including named headings and numbered lines. The pre-existing ten lint errors in the probe work item remain recorded in the inventory. These checks cover the reviewed implementation and the documents. They give no credit toward the proposed reader trial or the 39 live probes.

## 2026-12-14 17:26+08:00 review joint design and plan — Codex gpt-6-astra xhigh (fallback: no)

Verdict: changes requested. Commit: c1197aefdab49eccbbcd9f9b87cdacb6e2ab2ca5
Stage: production

- R1 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation.md:119 — A managed task at its failure limit cannot publish the required README and log edits. Specify who retains the pending handoff, what the next reader sees while it remains unpublished, and when authorized recovery permits publication. Cover a stop with no permitted operation.
- R2 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation.md:176 — Steps 1–4 lack a shared record format, reader and writer interfaces, refusal behavior, file ownership and runnable acceptance checks. Specify those contracts and fixture locations with a proof command and result path per step. Establish disjoint edits before running steps 2 and 3 together.
- R3 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation.md:178 — Step 3 omits the worked example required by the parent. Verify that it resolves and demonstrates the assigned input and outcome. Test a correct example against absent, broken and mismatched ones. Missing evidence must identify the parent prerequisite and leave Floor status alone.

The independent reviewer checked the three documents and four review sources at the pinned revision. The conductor verified the findings separately in the source and disposable local repositories.

- **R1.** After three failed command checks, the [managed start check](../../../plugins/pd/floor/checks.py#L105) and [write guard](../../../plugins/pd/floor/guard.py#L449) refused edits to both files before and after a valid freeze. All four attempts returned exit 2. The frozen commit and [receipt revision](../../../plugins/pd/references/workflow-method.md#L242) stayed current.
- **R2.** The [handoff example](../../../plugins/pd/references/log-entries.md#L121) leaves the new fields unspecified. Compare [contracts and tests](../../../plugins/pd/skills/designing/SKILL.md#L27) with [task boundaries](../../../plugins/pd/skills/planning/SKILL.md#L53). At the same commit, an unpublished README edit changed [project status](../../../plugins/pd/scripts/pd-status#L23). In a separate managed fixture, guarded README and log writes advanced the [work version](../../../plugins/pd/floor/tree.py#L1337) from 0 to 2 while the record digest stayed constant. Distinguish the committed view, the live record and the version used for proof.
- **R3.** The [review brief](../../../plugins/pd/scripts/pd-method-brief#L81) accepted all four example variants. Its structural checks cannot establish the [worked example requirement](../../../plugins/pd/references/workflow-method.md#L21) in [G3](2026-12-14-method-documentation/method-gaps.md#L11).
