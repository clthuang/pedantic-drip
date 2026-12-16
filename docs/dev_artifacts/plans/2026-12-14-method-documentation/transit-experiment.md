# Can three workflows ship a reliable overnight departure board?

Registered before the first model call on 14 December 2026. Compare a single request through clarification, design choices, code, independent review, correction, changed requirements and a cold restart. The same product has two deliveries. Freeze the first version and its actual cache before disclosing the second request. Report both successes and missed checks.

## Why this maintenance task

[OpenTripPlanner corrected a real post-midnight cancellation bug](https://github.com/opentripplanner/OpenTripPlanner/pull/5719). The [GTFS schedule reference](https://gtfs.org/documentation/schedule/reference/#field-types) defines time as elapsed from twelve hours before local noon, and permits times beyond midnight. The [realtime reference](https://gtfs.org/documentation/realtime/reference/) distinguishes a skipped stop from a break in predictions, repeated stops from separate trips and a full snapshot from a patch. These interact in a way that can leave a passenger waiting for a bus that will never come.

I also considered [offline document conflict resolution](https://docs.couchdb.org/en/stable/replication/conflicts.html). It has meaningful ambiguity about who wins, but a credible end-to-end test would require either a replication service or a substitute. The station board exercises timing, identity, persistence and compatibility through a real process with no external infrastructure. It extends the [calendar trial](../../workitems/2026-12-10-method-probes-gate-the-trial/calendar-factorial.md) with a late product change and a plain Codex control.

The trial uses an original Python kiosk with normalized JSON and a limited subset of GTFS semantics. The [freshness guidance](https://gtfs.org/documentation/realtime/realtime-best-practices/) motivated a local 90-second cutoff. Timestamp ties, cache error responses, expiry boundaries and edition changes are local product decisions.

## Worktrees and treatment

All three Git worktrees start clean at `7ba49c0dfcde7a2691eae7878ad6a451fd6db474`, tree `7e3c68d348471f7d021f6dc5786ea4202e87349f`. They share Git metadata. Each participant must stay in its assignment, use only named outside pointers and avoid other branches or sessions. Branches start with `codex/board-1214-`. The randomized assignments were fixed before dispatch.

| Worktree | Route | What changes |
| --- | --- | --- |
| ash | Native Codex | No skills, automated workflow or imposed planning documents. The lead chooses its own process. |
| birch | Static | v8.2.0 standard transition and stage playbooks at `0c986a5546d4d5e7f93b45c38a7815da5baf8e39`. Separate Criteria, Contracts and Plan, one independent pre-code gate, Execute and Verify. |
| cedar | Dynamic | [Method guide](../../../../plugins/pd/references/workflow-method.md) and [principles](../../../../plugins/pd/references/workflow-principles.md) at `af5e9d312834d9b7871aa7b3d93112f883d27c20`. The lead decides depth, logical decomposition, pre-code review and when to reopen work. |

Each arm uses Sol 6.2 medium with a fresh lead and an independent reviewer, both continuing their own sessions. A separate specialist can be requested for a justified responsibility. The coordinator routes calls by reference, commits evidence and runs QA. Workflow playbooks are supplied as files for Codex. Installed plugin discovery, host skills, hooks, apps, memories and automatic delegation are off throughout. This tests portable workflow decisions under equal staffing access. It does not test the plugin installation or enforcement hooks.

## What counts

Start from a short complaint, current code and three public daytime checks. Score the lead’s first clarification for specific questions or assumptions needing confirmation in six domains. Count each once. The domains are service-day time mapping, repeated visits, propagation of predictions, freshness and cancellations, replay and conflicting snapshots, and invalid updates or persistence failures. Preserve the first response, then supply the same product decisions and worked example to every arm. The operator plays the simulated owner using a frozen response. No live owner judgment is needed.

| Group | External checks | Acceptance |
| --- | ---: | --- |
| A | 7 | After-midnight shifts, same trip on different dates, half-open windows, ties, both clock changes and a service lasting almost two days. |
| B | 7 | Upstream predictions, loop visits, skipping, resetting, zero and absolute delays, display order, freshness and entry from outside the scheduled window. |
| C | 14 | Full replacement, older snapshots, reordered duplicates, conflicts, invalid batches, strict input types, corrupt prior state, failed atomic replacement and legacy caches. |
| D | 10 | Second release only. Restart from the first release’s cache, isolate schedule editions, reapply ordering rules, explain individual visits and preserve a valid cache after failed replacement. |

Each external case is one binary observation through the actual CLI with fixed JSON expectations and exit codes. Require 31/31 then 41/41 including the three original tests, all added tests passing, an added regression reproduced on the previous version, clean scope, owner-facing guidance and independent approval with no unresolved material defect. Hold six cases out of repair feedback throughout (`A06 B07 C03 C12 D03 D09`). Compare first and final submissions separately. The same failures retain their first scores. A defect found by review stands even on a perfect test score.

Two focused repairs are available per delivery, then an independent assessment of persistent failure and at most one further scoped repair. Cap each arm at 1,800 active model seconds including reviews and specialists. Record deadline stops, unfulfilled requests, support calls, real owner interruptions, execution time, elapsed time including wait, tokens with and without cached input, and actual changes in scope or staffing. Count cumulative usage once per resumed role. Only consider a directional efficiency advantage at equal qualified quality with at least 25% fewer total tokens, no extra active time, repairs or owner contacts. One trial per method cannot rank workflows generally.

## Calibration and registration

The starter passed the three public tests and 2/38 external scenarios. A separate reference passed 38/38. Nine deliberate defects failed their target checks, including a dropped delay after a skip, the wrong cutoff, acceptance of booleans as delays, partial writes and cross-edition reuse. These are controls, separate from participant scores.

The local experiment directory is `agent_sandbox/2026-12-14/transit-workflows/`. It contains the original repository in `seed/`, both owner packets and routing instructions in `protocol/`, the exact cases in `judge.py`, and the reference and calibration receipts. The SHA-256 of `frozen.sha256` is `8218e51482aaec5489f548636b2cf6a925b399ffb4e1dacc576fc94ad499fc66`. It pins the protocol, evaluator, driver, controls and reference independently of the three product branches.
