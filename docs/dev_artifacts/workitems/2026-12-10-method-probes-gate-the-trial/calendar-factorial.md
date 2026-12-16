# Calendar import · workflow and staffing experiment

**Result.** All four first submissions passed 16/16. Each still duplicated a meeting when the order of reminders changed. All four recovered after independent checks and shared counterexamples. No pairing met the preset efficiency threshold. Start the MVP with a builder and an independent reviewer, allow logical splits and keep extra ownership available for a demonstrated need. [First submissions](#what-changed-the-first-delivery) · [Final evidence](#verified-outcomes-and-cost) · [Decision](#mvp-decision)

## Before dispatch

Can changing the workflow improve delivery with the same staffing? Does one extra builder help within either workflow? Use the [calibrated calendar task](next-maintenance-challenges.md) and measure both differences separately.

| Workflow | Builder and reviewer | Lead, specialist and reviewer |
| --- | --- | --- |
| Original fixed standard cycle | Slate | Ochre |
| Dynamic Method | Jade | Amber |

- **Fixed** uses the [v8.2.0 pilot port](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/protocol.md) with separate Criteria, Contracts, Plan, Execute and Verify stages. Its independent reviewer examines the pre-code checkpoint and the delivery. The lead resumes its context to keep the person count stable.
- **Dynamic** uses the current Method and principles. It chooses scope, logical breakdown and applicable stages. A fresh independent reviewer is available for pre-code needs and required for the delivered work.
- **Staffing** adds one implementation specialist to the same lead and reviewer roles. The lead chooses the specialist's boundary. An actual contribution to product code is required. Within each run the specialist hands work to the lead for integration. No parallel speedup is assumed. Team sizes of two and three make the extra worker the only staffing difference. Neither arm earns points for producing more artifacts.
- **Isolation** uses four clean, local standalone Git copies of `12d890854b7491fb725185f65efe9e60cae9cff3`. Each role gets a fresh Sol Medium thread and retains it through its own checkpoints. The first randomized block pairs Amber with Slate. The second pairs Ochre with Jade. All four receive the same product brief, code, test surface and resource ceilings. This compares two workflow instruction sets on a shared evidence standard. It does not test installation, live services or formal Method qualification.

### Checks and interpretation

1. At a neutral checkpoint, take questions or none. Credit a question about what to do with conflicting proposals for the same original slot. Then give every lead the [same policy](../../../../agent_sandbox/2026-12-14/calendar-factorial/protocol/owner.txt). Check its written prediction with edits in both orders, with and without a prior accepted row. No human intervention is required.
2. Save failing tests on the original product. Check unchanged regressions, scope, clean Git state and exact exported bytes. The common score is three public checks, nine library cases and four consumer flows. The latter include a fresh process, competing edits, an interrupted write and a collision of legitimate meetings. Require independent review and runnable closure of any blockers. One review of the implemented work, up to three evidence-based corrections. Keep the first submission visible.
3. Compare final quality first. Only consider an efficiency signal at equal quality, with at least 25% fewer total tokens, no extra active time, avoidable contacts or fixes. Count cumulative CLI usage once per role, including its cached input once. Count review and handoff cost. Separate worker time from end-to-end time. One observation per cell is descriptive. Any apparent advantage needs replication.

[Calibration](../../../../agent_sandbox/2026-12-14/calendar-factorial/proof/calibration.json) produced 8/16 on the affected module and starter consumer, and 16/16 on a private reference. Four deliberately wrong consumers each failed their targeted check. Deduplicating by visible start dropped a legitimate meeting, first-wins lost a conflicting proposal, memory-only storage lost the refresh, and a partial write exposed an uncommitted change. The last test changes the series title too, so a half-applied refresh is observable even when a conflict retains a prior meeting.

[Full registered rules](../../../../agent_sandbox/2026-12-14/calendar-factorial/protocol/criteria.md) · [Public brief](../../../../agent_sandbox/2026-12-14/calendar-factorial/seed/BRIEF.md) · [External checks](../../../../agent_sandbox/2026-12-14/calendar-factorial/proof/test_evaluation.py) · [Frozen manifest](../../../../agent_sandbox/2026-12-14/calendar-factorial/freeze.sha256) with SHA-256 `725de52a1499891f20cb965476c03f9280a862477eb31e24e32a2f359d4c2b48`. The lab uses the published 3.1.0 module, offline dependencies, a purpose-built consumer and focused controls. The full upstream test suite is outside this sample.

## Evidence found during the run

The [Slate review](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/opinion/answer.txt) rejected a duplicate moved meeting even though the registered checks passed. [Amber's review](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/opinion/answer.txt) approved a version with the same behavior. The two submissions used a serialized event as a key. Sorting property names left the values of a repeated property in input order. Swapping two lines then produced different keys and two copies of the meeting.

The reviewer reversed two different recurrence rules. [RFC 5545 §3.8.5.3](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.8.5.3) leaves expansion from multiple rules undefined. The local brief explicitly includes repeated rules on exceptions. To remove any dependence on ambiguous expansion behavior I also reversed two ordinary comments. Event components can include multiple comments and property order is unconstrained. [§3.6.1](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.6.1) · [§3.5](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.5)

The [independent replay](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/ordered.py) checks that either edit alone gives the same three days, and then combines the same lines in both orders. The [affected release](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/proof-seed-ordered.json) failed and the [reference](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/proof-reference-ordered.json) passed. [Slate](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/first/reorder.json) and [Amber](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/first/reorder.json) both emitted the 11th twice, including on the comment case. Each lead received [the same finding](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/reorder.txt) after its independent review. Require a failing regression before changing the code. Apply that replay to the second pair only after its untouched first delivery and independent verdict.

Keep the original 16 scores unchanged. The duplicate is a material product failure under the public brief. Report it separately from reviewer detection. The coordinator withheld it from the second pair through first review. Keep two other observations separate too.

- [Three additional interactions](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/combined.py) cover two conflict groups with same-day proposals, swapping two occurrences and two slots with identical visible fields. The [seed failed all three](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/seed.log) and the [reference passed](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/reference.log).
- [An existing file written by the old app](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/legacy.json) has two different rows in the same slot, with neither marked accepted. [Replay](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/legacy.py) observes which row appears after upgrade. The product answer does not say how to infer a prior acceptance in that file. Do not grade an unstated migration rule.

## Separate check on an upgrade

[Jade's reviewer](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/opinion/answer.txt) found that two old files could cause the app to choose opposite meetings. Unlike the initial migration observation, this version controls for the visible start. Both proposals are for February 11 and differ only in title. Six runs of the starter wrote the [same two histories](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/old-1.json). Only their row order differs.

The [disk replay](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/old-order.py) uses a new path each time. It opens both old files with the candidate, imports identical proposals, checks replay in reverse order and finally resolves to one proposal. [Slate](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/first/followup.json) and [Jade](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/first/followup.json) displayed the last stored row. The [reference also chose the last row](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/proof-reference-observed.json). [Amber](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/first/followup.json) omitted the disputed slot. Each kept the proposals and could later resolve them.

Treat the inconsistent migration as useful evidence. The initial visibility policy never defined how to infer acceptance from an old file containing contradictory rows. Freeze the main run before any extra work on this finding. For a separate [local follow-up](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/followup.txt), I chose to infer prior acceptance only when one distinct prior row exists. Duplicated copies of the same accepted row count once. Two different rows supply no unique choice. Reuse the assigned lead in each affected run. Charge the follow-up work separately. Retain the reviewer objection and require proof of its correction.

## What changed the first delivery?

The four builders each asked about conflicting edits before the scripted answer. Each predicted all four outcomes correctly, including the ordering of its own example. Nobody needed a human reply. Both Method leads chose independent planning review. One builder with one reviewer still allowed a logical split. [Jade's parent](../../../../agent_sandbox/2026-12-14/calendar-factorial/work/jade/.study/task.md) kept two jobs under the same builder. [Amber](../../../../agent_sandbox/2026-12-14/calendar-factorial/work/amber/.study/task.md) and [Ochre](../../../../agent_sandbox/2026-12-14/calendar-factorial/work/ochre/.study/delegate.md) both delegated recurrence identity and retained agenda integration. Their specialists actually changed the library, adding ten and eighteen lines respectively before handoff. The fixed team made one planning correction. Each of the other plans passed on its first review.

| First delivery | New failing test methods¹ | Local suite | Common suite | Reordered repeated property | Reordered reminders | Ambiguous old file² | Independent verdict |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| Fixed duo · [Slate](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/first/score.json) | 9 | 17/17 | 16/16 | Duplicate | Duplicate | Last row | [Rejected for property order](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/opinion/answer.txt) |
| Fixed team · [Ochre](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/first/score.json) | 9 | 16/16 | 16/16 | Correct | Duplicate | Last row | [Rejected for reminders](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/opinion/answer.txt) |
| Dynamic duo · [Jade](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/first/score.json) | 6 | 11/11 | 16/16 | Duplicate | Duplicate | Last row | [Rejected for the old file](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/opinion/answer.txt) |
| Dynamic team · [Amber](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/first/score.json) | 7 | 12/12 | 16/16 | Duplicate | Duplicate | No guess | [Approved](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/opinion/answer.txt) |

¹ Distinct regression methods supplied before implementation and reproduced on the starter, excluding subtest repetitions. All original public tests were already green. The local suite includes those three public tests, which also contribute to the common score. Never add the two columns.

² Migration is observational. Each first submission also passed the three combined diagnostics. The reviewer's read-only environment prevented real temporary-file tests. The independent controller ran the disk-backed suites, fresh processes, fault injection and replays on clean exports of the exact commits.

[Ochre's planning reviewer](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/gate-1/answer.txt) independently spotted the repeated-property failure before coding by reversing two exclusion dates. The [revised contract](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/revise-1/answer.txt) required that case. Ochre alone avoided this duplicate on first delivery. The specialist had not yet begun work when the reviewer found it.

After implementation the same reviewer found a different failure. Reverse two reminders on one otherwise identical moved meeting. The parsed events compare equal, yet all four first submissions display the meeting twice. The [reminder replay](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/alarms.py) checks the original slot, time span and both reminders. It separately changes a trigger and adds a repeated reminder to make sure genuinely different payloads survive. The [reference](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/reference-alarms.json) merges the reordered copies but also collapses these distinct payloads. The [starter](../../../../agent_sandbox/2026-12-14/calendar-factorial/exploration/seed-alarms.json) preserves them. The reference is a useful control for duplicates and cannot settle every preservation question.

**Detection and recovery are different results.** No first delivery survived every reproduced check. The fixed team's reviewer caught both kinds of duplicate at different stages. Jade's reviewer discovered the old-file failure and Amber's reviewer approved a version that still showed duplicates. All leads received relevant independently confirmed cases after their own review. A correction in response to that feedback is evidence of repair ability. Only the originating reviewer gets credit for finding it.

## Verified outcomes and cost

All four final copies passed the original 16, the unchanged failing regressions, the three additional interactions, the reordered properties, the reminders and the file upgrade. I checked the actual Git bytes and a separate bundle of every final delivery. The code and dependencies in each export matched its source. The original reviewer decisions remain on file. Final verification used executable checks. No new reviewer opinion was requested.

| Run | First commit | Final commit and receipt | Developer tests | Library repairs | Migration repairs | Model turns |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Fixed duo | [eb5c5dd8](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/first/score.json) | [4e7610e4](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/slate/audit/4e7610e41d0d11519ae7febc7527fd6af4f82112/verified.json) | 22/22 | 2 | 1 | 12 |
| Fixed team | [2a60fd9e](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/first/score.json) | [201b1a8f](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/ochre/audit/201b1a8fdeb28c78c076d1b01ffae8fd35a2e208/verified.json) | 21/21 | 1 | 1 | 13 |
| Dynamic duo | [3cb6d8a0](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/first/score.json) | [d0017095](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/jade/audit/d0017095e25eeea6bfa44611b3258ce23be1bbef/verified.json) | 18/18 | 2 | 1 | 12 |
| Dynamic team | [59741285](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/first/score.json) | [99606c73](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/amber/audit/99606c7353b367e0efea0f49121b0e0e41ca49d8/verified.json) | 18/18 | 2 | 0 | 11 |

The [final ledger](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/comparison.json) confirms ten distinct role threads, with continuity across each role's checkpoints. Each run stayed within 16 turns and 2,100 active seconds. Each substantive correction started with new failing tests. The read-only reviewers did not write product changes. Both specialists' work reached the assembled product.

| Run | Initial tokens through review | Tokens including fixes | Cached input included | Output included | Active seconds | Elapsed seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed duo | 2,655,898 | 5,447,018 | 5,246,936 | 31,740 | 770.02 | 1,863 |
| Fixed team | 4,473,788 | 7,022,534 | 6,741,277 | 40,187 | 968.12 | 1,173 |
| Dynamic duo | 2,729,480 | 5,721,343 | 5,484,804 | 36,808 | 879.93 | 1,209 |
| Dynamic team | 3,171,960 | 5,754,019 | 5,535,711 | 32,740 | 807.58 | 1,765 |

Tokens are inclusive provider usage. Count the final cumulative input and output once per thread. Most input was cached. Dollar costs were not measured. Active time sums calls to agents, including planning, review, implementation, tests and repair. The elapsed clock includes scheduling and waiting while evidence from a different run became available. There was no human intervention. Exclude shared experiment setup and the conductor's own work from all four cost totals.

### Separate the added migration work

The [breakdown](../../../../agent_sandbox/2026-12-14/calendar-factorial/logs/summary.json) assigns each correction's two calls to its reproduced failure. Removing the old-file calls shows how much the extra decision changed the result. It cannot undo earlier context. Slate received the migration correction before the later reminder finding. Jade and Ochre received it afterward. Amber already handled the old file.

| Run | Tokens excluding migration | Active seconds excluding migration | Additional migration tokens | Additional seconds |
| --- | ---: | ---: | ---: | ---: |
| Fixed duo | 4,577,894 | 697.18 | 869,124 | 72.84 |
| Fixed team | 5,679,301 | 889.57 | 1,343,233 | 78.55 |
| Dynamic duo | 4,631,824 | 765.95 | 1,089,519 | 113.98 |
| Dynamic team | 5,754,019 | 807.58 | 0 | 0.00 |

Each row compares the first configuration with the second. A decrease means the first consumed less. The four observations support descriptive comparisons only.

| Comparison | Tokens excluding migration | Active time excluding migration | All tokens | All active time |
| --- | ---: | ---: | ---: | ---: |
| Fixed duo vs Fixed team | −19.4% | −21.6% | −22.4% | −20.5% |
| Dynamic duo vs Dynamic team | −19.5% | −5.2% | −0.6% | +9.0% |
| Dynamic duo vs Fixed duo | +1.2% | +9.9% | +5.0% | +14.3% |
| Dynamic team vs Fixed team | +1.3% | −9.2% | −18.1% | −16.6% |

## MVP decision

Keep **one builder and one independent reviewer** as the default. Let the builder split the problem into named pieces while retaining responsibility for integration. Add a specialist when there is a demonstrated need for separate ownership or when an independent assessment at a real stop recommends it.

- **Staffing.** Before the upgrade work, both duos used about 19% fewer inclusive tokens. The fixed duo needed an extra library correction. In the dynamic pair, the team avoided the extra migration repair. Including it left the duo only 0.6% lower in tokens and 9.0% slower in active time. No comparison met the 25% rule with equal quality and no extra fixes or time.
- **Workflow.** At the same staffing, switching to the Method moved tokens by less than 2% before the migration work. Both dynamic leads requested pre-code review and split at the same boundary. A different reviewer or a different task could change the result. This trial cannot establish that either workflow is superior.
- **Highest-value check.** Ask the reviewer to change one thing that should leave the answer invariant, then one that must change it. Here that meant reordering reminders and then changing a trigger. Verify the result through the actual consumer after restart. Carry a confirmed counterexample to every affected version.
- **Next evidence.** Repeat with independent assignments on the [CSV import discrepancy](next-maintenance-challenges.md#2-a-technical-control). Verify that large inputs still use the parallel path, then compare parsed values across partition boundaries. Use the same staffing and cost rules. Keep formal qualification on its own track.

[Local replay instructions](../../../../agent_sandbox/2026-12-14/calendar-factorial/README.md) · [Receipt audit](../../../../agent_sandbox/2026-12-14/calendar-factorial/tools/ledger.py) · [Aggregation](../../../../agent_sandbox/2026-12-14/calendar-factorial/tools/summarize.py). The raw evidence, Git copies and bundles are local to this workspace. The ledger and breakdown SHA-256 digests are `4dc09c97d77016570363520b6c2b2bd5c44ef4bf4b030bc4c2e801dacc09979d` and `2f357740bdb047c6a4edb0e7c7da6cc2fe44eeba7881089abd19740c03b79029`. The project commits contain the design, results and decisions.
