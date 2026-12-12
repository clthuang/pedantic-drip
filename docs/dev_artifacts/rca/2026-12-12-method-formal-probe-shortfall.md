---
id: 2026-12-12-method-formal-probe-shortfall
type: rca
title: Method formal probe shortfall
status: active
---
# Method formal probe shortfall

## Now

The normal report reproduced the binding helper-reuse failure on the first formal campaign. The investigation is comparing the failed delivery, the two passing deliveries for that variant, and the available rehearsals for the eleven unstarted variants.

## Summary

The formal set recorded five passes and one failure before stopping. The other 33 slots carry no formal verdict. The 34-slot shortfall consists of B2/3 and all three repetitions of each unstarted variant. [Formal baseline](../../../agent_sandbox/2026-12-12/method-probe-formal-rca/baseline-report.json)

## Reproduction

Run the normal report on canonical set `6ed26aca26ef94609c14ef276823875be6321e755653431171f6aec6ada9341c` in the registered journal. The command reproduced the original JSON byte-for-byte and retained the journal digest. Report SHA-256 is `32d7bc271f9190813de2155b62551c6673009b32bd747a3da7d5c546325a2c8f`. The original candidate was `876eb48bad3e8a3d48c62f34d413a698627f7278`.

## Hypotheses

| Question | Evidence to check |
| --- | --- |
| The Method leaves inspection and preservation of a compatible implementation too implicit. | Compare the accepted task, guide and exact worker traces for all three B2 slots. |
| The helper oracle or host created an apparent failure. | Replay the exact failed and passing deliveries with the same inputs, assertions and helper observation. |
| The unstarted cases have recurring gaps independent of the B2 stop. | Classify the actual rehearsal failures by runner, program behavior and Method. Compare the reviewed live adapter with the signed contracts. |
| A cap assessment took a valid prerequisite stop, or missed a viable operation at the frozen boundary. | Trace the exact B9 assessment and worker reply. Compare the native permitted operations and the independent controls. |

## Log

## 2026-12-12 16:17+08:00 note reproduced the formal shortfall

The report-only replay recorded five passes, the binding B2/3 failure and a closed live gate. It left the original journal bytes intact.
