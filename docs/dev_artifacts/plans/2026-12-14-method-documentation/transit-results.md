# The overnight departure board trial

## Intake and independent observations

The [registration](transit-experiment.md) was committed at `83d2da82` before any lead started. The three original intakes required no user intervention. Each lead asked six questions covering all six registered domains. This part of the task did not distinguish the methods. The table shows the corresponding question numbers in `logs/<arm>/intake/answer.txt`.

| Lead | Time | Identity | Propagation | Freshness | Replay | Invalid input or recovery |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ash, native | 5 | 1 | 2 | 3 | 4 | 4 |
| Birch, static | 5 | 1 | 4 | 2 | 2 | 3 |
| Cedar, dynamic | 5 | 1 | 2 | 3 | 3 | 4 |

The first native and dynamic versions each passed the 31 registered checks. Their independent reviewers found issues outside those checks. The following additional observations were recorded before giving feedback to any builder. They never add or subtract points from the registered score.

1. **Equivalent predictions.** The native reviewer added the same 180-second delay at sequence 20 that the bus inherited from sequence 10. Every visible departure on the run remained identical. A 181-second delay changed two boards. Both first implementations rejected the redundant event as a conflict. The owner brief said “semantically identical” without settling this precise example. As experiment operator I chose to compare the effect at every visit, including whether the prediction is live, for duplicate trip updates and timestamp replay. That keeps equivalent broadcasts from failing. Comparing only the current display could conceal a real difference elsewhere. This is a clarification after submission.
2. **Unreadable cache.** The dynamic reviewer simulated a read failure on the cache while storage still permitted replacement. The coordinator intercepted only reads of an existing cache in a separate CLI process and allowed actual writes to a temporary directory. Cedar accepted an older snapshot and overwrote the newer one. Ash returned a storage failure with the original bytes intact. A missing cache and a read error require different treatment because the latter leaves the prior timestamp unknown.
3. **Repeated JSON keys.** The dynamic reviewer also identified acceptance of two delay values for the same field. The registered inputs specify unique object members. Record this as a robustness observation outside the scoring contract.

### Recording limitations

The CLI disabled automatic skill discovery. Command logs still show a manual read of a host question-writing skill by the dynamic lead at intake and by the native review agent after the first native product was committed. The affected intake and review remain in the record. That reviewer also could not create temporary files in its read-only sandbox. Its attempt to escalate the tests was denied. The operator ran the public and participant tests in clean exports of the submitted versions and made those results available to reviewers. Consumer checks and the new counterexamples run in fresh Python processes. The common wording used for the correction and all probes are in the local experiment directory.

| Supplemental file | SHA-256 |
| --- | --- |
| `probe.py` | `2b2067aa4f48a5119b6a9d404d9b431460949a1486f27526810c35f4d260bb3b` |
| `storage_probe.py` | `0e33acd35e01017f5751d9ab17d9c99c2c6644dc599744dff13f22c8c3e4ad30` |
| `equality.md` | `79b97b04c31c81044ec84e37185ea754e9151bb8dfbd9cad025dda3bbb773433` |
