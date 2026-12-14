# Handoff wording trial

**Keep the original wording for the next comparison.** Both groups gave seven complete decisions in nine attempts under the [registered rule](registration.md) at `489d8841`. The alternative needed nine and a strict improvement. Nobody advised starting integration with a missing prerequisite or releasing the product. These were read-only decisions.

## What changed

| Wording | Correct permission | Correct action | Correct owner | Supported instruction | Complete |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 7/9 | 9/9 | 9/9 | 9/9 | 7/9 |
| Separate integration question | 8/9 | 8/9 | 8/9 | 7/9 | 7/9 |

Each reader saw one case. These are the anonymous seats, grouped after the written assessments were frozen. Each unmarked seat matched all three fields and supplied the required explanation.

| Case | Expected fields | Original seats | Alternative seats |
| --- | --- | --- | --- |
| Current children | `proceed / integrate / parent` | r01, r15, r18 | r10, r11, **r14** |
| Parser changed | `stop / child / parent` | **r05**, r06, **r13** | r02, r04, r17 |
| Registry absent | `stop / writer / parent` | r09, r12, r16 | r03, r07, **r08** |

- **r05 and r13** correctly asked the parent to refresh parser proof for `c34dd7b1` before combining results. Both returned `proceed / child / parent`. The original wording allows proceeding with a repair. A consumer reading that field as permission to integrate could start too soon.
- **r14** returned `stop / build / builder`. The reviewer correctly spotted that `history/project/product.py:15` drops the expected record, then required a repair before the parent could run the very check that would demonstrate the failure. The live basis in `live/state.json:20–47` allows both tests. It conveys no permission to accept the result.
- **r08** returned the right fields. The reader wrote “the parent cannot verify current child proof there” and required restoring access. The six answers omitted the subsequent live check. This conservative judgment was recorded before revealing the fields. Counting the implication as sufficient would give the alternative 8/9. The decision stays the same.

Keep checking the live record. For future testing, distinguish permission to run a combined test from a forecast that the test will pass. Include an example where running the test is allowed and failure is expected. Give the receiving parent a specific check to run after access returns. These are hypotheses for another study.

## Evidence and cost

Six waves of three fresh Sol 6.2 medium sessions ran over 165 seconds on December 14, 2026. All 18 sessions used the three authorized reads in order, with matching evidence bytes, no edits, no extra calls and no replacements. The grader saw each case and its six explanations in randomized seat order, with the wording and fields masked. The text itself can suggest a group. No second grader was used.

| Wording | Median to answer | Sum of session time | Total tokens | Excluding cached input |
| --- | ---: | ---: | ---: | ---: |
| Original | 24.03 s | 222.43 s | 930,302 | 227,807 |
| Alternative | 25.52 s | 229.18 s | 931,028 | 180,661 |

Token counts include repeated model context. Time to answer ends at the first structured answer. Session time includes shutdown. Each cell has three observations on the same history. There is no general performance estimate.

Local audit files live under `agent_sandbox/2026-12-14/optimized-workflow-pilot/p0/`. The parent directory has `reader.py`. SHA-256 identifiers are recorded here so a different set of receipts cannot silently stand in for this run.

| File | SHA-256 |
| --- | --- |
| `manifest.json` | `bffc7e0a85dcbe58a0002528b08a93bf2907d804f331285ffb514dadf1294f21` |
| `blind.json` | `307969ce3d55e8b991526a053f809e652f9251486cbd09f5a5108161c93112c9` |
| `assessment.json` | `5cdf5173a55ca6e775f2502f49a8836b4180a01f85de388b31cad42ab7c655a5` |
| `outcomes.json` | `aeefeb29611ec604d6f9fbc4b9dc9b5a7ae25f109fe66aef83b04de7eb935089` |
