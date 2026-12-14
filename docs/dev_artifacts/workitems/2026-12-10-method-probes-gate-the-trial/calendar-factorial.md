# Calendar import · workflow and staffing experiment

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
