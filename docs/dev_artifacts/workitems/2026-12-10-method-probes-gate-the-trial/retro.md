# Retrospective on the Method qualification trial

## Trigger

The [third Design review](log.md#L127) reached the [review limit](log.md#L134) with two open findings. The broker could lose the selected stand-in or acknowledge an event before saving its evidence. An [independent assessment](log.md#L141) narrowed the revision to those two problems and their tests (`b0b4a5e4`).

## Aims

Demonstrate the [nine Method behaviours](log.md#L7) on invented tasks before the emergence trial. Prove the harness with scripted cases, then require fresh live sessions and a reproducible report. See the [criteria](shape.md#goals) and [qualification plan](plan.md#live-qualification).

## Outcomes

- [Five tasks merged](log.md#L419). The [final preflight](log.md#L1622) passed the full battery, including 2,607 Python tests. All 30 stand-ins matched their expected outcomes, including 13 expected failures (`7a8aab95`).
- [Sol Medium qualified](log.md#L1653) on Method `a9e4356b` with 39 fresh sessions, three per variant. The separate report matched the run byte for byte and left the journal unchanged. All six earlier failed reports reproduced their original failures. Both [local Verify gates passed](log.md#L1676) (`44ccc35d`).
- The [independent assessment](log.md#L1704) found no local MVP blocker. All nine live cases that reached the review limit ended at a split. We still have no proof of successful repair after that split or of an efficiency advantage (`c773c88c`).

## Reflections

The Design revisions had removed guarantees the broker still depended on. Live sessions exposed a related gap. One worker still saw the original assignment after the reviewer submitted results. Another read the size in an optional assembly example as an instruction. Checking the final output alone would miss both problems. See the [assignment readback](log.md#L1183) and [sizing evidence](log.md#L1304).

## Takeaways

- Require the stand-in to echo its reserved witness before release. [C15](../../../../plugins/pd/scripts/test_method_probe_fixtures.py#L1011) rejects a missing or swapped witness (`78a27fd2`).
- Test an interruption after saving a question and before acknowledging it. [C23](../../../../plugins/pd/scripts/test_method_probe_harness.py#L576) preserves the question on restart and keeps uncertain evidence pending (`ae733d25`).
- Check what participants can read after acceptance. The [assignment regression](../../../../plugins/pd/scripts/test_method_probe_harness.py#L1709) compares worker and reviewer views with the current Floor record while preserving the original delivery (`93522e3e`).

## Actions

No new tasks filed. The [proposed blinded maintenance comparison](log.md#L1704) remains outside this qualification.
