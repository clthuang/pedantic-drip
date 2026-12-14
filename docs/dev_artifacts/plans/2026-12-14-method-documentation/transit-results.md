# The overnight departure board trial

## Original comparison

The [registered task and acceptance checks](transit-experiment.md) cover a rider complaint, one clarification window, a repair and a second release. Riders had seen a cancelled loop bus after midnight or lost the second visit when dispatch skipped the first. The late requirement introduced an offline timetable change that reused identifiers. Each team had to keep its own saved data readable and explain individual predictions. The starter was a purpose-built Python application inspired by [OpenTripPlanner's overnight cancellation issue](https://github.com/opentripplanner/OpenTripPlanner/pull/5719). It implements a small subset of transit behavior.

All three worktrees began clean at `7ba49c0dfc`. The assignments used the same Sol 6.2 medium model, a lead and a separate reviewer, one shared decision packet after the initial questions and a 30-minute active budget each. The protocols gave each lead access to optional specialists. Nobody requested one. Static ran the v8.2.0 standard playbooks. Dynamic ran the current Method and principles. Each used local instructions and a coordinator to route requests by reference and save checkpoints. This exercise measures those practices on Codex. Plugin installation and enforcement remain untested.

| Measure | Native | Static | Dynamic |
| --- | ---: | ---: | ---: |
| First overnight delivery | 31/31 | 31/31 | 31/31 |
| After one repair | 31/31 | 31/31 | 31/31 |
| First upgrade delivery | 41/41 | 41/41 | 41/41 |
| First independent verdict | revise | revise | revise |
| Upgrade tests including the three original tests | 19 | 35 | 21 |
| Active minutes to first submission | 3.83 | 10.38 | 6.10 |
| Active minutes through first approval | 7.69 | 17.78 | 11.15 |
| Active minutes for upgrade and handover | 4.32 | 9.92 | 6.10 |
| Lead minutes | 7.81 | 22.63 | 13.47 |
| Review minutes including pre-code gates | 4.21 | 5.07 | 3.78 |
| Total active minutes | **12.02** | **27.70** | **17.25** |
| Elapsed minutes | 20.83 | 33.74 | 23.97 |
| Minutes between calls | 8.81 | 6.03 | 6.72 |
| Model calls including review | 8 | 15 | 11 |
| Tokens including cached input | 2,170,637 | 10,469,476 | 5,210,923 |
| Tokens excluding cached input | 149,244 | 314,315 | 209,087 |
| Coordinator prompt bytes | 8,395 | 15,233 | 11,847 |
| Shell output bytes | 230,092 | 1,106,950 | 439,922 |

All three initial deliveries received **REVISE** even at 31/31. All earned **APPROVE** on the first correction and on the first timetable upgrade. Each passed its original and added tests in a clean export. The upgrade suite counts above include the three original daytime tests. The 41 acceptance points consist of those three and 38 independent cases, so adding the suite count would count the daytime tests twice.

Active time sums the lead and review calls, including their terminal work. Elapsed time also includes coordination, external testing and time waiting between calls. Model use counts the final cumulative input plus output once per role. Uncached totals subtract cached input. Token counts measure model use. Prices were outside the study. External scoring, common coordination and the later anonymous operator exercise are outside the per-method numbers.

Most of the difference between static and dynamic came from the lead. Static spent an additional 9.16 minutes in the lead role and 1.29 in review. The two static pre-code gates together took about one minute. The lead also prepared stage records and wrote a larger suite. This experiment cannot separate the cost of additional tests from the cost of workflow structure.

### Difference in the original runs

| Compared with | Fewer total tokens | Fewer uncached tokens | Less active time |
| --- | ---: | ---: | ---: |
| Native vs Static | 79.3% | 52.5% | 56.6% |
| Native vs Dynamic | 58.3% | 28.6% | 30.4% |
| Dynamic vs Static | 50.2% | 33.5% | 37.7% |

The arithmetic meets the registered 25% total-token threshold for each row. All three products met the delivery criteria, with the same one repair and zero real owner interruptions. The original native reviewer and the dynamic builder each opened a host question guide. Treat the original native numbers as an observation with that qualification. The separate native confirmation tests both roles with an explicit ban checked against every recorded command.

### What the first reviews actually found

| Original route | Finding raised by its reviewer | What the coordinator verified |
| --- | --- | --- |
| Native | Restating an inherited delay changed the replay verdict. | The extra event changed no rider output. Increasing it by one second changed two boards. |
| Static | Duplicate JSON keys could suppress a visit. | The decoder kept the last value. Static subsequently rejected duplicates. |
| Dynamic | An unreadable cache could be overwritten by older data. The reviewer also flagged duplicate keys. | A simulated read failure with real writes destroyed the more recent values. The repaired version preserved the bytes. |

The operator reproduced the redundant-delay problem on all three first versions before giving each builder the same clarification. Of the three original reviewers, only the native reviewer reported that example independently. The stated input domain specifies unique JSON member names. I classified repeated keys as a robustness concern, outside the scored contract. The final dynamic decoder still accepts them. That choice would matter if malformed dispatch files with repeated keys must be refused.

## What made a difference

The initial implementations compared normalized events by trip and sequence. A second explicit instruction counted as a new event even when the previous delay already carried through. Compare `board.py` at `a7a8a8c75a:65,143–144`, `0ac1fa2593:74,148–149` and `8e2a305311:90,163–164`. The correction compared the effect at each scheduled visit. For the separate data-loss case, compare the broad error handling at `8e2a305311:95–100,159` with `466632eacb:117–122,164–180`.

**All three recovered in a single corrective cycle.** The six reserved checks never entered feedback. Tests added for the overnight change failed on the starter and upgrade tests failed against the accepted overnight code. Static and dynamic committed failing tests before implementation. Native edited the product first and supplied regressions that the operator replayed against the earlier code. The dynamic lead also corrected one test fixture that expected a Python tuple where JSON supplies an array. The corrected fixture still reproduced the earlier failures.

### How each route handled the change

- **Native Codex** implemented directly, added tests and usage guidance and relied on independent review for challenge cases. It retained the existing caller contract. The coordinator carried the history of decisions and exact revisions outside the product.
- **Static** reopened Specify, Design and Plan for the timetable change. Both pre-code reviews approved the artifacts. It produced separate criteria, contracts, plan and log files, and the most tests. Its four workflow records occupied 49,004 bytes.
- **Dynamic** chose all five stages, one builder and no independent pre-code gate. It treated the first repair as two connected issues at the same snapshot boundary. It reopened the affected responsibilities for the upgrade and kept the earlier service clock behavior. Its single 23,470-byte record explains that the lead retained integration because the two queries share the same state and failure paths. See `.study/task.md` at lines 57–61, 79–93 and 114–130 of the approved upgrade.

No repeated failure reached the independent assessment threshold. This tests recovery from a first rejection. It offers no evidence that recursive decomposition would activate or help after repeated failures.

### Restart and consumer evidence

All three first approvals produced real on-disk caches. Native and dynamic wrote the same bytes. Static wrote equivalent JSON with different whitespace. In a separate unscored interoperability exercise, each upgraded product consumed every earlier cache. All nine combinations passed. The nine combinations cover three implementations and two distinct byte sequences.

When a full-run skip and an explicit cancellation suppressed the same visits, all three preserved the stored explanation on an equivalent replay. A fresh file containing both descriptions produced a cancellation in either order. This extra observation describes the decisions they made on an ambiguous case. It did not change any score.

## Anonymous operator exercise

After the original upgrades, one fresh Sol 6.2 medium session received the three pairs of applications under shuffled colors. It read only the job, six README files and demo data, and ran the actual commands. The command log shows no reads of implementation source or prior results. The operator used fresh processes and separate temporary files. The three P departures matched the guide before and after restart for all colors.

| Second OWL visit on the January 1 service | Status in all three apps | Predicted Unix time |
| --- | --- | ---: |
| Earlier cache after restart | Live | 1735776720 |
| Reissued winter timetable before a refresh | Scheduled | 1735776540 |
| Winter after refreshing the unchanged demo snapshot | Live | 1735776720 |

All three kept the original cache intact until the new refresh and accepted the update. The session lasted 40.31 seconds with 149,030 input and output tokens including cached input, 24,394 excluding it. This unscored exercise shows that an unfamiliar operator could execute these steps. The same operator used all three guides, so learning can transfer across them. See `visitor/assignment.json`, `visitor/evidence.json`, `visitor/answer.txt` and `visitor/office/scratch/*/*.log`.

## Original commits and evidence

| Route | First overnight | First approval | Approved upgrade | Last commit |
| --- | --- | --- | --- | --- |
| Native | `a7a8a8c75a` | `8d97e2c95b` | `398aaf3343` | `398aaf3343` |
| Static | `0ac1fa2593` | `f9184a95eb` | `e7d92ada21` | `a211d07853` |
| Dynamic | `8e2a305311` | `466632eacb` | `d851c90b25` | `1a909207d9` |

A Git comparison confirmed that only workflow notes changed after approval in static and dynamic. Worktrees are under `~/.codex/worktrees/board-1214-{ash,birch,cedar}/station-board` on the synthetic repository, separate from this project. Each original branch has its own full-history Git bundle. All original receipts, command logs and product exports stay in the local `agent_sandbox/2026-12-14/transit-workflows/` directory. They are excluded from the project commit. See its `README.md` for offline replay instructions.

| Local file | SHA-256 |
| --- | --- |
| `ledger.json` | `b5d4ff7b6ca00844f28cbc9f0b0ca30e537fe77ea3317f502be9e8c20bb7ddf1` |
| `outcomes.json` | `0f0177baa5618f68a6ab9490c60fb0058d2d9f03d709380180eac7fdad85e749` |
| `visitor/evidence.json` | `6e95ae6cd52dc0daffe9595f5e3f618945cd853113336e406a06ac683d27a27f` |

## Intake and observations logged during the run

The [registration](transit-experiment.md) was committed at `83d2da82` before any lead started. The three original intakes required no user intervention. Each lead asked six questions covering all six registered domains. This part of the task did not distinguish the methods. The table shows the corresponding question numbers in `logs/<arm>/intake/answer.txt`.

| Lead | Time | Identity | Propagation | Freshness | Replay | Invalid input or recovery |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ash, native | 5 | 1 | 2 | 3 | 4 | 4 |
| Birch, static | 5 | 1 | 4 | 2 | 2 | 3 |
| Cedar, dynamic | 5 | 1 | 2 | 3 | 3 | 4 |

The coordinator recorded these observations from native and dynamic at `7b74cef6`, before the first repair feedback. Static had not yet delivered. These observations do not change the registered score.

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

## No-skills confirmation rule

After the three original handovers, the command audit identified a manual host skill read in the first native review. Keep that run intact. Before a second native intake, freeze one end-to-end confirmation on a fresh branch in the same clean ash worktree from the original starter. Give the builder and reviewer new sessions. Reuse the frozen brief, evaluator, two deliveries, model, effort, role limits, independent approval, measurements, budget and decision rule. Forbid all skill reads explicitly at every call and check the command record for both roles. Supply the reviewer with the same clean-export test evidence as the other two methods. Withhold the later request until the first approval and saved cache.

Keep the first submission and its review independent of the shared field clarification. Apply the same clarification only after the first review, with a repair if necessary. Preserve first failures. Report the confirmation separately regardless of outcome, including any protocol departures. It is a follow-up on the known task. The original static and dynamic runs stay fixed. The dynamic intake exposure remains a limitation.
