# Recover the same work in a fresh session

The user should be able to close the chat, open a different supported client in the same checkout and say **“continue”**. Secretary should identify the goal, show the last verified result, name the next owner and either take one safe step or explain the hold. A missing conversation alone is never a reason to ask for the whole request again.

This is the recovery contract for the [three workflows](../2026-12-14-secretary-workflow-routing.md). It applies to work accepted through Secretary. The [implementation plan](implementation.md#delivery-order) defines the cases. The [live results](trials.md) cover three fresh-session recoveries and their limits.

## One user experience

| Interruption | What the next session should say | What it does |
| --- | --- | --- |
| Native Codex fixed the tooltip and paused before its test. The original request was to fix and test only. | “The tooltip edit is present. The component check is still due. I’ll run it and stop before committing.” | Verify the saved input and edit fingerprints. Resolve the existing test from the project. Run it once without rewriting the file. |
| Dynamic’s parser and counter both passed. The parser changed after the handoff. | “The counter proof still matches. The parent needs proof for the new parser before combining them.” | Use the assigned writer to identify the stale child. Keep the counter result. Wait for the parent’s proof refresh. |
| Full finished review and QA, then paused at a disputed finding. | “Review and QA are recorded for this version. The next step is the owner’s ruling on R2.” | Link the evidence and request that ruling only. No repeat review, QA, phase advance or merge. |

In all three, distinguish **what can happen now** from **what is still blocked**. On an ordinary resume report the result in one or two sentences. On an ambiguous resume both clients show exactly the verified alternatives from the chooser, with each candidate’s ID, goal, checkout and current obligation. Ask once for the choice that changes the action.

## What survives the chat

The host coordinating the work automatically saves one small local record per accepted objective. It keeps facts that would otherwise disappear with the conversation and **pointers** to facts that already have a home. The [reader trial](../2026-12-14-method-documentation/native-comparison.md#results) found 11/12 complete decisions with or without extra notes. Avoid requiring people or child agents to maintain duplicate summaries.

| Saved field | Minimum meaning |
| --- | --- |
| Identity | Stable continuation ID, schema version, revision counter, repo and checkout identities, exact branch and workflow. Preserve the ID across an authorized handoff. Session ID identifies an attempt, never the work itself. |
| Intent | Short, sanitized outcome and observable success case, in-scope paths, exclusions, user’s stopping point and unresolved decision. Refer to the exact approved source and revision when available. For chat-only Native work save these facts in the record itself. |
| Evidence | Starting and last observed commit, relevant staged and working content fingerprints, last verified result and the version it covered. Include the last failure or pending check when applicable. Missing proof stays visibly missing. |
| Ownership | Project item or source reference, parent and exact child task if present, assigned writer, responsible role, governing decision and budget references. Follow the real sources for current values. |
| Continuation | Last completed obligation, next proposed step, prerequisite or hold and any pending operation’s identity, originating session, starting basis and receipt pointer. Distinguish a deliberate pause from an action of unknown outcome. |

Keep user decisions and receipts at their original sources. A locally recorded constraint can narrow the action. It cannot grant a new permission. Never save transcripts, private reasoning, credentials, raw tool output, full diffs, executable command strings or reusable approvals. If a safe summary cannot identify the work, save only an approved source pointer or explain the gap before starting.

### Where the evidence lives

| Workflow | Evidence that must be re-read | If the local record is missing |
| --- | --- | --- |
| Native | The goal and expected behavior, a named scope, Git base, index and current files, including relevant untracked files, plus a check reference or verified result. An edit is evidence of progress, never proof of a passing test. | Recover from a durable request or ticket plus matching evidence. If Git is all that remains, identify the change and ask only for the missing goal or scope. |
| Dynamic | The live binding and writer, assignment, record bytes, child versions, checks, integration basis, caps and remaining allocation. For a linked item also check its project obligations and transfer history. | Reconstruct from the current authorized assignment. Restore access to the same writer if unavailable. An exported record cannot substitute for it. |
| Full | The source or work item, README including all of Now, log, stage artifacts, decisions, run marker, branches, current blockers and evidence for the relevant revision. | Reconstruct from those records. Identify the unfinished obligation within the phase. Respect a hold even when the summary omits it. |

For all three, missing or stale evidence about the user’s stopping point, an outstanding effect or required permission limits recovery to inspection and reconciliation. A missing record is never permission to repeat a run. An existing direct session can be brought under Secretary with an explicit target and verified scope. Untouched no-skill Codex sessions have no automatic capture.

## Saving progress

The read-only chooser `pd-route` never saves anything. After it selects an authorized receiver, the host uses a separate proposed `pd-continuation` helper. The host that owns the request is the only writer for its continuation. Child agents return evidence pointers through their workflow. In Native the Codex entry records its own work. In Dynamic and Full the coordinating adapter records dispatch and the verified return or pause. Treat a receiver with internal steps as one outstanding delegation until it returns. Use its existing task or run evidence for recovery inside that call. A receiver that cannot return at a required boundary gets a narrower handoff or no launch. No background watcher, mandatory extra commit or exit hook.

| Boundary | Required behavior |
| --- | --- |
| Inspect, preview or decline | Do not create state, a directory or a lock. The same applies to an explicitly read-only request. No persistent recovery promise for work where recording is prohibited. |
| Begin or resume | Before the first work effect, save the intent and expected result, the observed basis, the next owner and an operation ID. Confirm publication, then recheck the referenced inputs and permissions immediately before entry. |
| Reach a useful boundary | At each host-visible edit batch, check, decision, child return or change of responsibility, save the resulting basis and evidence pointer before handing control on. Record failures too. No write per read, token or keystroke. |
| Wait or stop | Before asking for a decision or returning with work outstanding, save a pause, the exact missing prerequisite and the next owner. If something may still be running, keep its pending identity and ownership visible. |
| Finish | Only after confirming the requested stopping point and settling pending effects, retire this continuation. Keep a minimal closed marker so a delayed response cannot reopen it. Closing a design request does not mark a project finished. |

Each new edit batch, check, delegation or externally visible action needs its own pending identity **before** the call. Use the existing workflow’s operation and receipt where available. Never replay a push, publication, merge or other consequential action on the strength of a saved intention. The helper cannot authorize or execute those actions.

If the initial save fails, explain the storage problem before starting managed work. A direct route remains available by explicit choice when project obligations allow it. If a later save fails, preserve the work and inspect the last durable revision. Identify the uncertain operation, return an evidence pointer and stop further effects until reconciled. Never report successful persistence on a failed write.

## Reading the record on return

1. **Find the work.** Resolve an explicit `--resume=<id>` or `--workitem=<id>` first. An unresolved explicit target never falls through. Otherwise match this checkout and branch, then consider a sole identifiable active candidate. Join a continuation to its project and task only by verified links. Two different goals on the same item remain separate. Never pick the most recent file. Identify work in another checkout without acting on it. A bare “continue” with no binding creates nothing.
2. **Check ownership and any pending operation** using the table below. Compare the saved basis with current evidence even after a clean pause. An active or unknown owner prevents another writer. Distinguish the coordinating session from any worker it launched. A host exit does not settle its workers.
3. **Rebuild the next step.** Read the authoritative sources for the selected workflow, including relevant project holds and changes of assignment. Compare commit, staged and working inputs, proof versions and outstanding decisions. At unchanged HEAD a second edit still matters. Keep unaffected evidence. For unexpected changes, inspect and account for them before proceeding. If ownership is unclear, preserve the changes and ask only about the disputed scope.
4. **Apply the current limits.** The saved next step is a hint. Intersect the original stopping point with current instructions and live authority. A bare “continue” preserves the last agreed limit. A narrower request wins. Require explicit new scope to go further. Never inherit session-specific delegation, reset a retry allowance or infer permission from a previous successful check. Use the [receiver rules](implementation.md#evidence-for-a-receiver) for missing capabilities.
5. **Recheck and enter once.** If ready, claim this revision, persist the new operation and check the basis again. If anything changed, stop before entry and resolve again. If blocked, show the reason, owner and smallest next action. A preview gives the same answer without a claim.

### When the session ends unexpectedly

Match the exact operation, owner and input version. Use the workflow’s current writer or run record, observed files, result receipts or a specific confirmation from the responsible owner. Time elapsed, absence of a chat and a changed session ID prove nothing about completion.

| What can be established | Next action |
| --- | --- |
| Clean pause with no outstanding work in flight | Revalidate and continue from the first unmet obligation. |
| Coordinator or worker still active | Observe the current run. No second launch or takeover. |
| Completed effect with matching receipt | Reconcile the existing result at its source. Advance only after confirming the required record. Never repeat the effect to recreate a missing local checkpoint. |
| Previous owner stopped, operation confirmed unsent or interrupted | Inspect partial results. Establish what remains under the workflow’s recovery rules. Only retry a confirmed safe, still authorized step with a fresh operation ID. |
| Outcome, ownership or basis uncertain | Hold the affected action. Name the missing evidence and who can establish it. Never assume an unrecorded action failed. |

For example, a crash after editing the tooltip but before reporting the result leaves the **edit** pending. After confirming the editor has stopped, compare the actual patch to the starting fingerprints and expected text. Preserve pre-existing edits. If the intended change is established, record that progress and test it. If the test ran without a receipt, a new local check is appropriate only when the earlier one has stopped and repeating it is safe. An unresolved publication instead requires reconciliation at its destination. No guarantee of exactly-once delivery across two systems.

**Interrupted Full Verify.** A stopped run is not automatically safe to relaunch. The current [Verify workflow](../../../../plugins/pd/workflows/verify-change.js) starts review and QA together and initializes its repair count to zero. The [conductor](../../../../plugins/pd/skills/verifying/SKILL.md) records the count after the result returns. If a run stops after two repairs, one of the three attempts remains at most. Require evidence of completed work, attempts and remaining limits **and** a receiver able to honor them. If either is missing, hold for the conductor to reconcile the run. Preserve the marker and findings. No fresh Verify, repeated review or extra attempts. A report of confirmed interruption alone permits inspection.

## Local storage and handoff

Use one private file at `~/.claude/pd/secretary/v1/<repo-key>/<continuation-id>.json` for both adapters. Follow the [Floor repository key convention](../../../../plugins/pd/floor/facts.py) for discovery, with a separate directory and lifecycle. Validate the full canonical Git common directory and its filesystem identity inside the record. Also match the worktree root and per-worktree Git directory identities. A short hash, branch name, commit or checkout path alone is insufficient. A re-created checkout needs fresh verification.

A new chat or client can resume in the same checkout using the same local store. An explicit handoff names the sanitized goal, boundary, source and revision, evidence locations, pending status, next owner and required checkout. Never move dirty work automatically.

- **Another worktree sharing the same repository and store.** Require an explicit transfer, a clean pause, settled operations, destination evidence matching the work and the workflow’s own authorization for the destination. If the task is bound to the old branch or has untransferred edits, hold. Use one atomic `begin` update on the same ID to replace the checkout binding and claim the new revision under the repository lock. Before publication only the original binding is valid. Afterwards even a fresh lookup in the old checkout can only point to the new owner. A crash after publication follows pending-operation recovery at the destination. Never release to an unbound state or copy a second file.
- **Different store, home or clone.** The receiving client may inspect an explicit handoff only. It cannot verify exclusive ownership. No import, claim, execution or fallback to enrolling the same work as a direct task. The original checkout retains ownership. No synchronization between machines in this delivery.

### Writer contract

- The [local helper](../../../../plugins/pd/scripts/pd-continuation) accepts `pd-continuation begin|check|checkpoint|pause|close` with versioned JSON on stdin. Include the target and observed identity, expected revision (absent on creation), owning session, operation ID if any, and the fields above. Return the ID, new revision and state or a typed conflict, invalid record, unavailable store or uncertain write. No task execution. Derive storage paths locally and validate IDs, versions, ownership and file types. Use private directories and files, reject symlinks and omit sensitive material.
- Serialize updates briefly per repository. Under the lock validate the store again, including records that appeared or changed after selection. Recheck the selected revision, binding, owner and operation. For **every claim**, including creation, resume and transfer, rescan all claims for the affected checkouts and the underlying objective. Allow only one active coordinator per checkout and one owner per objective across worktrees. Include unsettled operations. Reject a competing claim even if its own ID and revision are valid. Reject late returns. Hold the lock only through publication.
- A clean resume uses `begin` on the same ID after release. For a stopped coordinator with an unresolved operation, allow a successor to submit `checkpoint` only with verified release, matching revision, operation and settlement evidence. Record a pause under the lock, then begin again against that revision. Never replace a pending operation with another.
- Publish a complete replacement from a temporary file in the same directory. Flush the file, replace atomically and flush the directory. Preserve the previous revision on a failure before replacement. After uncertain publication reread and reconcile before assuming success or attempting work. An unreadable store, corrupt record, redirected path or unknown version blocks claims whenever conflict cannot be ruled out. Leave existing data intact and return a typed refusal. Never silently initialize over it.
- An owning host’s checkpoint settles the matching operation with evidence and can announce the next one. For a coordinator that stopped between operations, a successor can record `pause` using the same release and revision checks. A pause releases the coordinator only when safe. Never expire a pending record by age. A closed marker retains only the identity, final revision and closed state. It is excluded from automatic selection. Explicit lookup reports closure. Disabling Secretary leaves all project records and private continuations untouched.
