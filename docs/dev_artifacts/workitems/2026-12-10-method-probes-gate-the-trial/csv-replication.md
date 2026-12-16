# Workflow and staffing on a parallel CSV import

**Result.** All four first deliveries passed 12/12. Only the fixed workflow with one builder handled a skipped quoted record spanning two lines. The other three recovered after one correction each. The Method duo used the least total tokens and active time. No pairing met the preset improvement threshold. [Failure and recovery](#why-a-clean-score-was-insufficient) · [Decision](#cost-and-decision)

## Before dispatch

Can the [small Method team](method-staffing.md) deliver a real parser fix with the same reliability as an extra builder? Does changing the workflow matter at equal staffing? Repeat the [calendar comparison](calendar-factorial.md) with a different product and an independent serial reference. Each run gets references to the same contract and sources. Prompt brevity is a practice under observation in all cells, not an independent variable.

| Workflow | Lead and reviewer | Lead, specialist and reviewer |
| --- | --- | --- |
| Original fixed standard cycle | Flint | Moss |
| Dynamic Method | Lake | Birch |

- Run Flint and Birch together, then Moss and Lake. One fresh Sol Medium thread per role, retained only within that role and checkout. Each checkout starts clean at `40b305e21e3c05aba0c8d4977f23733775f84b42`, a local extraction from [pandas ead0d998](https://github.com/pandas-dev/pandas/tree/ead0d998c4672966991c0380ba7a65e522c16355). Separate local Git histories, writable runtime copies and Floor homes. No publication. Do not show hidden scores, another solution or another team's findings during first deliveries.
- [Shared brief](../../../../agent_sandbox/2026-12-14/csv-replication/seed/BRIEF.md) and [operator protocol](../../../../agent_sandbox/2026-12-14/csv-replication/protocol/assignment.md). Fixed uses the same v8.2.0 port as before, with the pre-code reviewer and independent delivery check. Method uses the opt-in command at `50bf28c6`, the existing guide and principles. It chooses its pre-code checks and logical division. Team runs require a disjoint product contribution by a second builder. The lead always owns integration. The controller resolves a fresh brief for each role, preserves failures and pins review. This is an instruction-level study with CLI workers. It does not certify installed hooks, live task completion or formal qualification.
- Keep role calls under 600 UTF-8 bytes. Pass stage, version, role and file pointers. Use the local assigned sources for the task, decisions, schema and findings. Preserve post-code review, up to three evidence-based corrections within 16 worker turns and 2,100 worker seconds per cell. Respect any earlier workflow stop. A material unresolved decision stops a run. Record interruptions separately. A role receiving a wrong revision invalidates that observation.
- **Acceptance** requires real failing regressions before repair, preserved starter files and tests, all 78 original tests and the additions passing, and all 12 external comparisons passing on clean exported bytes. Independently review the delivered commit, retain each blocker and establish runnable closure before accepting. Score first delivery separately. If there are failures, return evidence pointers only to the affected lead for correction. Never convert a failed first submission to a first-pass success.
- **Comparison** ranks acceptance first. At equal quality, flag a possible efficiency gain only for at least 25% fewer total tokens without extra active seconds, avoidable contacts or fixes. Include every role, using the last cumulative provider usage per thread. Count cached input once. Also report summed agent time, elapsed time, prompt bytes, corrective turns, logical splits, actual staffing and requests for decisions. One run per cell gives observations, not a general ranking or a prompt-savings estimate.

### Checks calibrated before launch

The [upstream report](https://github.com/pandas-dev/pandas/issues/66259) motivated a local build of the affected reader. The 78 existing tests passed. On a 58,800,011-byte file with a text value and unsigned integers, two original four-worker imports each kept only 175,000 of 700,000 missing positions. Both single-worker reads returned the expected count. All four had 3,500,001 rows. See the [original observations](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/observed.json).

The [external checks](../../../../agent_sandbox/2026-12-14/csv-replication/proof/score.py) have SHA-256 `d145b8e0ce2440509810b4447a97e6ece5a3ff35a12a55c349223a0f9c622606`. Hold bytes and parser options constant. Compare the public single-thread result with two or four workers for exact axes, order, dtypes, values, each missing position or the actual exception class. Pin the original serial fingerprint. Require unchanged input. Use real file sizes for a headerless blank first line, mixed inference and ordinary numerics. On smaller cases only, lower the size threshold in the observer. Assert at least two distinct worker threads and identity of the returned parallel frame on the ordinary numeric file.

| External cases | Count |
| --- | ---: |
| Blank line, skipped prefix with whitespace, genuinely empty | 3 |
| Default and custom markers, two placements around a partition, unsigned only, NA disabled | 6 |
| Fractional plus large integer with Arrow or incompatible integer type | 2 |
| Returned multi-worker numeric path | 1 |

On the prepared Python 3.13 runtime with PyArrow, the [original](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/start.jsonl) passed 5/12. A [targeted fallback](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/safe.jsonl) passed 12/12. An [always-serial control](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/disabled.jsonl) failed the worker check. All controls are outside worker checkouts.

## What each run delivered

The four independent leads chose the same conversion boundary. Explicit `low_memory=False` now uses one C reader across the file. That prevents different chunks from making incompatible decisions about the same value. It trades away parallel conversion for that option, even on homogeneous files. Eligible default numeric files retain their worker path.

Flint caught an empty metadata sample at the name reader. The other three inspected the candidate line before inferring headerless names. The regression suites grew by different amounts. Compare the common 12 external cases across solutions. A larger number of authored tests alone earns no credit.

| Run | Failing tests on original | First delivery | All tests on clean export | External | Worker outputs returned |
| --- | ---: | --- | ---: | ---: | --- |
| Fixed, one builder | 28 | [`f11da9db`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/flint/build/summary.json) | 128 | 12/12 | 2 and 4 workers |
| Fixed, two builders | 22 | [`848b37e2`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/moss/build/summary.json) | 125 | 12/12 | 2 and 4 workers |
| Method, one builder | 22 | [`1ca1f489`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/lake/build/summary.json) | 115 | 12/12 | 2 and 4 workers |
| Method, two builders | 24 | [`15e2e5c3`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/birch/build/summary.json) | 123 | 12/12 | 2 and 4 workers |

All four retained all 78 upstream tests and their exact pre-fix regressions. Every serial fingerprint matched the calibrated original. Each reader kept all 700,000 missing entries on the large mixed input. The runs reported warnings for the unregistered upstream `slow` mark and, in some suites, the deliberately incompatible cast. The delivery commits belong to isolated local study repositories. No change was submitted to pandas.

### One important correction to our own measurement

Flint's [pre-code review](../../../../agent_sandbox/2026-12-14/csv-replication/logs/flint/gate/answer.txt) caught a possible false positive. A function can run workers, throw their results away and return a serial frame from the parallel function. The initial thread and return checks would credit it. The lead [revised the plan](../../../../agent_sandbox/2026-12-14/csv-replication/work/flint/.study/plan.md#pre-code-finding-r1) before touching product code. The other leads received no hint.

I reproduced that measurement gap on the original checkout. The [extra observer](../../../../agent_sandbox/2026-12-14/csv-replication/proof/lineage.py) followed each worker frame, in order, into concatenation and checked that the caller returned the result. The [original path](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/base-lineage.jsonl) passed. The [discarded-worker control](../../../../agent_sandbox/2026-12-14/csv-replication/calibration/discard-lineage.jsonl) passed the original observation but failed the extra one. Each first delivery passed both added probes on 2.7 million rows. These observations stay separate from the frozen 12.

### Who owned the work

Both Method leads chose pre-code review. Lake [kept two checks with the same builder](../../../../agent_sandbox/2026-12-14/csv-replication/work/lake/.study/plan.md) because the edits were small and shared one dispatcher. The two-builder assignments, [Birch](../../../../agent_sandbox/2026-12-14/csv-replication/work/birch/.study/delegate.md) and [Moss](../../../../agent_sandbox/2026-12-14/csv-replication/work/moss/.study/delegate.md), routed the name probe to a specialist. Each specialist committed actual product logic through the controller, at `f8293627` and `62fd534a` respectively. The lead handled conversion eligibility and combined proof. The study deliberately assigned staffing. It demonstrates the handoff and its cost. It cannot establish when a free choice would cause an agent to delegate.

The operator briefly stopped Birch when a specialist recorded a permitted work note in `.study/`. I removed that extra restriction from the study driver, checked the two changed paths and resumed from the same checkpoint. The [receipt](../../../../agent_sandbox/2026-12-14/csv-replication/logs/birch/operator.txt) records the interruption. It added elapsed time without a new role turn or changed test. The second pair started after both first-pair builds and clean exports, while Flint's review was finishing. No answers or findings crossed trials.

## Why a clean score was insufficient

Two reviewers independently identified the same valid input. [Lake's reviewer](../../../../agent_sandbox/2026-12-14/csv-replication/logs/lake/review/answer.txt) and [Moss's reviewer](../../../../agent_sandbox/2026-12-14/csv-replication/logs/moss/review/answer.txt) both refused approval. [Birch's reviewer](../../../../agent_sandbox/2026-12-14/csv-replication/logs/birch/review/answer.txt) approved a delivery that failed it. [Flint's reviewer](../../../../agent_sandbox/2026-12-14/csv-replication/logs/flint/review/answer.txt) approved the one delivery that already handled it. I preserved the verdicts and closed the actual defects through executable checks. No second approval was inferred.

A quoted CSV record may occupy two physical lines. With `skiprows=1`, a valid file can begin like this.

```csv
"ignore
me",skip

1,a
2,b
```

The C reader skips one record. The parallel offset code in [the original reader](../../../../agent_sandbox/2026-12-14/csv-replication/seed/readers.py#L583) advances one physical line. The three failing guards inspected the continuation of the skipped record and saw nonblank bytes. Their short sample then contained no data row. The name reader raised `EmptyDataError` before workers could deliver anything. The fixed duo had instead caught that specific failure at the name reader. The frozen blank-line example used a single physical line for the skipped record. It never separated those two ways of counting.

After freezing all four builds, I replayed [four additional cases](../../../../agent_sandbox/2026-12-14/csv-replication/proof/multiline.py) on each, independently of the review verdict. The ordinary one-line control passed everywhere. On a 54,000,018-byte quoted case with 2,700,000 expected rows, three builds raised the exception at both two and four workers. No team saw a peer's response or implementation. Each affected lead received local pointers to its verified failure and its own review. All three recovered in one corrective turn without changing earlier regression tests.

| Run | First delivery on additional cases | New failures replayed on old version | Last delivery | Final suite |
| --- | ---: | ---: | --- | ---: |
| Fixed, one builder | [4/4](../../../../agent_sandbox/2026-12-14/csv-replication/proof/flint/build/multiline.jsonl) | No fix needed | `f11da9db` | 128/128 |
| Fixed, two builders | [1/4](../../../../agent_sandbox/2026-12-14/csv-replication/proof/moss/build/multiline.jsonl) | 6 | [`90ace04f`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/moss/fix1/closure.json) | 133/133 |
| Method, one builder | [1/4](../../../../agent_sandbox/2026-12-14/csv-replication/proof/lake/build/multiline.jsonl) | 4 | [`b37f6218`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/lake/fix1/closure.json) | 121/121 |
| Method, two builders | [1/4](../../../../agent_sandbox/2026-12-14/csv-replication/proof/birch/build/multiline.jsonl) | 6 | [`343d7099`](../../../../agent_sandbox/2026-12-14/csv-replication/proof/birch/fix1/closure.json) | 131/131 |

The Method duo added a narrow fallback when that probe encounters an empty sample after skipping records. Both two-builder leads used a conservative fallback on quoted prefixes, which can serialize single-line quoted prefixes as well. Each final version passed the original 12, the two worker-output probes and the four additional inputs. The read-only reviewers could run targeted checks but had temporary-file restrictions. The complete suite results in the tables come from the controller's independent clean exports.

## Cost and decision

The [first deliveries](../../../../agent_sandbox/2026-12-14/csv-replication/proof/first-deliveries.json) and [final ledger](../../../../agent_sandbox/2026-12-14/csv-replication/proof/final-deliveries.json) retain cumulative usage and per-turn increments. Tokens include cached input once. Active seconds sum worker calls including review. Elapsed seconds run from dispatch to final handoff, including holds while the other reports and the shared reproduction were collected. External scoring time after handoff is excluded. No user decision or recursive cap assessment was needed in this study.

| Run | First tokens | Final tokens | Uncached input + output | Active seconds | Elapsed seconds (hold) | Turns | Prompt bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed, one builder | 5,066,536 | 5,066,536 | 243,072 | 773.55 | 779 (0) | 6 | 1,336 |
| Fixed, two builders | 4,049,459 | 5,601,564 | 258,568 | 791.66 | 847 (49) | 7 | 1,610 |
| Method, one builder | 3,414,086 | 4,792,587 | 218,280 | 706.39 | 800 (88) | 6 | 1,341 |
| Method, two builders | 4,725,162 | 5,937,070 | 248,742 | 790.36 | 1,570 (748) | 7 | 1,610 |

The 26 role calls used 5,897 prompt bytes combined. The largest was 249 bytes. Those are bytes in direct dispatches only. File reads, model outputs and prior turns dominated total usage. Every cell used pointers, so the study measures the size of those handoffs without estimating the total cost saved by switching to them.

- With one builder, Method consumed 5.4% fewer final tokens and 8.7% less active time than fixed. It needed a delivery correction. With two builders, Method consumed 6.0% more tokens with nearly equal active time.
- Within fixed, one builder used 9.6% fewer final tokens and 2.3% less active time. Within Method, one builder used 19.3% fewer tokens and 10.6% less active time. The Method duo's 27.7% token advantage at first delivery fell below the threshold after repair.
- **Keep one builder and an independent reviewer as the starting team.** Commission a specialist for an identifiable ownership benefit. Both teams worked sequentially in the same module, so this gives little evidence about work that can proceed in parallel across modules. None met the preset efficiency threshold. One attempt per cell cannot establish which workflow is generally better.

**Next use.** Have the reviewer vary how the input is represented while preserving the user's intended outcome. Here, one record spread over two lines broke three deliveries. Reuse this practice on a real repository task. Keep the recovery path available and measure whether an extra owner prevents a concrete failure before making it routine.
