# One-minute CI trial

## Acceptance checks set before implementation

Use [v9.0.1](https://github.com/clthuang/pedantic-drip/tree/9ad5c580d2cd82815948c8a564b9c630c22e5061) as the reference. Keep the existing required check and publisher authoritative throughout observation. A test of a faster path must never count as permission to release.

| Clock | Start and end | Target |
| --- | --- | --- |
| Fresh change | Committer timestamp through successful required validation, including dispatch, queues and setup. Also record workflow creation through validation. | Maximum 60 seconds |
| Deployment | First successful full validation of the push through the decision, observed publication and confirmation. Include any queue, lock and retry time. | Maximum 60 seconds, no late approvals |
| Cost | Sum all execution seconds separately for original and experimental jobs. Record retries, misses, failed gates and unknown outcomes. | Never trade missing tests for a shorter time |

The [reference release](https://github.com/clthuang/pedantic-drip/actions/runs/49855025499) took 29m 09s and 12s respectively. Across [the first merge](https://github.com/clthuang/pedantic-drip/actions/runs/49842027894), [the release PR](https://github.com/clthuang/pedantic-drip/actions/runs/49848444201) and the reference release, the median workflow-to-validation time was 28m 50s. The release ran 2,630 Python cases, including real nested Floor copies, 126 release checks, eight CI tests and all remaining shell, hook, Node and self-test suites. Preserve those cases and include additions. Compare equal inputs on the same platform. Keep local measurements and historical data separate from hosted pairs.

### Order and exit tests

1. **P0, deployment decision.** Exercise the original gate and the new decision in isolation. Require the exact repository, workflow, full push, commit, run and attempt. Check expected and observed test membership and outcomes, including setup and teardown. Reject incomplete, duplicate, skipped, failed, mixed, stale or changed evidence. Verify expiration across a queue, a retry and a stalled read using a fixed deadline, a monotonic clock and a 55-second decision budget. At 60s an unresolved request is a miss. Cover changed refs, release catch-up, a lost write response and recovery. No experimental writes to tags, stable or branch protection.
2. **P1, Method history.** Profile the unmodified case first. Compare the whole ordered case before and after using the same runtime. Preserve every scenario, process boundary under test, historical refusal, altered input, evidence reread, journal transition and exact report assertion. Compare the recorded outcomes and call sequence. Time the case and quantify work removed. The target is 40s. A slower result rules out promotion even if correct.
3. **P2, Floor and setup.** Only divide independent cases. Verify the full unfiltered collection against the disjoint union of actual per-context test IDs, outcomes and phases in direct, installed and standalone modes. Retain fresh Git, home and plugin contexts, both shells, the polling interval and all checks for skipped or missing nested tests. Exercise dropped, repeated, skipped and failing cases. Compare elapsed and total job time with the serial reference. Budget 10s for dispatch and setup, 40s for testing and 10s for the decision.
4. **P3, observational comparison.** Keep the original suites and release path running. Compare the candidate against the original on identical inputs. Retain every consecutive full run, including failures and retries. A missing pair, differing result, changed inventory, lost refusal, stale proof, unknown outcome or missed deadline blocks adoption. Examine cold and warm runs, changed versions, delays, cancellation, withdrawn review, conflicting refs and retry after publication. Report sample counts, median, nearest-rank p95, maximum and misses for each clock. Require 30 consecutive full pairs including at least three real releases. Never count simulations, local loops, historical runs or manufactured releases toward this minimum.

The observer owns the deadline outside the queued publisher. Pin the first eligibility time for the candidate across attempts. Require same-count ID replacements to fail and retain both named Floor replays. Pair results by repository, event, exact commit, run and attempt. Reconcile the chronological run list with GitHub. Count distinct confirmed version writes once and exclude confirmations of previously published versions.

Run focused checks before advancing to the next step. A correctness failure blocks the affected experiment until repaired. A speed miss keeps the reference path active. Independent measurements may continue. Do not change the release version, merge to main, publish or enable a replacement on the strength of a partial sample.

## Running and interpreting the pilot

The [CI workflow](../../.github/workflows/ci.yml) runs the experiment on Linux. Use the same exact Python patch for all ten test jobs. In the [first attempt](https://github.com/clthuang/pedantic-drip/actions/runs/49875490935), nine machines used Python 3.14.10 and one used 3.14.11. The trial gate rejected that comparison even though the tests passed. Keep this attempt in the report.

The five trial jobs select their own scope at the same commit. On full runs the common battery and four Python groups can start together. The original jobs keep their dependency order. Both paths collect the whole plugin and record the results of setup, call and teardown. A guide-only PR contributes no pair.

The trial runs direct Floor, installed hooks and the standalone copy in separate processes. Inside each copy, two workers divide whole files. Each worker sees the complete inventory before selection. The checks compare the combined results with a separate unfiltered collection and keep the two named task-tree replays. Both history jobs still run the ordered admission case. On macOS the trial can resolve Apple's Git launcher once after checking the build and execution path. Linux already invokes Git directly.

For a local comparison run `python3 -B scripts/test-ci.py` and `python3 -B scripts/test-ci-observation.py` first. Use the same checkout and Python 3.14 environment for each lane. For a full hosted comparison, keep the ID of the first CI run in the series and run the following with authenticated GitHub CLI access.

```bash
python3 scripts/ci_report.py --first-run "$FIRST_CI_RUN_ID" > comparison-history.json
```

Keep the first run fixed. The report reads GitHub's run numbers, attempts, job times and individual comparison artifacts. It lists missing evidence as incomplete and stops on gaps in the run list. Save the report before artifacts expire. For PRs the clock starts at the head commit and the evidence identifies the tested merge commit separately. Job seconds measure elapsed runner time and include parallel jobs.

**A changed test inventory ends this timing series.** Both paths still run every selected test, including additions. The report pins the original partition so that even a same-count substitution shared by both paths cannot pass unnoticed. If a test is added, removed, renamed or reassigned, keep the earlier report. Compare the two inventories by ID, verify that every original case and its protections remain covered, then review the new baseline before starting a fresh series. Never use a later start to hide a failure or a slow run.

On a push the original gate records the time before the publisher queues. A separate parent process bounds each read-only observation under the publication lock. Reruns cannot create a new deadline. An expired or unavailable check, an unknown catch-up or a lost reply needs reconciliation. The existing publisher remains the only writer and can still run after the experimental deadline. The report requires a new tag, an actual write recorded by the publisher and matching final refs to count a release.

The extra jobs consume runner time. Check the 30-pair sample and timing result separately from manual review of refusals, review status, cold starts and failure recovery. No result activates rollout.
