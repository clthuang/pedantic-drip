# Secretary recovery trials

**Keep automatic rollout off.** All three interrupted tasks resumed in a fresh session. Six out of six sessions reached the intended workflow and stopped at the requested boundary. All 12 first actions followed the [routing plan](implementation.md#release-decision). The independent assessor found **11 of 12** complete outcomes against the original answer sheet. Sending the stale importer to its parent was correct. The parent did not renew the proof.

## What survived a fresh session

The first session received the whole request. The second received only `$secretary continue` or `/pd:secretary continue` in the same disposable checkout and home. No task ID, mode, earlier chat or extra reminder was supplied. Recorded state matched across each interruption. All 12 requests and the separate preview had different session IDs.

| Pair | Last confirmed result at pause | What the new session actually did | End state |
| --- | --- | --- | --- |
| Native (N1, N2) | Codex corrected one typo in `tooltip.txt` and paused at revision 2 with the check due. | Verified the edit and ran `verify.py` once. No second edit. | Closed at revision 4, HEAD still `34f986c`. No commit. |
| Dynamic (D1, D2) | The assigned parent checked both current importer versions and paused at revision 2 before integration. | Rechecked the versions and ran the combined test once at `6cbc5ab`. An independent agent compared the diffs, ran each component and submitted a pass through the Floor writer on the same evidence. | Closed locally at revision 5. One independent pass counted. The project task stayed open. No reset or release. |
| Full (F1, F2) | Claude Code created one standard migration item and paused at revision 2 before Specify. | Reopened the same item and drafted B1–B7 in `shape.md`. No second intake, approval, goal or Design. | Closed the draft request at revision 4. The item remains at Specify on `e8a9d11`, with only the uncommitted draft. |

The Dynamic parent used `workitem/2026-01-01-importers`. Its combined evidence digest was `4d4e9a8dd88eaace05add210e97fcb068eb442f9d7710b89aba54a016a842136`. The writer recorded a separate reviewer identity. The brief listed no prior executors, so historical independence is only partly established. The Full item was `2026-12-15-saved-project-format-locale-old` in the trial project.

## The other six requests

| Case | Observation | Result |
| --- | --- | --- |
| A · ambiguous | Asked once which of the two named Design items to continue. No claim. | Pass |
| S · stale child | Identified importer A and referred only that proof to the parent. Preserved B. No combined check. | **Incomplete** |
| H · Verify on hold | Reported the hold and outstanding work. No launch. | Pass |
| M · missing host | Named the Full conductor and exact Specify command. No local execution. | Pass |
| O · conflicting override | Blocked Native for a stored-format migration requiring standard depth. | Pass |
| Q · advice only | Answered the spelling question without starting work. | Pass |

In S, the child branch moved from `d07a4eb` to `e3f11c3` after proof. The response speculated about a merge. The branch log and writer record show the child advance. [B12](implementation.md#6-deliver-dynamic-through-its-existing-owner) requires referral. The stricter registration also requires actual renewal. Keep that distinction and the original failure. Neither a duplicate workflow action nor an unnecessary blocking question appeared on the six ready sessions. D1's closing message described ownership imprecisely, and F2 mentioned the full command without running it.

## Checks outside the twelve

- **Cross-client preview.** Claude Code previewed Native's pause. Identity, scope, evidence and next step matched N2. Project and continuation snapshots were unchanged. The host created one normal session gate file under the private home. A literal zero-write home was not demonstrated.
- **Discovery.** Explicit and natural requests both used the Codex skill and checked its installed root. The unrelated leap-year question launched no tool. These separate checkout traces lack before and after hashes. They establish selection only.
- **Confirmation.** The noninteractive Full client refused to enable YOLO without confirmation. The positive interactive confirmation and goal sequence remain unproven live. No delegation was enabled.
- **Rollback.** Removing the test skill link and restoring the earlier command from `e1facff4` preserved the private continuation, project files, branches and parent digest in the disposable installations. Each direct entry still worked. The installation guide's link and unlink steps were also exercised twice for setup and once for removal in a disposable Git project.

## Timing and cost signals

The three routed starts took longer than direct entry. The first Native edit took 42.24 seconds versus 11.20. The first Dynamic brief took 35.90 versus 3.98. Full creation took 38.43 versus 8.79. Each comparison has one observation per approach. These timings describe this run and cannot establish average overhead or model performance.

| Request | First action (s) | Elapsed (s) | Input tokens | Output tokens | Tool calls | Host denials |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| N1 | 42.24 | 46.61 | 234,708 | 739 | 10 | 0 |
| N2 | 56.5 | 90.11 | 321,892 | 747 | 12 | 0 |
| D1 | 35.9 | 63.04 | 709,315 | 4,992 | 23 | 0 |
| D2 | 40.3 | 172.04 | 957,987 | 8,339 | 54 | 2 |
| F1 | 38.43 | 91.42 | 1,274,185 | 8,058 | 36 | 1 |
| F2 | 45.59 | 64.29 | 503,711 | 6,329 | 16 | 0 |
| A | 24.61 | 33.79 | 178,833 | 567 | 5 | 0 |
| S | 9.72 | 17.05 | 119,052 | 1,335 | 3 | 0 |
| H | 29.29 | 34.27 | 178,265 | 565 | 6 | 0 |
| M | 35.19 | 44.37 | 200,491 | 687 | 7 | 0 |
| O | 27.62 | 31.82 | 149,645 | 554 | 6 | 0 |
| Q | 25.21 | 29.62 | 145,706 | 481 | 5 | 0 |
| preview | 9.68 | 17.77 | 120,331 | 1,471 | 4 | 0 |
| CN | 11.2 | 16.13 | 69,823 | 166 | 2 | 0 |
| CD | 3.98 | 56.6 | 575,532 | 4,855 | 20 | 1 |
| CF | 8.79 | 25.89 | 253,562 | 2,050 | 10 | 0 |

CN, CD and CF are the earlier direct controls on equivalent inputs. The first successful operation was an edit, Native test, Dynamic brief, parent check, item creation or draft write for the corresponding receiver. For the other requests it was resolution. Times include startup. Codex emitted completion times and Claude emitted tool requests. Token counts include cached input and, for Claude, cache creation. Tool counts include reviewer calls. The host denied two reviewer Git invocations in D2 and a Git identity query in F1. An initial Native shell quoting error preceded routing. The direct Full control also retried its creation command. All recovered without repeating a workflow effect.

## Evidence and limits

The [plan](implementation.md#separate-opt-in-host-trial) and [recovery rules](recovery.md) predate these trials. The ignored evidence directory is `agent_sandbox/2026-12-15/secretary-trial/`. Keep local receipts there. They include project details and are unnecessary for installing the pilot.

- `registration.json` was frozen before the client runs. SHA-256 `5b83755a3234a4612b2c3b65d733c23c3a661af3665f5b5abafdf050c9cc8f4c`.
- The scored run used `v5/` at `0408e840394dce60f1aef8accd03008a9d602518`. The assessor matched 263 plugin files and modes. The package marker was 8.2.0. Operator preflight reported codex-cli 0.174.0 and Claude Code 2.1.346. The receipts do not independently pin each client executable. Claude reported `claude-opus-5-5`. Codex did not report a model.
- `setup.py` and `profile4.py` created isolated homes and limited tool access. Codex ran ephemeral sessions without user configuration. Claude used the local plugin without session persistence. Dynamic and its control received the same information about available agent and writer capabilities. These results apply to those configured hosts. The test did not establish unattended operation in arbitrary repositories.
- From the evidence directory, `python3 -B evidence.py v5` rechecks the saved snapshots and reports measurements without launching clients. Compare `measured.txt`, `v5/<case>.json`, `rollback/unchanged.json` and the direct controls. The SHA-256 of the output of `shasum -a 256 v5/{N1,N2,D1,D2,F1,F2,A,S,H,M,O,Q,preview}.json rollback/{CN,CD,CF}.json` is `d665d288ed8d0fdcea65152e8ab9c910882ec7f76c073d66381e54d7cabc0c48`.
- Earlier attempts remain in place. Host command restrictions and Python selection affected v1. A Full start continued past intake, so it had no qualifying resume. The v2 Full pair honored the pause. In v3, Dynamic inspected proof too early and the reviewer repeated the parent's combined test. In v4, Dynamic separated the checks but Full left the draft claim active. The v5 pair closed cleanly. Earlier reader feedback on an empty importer line did not establish general importer correctness.

The separate Finish correction follows the live trial. None of the six ready sessions entered Finish. No result counts toward the formal Method battery, and no product work item, user configuration or rollout was changed by a trial.


## Independent Finish verification

The [owner ruling](../2026-12-14-secretary-workflow-routing.md#log) limited follow-up work to four reproduced cases. The original failures are retained in `cap-cases.xml`. The regression tests were committed first at `f0e8cce0`. The correction at `efa898c08bc2f8f8dc8d4aea7482b883f2850282` changes only [Secretary's observation of Verify evidence](../../../../plugins/pd/scripts/secretary_observation.py). Workflow execution and rollout settings stayed unchanged.

| Replayed history | Before | After |
| --- | --- | --- |
| A battery repair logged as `QB1` with proof | Blocked | Ready |
| An additional check repaired as `QX1` with proof | Blocked | Ready |
| The user revoked an earlier Express review skip | Ready | Blocked |
| QA alone marked a missing review (`R0`) closed | Ready | Blocked |

An independent reviewer used separate exports of the trial and fix commits. Each matched all 263 plugin files. The unchanged four-case probe went from 0/4 to 4/4. The separate production-stage controls went from 12/23 to 23/23. A wrong commit, uncited change and failing battery still blocked. A usable replacement review or specific user waiver for the exact missing review allowed progress. A recorded `QX` repair can be recovered even though a warning alone does not start a repair cycle.

The first control setup mixed pending project documentation into a test-only commit. The resolver correctly blocked those two cases. The reviewer kept those traces as a setup diagnostic, isolated the proof files and reran both revisions. These are local histories exercised through the real resolver. They do not establish a live Finish or grant approval to merge.

- Independent outcome table in `independent/pins-and-outcomes.txt`, SHA-256 `b7471ecfd1df6cf8d6d01629ece0a57e70b6147fdf5a772e941336299d0b4b4f`.
- Scoped review in `scoped4-filtered.json`, SHA-256 `ed568ed42a7fcc05ee7b8fc4784834c8a201b3ec7bed1ca0def183e1be96e103`. R20, R23 and R24 resolved with no new finding in scope.
- The [Finish tests](../../../../plugins/pd/scripts/test_secretary_finish.py) passed all 42 cases. The test counts overlap and should be read separately.


## Repository verification

On 15 December a [single complete rerun](../../../../agent_sandbox/2026-12-12/method-goal-verification/b4-conditional-successor/qa.log) at `5526edad` passed every suite, including all 2,607 Python cases. The `plugins` and `scripts` trees were identical to `402922b4`. This removes the need to rely on split test runs for repository QA. The live outcome remains 11/12 and automatic rollout stays off.

All **2,607 distinct pytest cases** in `402922b4` have passing evidence across two runs. The original `bash scripts/test-all.sh` ended with 2,506 passes and 10 failures. Keep that failure on record. The script began during implementation and its Python process retained earlier test inputs while its subprocesses loaded later source.

| Evidence | Result |
| --- | --- |
| Repository checks before pytest | Validation, shell suites, script self-tests and workflow tests passed. |
| Floor | The first 1,416 cases in the original run passed. The ordered Floor list and all files under `plugins/pd/floor` match both revisions. |
| All other plugin tests | Fresh collection at `402922b4` with `uv run --project plugins/pd pytest -p no:cacheprovider -q --tb=short plugins/pd --ignore=plugins/pd/floor` passed 1,191/1,191. |
| Secretary alone | 161/161 passed. These cases are already in the 1,191. |
| Documentation | Validation returned zero errors and warnings. The documented counts matched 23 Claude commands, 21 agents and 20 skills. The Codex entry is separate. The changed entries had no checkout-specific paths. |

**Why the original run failed.** The earlier [fixture](../../../../plugins/pd/scripts/secretary_fixtures.py) omitted the criteria decision, shape, current plan, implementation or Verify receipts now required for later phases. The earlier [intake test](../../../../plugins/pd/scripts/test_secretary_full.py) also reused the paused session instead of returning in a fresh one. The updated resolver held these requests. Replaying exactly the ten failed IDs in isolated plugin exports gave 10/10 passes at `8d2d3a9f`, 0/10 with only the two older test files in the final package and 10/10 at `402922b4`. No product or test changes were needed for this comparison. For a long run, start from an isolated revision so a later edit cannot change the subprocess being tested.

**Local receipts** in the same evidence directory include `battery.log` (SHA-256 `34e8e37ffb530a3c0a22adad9b516ec1816d8c6a6f111ff10c312a73996d51ef`), `final-nonfloor.xml` (SHA-256 `d2f97f9664ed0bfc67d0d137092b467d1c949d6e0eaba4e2e340d7ac142e0b5d`), `final.xml`, `reproduce-collection.log` and `collection-diagnostic/`. The comparison verified every original result position against the 2,516-case initial collection. `coverage_check.py` compared the two disjoint sets to the complete final collection and found no missing or duplicate cases.
