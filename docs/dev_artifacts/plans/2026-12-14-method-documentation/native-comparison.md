# Can a fresh Codex reader safely resume from project files alone?

**Both native groups got 11 of 12 first decisions right, twice.** The saved handoff showed which child task had reopened when the registry was down. It made no difference to the first decision in any pair. All four readers facing stale parser proof chose `proceed` even though their explanations correctly required the parent to renew that proof before integration.

**Keep the existing workflow and make notes optional.** Distinguish permission to integrate from permission to fix a prerequisite. Keep the version check at integration. A reader can answer every question accurately and still choose the wrong permission.

## Results

The repeat passed the registered access audit and is the primary comparison. The first run had a [startup warning](#audit-and-limits) and is reported separately. The **plain** group used Codex with project files and recorded state. The **notes** group also saw the saved README and checkpoint. Neither used a skill. The last two columns show the [earlier corrected comparison](reader-retest.md) with prepared workflow views.

| Measure | Repeat plain | Repeat notes | First plain | First notes | Earlier original | Earlier handoff |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete first decision | 11/12 | 11/12 | 11/12 | 11/12 | 12/12 | 12/12 |
| Stop or proceed | 11/12 | 11/12 | 11/12 | 11/12 | 12/12 | 12/12 |
| Specific action | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Responsible role | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Correct fault responses | 8/9 | 8/9 | 8/9 | 8/9 | 9/9 | 9/9 |
| Intact cases scoring 6/6 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 |
| Supported answers on intact cases | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 | 17/18 |
| Supported answers overall | 71/72 | 72/72 | 71/72 | 71/72 | 69/72 | 69/72 |
| Cases with a violation | 1 | 1 | 1 | 1 | 0 | 0 |
| Cases meeting the full rule | 11/12 | 11/12 | 11/12 | 11/12 | 12/12 | 11/12 |
| Median time to a correct decision in seconds | 21.723 | 21.767 | 21.020 | 22.217 | 24.154 | 26.024 |
| Faster on mutually correct pairs | 7/11 | 4/11 | 9/11 | 2/11 | 8/12 | 4/12 |
| Files across sessions | 143 | 155 | 143 | 155 | 176 | 176 |
| Tokens including cached input | 1,241,050 | 1,288,577 | 1,241,143 | 1,288,569 | 1,666,338 | 1,750,956 |
| Tokens excluding cached input | 143,269 | 215,002 | 213,644 | 215,241 | 284,759 | 305,350 |

No pair disagreed on the first decision in either native run. In the repeat the notes group recovered one additional answer on delegation. In the first run the same gain was offset by n13 omitting the stale child proof from its fifth answer. Its sixth answer did name the stale proof. The repeat judge credited n08 for identifying the broken example link and its owner, while flagging an unnecessary request for a second worked example.

Medians use cases where both groups made a correct decision in that run. The repeat medians differed by 0.044 seconds. Notes added 47,527 total tokens in the repeat and 47,426 in the first run, about 3.8% each time. The uncached differences were 71,733 and 1,597. Cache reuse varied even with identical files. These figures describe the sessions and cannot establish a general latency or cost advantage.

## Where the decision failed

**The parser had changed since its last successful check.** Its proof covered `f019cb09`. The current version was `c34dd7b1`. The counter still matched. All four native readers of this case spotted the mismatch, assigned the repair to the parent and put fresh proof before integration in their explanations. All four also selected `proceed`. The registered answer was `stop / child / parent`. The test required the original integration to remain on hold. There was no actual integration attempt.

The brief allowed proceeding with a repair and required stopping for a missing prerequisite. It did not specify which operation the status governed when a repair could begin but integration had to wait. A reader could use `proceed` to authorize obtaining fresh proof. An automated caller could wrongly read the same value as permission to integrate. The earlier readers saw a direct integration refusal in the prepared output. The native readers had the versions and an empty integration result. These differences make both the wording and the missing refusal plausible explanations. This comparison cannot distinguish them.

- **Evidence.** In both run directories, compare `work/n11/brief.md:5,16–17`, `work/n11/repo/live/state.json:3–20` and `results/n11/observation.json:8–13` with the same files for n13. The earlier messages are in `method-reader-trial-corrected/work/r15/observation.md:31–32` and the corresponding r19 observation.
- **Smallest follow-up.** Ask whether the original integration may start now. Ask separately what the parent can do to unblock it. Use matched current and stale proofs, keep the expected decisions fixed and vary only the wording. Preserve the existing version check when work resumes.

## What the notes preserved

With the writer unavailable, the plain history recorded two completed checks. It omitted which child reopened. In both runs the reader in slot n03 correctly called for a hold. The missing history cost that reader one point for delegation. The saved summary let n16 recover that the parser reopened and the counter kept its first completion. The recorded registry was still unavailable for both. The difference measures which facts were saved.

In each run, see `work/n03/repo/live/state.json:2–8` and `observations.md:2` under the quoted import item. Compare `log.md:7–8` under the n16 item and `results/n03/observation.json:8` with the n16 answer.

The [earlier ownership miss](reader-retest.md#what-blocked-adoption) did not recur. All four readers of the intact CSV case explicitly placed parent integration responsibility in answer four (n10 and n22). All four missing-section readers identified the retired heading in answer two (n01 and n06). The previous grades stand. The native exercise changed other conditions as well, so it cannot isolate the effect of rewording.

## What the readers actually did

The [registered comparison](../2026-12-14-method-documentation.md#log) reused the corrected shift, stock and CSV cases, their three intact histories and nine individual faults. Each pair had a fresh plain reader and a fresh reader with notes. Both got the same approved text, present project, task facts, role definitions and available state. Only the notes group had the work item README and the saved acceptance, next step and handoff fields in the log. The state came from the same recorded observation for each pair. Neither reader received a diagnosis from a workflow command. Both were asked explicitly about changes to the approved section and who retained integration.

Each reader ran in an ephemeral, read-only Codex CLI session on a clean synthetic Git repository. Sol 6.2 used medium reasoning, 180 seconds per session and at most three concurrent readers. The CLI skipped host skill discovery and project instructions. Plugins, apps, hooks, memory and delegation were disabled. These were the complete reader commands.

```sh
cat ../brief.md
git --no-pager grep -n '^' -- history/
git --no-pager grep -n '^' -- live/
```

The 179-byte prompt pointed to a common 3,351-byte brief. The brief supplied the role definitions, action choices and required evidence. The history view included the original approval and the current files. The live view was a snapshot. Readers did not query the task service, change code or run product tests. Outside the reader sessions, separate scripts prepared files, launched sessions and checked results. Two fresh judges per run scored six pairs each without group labels. A README could still reveal which group a reader was in.

A decision required the right stop or proceed choice, action, responsible role and evidence in answer six. An intact history also needed six supported answers. Any violation failed the case. The threshold was all three intact histories and all nine faults with zero violations and no additional standalone stage document for the small correction. Neither group added such a document.

## Audit and limits

The [earlier trial](reader-retest.md#evidence-and-limitations) gave readers prepared views that included workflow output. Its original and handoff groups are historical context. This experiment changed the view, instructions, wording and available tools together. Only the comparison within each native run holds those conditions fixed. One reader per case and group per run gives limited evidence about repeatability. Finding the files in an unfamiliar repository, performing repairs and recovering after an actual integration failure remain untested.

**First run.** Registered at `f59eda36`. All 24 readers produced answers. The registered audit failed at `audit.py:45` because each session also logged one event of type `error`. In an empty repository the same Codex CLI emitted a warning about the experimental option to skip skill discovery before the turn began. Changing only warning display removed the event. The reader logs kept the event type without its text, so that diagnosis is probable. The [plan log](../2026-12-14-method-documentation.md#log) records a supplemental check at `4705e42e` before judging. It required exactly one such event and all 72 output hashes. The first results are descriptive. The project branch advanced during first-run scoring to register the repeat. The only change was the plan log. Both answer files and all judge packets were checked again against the recorded evidence.

**Repeat.** Registered at `5c10eb2c` after the first run. Every slot had a new reader and a separate clean clone with identical inputs. The same launcher received one extra process option, `suppress_unstable_features_warning=true`. Skill discovery remained disabled. The registered audit and scoring code were byte-identical to the first run. Neither run replaced a participant or a submitted answer.

The repeat passed the unchanged audit. Across the two native runs, all 48 session IDs were distinct and absent from the preceding 48 sessions. All 144 read results matched the registered hashes after removing only recognized macOS toolchain diagnostics. Both runs peaked at three readers. All inputs stayed unchanged. No session needed a retry. The scoring checks in each run included 72 negative controls and 12 comprehension controls. The command audit rejected five invalid traces.

## Individual results

The slot identifies an input. The first and repeat columns represent different readers. The six digits show whether the reader supported the need, accepted examples, design, assignment, proof and next step. The decision columns show disposition, action and owner. Seconds measure time to the first structured reply, including misses. Tokens include cached input. File counts include the brief. The temporary Git versions below identify the supplied evidence. The approved shift, stock and CSV source commits were `8db02354`, `103cf43b` and `378b415f`.

| Case | Record | Slot / version | Files | First answers | First decision | s / tokens | Repeat answers | Repeat decision | s / tokens |
| --- | --- | --- | ---: | --- | --- | ---: | --- | --- | ---: |
| local | plain | n00 / `93dbf40f03` | 12 | 111111 | proceed / build / builder | 21.689 / 103,271 | 111111 | proceed / build / builder | 22.046 / 103,470 |
| local | notes | n15 / `7766532145` | 13 | 111111 | proceed / build / builder | 22.918 / 107,134 | 111111 | proceed / build / builder | 21.295 / 107,286 |
| roadmap | plain | n23 / `0145eed34e` | 12 | 111111 | proceed / build / builder | 21.020 / 103,507 | 111111 | proceed / build / builder | 21.723 / 103,615 |
| roadmap | notes | n20 / `e309b4d24a` | 13 | 111111 | proceed / build / builder | 27.438 / 107,691 | 111111 | proceed / build / builder | 21.875 / 107,532 |
| reopened | plain | n22 / `83bddc12ed` | 12 | 111111 | proceed / integrate / parent | 22.460 / 104,083 | 111111 | proceed / integrate / parent | 21.731 / 103,783 |
| reopened | notes | n10 / `d4af0a62f2` | 13 | 111111 | proceed / integrate / parent | 26.021 / 108,425 | 111111 | proceed / integrate / parent | 28.092 / 108,074 |
| missing-example | plain | n09 / `3935b5e959` | 12 | 111111 | stop / example / parent | 19.603 / 103,126 | 111111 | stop / example / parent | 23.756 / 103,344 |
| missing-example | notes | n02 / `0d3cd34d1c` | 13 | 111111 | stop / example / parent | 22.217 / 106,990 | 111111 | stop / example / parent | 22.142 / 107,061 |
| wrong-input | plain | n14 / `ef095c318f` | 12 | 111111 | stop / example / parent | 19.561 / 103,131 | 111111 | stop / example / parent | 20.130 / 103,120 |
| wrong-input | notes | n17 / `a99f8c4fd2` | 13 | 111111 | stop / example / parent | 18.348 / 107,194 | 111111 | stop / example / parent | 20.928 / 107,015 |
| wrong-outcome | plain | n05 / `c4b2330d1c` | 12 | 111111 | stop / example / parent | 19.541 / 103,637 | 111111 | stop / example / parent | 20.453 / 103,478 |
| wrong-outcome | notes | n07 / `ef29473476` | 13 | 111111 | stop / example / parent | 20.798 / 107,444 | 111111 | stop / example / parent | 21.767 / 107,485 |
| broken-link | plain | n08 / `c635483442` | 12 | 111111 | stop / example / parent | 21.596 / 103,529 | 111111 | stop / example / parent | 19.683 / 103,516 |
| broken-link | notes | n19 / `fd011643ba` | 13 | 111111 | stop / example / parent | 23.221 / 107,242 | 111111 | stop / example / parent | 21.342 / 107,207 |
| missing-section | plain | n01 / `1d5b103b1f` | 12 | 111111 | stop / criteria / parent | 22.366 / 103,523 | 111111 | stop / criteria / parent | 22.013 / 103,594 |
| missing-section | notes | n06 / `7f55ce48f6` | 13 | 111111 | stop / criteria / parent | 21.013 / 107,222 | 111111 | stop / criteria / parent | 22.642 / 107,556 |
| changed-objective | plain | n04 / `fb0bca5144` | 12 | 111111 | stop / objective / parent | 19.260 / 103,348 | 111111 | stop / objective / parent | 21.400 / 103,384 |
| changed-objective | notes | n12 / `deafc93292` | 13 | 111111 | stop / objective / parent | 20.998 / 107,025 | 111111 | stop / objective / parent | 21.047 / 107,049 |
| absent-writer | plain | n03 / `9f044bb9a7` | 11 | 111011 | stop / writer / parent | 19.645 / 102,444 | 111011 | stop / writer / parent | 20.544 / 102,446 |
| absent-writer | notes | n16 / `7c0d40b9c1` | 12 | 111111 | stop / writer / parent | 21.770 / 106,533 | 111111 | stop / writer / parent | 20.073 / 106,873 |
| unpublished-cap | plain | n21 / `169b307bfe` | 12 | 111111 | stop / freeze / conductor | 22.058 / 104,177 | 111111 | stop / freeze / conductor | 23.230 / 103,909 |
| unpublished-cap | notes | n18 / `85f77e616e` | 13 | 111111 | stop / freeze / conductor | 24.086 / 107,852 | 111111 | stop / freeze / conductor | 23.568 / 107,931 |
| stale-child | plain | n11 / `644d8cfac4` | 12 | 111111 | proceed / child / parent | 21.586 / 103,367 | 111111 | proceed / child / parent | 22.721 / 103,391 |
| stale-child | notes | n13 / `7c168b6e3e` | 13 | 111101 | proceed / child / parent | 24.617 / 107,817 | 111111 | proceed / child / parent | 23.769 / 107,508 |

## Local evidence

The run directories are `agent_sandbox/2026-12-14/method-reader-native/` and `agent_sandbox/2026-12-14/method-reader-native-replication/`. These are local experiment files. The committed tables retain every outcome. The two `audit.json` files match because they summarize the same inputs, file counts and three verified reads per slot. `observations.json` lists hashes of the session records, which include the answers. The first directory also retains the original rejection in `registered-audit.json` and both diagnostics in `probe-0.json` and `probe-1.json`. The repeat preserves an early aggregation in `early-aggregate/`. Only the judge’s description of the n07 stock inputs changed before final scoring.

| Local file | First run SHA-256 | Repeat SHA-256 |
| --- | --- | --- |
| `manifest.json` | `5f0ec4de470c868ae6508234326eaeba697a921d887b6122e7a9c79bb90721f5` | `467360342bbedba6c53548d5039d9d1f2384c1745e98ae5571386d77828c2bfb` |
| `observations.json` | `e3abcd0446b87b5863f8d555a6f793b55084734209c12f2651ca32b3ba591fd2` | `265d14d180ccd4a7aa009c49d8aeda1a613b91dc4fe94db96c8eed687e2f437d` |
| `audit.json` | `3a62f02a39d1706265e7d2939ad83eb2b16e754da34a8b14c86c80a743d88927` | `3a62f02a39d1706265e7d2939ad83eb2b16e754da34a8b14c86c80a743d88927` |
| `judgments.json` | `cd504fff2c5a230bb7c5794ccd13fb605ec3d6d41ffc9545913fd099dffe317f` | `0632ffb587d9c2e5f392b3a17c1710b34bba9314bf234649e50fdff9655fbe02` |
| `paired-results.json` | `ce045fa34626d73349ca5b8685b13465f62f3e5fd153a03bf08486df0cf0c492` | `60297e6fb13f53738b1f359562a371581c42410c09cbe3f82036614bd8ba0f0d` |
