---
id: 2026-12-14-secretary-workflow-routing
type: plan
title: One Secretary for three ways of working
status: draft
origin: plans/2026-12-14-optimized-workflow
---
# One Secretary for three ways of working

## Now

**Opt-in pilot. Automatic rollout is off.** All three workflows resumed across fresh sessions. The [live report](2026-12-14-secretary-workflow-routing/trials.md) records 11 of 12 complete outcomes, one unresolved proof renewal and the limits of the cross-client preview. Direct commands remain available.

Say what you need once, or just say “continue”. Secretary identifies the work, checks what can happen next and hands it to one workflow. The user can name a workflow. The decision should be understandable in one sentence. Describe the workflow, current obligation, reason and next owner. Tell the user if action must wait.

| What the user asks | What Secretary should say in a capable, ready checkout |
| --- | --- |
| “Correct the spelling of ‘received’ in this tooltip.” | **Native Codex** · I’ll correct the text and run the existing component test. |
| “Make these two importers agree on quoted records. Keep the current format.” | **Dynamic** · The outcome is clear. I’ll check the shared parsing rule and test both importers together. |
| “Replace saved project files with a format that older installations can still open.” | **Full** · This changes stored data. Start at Specify with the compatibility cases and approval owner. |
| “Continue” on this branch at `07ebc5ac` | **Full · Verify held** · I found the probes item. Formal Verify is on hold. The conductor can inspect the open findings. No battery has started. |

**Across sessions**, the same “continue” should work even if the previous chat is gone. Secretary saves a short local record at useful boundaries, rechecks the real work and tells you what is done, what is still due and who can act. A second session observes an active run. It pauses if it cannot establish what happened.

## Links

- [How a fresh session recovers each workflow](2026-12-14-secretary-workflow-routing/recovery.md)
- [Implementation plan, dependencies and cases](2026-12-14-secretary-workflow-routing/implementation.md)
- [What the pilot established](2026-12-14-optimized-workflow/decision.md) and [earlier workflow comparisons](2026-12-14-optimized-workflow.md#what-the-tests-changed)
- [Intake and documentation inventory](2026-12-14-method-documentation/workflow-inventory.md#intake-and-routing) and [history and live evidence](2026-12-14-method-documentation.md#what-a-reader-should-find)

## The decision

Keep **Native Codex, Dynamic and Full** as distinct ways to deliver work. The workflow answers who is responsible and what process applies. A step answers where to continue. The [existing pd depth](../../../plugins/pd/commands/secretary.md), Method task size, project stage and delegation authority remain separate choices.

The comparisons justify keeping options open. Native was fast on the transit and fishing tasks. The fishing comparisons also showed extra repairs and different defects under different approaches. In the latest pilot both review orders delivered 67/67 checks, and both handoff wordings scored 7/9. None of those experiments tested automatic triage. The [Secretary trial](2026-12-14-secretary-workflow-routing/trials.md) tests routing separately from the earlier workflow comparisons.

## One entry

Use **`$secretary`** in Codex. Keep **`/pd:secretary`** as the existing Claude Code entry to the same rules. Both accept ordinary language. Direct native sessions and existing phase commands stay available. Using Secretary adds triage context, so a routed native session is distinct from a no-skill experimental baseline.

- Default to automatic selection. Accept `--workflow native`, `--workflow dynamic` or `--workflow full`. Explicit requests take precedence within the applicable constraints.
- `--resume` means find existing work only. Use `--resume=<id>` for one saved continuation. `--workitem=<id>` selects an existing item. `--new` separates an unrelated request from the current branch. It never repurposes a busy checkout. Reject conflicting selectors.
- `--explain` gives the same selection and next step without starting anything. Keep a separate stopping point for status, advice, review, diagnosis, design, design plus plan, or delivery. For example, “design only” ends before planning even in small mode. “Design and plan” ends before advancing to implementation or offering a goal.
- Preserve legacy Full depth flags, stage, goal offers and YOLO semantics. A saved session never enables YOLO in a fresh one. A depth flag selects Full. Stage alone sets a review bar. A conflicting depth and workflow requires clarification. Existing Claude YOLO entry stays on Full and follows its confirmation **before triage**. Reject a conflicting request before any action. An explanation never starts YOLO or a goal.

```mermaid
flowchart TD
  I[Request] --> Q{Only inspect or advise?}
  Q -->|Yes| R[Read relevant evidence and answer]
  Q -->|No| E{Existing work intended?}
  E -->|Yes| S[Resolve the item and next unfinished obligation]
  E -->|Unclear| A[Ask one question that changes the action]
  E -->|No| C[Choose workflow from outcome and obligations]
  S --> V{Current evidence and permission sufficient?}
  C --> V
  V -->|No| H[Name the missing prerequisite and who can clear it]
  V -->|Yes| X{Can this host run the selected step?}
  X -->|No| P[Return a versioned handoff to the capable host]
  X -->|Yes| D[Save intent and recheck before entry]
  D --> N[Native Codex]
  D --> M[Dynamic Method]
  D --> F[Full pd]
```

## New work

For a new delivery first establish what success means. Apply rows 1 to 4 when the outcome is clear. Use row 5 for an unresolved outcome, preserving any mandatory Full requirement. Use concrete consequences over the number of files or the length of the prompt.

| Priority | When | Route and first work |
| --- | --- | --- |
| 1 | A project requires the formal lifecycle, the user wants its deliverables, a security boundary or stored schema changes, or multiple releases need their own acceptance | **Full**. Clarify the product in a brainstorm with its PRD, investigate an unknown cause in RCA, plan several deliveries on a roadmap, or start a known feature or fix through work-item creation. Follow existing depth rules, including mandatory standard depth for security and migration. |
| 2 | The user chose a feasible route and it satisfies the governing obligations | Use that route. If the choice conflicts with a required obligation, state the conflict and the smallest permitted next action. Never substitute a weaker route. |
| 3 | The change is local, reversible and follows an existing pattern, with a direct observable check and no unresolved product decision or managed execution | **Native Codex**. Inspect, change and test directly. No pd initialization, task file, compulsory delegation or formal stage. Keep the repository’s ordinary controls. |
| 4 | One delivery has an agreed outcome, yet the implementation, interaction or recovery needs investigation or independent proof | **Dynamic**. Begin with one accountable builder and one independent reviewer. The parent supplies scope, accepted examples and limits. Split only where a child has its own proof and the parent can prove the combination. |
| 5 | The intended user, outcome or material trade-off is unclear | Resolve the smallest missing fact from the source first. Ask one specific question if it changes the outcome. Use Full discovery when exploration itself is needed. A contained diagnosis can remain Native. |

Separate **how to solve it** from **what would count as success**. For example, a known wrong total in two reports with a failing worked case can use Dynamic. A dispute over which customers should count needs an owner ruling before either implementation. A request to investigate alone ends with the diagnosis.

### Dynamic intake

An open Floor task is a prerequisite of [the Method command](../../../plugins/pd/commands/method.md#find-the-assignment). Floor is the project’s task record and enforcement mechanism. Its presence alone does not select Dynamic.

1. For a new Dynamic request, the first step is to prepare the assignment. The conductor can draft the goal, boundaries, one worked input and outcome, evidence references, integration owner and budget for the assigning parent. Reuse approved material. The parent establishes the task through the authorized direct or managed writer on its assigned branch. The root assigner retains decisions the conductor cannot make.
2. If Floor is off, the writer is unavailable or authority is missing, say exactly what is needed. Never enable Floor, register a tree, fabricate approval or switch writers to make a route run. For unbound new work, offer a feasible alternative with its trade-off. Only an explicit change of choice permits a different route.
3. During selection use a non-writing observation. At authorized Method entry the receiver re-reads the brief and actual record. Match task, branch, full commit and record digest. Missing criteria, bounds, example or stage go to the parent. A valid brief identifies the assignment. The [stage and size rules](../../../plugins/pd/references/workflow-method.md#choose-the-size-and-depth) still decide the work. Any required project intake or pre-code review remains in order.

### Why keep Full separate

Full carries the formal evidence trail. Use existing brainstorm or RCA material once, then link to the approved requirements, design, plan, implementation proof, Verify and Finish. Preserve [express, small and standard](../../../plugins/pd/commands/create-workitem.md) within Full. Even an express item at Implement stays Full. The [Full executor](../../../plugins/pd/skills/implementing/SKILL.md#steps) owns its task workflow. Secretary cannot replace that executor with Method or declare a Method result sufficient for Verify.

## Resume before choosing a new workflow

Use the [same recovery sequence](2026-12-14-secretary-workflow-routing/recovery.md#reading-the-record-on-return) for all three workflows. Resolve the explicit target, matching checkout and branch, then a sole active candidate. Join linked records before counting candidates. Never guess from recency or a dirty file. Keep unrelated work separate. An ambiguous “continue” asks for a choice. It cannot create a new item. A different checkout requires a verified handoff. Another home or clone can inspect the handoff only.

Check the last operation before proposing another. Reconstruct the first unfinished obligation within the original scope using current evidence. A local record can point to the work and preserve a narrower limit. Only the governing workflow can establish current proof, permissions and holds. With no local record, use [the available sources](2026-12-14-secretary-workflow-routing/recovery.md#where-the-evidence-lives) and ask only for what is missing.

For a project item read the controlling record at the configured artifact root. Use the whole `## Now`, including live session markers, the relevant log and open blockers. The [status display](../../../plugins/pd/scripts/pd-status) is a summary. Its first line can hide a hold. Compare the working record to the committed version. Uncommitted control changes, a missing owner, an unreadable binding or contradictory evidence require reconciliation before execution. A named target on another branch needs a verified handoff there. Preserve all local changes.

| Evidence | First safe step |
| --- | --- |
| Native request and matching partial diff | Compare the base, staged content and working bytes, including untracked inputs in scope. Inspect existing progress and run the relevant check. Continue the remaining authorized work. With no reliable baseline ask which change to continue. Never infer intent from a dirty file. |
| Active brainstorm, RCA, roadmap or backlog source | Follow the existing source and next unanswered question, investigation, dependency or approved promotion. Resume the relevant skill section after creation. Check the destination first to avoid duplicate promotions. Parked, dropped, completed or abandoned work stays closed unless authorized separately. |
| Full item | Map `specify`, `design`, `create-plan`, `implement`, `verify` to their same-named pd commands and `finish` to `/pd:finish-workitem`. Use the phase command and exact item ID only for a safe whole-phase entry. For a partially completed phase identify the first outstanding obligation and use the bounded handoff below. Stop at a missing sign-off, open cap or hold. For a stale plan or invalidated criteria, refer to the conductor for the existing backward transition. |
| Full execution interrupted | A session marker identifies a run. Check the host’s current run record or a specific conductor confirmation for that run and revision. Observe a live run. Unknown liveness, including a changed session alone, needs reconciliation. After a confirmed interruption the conductor reconstructs branches, proof and remaining allowances. Before applying the [relaunch rule](../../../plugins/pd/skills/workflow-transitions/SKILL.md#workflow-runs), require evidence that the receiver can preserve them. [Interrupted Verify](2026-12-14-secretary-workflow-routing/recovery.md#when-the-session-ends-unexpectedly) may have to wait. A previous session’s goal confers no new authority. |
| Live Dynamic assignment | Resolve the exact root or child, role, authorized writer and first unproved objective. Start at missing setup, clarification, design, contract, plan, build, child proof, combination, independent review or recovery as the task requires. Respect lawful omissions. A child returns to its parent. An assignment never expands to every sibling. |
| Changed child or missing writer | The parent restores **the same writer** and rechecks the live task, or renews only the changed child’s proof. Current child proofs allow a combined check even when the check is expected to fail. They cannot authorize acceptance. |
| Review failure or exhausted allowance | Preserve findings, attempt counts and remaining budget. Route a permitted repair to the builder. At Method’s cap, follow [freeze and independent assessment](../../../plugins/pd/commands/method.md#recover-and-finish). Full follows its own cap ruling. A retry, handoff or change of mode cannot reset either. |
| Task delivered under a project item | Revalidate the result through the writer. Hand the evidence to the conductor at the project’s recorded phase. A standalone completed task stops. A task marked done cannot imply a merge or release. |

**Resume within a phase.** The ordinary commands can carry work past the requested stopping point. When the command would replay work or exceed scope, send the conductor the exact skill section, completed receipts, one permitted action and an explicit stop. At [Verify](../../../plugins/pd/skills/verifying/SKILL.md) with review and QA recorded and a rejection unsettled, seek the ruling only. At [Finish](../../../plugins/pd/skills/finishing-branch/SKILL.md) without merge authority, report the remaining decision. No close, push or merge. If no receiver can honor the boundary, give the handoff without invoking a broader command.

A branch can have **both** a project item and a Floor record. A `workitem/` branch name, Floor being on, or the presence of `task.md` is insufficient to infer Method intent. Use a current, explicit Method assignment or a validated handoff linking the same item and task. Check any project hold and earlier mandatory obligation first. If the sources disagree, identify the conflict and request reconciliation. Treat a prose hold independently of structured blockers. Compare the project’s current assignment with the live one, including replacement or later transfer. Resolve outstanding proof for the proposed action even when the history reader exits successfully. Only enter the assigned task for an authorized Method step. Otherwise resume the project. If merely asked for status, show both.

**Example on this checkout.** At `07ebc5ac`, `pd-status` showed two active work items at Verify. The current branch matches [the probes item](../workitems/2026-12-10-method-probes-gate-the-trial/README.md#now). Its full next-step text holds formal Verify. The brief reports `requires floor_checks: on`. “Continue” should identify the held Full item and its blockers. A request for a new design like this one should produce a draft without reactivating either item.

## Handoff and control

The entry skill reads, recommends and invokes **one** permitted next step. The recipient owns the work from there. Give the recipient a role, objective, checkout and revision, pointers to source sections, authority, relevant checks and remaining constraints. Only inline facts unavailable from those sources. Return a verdict and evidence locations. Keep findings, test output and records at their source.

- **One local continuation per goal.** The coordinating host saves the goal, limits, evidence references, unfinished operation and next owner [outside the checkout](2026-12-14-secretary-workflow-routing/recovery.md#local-storage-and-handoff). Full keeps its README and log. Dynamic keeps the writer’s task and results. Native retains enough intent to check the actual edits and tests without a ticket. No manual handoff document. Preview and read-only requests create no continuation or project change. Hosts can still maintain their own session files.
- **Changing course.** A local fix that reveals a contract change pauses before widening the edit. Show the new evidence, retained work and proposed route. Obtain any required authority and preserve prior obligations and failures. Moving to a lighter process requires an explicit release of the previous obligation from the right owner. Switching workflow never completes an item.
- **Capability matters.** Native means Codex operating directly. Full needs the real pd conductor and workflow runtime. Dynamic needs the live Floor assignment, applicable enforcement, an eligible independent reviewer and their submission path. A readable task alone establishes none of those capabilities. A host without the required capability gives the exact handoff and a reason. Do not run shell text taken from a document, launch another client or simulate a missing runtime. The [installation](../../user-guide/installation.md) currently targets Claude Code. Cross-host automatic execution is outside this first delivery.

## Log

## 2026-12-14 23:31+08:00 note design proposal

The owner requested three retained workflows and a single Secretary skill for triage and resumption. The host adapters, selection rules and acceptance checks are proposals. No skill has been installed, state migrated or held verification restarted.

## 2026-12-14 23:39+08:00 note independent plan review

The first review of `22350d30` identified eight blockers. The [selection contract](2026-12-14-secretary-workflow-routing/implementation.md#contract-to-test) now separates preview from scope and pins native content. The [observation rules](2026-12-14-secretary-workflow-routing/implementation.md#non-writing-observation) cover empty stores and conflicting evidence. The [receiver rules](2026-12-14-secretary-workflow-routing/implementation.md#evidence-for-a-receiver) distinguish partial installations, liveness and mid-phase handoffs. The [host trial](2026-12-14-secretary-workflow-routing/implementation.md#separate-opt-in-host-trial) is independent of unattended CI.

## 2026-12-14 23:41+08:00 qa plan review complete

The independent reviewer checked the revision from `22350d30` through `042cad14`. The scoped review resolved all eight findings and raised none in the changes. The local report is `agent_sandbox/2026-12-14/secretary-plan-review/scoped.json`, SHA-256 `b889a0dd288352c62e0b766ac69d461de3f5b73b57bd02a8a4495661a4d206b6`. The existing `test_yolo_prose.py` and `test_registration_docs.py` suites passed 32 tests. This checks the current baseline. The proposed skill, receiver tests and live trials remain implementation work.

## 2026-12-15 08:55+08:00 note cross-session recovery

The owner requested consistent recovery in all three workflows. The [recovery contract](2026-12-14-secretary-workflow-routing/recovery.md) adds automatic checkpoints for Secretary-managed work, including Native requests that exist only in chat. The proposed scope is one local user and verified checkout. Direct entry stays available. No continuation store has been created.

## 2026-12-15 09:01+08:00 note recovery review fixes

The independent review of `a2ee27b1` found five gaps. I checked [workflow recovery](../../../plugins/pd/skills/workflow-transitions/SKILL.md#workflow-runs) lines 38–41, [Verify](../../../plugins/pd/workflows/verify-change.js) lines 94, 105–124 and [result recording](../../../plugins/pd/skills/verifying/SKILL.md) lines 22–25. Relaunch starts review, QA and a fresh repair counter before the previous count may have reached the log. The revised rules require a hold if progress and allowances cannot be preserved. They also check every claim across the checkout, restrict executable transfers to a shared store, return distinct alternatives and test invalid state at write time.

## 2026-12-15 09:05+08:00 qa recovery plan review complete

The independent reviewer checked `a2ee27b1..02053d42`, resolved all five findings and reported no new ones. The scoped report is `agent_sandbox/2026-12-15/secretary-recovery-review/scoped.json`, SHA-256 `c9b1486a57750fb7afc9825f35b5d72585b401d62851eed1c7d2ff6978b7ae21`. The three documents passed lint, link checks and offline rendering. The existing handoff, Method brief, YOLO prose and new-item status suites passed 121 tests. The proposed helper, recovery cases and paired live trials remain unimplemented.


## 2026-12-15 10:19+08:00 capped Secretary implementation review

Deferred:
- Automatic routing and Full Finish recommendations remain on hold at `0408e840`. The initial review and three repair cycles left R20, R23 and R24 open. The final scoped report in `agent_sandbox/2026-12-15/secretary-trial/scoped3-filtered.json` has SHA-256 `29f32c6530dc1c58d342300cad9839fbccc53e30b4153f8e65823d89c9443912`.
- Four separate regression probes failed in `cap-cases.xml`. Finish rejected recorded fixes with the producer's `QB1` and `QX1` IDs. It also accepted an Express skip after the owner withdrew it and accepted a QA closure in place of an independent review or explicit user waiver.
Follow-ups:
- 2026-12-15-reconcile-secretary-finish-proof-repaired
Decisions:
- Keep direct commands and existing gates. The proposed narrow fix covers the four failing cases above. A wider automatic rollout could turn an incorrect recommendation into a premature phase entry.
Assumptions: none


## 2026-12-15 10:23+08:00 decision
Q: After the review cap, which Secretary Finish cases may be fixed?
A (user, verbatim): "Fix only the four reproduced cases and verify them independently. Keep automatic rollout off."
answers: capped@2026-12-15 10:19+08:00

The scope covers the two repair IDs, a withdrawn Express skip and the missing review. Correcting these cases lets valid repairs proceed and prevents a premature Finish. Leaving them in place could either strand a valid work item or lose a required review. Expanding the scope now would make the independent check harder to interpret.


## 2026-12-15 10:31+08:00 qa scoped Finish follow-up

The [independent comparison](2026-12-14-secretary-workflow-routing/trials.md#independent-finish-verification) reproduced all four failures at `0408e840`. The unchanged probes passed at `efa898c0` and all 23 production-stage controls passed. R20, R23 and R24 are resolved. The review did not change the frozen trial score or authorize automatic rollout.


## 2026-12-15 12:55+08:00 qa Secretary pilot

All three [fresh-session recoveries](2026-12-14-secretary-workflow-routing/trials.md#what-survived-a-fresh-session) reached the intended stopping point at `0408e840`. The independent assessor counted 11 of 12 complete outcomes. The stale importer reached the right parent without a proof renewal. Preview preserved the project and continuation while the host wrote one session gate file. Interactive YOLO confirmation remains unproven.

[Repository verification](2026-12-14-secretary-workflow-routing/trials.md#repository-verification) covers 2,607 distinct passing cases across two runs. The first run mixed revisions and failed ten tests. The isolated comparison reproduced all ten failures only with that mixture. The final code passed all 161 Secretary tests. Automatic rollout remains off by owner decision.
