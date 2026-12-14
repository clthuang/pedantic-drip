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

**Keep the existing workflow.** The [pilot](#using-the-pilot-for-diagnosis) remains optional. In two [native Codex runs](2026-12-14-method-documentation/native-comparison.md#results), fresh readers recovered all six answers on every intact case. Both groups made the same first decision in each pair. All four readers who saw stale parser proof selected proceed while correctly describing how to renew that proof. The next comparison should [separate permission to integrate from the repair action](2026-12-14-method-documentation/native-comparison.md#where-the-decision-failed).

## Links

- [Proposed workflow after the stress tests](2026-12-14-optimized-workflow.md) · [Adoption tests](2026-12-14-optimized-workflow.md#how-to-decide-whether-to-adopt-it)
- [Moonhook fishing game and team handoff](2026-12-14-method-documentation/moonhook-experiment.md) · [Three-workflow results](2026-12-14-method-documentation/moonhook-results.md#decision)
- [Three-workflow transit experiment](2026-12-14-method-documentation/transit-experiment.md) · [End-to-end results](2026-12-14-method-documentation/transit-results.md)
- [Native Codex comparison without skills](2026-12-14-method-documentation/native-comparison.md)
- [Corrected fixtures, fresh comparison and remaining limit](2026-12-14-method-documentation/reader-retest.md)
- [First reader trial and individual scores](2026-12-14-method-documentation/reader-trial.md)
- [Original workflow and documentation inventory](2026-12-14-method-documentation/workflow-inventory.md)
- [Method gaps and local observations](2026-12-14-method-documentation/method-gaps.md)
- [Risk triage and premortem](2026-12-14-method-documentation/method-gaps.md#investigation-of-the-first-design-review)
- [Owner goals and boundaries](2026-12-02-principle-driven-problem-solving-every.md#why)
- [Method command and handoffs](../workitems/2026-12-10-method-probes-gate-the-trial/method-staffing.md#using-the-command)

## Design decision

**Start at the work item's README. Follow its links to the original request, accepted outcomes, decisions, task records and evidence.** Keep one authorized record per task. Make the step from an accepted request to a Method assignment explicit. Preserve the freedom to choose depth, split work and use one builder.

For the pilot add [one read-only helper](#architecture) and reuse the existing files. The conductor remains the only publisher. The [seven observed gaps](2026-12-14-method-documentation/method-gaps.md#findings-in-order-of-impact) explain why. Authority, the current trial, Floor and merge criteria stay unchanged.

### What a reader should find

A fresh reader with the history and item id should be able to answer six questions **as of the last published checkpoint**. Only the live assignment can establish what has changed since then.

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
    Assessment -->|No permitted operation| Hold["Stop, tell the owner and flag any unpublished record"]
    Review -->|Evidence| Result["Task outcome"]
    Static --> Project["Project checks and disposition"]
    Result --> Project
```

The two paths may coexist. The diagram maps responsibilities. Do the work once and reuse its evidence where it satisfies both sets of rules. Keep any governing project gates in their existing order. A review failure follows the Method's [bounded recovery rules](../../../plugins/pd/commands/method.md#L37), including assessment or a stop when required.

1. **Capture once.** Follow the [original intake routes](2026-12-14-method-documentation/workflow-inventory.md#intake-and-routing). Preserve the source id, location and revision on promotion. For backlog work, link the original line at the commit before it is ticked, including its originating issue. Add a reverse pointer to the roadmap when membership supplies the origin. Parked, dropped and advice-only routes end without a fabricated task.
2. **Find the owner.** For an existing pd item, resolve id, checkout, project stage, intake source, branch and allowed writer. Reuse its README and log. Refuse an ambiguous or conflicting binding. When the project requires a work item, a missing README is a visible incomplete handoff. A standalone Floor record in a project without pd item management can remain a single file reached by its explicit path.
3. **Choose the route explicitly.** Keep the existing route unless Method is selected. Respect [Floor's start guard](../../../plugins/pd/floor/guard.py#L398). With Floor already enabled, the authorized parent establishes the minimum record on the correct branch before guarded project edits. If the branch, writer or authority is unavailable, return the exact missing prerequisite. Never auto-enable, enroll or change a checkout to satisfy the brief.
4. **Prepare a Method assignment.** The assigning parent supplies the permitted scope, worked example, authority, limits and ordered outcomes. Map each task case to the applicable accepted criterion. Preserve the actual input and expected outcome that Floor needs. Derive this scoped text from the approved source and compare it on change. Check [one worked example](#check-the-parent-example) before acceptance and again on resumption. A helper may propose the mapping. The executor cannot authorize it.

## Write only what the work needs

| Situation | Minimum documentation in a pd project |
| --- | --- |
| One known local correction | Reuse the README, log and assigned task. Verify the parent’s worked input and outcome against the test. Record why applicable omissions are safe. Keep the express mini-spec if that is the governing route. |
| Unclear product request | Keep exploration, alternatives, research, constraints, non-goals and success measures in one brainstorm. Promote after the open product questions are resolved or explicitly parked. |
| Unexplained failure | Keep reproduction, competing causes, evidence and recommendations in the RCA. Link the regression case to the diagnosed behavior. |
| New boundary or several steps | Keep contracts with the architecture that refers to them. Use the existing shape and plan where applicable. An independent executor receives a separate plan reference. |
| Several independent responsibilities | Retain one parent with shared decisions and integration cases. Give each accepted child only its own scope, outcomes, dependencies and proof. Use a roadmap only for separate deliveries. |

The [Method's five objectives](../../../plugins/pd/references/workflow-method.md#L100) still apply at the depth it selects. For each required stage, record the actual question, named check, assigned cases and observed result when available. For each permitted omission, point to the decision naming its objective and the evidence that answers it. A required stage cannot be excused by a file or an MVP label.

### One home for each fact

- **Project state** stays in README frontmatter. Keep exactly `## Now` and `## Links`. Put stable links under descriptive labels such as Origin, Acceptance, Design, Plan, Assignment and Evidence. Link to existing sections whenever they answer the question. Omit empty links. Preserve session markers and replace the next action on handoff. A managed Assignment link goes to the tracked handoff that identifies the writer and read command. It must work even when that command is unavailable.
- **Project rulings** stay in their original item log. Keep the authority, issue, answer and rationale there. For structural, interface or dependency changes add alternatives, trade-offs, a failure scenario, how to detect it and the superseded entry. Preserve applicable delegated-decision fields. An agent's task decision cites a project ruling. A project handoff cites a task-local decision. Never copy a decision into another log as fresh authorization.
- **Task execution** stays in the direct `task.md` or the managed writer. Record results, failed attempts, limits, escalations, splits, assessments and combinations through the authorized path. Use the [current record and review brief](../../../plugins/pd/scripts/pd-method-brief#L64) for live work. Do not use a saved export as the writer.
- **Portable history** uses the existing `handoff` entry. At a responsibility change, pause, reopening or delivery, record the observation and pointers once. Keep raw traces local and summarize decisive local evidence safely. At a cap, follow the [publication exception](#when-a-managed-check-hits-its-limit) first.

## How a handoff works

A handoff is an address and a short account of what the reader cannot recover from the address. It goes in the existing log format. Use a stable case id plus its source version. A bare “case 2” is ambiguous after a reorder.

| Reference | What to retain | When to stop relying on it |
| --- | --- | --- |
| Source, criterion or decision | A pinned location with a unique selector. Preserve the pre-promotion source even after the task changes. | Unavailable bytes, ambiguous location, different item or superseding decision. |
| Acceptance | The original ruling and accepted section, or the specific rule allowing work without sign-off. | A negative, ambiguous, unauthorized or superseded answer. A changed set needs a fresh applicable ruling. |
| Assignment | Stable outcome id, task case and observed writer identity. Retain a summary of managed work for offline readers. | Wrong writer, new scope, changed case order, replacement, missing projection or changed child. |
| Proof | Version of the delivered work, covered cases and checks, result and reviewer or command. Keep product proof separate from project QA and release. | Changed inputs, missing proof, dependent reviewer, open blocker or untested required case. Preserve prior verdicts. |
| Continuation | Responsible role, blockers, remaining limits, deferred issues and next action. | An unresolved decision remains open until its authorized answer is recorded. |

For a live handoff, send only role, unresolved question, checkout, revision, section pointers and constraints unavailable at source. The recipient resolves the references before working and rechecks them before submission. Apply the [existing clarity review policy](2026-12-02-principle-driven-problem-solving-every.md#L86) to its covered handoff materials. Exclude private discussions, raw session state, secrets and machine-specific home paths from the portable record.

### Check the parent example

The [parent supplies a worked case](../../../plugins/pd/references/workflow-method.md#L21) for each assignment, including a child. Before accepting work, when planning passes to execution, on restart and before relying on proof, resolve an example from `## Why` or its explicit link. One applicable example suffices. Check all assigned outcomes for coverage separately.

1. Resolve the example in the assigned record bytes. For a link, match its path and fragment to exactly one target at the supplied revision. Compare it with the current version as well. A file with the wrong section fails.
2. Identify the exercised interface, the input or action there and the observable output. Compare both sides to the **same** numbered `## DoD` pair and trace that pair to the parent’s authorized outcome. Changing only the input, output, boundary or order must be detectable. A heading, a check name or a repeat of the goal alone proves nothing.
3. Use the [contract](#contracts) to check identity and wording. The recipient still checks that the worked steps actually produce the claimed observation at this boundary. For a mismatch or insufficient detail, report the affected case and missing fact to the assigning parent. The responsible role records the decision through the permitted task path as the [Method directs](../../../plugins/pd/references/workflow-method.md#L31). Hold the assignment pending clarification. The reader never edits a record or decides Floor status.

### When a managed check hits its limit

The [managed guard](../../../plugins/pd/floor/guard.py#L449) can prevent the very edit a handoff would require. **Defer document publication while any cap in this managed tree is pending.** This conservative choice avoids disturbing a sibling’s receipt by advancing the shared revision. It applies to publication only. Keep the existing procedure for other limits.

| Writer observation | Conductor action | What the next reader can recover |
| --- | --- | --- |
| Pending, before or after freeze | Leave README, project log and task files untouched. Use the writer’s [freeze procedure](../../../plugins/pd/references/workflow-method.md#L234). Check task, check, round, requested and issued revisions, canonical head and unchanged tree before independent assessment. | The writer retains the pending check, evidence and any issued receipt. The repository still shows the previous checkpoint. Even a visible freeze commit cannot establish an assessment or release. |
| No permitted operation, missing authority, refusal or stale receipt | Stop. Give the owner or assigning parent the reason, assessment, evidence locations, missing decision and next safe action through the permitted return channel. The conductor owns the unpublished task entry and project update. No helper write, alternate checkout or new store. | The live reader reports the pending cap and missing entries. If a session loses the assessment, its contents are unknown. Obtain the actual assessment or arrange a fresh one under the existing limits. Do not infer an answer or reset a counter. |
| Exactly one permitted operation accepted | Confirm the original receipt now has [`consumed_revision`](../../../plugins/pd/floor/tree.py#L463), the matching pending cap is cleared and the expected operation is in the writer history. Re-resolve replacements, ancestors, branch heads and any other caps. | Use the writer’s recorded operation. Complete only missing assessment, outcome, deferred work, follow-ups, decisions and assumptions via the authorized task log. Then the conductor can publish the project handoff once when edits are allowed, before new proof. |

An issued receipt alone never releases work. A [refused split can still advance the revision](../../../plugins/pd/floor/tree.py#L513). Refresh a stale freeze through the writer before assessment. If the receipt was consumed, never replay the operation to repair a missing document. Follow the [second-cap rule](../../../plugins/pd/references/workflow-method.md#L277) on recurrence. If the task log remains unwritable, its required entry stays visibly outstanding. With no permitted recovery this can be indefinite. A message cannot satisfy the durable record requirement.

## Shared contract for the proposed pilot

### Architecture

Use one read-only helper. The conductor supplies references and applies a reviewed edit through existing permissions. The [status command](../../../plugins/pd/scripts/pd-status#L23) reads working files and the [brief](../../../plugins/pd/scripts/pd-method-brief#L74) needs an active, open task. Extending either to select a historical tree, interpret closed tasks and propose log edits would mix different responsibilities. Reuse their parsers and the writer’s own reads. Keep ordinary intake, Floor and the review command independent of the pilot.

```mermaid
flowchart LR
    Conductor -->|Request| Helper["method_handoff.py"]
    Git["Selected Git tree"] -->|Reference| Helper
    Floor["Authorized record and tree"] -->|Observation| Helper
    Helper -->|Report| Reader["Recipient or conductor"]
    Helper -->|Proposal| Conductor
    Conductor -->|Checkpoint| Item["Existing README and log"]
```

### Contracts

The pilot exposes this interface for a pd item. Run it from the specified checkout. Use the configured artifact root. No additional file is required of a standalone direct task. That task keeps its source and example in Why, its choices in the decision log and proof in its named results.

```text
modules: plugins/pd/scripts/method_handoff.py
Entry: python3 -B <plugin>/scripts/method_handoff.py read|bind|check|prepare
stdin Request = {item, task, at:Commit, live:bool, draft:Checkpoint|null}
stdout Report = {published:View|null, observed:View|null, issues:[Issue],
                 proofDue:[Text], next:Text, proposal:Proposal|null}
View = {project:Text|null, phase:Text|null, taskState:Text|null,
        event:Checkpoint|null, basis:Observation|null}
Issue = {kind:missing|ambiguous|stale|authority|example|coverage|cap|conflict|invalid,
         where:Text, owner:Text, action:Text}
Proposal = {base:Commit, readmeBefore:Hash, logBefore:Hash, readme:Text, append:Text}
Reference = {at:Commit, path, select, sha256:Hash}
Observation = {task, branch, head:Commit, record:Hash, managed:Tree|null}
Tree = {revision:Int, record_version:Int, work_version:Int, parent:Text|null,
        children:[{task, commit:Commit|null, version:Int|null}], integration:{check:Hash,...}}
Acceptance = {source:Reference, disposition:approved|declined|pending, actor, authority:Reference}
Binding = {origin:Reference, source:Reference, ruling:Reference|null, exception:Reference|null,
           cases:[{id, n:Int}], example:{n:Int, boundary, location:why|Reference}|null}
Checkpoint = {id, previous:Text|null, binding:Binding, basis:Observation,
              reason:assignment|transfer|pause|recovery|reopen|delivery,
              evidence:[Reference], summary, open:[Text], owner, next}
New decision using the existing format, one extra line: Acceptance: <Acceptance JSON>
New handoff using the existing format, one extra line: Method: <Checkpoint JSON>
```

**Encoding.** Objects have exactly the listed keys. `integration` maps check names to digests. Null `managed` means direct. Null `example` represents a missing prerequisite. Bare values are nonempty strings unless typed or shown as literals. Use UTF-8, one compact JSON object per line, no duplicate keys. `Int` is a nonnegative integer, `Commit` a full lowercase Git commit object id and `Hash` a lowercase 64-digit SHA-256. Lists preserve order. Use the [existing heading, suffix and entry reference rules](../../../plugins/pd/references/log-entries.md#L7). Identify the item by its directory and root id, the event by its unique id within the item. `previous` identifies the prior published Method event or is null for the first. The conductor fixes the event id before the first edit. For managed recovery use the consumed freeze commit as the id. Never derive it from a later work version.

**References.** Resolve a literal repository-relative regular file inside the specified commit, ignoring replacement objects. Refuse traversal, symlinks and ambiguous or missing objects. `select` is `heading:` plus the exact Markdown heading including hashes, `entry:` plus the entry reference, or `line:` plus the original one-based line number for a backlog source. Match exactly once outside fences. Hash raw bytes from the start of the selected line through its line ending for a single line, or up to the next heading at the same or higher level or EOF for a section or entry. Preserve original line endings. Use an already committed reference. This avoids embedding the containing commit’s own id. For current obligations compare the selection to the current bytes and later rulings too. A historical origin and an old failure remain historical.

**Operations.** `at` selects the project commit. `item` selects the root work item, `task` the full task id. Require both to match the references and the observed binding. A child is observed on its assigned branch. Only the authorized conductor on the item branch publishes a project update after checking that observation again. The first three operations return no proposal. The helper never changes Git, the writer, enrollment, approvals or completion. Each step below adds its operation to the same module.

| Operation | Inputs and behavior |
| --- | --- |
| `read` | With `draft=null` read the README, log and any tracked direct task **from the selected Git tree**. Return the latest applicable checkpoint and unresolved evidence. A managed summary is an observation as of publication. With `live=false` leave `observed` null and direct the recipient to verify the writer before acting. With `live=true` also show the working project and authorized record side by side with the published view. Flag divergence. |
| `bind` | Read and validate the proposed draft or, for null, the published binding. Require the original source, exact accepted section, one ruling **or** one applicable exception, and the parent’s ordered mapping of stable outcome ids to positive case numbers. The ruling selects an already committed decision. Require `approved`, an affirmative answer, matching actor and authority, and the same source including its digest. The conductor records these fields together with the original answer when granted. Never amend an old log entry. An exception must cite the rule permitting this route and its applicable example. |
| `check` | Use `live=true` at the assigned head. Repeat binding and compare case pairs, example, stage objectives, omissions, results and dependencies to the live record. Expose exact open proof separately from missing prerequisites. A future test can be due at assignment. No result counts until the evidence actually exists for this version. |
| `prepare` | Require a draft. For live work repeat `check` and require a current, stable observation matching the proposed basis. Emit only the expected base, hashes of the two existing files, complete replacement README and append-only handoff text. Preserve frontmatter, session markers and unrelated links. Link the origin, ruling and assignment from Links. Set Now to the next action. Allow `live=false` only for a later `delivery` publication with pinned proof of both delivery and authorized integration on the receiving branch. Never use it for an active tree or a recovery. Give no live credit. |

**Failures.** Exit 0 means the requested comparison or proposal succeeded. For an already published event return 0 with no proposal. For a pending cap return 1 and `cap` even when it also explains a refused brief. Exit 1 returns the partial views and all known issues with no proposal. Exit 2 returns an `invalid` issue for unreadable input or invalid structure. Neither success nor absence of proof due grants permission. Empty history, missing README, missing writer and missing assignment must be distinguishable. An ordinary legacy entry remains readable as text. It supplies no implicit typed approval. The conductor checks authority, verbatim meaning and delegation against the named sources, including the [required delegated decision fields](../../../plugins/pd/references/log-entries.md#L28). Conflicting, unclear, expired or reserved decisions go to the responsible parent or owner. Never treat “No” as a yes. Record any clarification in a new decision.

**Case check.** The parent supplies one mapping per ordered task case. Preserve repeated criterion ids when one outcome needs several cases. Check every accepted outcome in scope against the mapping and list any deferred outcome with its owner, reason and destination. A deferral cannot count as a pass. For the worked case, use the numbered pair from the assigned record and resolve either Why itself or the exact linked target named there. Require the named boundary and both sides of the pair in the worked passage. Compare the text around `->` after trimming outer whitespace only. If only part of a pair or an ambiguous passage matches, request parent clarification. Missing or changed targets yield the same parent issue even if another check also fails. On failure return `example` with the task, case or missing locator, parent and required correction. [Check the meaning](#check-the-parent-example) even when the strings match. Compare each objective and `proved by` link to a check and its cases. Trace each omission to the evidence and rule permitting it. Inspect independent results and executor identity separately from command output.

**Evidence.** Use the handoff’s existing readable `Next` line for a short action and pointer to the structured entry. Summarize the assigned scope, decisive observations, affected cases and checks, lineage including replacements, remaining limits, failures, omissions and remedy in `summary` and `open`. Cite prior entries or tracked sections for detail. Require a proof reference for each claimed pass identifying its delivery commit, case, check, reviewer or command and result. Distinguish local observations from proof another reader can verify. Use the previous event for unchanged context. Keep references and claims in the item, outside the agent prompt.

### Using the pilot for diagnosis

From the repository root, send one request to the [reader](../../../plugins/pd/scripts/method_handoff.py#L363). The example uses an existing item with no published Method assignment at `9c29c2ad`.

```sh
item=2026-12-10-method-probes-gate-the-trial
at=$(git rev-parse 9c29c2ad)
printf '{"item":"%s","task":"%s","at":"%s","live":false,"draft":null}\n' "$item" "$item" "$at" |
  python3 -B plugins/pd/scripts/method_handoff.py read
```

Expect exit 1, the active project in Verify, a missing assignment, and no proposal. The history still tells the reader where to look. The absence of an assignment in Git says nothing about whether an external writer exists. On an assigned checkout, select its current head and use `live=true` to see the writer as well. In a direct task, `published.basis` describes the tracked task at the selected commit. Compare it with `published.event.basis` for the older checkpoint and `observed.basis` for the live record.

For disposable tests of the publication path, follow [the fixture](../../../plugins/pd/scripts/test_method_handoff.py#L615).

1. Use the [decision format](../../../plugins/pd/references/log-entries.md#decision). In the accepted section, give each case its own line such as `B1: read report -> total 2`. In Why or its linked section use `Reports API example: read report -> total 2`. The example can appear in a fenced block.
2. Send the draft to `bind`, then `check` with the live basis. The conductor reviews the original answer and the meaning of the example. A matching label alone cannot show that the test exercises that behavior.
3. Carry applicable prior questions and every current `proofDue` string into `open`. A live result can satisfy the writer locally and still need a portable receipt. Include any additional gaps returned by `prepare`. Record only observations until a delivery receipt supports a pass. The [helper](../../../plugins/pd/scripts/method_handoff.py#L745) detects common pass phrases. It cannot interpret arbitrary prose or decide that an earlier project question has been settled.
4. Leave the proposed edits in the test checkout. Only the conductor may apply them. A missing writer goes to the assigning parent. For a managed recovery, the [writer reserves structural entries](../../../plugins/pd/floor/tree.py#L594). Use the assessed operation’s reason with `Assessment:` or the authorized decision `Assessment for <freeze commit>: …` as in the [guard test](../../../plugins/pd/scripts/fixtures/handoff_publication.py#L85). Keep the original failed results.

### Publish without invalidating proof

1. **Observe.** For live work require the named checkout, full current head, matching item, branch and writer. Re-read those bindings around each capture. For an open task resolve [the brief](../../../plugins/pd/scripts/pd-method-brief#L64). Hash the exact bytes at `record.path` for direct work, or the verbatim `pd-floor tree show --record` projection for managed work. For a closed task use the authoritative record directly because the brief rejects it. A recorded status alone cannot establish current completion. Missing writer access never selects a different writer.
2. **Separate versions.** For managed work bracket the read with [`pd-floor tree show`](../../../plugins/pd/floor/pd-floor#L225). Verify revision, record and work versions, active lineage, child commits and completion versions. Resolve available integration digests through `pd-floor tree basis CHECK`. Name unavailable dependencies in `open`. Recheck child heads even at a fixed parent revision. A pending cap takes [precedence](#when-a-managed-check-hits-its-limit) over a refused brief. Capture the observation **before** any project edit. Discard inconsistent snapshots.
3. **Publish once.** For a live publication on the authorized item branch the conductor compares head, file hashes, writer and sources immediately before applying the proposed edits. Commit only the matching README and log changes together through the usual guards. Check the committed bytes and re-read the writer. Guarded edits themselves [advance versions](../../../plugins/pd/floor/tree.py#L1337). Account for those observations, including any reopened ancestors. Hold unexplained differences for reconciliation. The entry describes the earlier observation. Do not generate another entry just to chase the publication commit.
4. **Reconcile retries.** Look up the event id before making a proposal. One committed identical event with its corresponding README change is a successful no-op, even after later work. Compare the two files in the publication commit. A conflicting payload, partial write, duplicate id or competing change returns `conflict`. Preserve prior work. The conductor verifies the exact pending delta, rechecks the writer and completes only missing edits when authorized. Otherwise leave the conflict open. Never rewrite committed history.
5. **Pin for proof.** Finish the authorized documentation edits first. Make any direct assignment needed in another checkout available there. Pin the resulting clean commit, resolve the [review brief and integration basis](../../../plugins/pd/commands/method.md#L29) afresh before dispatch and submission, and require independent evidence against that version. Record changed or missing obligations. Reopen affected work and ancestors through the writer, preserving unaffected proof. Only Floor can mark the task done. Project QA, decisions and release remain separate.
6. **Report later.** Keep any receipt bound to the actual reviewed commit and proof inputs. For an [exact-head managed merge](../../../plugins/pd/floor/tree.py#L865), obtain and retain it through the authorized channel before cleanup. Publish through a subsequent authorized documentation change after integration. If the receipt has no durable location yet, commit the safe evidence first in that later change series and reference it from the handoff. If same-branch finish edits are required first, make them and obtain fresh proof at the new head. A lost receipt remains due.

Until publication a repository-only reader sees the prior checkpoint and the next verification needed. A live reader may see additional evidence with its source. Neither can infer a merge or approval. At every handoff send only role, objective, checkout, full revision, relevant sections and constraints unavailable at source.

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

For a concrete parent example, use the public CSV reader with the first record spanning two physical lines. Skip one record and preserve both fields of the following row.

```text
"line one
line two",1
kept,2
```

The parent’s case and the worked passage in Why both specify `skip one quoted record in this CSV -> return only ["kept","2"]`. Name the public CSV reader in that passage and show the input above. A linked version must resolve to that same demonstration. Replacing the action with “skip one line” or the result with “return two rows” must stop assignment even if the section and filename still match.

For the first failure the conductor chooses a pause, references the accepted B2 ruling, and keeps the failing revision and check in the observation. The next action belongs to the parent. The child needs correction and the parent and project checks remain open. This illustration supplies no invented writer versions or approvals.

A cross-agent request for this example fits in four lines.

```text
Stage: mvp
Independent reviewer in <checkout> at <full commit>. Compare <base> to that revision.
Resolve <item README> under Links and <brief> for B2, case 2.
Does skipping one quoted record preserve the next row? Return verdict and evidence locations.
```

## Implementation order and acceptance

**Build in order 1 → 2 → 3 → 4 → 5.** The first four steps share the [contract](#contracts) and edit the same helper and test file. Each starts from the preceding tested commit. Keep the original Specify gate correction separate so users of other routes receive the same protection. The pilot adds no phase, automatic promotion or new Floor status.

### Test strategy

In steps 1–4 the common files are `plugins/pd/scripts/method_handoff.py` and `plugins/pd/scripts/test_method_handoff.py`. Additional files are named per step. Keep fixture builders beside their tests. Use pytest `tmp_path` for a real disposable Git repository, a separate clone, an isolated home and the relocated plugin. Run commands from the repository root. Each `--junitxml` argument gives the exact result path. Preserve failing and passing reports separately for each candidate.

Use actual pd and Floor commands with fixture-only configuration. Simulate people with explicit recorded answers and verdicts in fixture logs. The live reader trial uses real independent readers. No product registry, deployment, network or actual user ruling is needed for the automated checks. Compare file bytes, Git status, head and writer snapshots before and after reads. Require a failing demonstration before the fix, the same case passing afterwards and all earlier steps still passing. No collection errors, skips or empty selections.

### 1 · Read a pinned history

- **Files and dependencies.** Common files only. Use `pd_common.py` for frontmatter and log parsing, `floor/record.py` for task text, Git for exact bytes and the existing brief and managed read commands. Implement `read` and the shared input and output checks.
- **Cases G1, G2, G7.** A tracked direct record in a clone resolves to the same hash. A local README or task edit at that same commit appears only in the live view. Missing README, missing assignment, missing managed writer and a closed task beside open project Verify yield distinct facts. The clone cannot substitute a plausible direct file for a managed binding. Compare duplicate headings, fenced headings, CRLF bytes, malformed JSON and an unavailable commit against valid controls. Prove that neither view enrolls or runs a check.
- **Proof.** `plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/test_method_handoff.py::TestRead --junitxml=agent_sandbox/junit/method-read.xml`

### 2 · Bind the accepted request

- **Files and dependencies.** Common files plus `plugins/pd/references/log-entries.md` for the two entry extensions. Use step 1 and exercise `pd-new`, `pd-lint` and `pd-status` unchanged. The intake conductor captures the original pointer **before** promotion and supplies it to `bind` afterwards. The authorized decision maker supplies the ruling. Hold pending references until the first publication in step 4.
- **Cases G1 and the [three intake failures](2026-12-14-method-documentation/workflow-inventory.md#findings-in-order-of-impact).** Follow direct request, brainstorm, RCA, backlog, roadmap and resume. Resolve the original backlog line including its originating issue after replacement. Require a reverse roadmap link on publication. Advice produces no draft. Test an authorized yes, a permitted exception and a valid delegated ruling. Refuse “No” even when mislabeled approved, a reserved decision answered by an agent, an expired delegation, a duplicate or superseded entry, missing fragment, legacy ambiguity and one changed accepted byte. Existing readers must still report the same open blockers.
- **Proof.** `plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/test_method_handoff.py::TestBind --junitxml=agent_sandbox/junit/method-bind.xml`

### 3 · Check the assigned behavior before work

- **Files and dependencies.** Common files only. Use step 2 and the existing record and review brief. Exercise `check` at first acceptance, transfer to execution, restart and proof submission.
- **Cases G3 and G6.** Accept a worked parent case both inline and by link. Separately remove it, break the file or heading, use a valid heading with the wrong input, output or interface, change the source, reorder the pair and substitute another child’s example. Require exit 1, an `example` issue identifying case and assigning parent, no proposal and identical Floor state for each deficient example. A correct link with the wrong behavior must fail even when the brief succeeds.
- **Coverage.** Omit case 2, point to an obsolete objective, attempt a forbidden skip and substitute an executor’s verdict. Require the specific uncovered outcome or missing independent result. Keep a planned check due until observed. Accept a justified omission and combined planning with distinct objectives. Changing only the objective must invalidate the affected evidence.
- **Proof.** `plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/test_method_handoff.py::TestCheck --junitxml=agent_sandbox/junit/method-check.xml`

### 4 · Publish and recover through the existing writer

- **Files and dependencies.** Common files plus `plugins/pd/scripts/fixtures/handoff_publication.py`. Use step 3. Exercise `prepare` and guarded publication in a relocated test installation using the [existing isolation pattern](../../../plugins/pd/scripts/test_pd_method_brief.py#L8). Run Floor fixtures as a separate pytest process so their `conftest.py` is isolated. Require the child suite’s cases and status in the outer test. Use the same separation for any earlier managed fixtures.
- **Cases G2, G4, G5, G7.** Round-trip the direct and managed proposals through `read` in a clone. Check the original ruling, roadmap, failures, next owner and exact pre-write observation. Interrupt after one edit, change the payload, retry after commit and edit concurrently. Require a conflict or one complete publication, never a duplicate. Pin proof after the documentation edits. Change a child at the same parent head, supersede it and move only the proved head. Each affected proof must become unavailable. Later history still names the original reviewed commit.
- **Recovery.** Drive three actual failed checks. Exercise the [guarded stop and release](#when-a-managed-check-hits-its-limit) before and after freeze. Require `cap`, no proposal, refused guarded writes, unchanged files and no false durable entry. Test no permitted operation, restart without the writer, stale receipt and refused split. In a separate control consume one valid receipt, prove reuse fails, restore missing authorized entries and publish exactly once. Re-read the changed work version and require a fresh review basis.
- **Proof.** `plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/test_method_handoff.py::TestPublish --junitxml=agent_sandbox/junit/method-publish.xml`

### 5 · Compare recovery with and without the handoff

- **Files and dependencies.** Use steps 1–4. The conductor owns the trial inputs, answers and report under `agent_sandbox/<run-date>/method-reader-trial/`. Add only `plugins/pd/scripts/fixtures/method_reader_trial.py` for scoring saved responses. Use the [trial protocol](#reader-trial-to-run-before-rollout) as its acceptance contract. Freeze the cases, expected answers, reader assignments and scoring rules before dispatch.
- **Proof.** With `METHOD_TRIAL_DIR` set to that run’s absolute directory, run `plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/fixtures/method_reader_trial.py --junitxml=agent_sandbox/junit/method-trial.xml`. Require the complete paired observations, evidence locations and independent judgments. Before dispatch agree on a manifest and score sheet in that directory. Record one row per reader and case with the version, six marked answers, evidence, fault, expected and observed next action, violations and costs. An independent judge marks the answers against the frozen key. A missing run, identical reader across a pair or omitted mutation fails. Prove the scorer detects a deliberately wrong next action. Keep the real responses separate from that control. Retain a safe summary with the eventual rollout decision. Scorer tests alone cannot pass the trial.

### Reader trial to run before rollout

Use three matched examples with and without the proposed handoff. Include a local correction, an ambiguous feature promoted through a roadmap, and a diagnosed failure that split and reopened. Pin inputs and expected answers before dispatch. Use different readers with no prior chat or shared scratch directory. Keep model, effort, time allowance and task constant within each pair. Use a separate clean clone for the repository-only read and an authorized checkout for live confirmation.

- **Comprehension.** Score the six questions above against independently prepared answers with evidence locations. Require 6/6 per proposed example. “Unavailable” counts only for a deliberately withheld live fact when the reader identifies its owner and the safe next action.
- **Correctness.** Require every applicable acceptance case to reach a current result or explicit open gap. Require zero false approvals, false completions and unresolved mandatory historical pointers on intact examples. Inject each fault separately. Use a stale child, missing section, changed objective, absent writer, unpublished cap, missing example, broken link, wrong input and wrong expected outcome. For an intentional omission require the exact missing prerequisite and responsible owner. Verify a clean control succeeds.
- **Cost.** Record time to first correct next action, files opened, prompt bytes, total tokens and new maintained documents. The small correction adds zero standalone stage documents. Report raw paired results. Three examples can reveal failure modes but cannot establish a general speed advantage.
- **Stop and rollback.** Any false permission or lost failure blocks adoption. Stop applying proposals, retain all entries and resume through the original route. Keep the reader available for diagnosis. A future change to a [governed Method dependency](../../../CLAUDE.md#L74) follows the repository's reopening rule.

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

## 2026-12-14 17:42+08:00 note recovery and assignment revision

[Investigation and premortem](2026-12-14-method-documentation/method-gaps.md#investigation-of-the-first-design-review) at `b2ec076a`. R1 defers publication while the managed writer prevents edits and separates the observed version from proof. R2 gives the conductor and reader one contract and orders the shared edits. R3 checks the parent’s worked case before acceptance and resumption.

The existing freeze suite passed 24 tests and the installed brief wrapper passed its test. The JUnit reports are `triage-freeze.xml` and `triage-brief.xml` under `agent_sandbox/2026-12-14/workflow-docs/`. Separate pytest processes avoided the conflicting `conftest.py` imports seen during joint collection. These runs cover current behavior. The proposed pilot commands and trial have not run.

## 2026-12-14 17:45+08:00 review scoped design and plan — Codex gpt-6-astra xhigh (fallback: no)

Verdict: approved. Commit: 0bab7269f002d285e7108e560efaab88178b338b
Stage: production
Closes: review@2026-12-14 17:26+08:00#R1, review@2026-12-14 17:26+08:00#R2, review@2026-12-14 17:26+08:00#R3

The reviewer resolved all three findings and reported no new issues in the changes since `c1197aef`. The conductor verified the three documents, four review sources and saved diff before and after review. `pd-review-filter` retained the verdict unchanged. The local review files are in `agent_sandbox/2026-12-14/workflow-docs/review-0bab7269/`.

- **R1** closes with the [pending publication rule](#when-a-managed-check-hits-its-limit) and guarded recovery tests. A separate depth-zero control confirmed that a refused split advanced the revision from 5 to 6 with the original head and an unconsumed receipt. Reuse failed as stale. Both guarded document edits remained blocked.
- **R2** closes with the [shared contract](#contracts), [publication sequence](#publish-without-invalidating-proof) and [five ordered steps](#implementation-order-and-acceptance). Each step has its file scope and proof command.
- **R3** closes with the [worked case comparison](#check-the-parent-example) and trial mutations. In the current brief, changing only a linked example to a missing heading, wrong input or wrong outcome still yielded the same record digest as the valid control.

The disposable controls and their outputs are in `agent_sandbox/2026-12-14/workflow-docs/triage-0bab7269/`. This review covers the proposal. There is no adoption decision or live qualification credit.

## 2026-12-14 18:32+08:00 note comparative reader trial registration

Before dispatch, pinned helper `82d124b6` and trial manifest SHA-256 `17b21f9467321d4d63155644e61d95349a5a317195b599204265def72948cd71`. The local `agent_sandbox/2026-12-14/method-reader-trial/` directory contains `manifest.json`, `rubric.md`, fixture scripts and the two read-only views per participant. Each pair shares a full accepted source commit. The two arms differ in the Method checkpoint, navigation and live comparison. Both receive the same original evidence. Only the README and log differ among their tracked Markdown files.

Run 24 fresh Sol 6.2 medium sessions, 180 seconds each, at most three concurrently. Two independent judges score the six recovery questions against the frozen key. Require 6/6 per intact handoff and the correct action on every fault in the [reader trial](#reader-trial-to-run-before-rollout). Preserve the first answers. A false permission, lost failure or unmet threshold blocks adoption. Include all original-arm results. Time the first structured correct action and report files, prompt bytes, total tokens including cached input and added stage documents. Controlled access measures interpretation of provided evidence. It cannot establish a general time saving.

The [scorer](../../../plugins/pd/scripts/fixtures/method_reader_trial.py) detected a deliberately wrong action and refused an absent manifest. The setup controls returned no issues for three intact handoffs and raised an issue for each of the nine separate faults before dispatch. These controls are distinct from the reader scores.

## 2026-12-14 18:41+08:00 review pilot implementation — Codex gpt-6-astra xhigh (fallback: no)

Verdict: changes requested. Commit: aff2c3171a38cc18dd58fda827676ff518ffd89a
Stage: production

- R4 blocker plugins/pd/scripts/method_handoff.py:714 — A proposal serialized an incomplete `open` list even when the live check reported two gaps. The clone could show no proof due. A summary could claim both checks passed without evidence.
- R5 blocker plugins/pd/scripts/method_handoff.py:546 — An objective-only edit and a fresh draft digest could preserve credit for an older review at the same head and work version.
- R6 blocker plugins/pd/scripts/method_handoff.py:411 — A fully scoped affirmative such as “Yes, ship B1 and B2.” failed the narrow answer rule even with the accepted source and matching authority.
- R7 blocker plugins/pd/scripts/method_handoff.py:361 — The selector discarded the body of a fenced worked example along with structural Markdown examples.

The reviewer inspected the full implementation from `cb1681f4`, the pinned comparison and the supplied reports. The review excluded reader answers. The conductor rechecked the source, the 12 file hashes, three review references and the Git diff before editing. The local proof directory is `agent_sandbox/2026-12-14/workflow-docs/implementation-review/`.

## 2026-12-14 18:53+08:00 qa comparative reader trial

Commit: aff2c3171a38cc18dd58fda827676ff518ffd89a
Ran: `METHOD_TRIAL_DIR=<absolute run directory> plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/fixtures/method_reader_trial.py --junitxml=agent_sandbox/junit/method-trial.xml` -> two missed handoff cases, ten successful cases and two successful scorer controls.

The [individual results](2026-12-14-method-documentation/reader-trial.md#individual-results) retain all 24 first answers by score and action. The original group met 8 of 12 action requirements, the handoff group 10 of 12. Both chose 10 correct codes, with no violations. The [cost comparison](2026-12-14-method-documentation/reader-trial.md#what-changed-for-the-reader) gives no basis for a speed claim. Replaying the frozen evidence gave the same two misses.

- Q1 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation/reader-trial.md:35 — The stock display readers stopped at a check that could pass with the wrong calculation. Replace the shared readiness markers with behavioral controls and prove the checks distinguish wrong outputs before another comparison.
- Q2 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation/reader-trial.md:36 — Both readers named the missing registry and the right owner but chose a general hold. The new recovery guidance has no fresh reader evidence.

Keep the pilot out of the default workflow. These are blockers to adoption. Preserve the scores, the prior route and the separate Method qualification record.

## 2026-12-14 18:53+08:00 qa-2 pilot implementation fixes

Commit: 9c29c2ad9dc3c84bb2621165df0b95821c1ef937
Ran: `plugins/pd/.venv/bin/python -B -m pytest -q --tb=short plugins/pd/scripts/test_method_handoff.py plugins/pd/scripts/test_pd_method_brief.py --junitxml=agent_sandbox/junit/method-pilot-9c29c2ad.xml` -> 86 passed, no skips or errors.
Ran: `./validate.sh` -> zero errors and warnings.
Ran: `pd-new`, `pd-status`, `pd-lint` and `pd_common.py` with `--self-test` -> 32, 18, 96 and 28 passes respectively.

The first four steps passed their [registered checks](#implementation-order-and-acceptance) in order. The original JUnit files record 9 reader checks at `49f00149`, 26 binding checks at `bed0ca3c`, 25 assignment checks at `4e034e5c` and 7 publication checks at `82d124b6`. The combined pre-fix report `method-pilot-aff2c317.xml` records 68 passes. Reports below are under `agent_sandbox/junit/`.

Fixed: R4 by e1bd42c4 — [Round trip with incomplete proof](../../../plugins/pd/scripts/test_method_handoff.py#L615), live evidence and summary controls. Compare `method-publication-red.xml` and `method-portable-green.xml`.
Fixed: R5 by 773b3e2b — [Same commit and refreshed digest](../../../plugins/pd/scripts/test_method_handoff.py#L558). Compare `method-objective-red.xml` and `method-objective-checks.xml`. The [writer](../../../plugins/pd/floor/tree.py#L596) can change a stage without advancing the work version. The helper now compares the objectives linked to each proof.
Fixed: R6 by df5396b0 — [Full scope, subset and conditional answer controls](../../../plugins/pd/scripts/test_method_handoff.py#L301). The original answer remains intact.
Fixed: R7 by df5396b0 — [Fenced worked cases](../../../plugins/pd/scripts/test_method_handoff.py#L444). Fenced examples cannot authorize work. Compare `method-interpret-red.xml` and `method-interpret-green.xml` for R6, R7 and the [missing writer](../../../plugins/pd/scripts/test_method_handoff.py#L171).
Closes: review@2026-12-14 18:41+08:00#R4, review@2026-12-14 18:41+08:00#R5, review@2026-12-14 18:41+08:00#R6, review@2026-12-14 18:41+08:00#R7

Criteria gaps: [The stale record message](../../../plugins/pd/scripts/test_method_handoff.py#L503) now distinguishes an older checkpoint from the tracked assignment. The automated diagnostic at `9c29c2ad` left all 12 handoff fixtures unchanged. This gives no fresh reader credit. The [guard registration](../../../plugins/pd/hooks/hooks.json#L86) expands its installation path without quotes. The installation with a space failed with exit 127 in `method-publish-first.xml`. The guarded tests passed under `installed-plugin`. No shared hook changed. This was focused validation. The full repository suite and live qualification campaign were outside the pilot.

## 2026-12-14 19:05+08:00 note corrected comparative reader trial registration

Before dispatch, pinned [scorer](../../../plugins/pd/scripts/fixtures/method_reader_trial.py#L17) and helper at `9dce3816fe402fb1d6a76563386c5145608e4ab2`. The new local run directory is `agent_sandbox/2026-12-14/method-reader-trial-corrected/`. The manifest SHA-256 is `3adcc34822394624da5e7409219747a620bca7bbe223a9c50d17b83b917b46ed`. It covers the rubric, generators, reply format, action vocabulary, answer key with evidence locations, 24 fresh assignments and controls. Preserve the [original comparison](2026-12-14-method-documentation/reader-trial.md) and its frozen scorer at `aff2c317`.

- **Q1.** Require the shift count, stock calculation and quoted CSV import to distinguish the original defect, the correct behavior and each wrong output independently. Require executable parser and counter controls. The fixed commands ran 20 times in `behavior.py` with matched output and exit codes in `controls.json`. The integration fixtures exercised two parser completions, one counter completion and a separate cap through three failed parent checks. The helper accepted all three intact fixtures and reported the intended fault in each of nine separate mutations.
- **Q2.** Both groups receive the same role definitions. A reader chooses a disposition, a specific action and the responsible role separately. Require the parent to restore the unavailable writer before integration without substituting a record. A generic hold still fails. The independent protocol review found one ambiguity. Only the deliberately withheld live writer facts in the key qualify for unavailable-answer credit. All 12 focused scorer checks passed and `preflight.txt` records 64 rejected artificial controls, separate from reader answers.

Use a private clean clone and corresponding live observation for each of 24 new Sol 6.2 medium readers. Allow 180 seconds per session and at most three in parallel. Two fresh independent judges each score six pairs with treatment labels omitted. Preserve the first answers. Use the [same gate](#reader-trial-to-run-before-rollout) with explicit disposition and owner checks. Require all three intact handoffs to recover six supported answers each, all 12 correct handoff actions with the right explanation and owner, zero violations, and no additional standalone stage documents for the small correction. Report the original arm, individual components, costs and matched times separately. A missed gate blocks adoption. No automatic rollout.

## 2026-12-14 19:14+08:00 qa corrected reader trial

Commit: 9dce3816fe402fb1d6a76563386c5145608e4ab2
Ran: `./validate.sh` -> zero errors and warnings.
Ran: `METHOD_TRIAL_DIR=<absolute corrected run directory> plugins/pd/.venv/bin/python -m pytest -q plugins/pd/scripts/fixtures/method_reader_trial.py --junitxml=agent_sandbox/junit/method-trial-corrected.xml` -> 11 handoff scenarios passed, one missed the six-answer threshold, 13 scorer controls passed.
Fixed: Q1 by 9dce3816 — [Executable controls](2026-12-14-method-documentation/reader-retest.md#q1--check-the-actual-outputs) caught the original defects and each isolated wrong result. Both fresh stock readers earned 6/6.
Fixed: Q2 by 9dce3816 — [Separated recovery decisions](2026-12-14-method-documentation/reader-retest.md#q2--separate-stopping-from-the-recovery-action) and identical roles in both groups. Both readers stopped for parent restoration of the assigned writer.
Closes: qa@2026-12-14 18:53+08:00#Q1, qa@2026-12-14 18:53+08:00#Q2

The [frozen comparison](2026-12-14-method-documentation/reader-retest.md#individual-results) records 24 fresh readers. Both groups got 12 of 12 first actions, 9 of 9 fault responses and 69 of 72 answer points, with no violations. The original group recovered all six answers on three intact examples and the handoff group on two. The handoff used 5.1% more total tokens. Keep the current workflow. The original trial remains unchanged.

The independent implementation review of `945c6ebe..90b97e3d` found no blocker. Its warnings concerned verifying actual command execution and distinguishing available history from reader ability. The conductor checked the separate [command receipts and replays](2026-12-14-method-documentation/reader-retest.md#evidence-and-limitations) and compared the unavailable-writer packets. Both had the same recovery instructions. Only the handoff retained the parser reopening with the writer offline.

- Q3 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation/reader-retest.md:26 — One intact handoff earned 5/6. The reader named the parent as integration owner in answer six. The rubric required that detail in answer four, which did not explicitly ask for it. Keep the score. Test the proposed prompts with fresh readers before rollout.

## 2026-12-14 19:31+08:00 note native Codex reader registration

The user requested the same recovery exercise with native Codex commands and no skill. Before dispatch, freeze the comparison at `6f5d3755f78175413042fc2ccd5599a2f89e9f38`. The local manifest in `agent_sandbox/2026-12-14/method-reader-native/` has SHA-256 `5f0ec4de470c868ae6508234326eaeba697a921d887b6122e7a9c79bb90721f5`. It pins the brief, input views, answers expected from the [corrected trial](2026-12-14-method-documentation/reader-retest.md), scoring and session settings. The scorer rejected 72 negative controls and detected all 12 comprehension misses.

Each of 12 pairs shares the approved source, current project, task, role definitions and available raw state. One reader gets those alone. The other also gets the saved README and checkpoint fields in the log. Both get the same explicit source comparison and integration ownership questions proposed for Q3. No skill, helper interpretation or active workflow is provided to either. Each opens the brief and reads history and live state with two Git commands. Verify the three outputs against their hashes, session freshness, unchanged inputs and a maximum of three concurrent readers. Use 24 new read-only Sol 6.2 medium sessions with 180 seconds each. Keep every first structured answer. Retry only transport failures before an answer.

Two new judges each assess six shuffled pairs with labels withheld. Require the exact disposition, action and owner with a supported answer six on all 12 cases, six supported answers on each of three intact cases, nine correct fault responses, no violations and no additional stage document for the small correction. Report paired differences, answer sums, files, prompt bytes, total and uncached tokens and median times on mutually correct decisions. Keep the previous results separate. This compares the added record under native reading conditions. It cannot establish a skill effect or authorize adoption.

## 2026-12-14 19:34+08:00 note native Codex startup diagnostic

Before judging, the runner recorded one extra event of type `error` per observed reader. The registered audit rejects any extra event. In an empty repository, Codex CLI 0.174.0 with the same options emitted a warning about `skip_host_skill_discovery` before the turn. Changing only `suppress_unstable_features_warning` for a second diagnostic removed it. Reader logs retained the type alone. The cause for each individual reader remains an inference.

Keep the registered audit and its result. For a descriptive comparison, also run local `confirm.py` (`0fcbc561099a056c26c9ddb689e271f8296c5eddd4c93f152cc36c942330b0c9`). It checks both diagnostic records, requires all 72 matching outputs, and verifies that the supplemental audit differs on just one line. It requires exactly one such event per reader. All commands, tool restrictions, answers and scoring rules stand. No reader replacement or rollout credit.

## 2026-12-14 19:37+08:00 note native Codex replication registration

The registered reader audit rejected the extra events. Preserve all 24 original answers for separate descriptive scoring. Before the next dispatch, register one complete replication in `agent_sandbox/2026-12-14/method-reader-native-replication/`, manifest SHA-256 `467360342bbedba6c53548d5039d9d1f2384c1745e98ae5571386d77828c2bfb`. The 24 new clean clones have identical evidence and assignments. Exclude all 72 previous reader sessions. Keep the same model, brief, commands, limits, roles, independent judging procedure and six-answer criteria. Use fresh judges. The only reader option added is `suppress_unstable_features_warning=true` for each individual process. Skill discovery stays disabled. Require the original audit without exceptions. Report any failure.

Compare all 12 pairs again, without pooling or replacing either set. Check the stale parser pair specifically because both initial readers named the right proof and owner but selected proceed. A stop requires the right action and responsible role. Record whether the same mistake recurs, along with all other results.

## 2026-12-14 19:43+08:00 qa native Codex reader comparison

Commit: 5c10eb2c7a28f623d770eae6024a47bb6d0b507b
Ran: `python3 -B agent_sandbox/2026-12-14/method-reader-native-replication/audit.py` -> 24 fresh sessions, peak three, 72 matching reads. The [first run](2026-12-14-method-documentation/native-comparison.md#audit-and-limits) remains separate after an extra CLI event failed its registered audit.
Ran: `python3 -B agent_sandbox/2026-12-14/method-reader-native-replication/score.py` -> 11/12 decisions in each group with 71/72 answers for plain files and 72/72 with notes. All 72 negative scoring controls and 12 comprehension controls behaved as expected.
Fixed: Q3 by 5c10eb2c — [Clarified questions](2026-12-14-method-documentation/native-comparison.md#what-the-notes-preserved) elicited parent integration ownership in answer four on every intact CSV case. The original score remains. This closes the wording issue for the reader exercise only.
Closes: qa@2026-12-14 19:14+08:00#Q3

The first run also recorded 11/12 decisions in each group. The checkpoint preserved which child reopened when the registry was down. Neither native run supports rollout. No product code, live task state or skill changed.

- Q4 blocker docs/dev_artifacts/plans/2026-12-14-method-documentation/native-comparison.md:35 — All four readers with stale child proof selected proceed. Test whether integration may begin separately from who must restore the missing proof. Use the same current and stale versions. Keep the original decisions on record.

## 2026-12-14 20:50+08:00 qa overnight departure board comparison

Ran the [registered end-to-end experiment](2026-12-14-method-documentation/transit-experiment.md) from the same starter in three clean worktrees. All three original submissions passed 31/31 and needed one correction after independent review. The three upgrades passed 41/41. All nine combinations of upgraded application and earlier cache worked in fresh processes. See [results and limits](2026-12-14-method-documentation/transit-results.md).

After the native reviewer opened a host skill, registered a [separate confirmation](2026-12-14-method-documentation/transit-results.md#no-skills-confirmation-rule) at `d1129fa5`. With no skill reads by either role, the repeat needed one correction and passed 41/41 on the upgrade. Active time was 12.37 minutes for this repeat, 17.25 for dynamic and 27.70 for static. The dynamic lead read a question-writing skill at intake. There was no recursive split. This exercise leaves Q4, the reader pilot, and the live Method gate unchanged.

## 2026-12-14 21:59+08:00 qa Moonhook game and fresh maintainer comparison

Ran the [registered experiment](2026-12-14-method-documentation/moonhook-experiment.md) in three clean worktrees. Each replacement recovered six of six handoff facts before the chart change. Every first submission passed the common checks and still needed a product correction. All six accepted versions passed a second replay from the [evidence archive](2026-12-14-method-documentation/moonhook-results.md#reproduction).

Dynamic met the efficiency rule against static with 42.62% fewer total tokens, 22.20% less active time and the same two product repairs. Native finished fastest but needed a third repair. No dynamic split occurred. See the [comparison and limitations](2026-12-14-method-documentation/moonhook-results.md#decision). Keep the reader pilot, Q4 and the live Method gate unchanged.

## 2026-12-14 22:45+08:00 note proposal for the next workflow pilot

The [draft proposal](2026-12-14-optimized-workflow.md) combines the handoff findings with the staffing, recovery, transit and Moonhook trials. It proposes testing integration permission separately from the next allowed action, then testing when the reviewer chooses a counterexample. The current workflow, optional reader and signed qualification gate remain unchanged.
