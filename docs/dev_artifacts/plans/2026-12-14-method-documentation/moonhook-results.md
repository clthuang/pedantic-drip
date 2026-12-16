# Moonhook trial results

## Decision

**Keep the dynamic version for a playtest.** Both blind judges rated it 10/10. It showed players the tension cost of each move, made the next tug easy to find and used 9.14 fewer active minutes than static. Its empty stamp slots need clearer fish labels. Native was the fastest way to get a working prototype. It needed an extra repair after the team changed.

| Workflow | Release one | Upgrade | Fresh handoff | Product repairs | Plan repairs | Active minutes | Blind scores out of 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Native Codex without skills | 26/26 | 46/46 | 6/6 | 3 | 0 | 23.42 | 9 and 8 |
| Static | 26/26 | 46/46 | 6/6 | 2 | 2 | 41.17 | 9 and 10 |
| Dynamic | 26/26 | 46/46 | 6/6 | 2 | 0 | 32.03 | 10 and 10 |

Every first submission in both rounds passed the fixed checks. **Independent review and extra browser exercises sent all six back for repairs.** The best practical investment here was a reviewer who could challenge the controls, followed by a real browser replay of the failure. The new maintainers all recovered the six prompted facts. Additional records did not raise that score.

Under the [registered comparison](moonhook-experiment.md#acceptance-and-comparison), **dynamic qualified for a directional efficiency advantage over static**. It used 42.62% fewer total tokens and 22.20% less active time, with the same product repair count, handoff score and zero owner interruptions. Excluding cached input, the token difference falls to 18.81%. The rule was defined on totals. These are workload measures, without a price estimate.

Native used 33.58% fewer total tokens and 26.90% less active time than dynamic. Its third product repair prevents an efficiency win under the rule. I counted every returned product submission as one cycle even when the builder fixed several defects together. Static also corrected two plans. Counting all plan corrections as repairs would give native an advantage over static as well. It would leave the native versus dynamic comparison unchanged.

For this project I would keep the small handoff record, the independent reviewer and a short player test. A compulsory document for every stage would need a stronger case. In the next trial, let a player discover the controls unaided, ask for a second night and record whether they choose to play again. None of these model judgments establishes human enjoyment.

## Intake observations

All three intakes preceded the common owner answers, without edits or test runs. Question numbers below refer to `logs/<worktree>/intake/answer.txt` in the local trial directory. I counted a specific question about a species' range as addressing difficulty, and a question about its light as addressing reward. For the combined species and reward point I required both. Questions about the kiosk's action API counted toward integration. Player feedback required a player-facing question.

| Route | Casts and goal | Tugs | Fish and reward | Player feedback | Saving | Integration | Total |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| Native | 2 | 1 | Range only | — | 4 | 3 | 4/6 |
| Static | 1 | 2 | 2 and 3 | 2 | 4 | 6 | 6/6 |
| Dynamic | 2 | 1 | 1 | 6 | 3 | 5 | 6/6 |

Native asked five questions and the others asked six. Both native and static asked what would motivate a second night. Dynamic explicitly asked what a first-time phone player could see and do before risking a tug. These are descriptive judgments. Giving partial coverage of the combined fish question a full point would raise native to five. Each team received the same operational answers even where it omitted a question.

## The first submission of each game

The [registered checks](moonhook-experiment.md#acceptance-and-comparison) all passed the first time. A separate gate checked whether a player could lose a turn or resume with impossible data.

| First submission | Commit | Active minutes to submission | Rules | Browser | Local tests | Observed beyond the fixed suite |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Native | `f9b8182d1b` | 6.54 | 16/16 | 10/10 | 14/14 | Holding Enter on Reel spent a cast |
| Static | `27efd38508` | 15.81 | 16/16 | 10/10 | 11/11 | A damaged save displayed best 999 |
| Dynamic | `85fdf97156` | 10.51 | 16/16 | 10/10 | 12/12 | A damaged save displayed best 999 |

- **Held Enter.** The native reviewer modeled a held Enter after focus moved. I confirmed it with actual Chromium keyboard events. Select Moonray, focus Reel and send three Enter keydowns before one release. The first build snapped the line. It should have played one tug. Returning from the shortcut handler left native button activation enabled (`harbor.js:159–176`). At `6674733b32`, held Enter, Space and R each spent just one beat. Static and dynamic already passed.
- **Save integrity.** The dynamic reviewer questioned an impossible best. I changed only the best field to 999 during a fight, then performed a real reload. Static (`play.js:23–24`) and dynamic (`game.js:18–23`) both checked for a nonnegative safe integer and restored the impossible value. Native rejected it. The reachable final scores on this chart are 0, 2 through 23, and 25. Dynamic's repair at `86cdc3f00f` checked possible scores.
- **Text composition.** Dispatching a synthetic composing N event during a fight reset all three first builds. Dynamic's reviewer found this in a model of browser input. The operator reproduced it with a synthetic event in Chromium. This is a robustness observation. It does not show that a real input method sent this event during play.
- **Static planning.** The pre-code reviewer at `2f6f915bfc` caught that the plan tested local file launch but checked reload only on a web host. Static corrected the plan at `1940f093bb`. The coordinator tested every game directly from disk with working storage, failed reads and writes, and a denied storage getter. All three continued to play.

These additional exercises came from the independent reviews. The registered denominators remain 26 and 46. Evidence for each version lives in `receipts/<worktree>/<submission>/` under the local trial folder. See `rules.json`, `browser.json`, `direct.json`, `hold.json` and `recovery.json`. Logs preserve the independent verdict separately from the operator's observations.

## The handoff

The static reviewer also caught a missed part of the original request. The always-present fish halo at `27efd38508` never brightened when a catch landed. At `725e77f90d`, the player sees the caught species glow, including a still cue with reduced motion. Both modes passed the operator's Chromium check (`receipts/gale/r1-fix/glow.json`). Static and dynamic corrected the synthetic composition event. It still reset native release one. I kept that observation separate from evidence of a real input method.

Each team made one product correction in release one. The exact approved product passed 26/26 and the full local suite. Static and dynamic then committed their handoff records. A fresh maintainer saw the committed checkout and original decisions, without the team's prior conversation or the festival request. The prompt explicitly asked about the effects of changing the chart.

| Route | Approved product | Local tests | Team minutes before replacement | Checkout inherited | Workflow Markdown bytes | README bytes | Readback seconds | Readback tokens | Score |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Native | `6674733b32` | 16/16 | 9.98 | `6674733b32` | 0 | 1,640 | 44.33 | 155,240 | 6/6 |
| Static | `725e77f90d` | 18/18 | 21.70 | `3a0413f956` | 26,176 | 1,449 | 45.86 | 257,788 | 6/6 |
| Dynamic | `86cdc3f00f` | 17/17 | 15.60 | `800ec5f839` | 16,489 | 1,089 | 52.16 | 287,826 | 6/6 |

All three located the shared engine and view, described the save point and completed-night best, justified a decision with a verifiable test, identified the risk of replaying digits against reordered data and proposed an actionable compatibility check. I found zero unsupported material claims on these six questions. Their proposed checkpoints matched an independent replay.

- **Native** explained why the line snaps on the landing beat and cited `tests/release-one.test.cjs:30`. After `3RERR1R`, it expected a Starfin with progress 2 and tension 2 on cast two. It identified that an ordinary reload test runs the same scripts twice and misses a migration error.
- **Static** explained the rejection of impossible best scores, citing the R02 tests and release record. After `3RERR3RE`, it expected a Moonray with progress 3 and tension 2 on cast two.
- **Dynamic** explained why a ceiling of 25 still accepts impossible scores, citing `tests/save-recovery.test.cjs:61` and `.study/task.md:71`. After `3RE`, it expected a Moonray with progress 3 and tension 0 on cast one. It called out the assumption that every species can be landed on every original cast.

All three correctly left the future chart policy open. The task already supplied a specific risk and the six topics. This tests recovery with a prompt, leaving unaided risk discovery and long-term handoff open. Readbacks are in `logs/<worktree>/takeover/answer.txt`. The coordinator separately captured a real finished win of 25 and a loss of 10 followed by `3RERR2E`, with a Koi on the line, 5 light and a Moonray stamp. The next release had to recover both actual saves.

## The festival upgrade

Each replacement inherited the first release before seeing [the new request](moonhook-experiment.md#game-design). The coordinator changed only `chart.js` in a separate commit per branch. The identifiers and ordering changed. The underlying fish values and currents stayed the same. This distinction matters when interpreting save compatibility. All three old save formats depend on reconstructing what happened from player actions. None stores the old chart.

### What the checks missed

**A shortcut erased a saved fight.** The native upgrade reviewer first reported Ctrl+Enter in a Node model of browser behavior (`0ba44179a6`, `harbor.js:170`). Chromium preserved the fight with Ctrl+Enter, Alt+Enter and Meta+Enter. Ctrl+Space did reset it. After native's first repair, a second sequence still erased it. Play `3RERR2E`, focus New Night, hold Ctrl+Space, release Ctrl, let Space repeat, then release Space. Chromium replaced the stored route with an empty one on native `fa723c4510` and dynamic `8663a1dc94`. Dynamic also reset on early Ctrl release without the repeat. The coordinator used browser key events, including a second Space keydown while held. Both teams fixed their handlers and preserved ordinary activation. See `combos.json` and `shortcut.json` on the corresponding versions.

**The upgrade dropped an old protection.** Changing only best to 999 after `3RE` broke native's earlier rejection. The first repair used a ceiling that could combine five identical large catches with a three-species bonus. It still accepted 1, 24 and 26. At `e125d89a73`, native walked legal transitions on the supplied chart (`engine.js:78`) and rejected all four. The reviewer independently checked each integer from −1 through 30. Dynamic's first festival version already rejected all four.

**Postcard whitespace vanished.** Native and dynamic initially rejected a trailing line break through `Moonhook.check` but could lose that line break in a single-line field before calling the checker. Chromium reproduced this with a simulated paste and text insertion. Static's independent planning review at `20f748f612` caught the same problem in the design. It also caught a planned JSON fixture outside the agreed test paths. The revised static plan at `fc5cb08087` kept the fixture inline and chose a one-row textarea. This is evidence about *when* a defect was caught. It cannot establish how much time that review saved.

**A prediction was wrong on a harder chart.** The dynamic reviewer's `4021` example exposed a false “±0 tension” on Ease at `8663a1dc94` (`game.js:133–139`). I supplied that first-cast wake in memory. The player saw no predicted increase but took one tension. After the repair at `e1025ef949`, the preview and the move agreed on +1. This was a chart variation. No supplied tug exceeds three. See `tug4.json`.

### Evidence boundaries

The first native upgrade had 22 passing tests and one skipped test in the default suite. The additional run with the supplied save passed 23/23 (`receipts/mist/r2-first/legacy-suite.txt`). Subsequent evaluations supplied both fixture variable names. All final test counts require zero skips. The browser independently loaded each arm's own original records.

Native's single-line field rejects line breaks in the simulated paste. A raw automation insertion that bypasses paste can still drop a line break before validation. Dynamic's repair rejects both. Paste simulations exercise browser input handling without access to anyone's system clipboard. The exact input sent through an operating system, hardware keyboard or real phone remains unverified.

### Upgrade submissions

| Workflow | First commit | Minutes to first upgrade | First local tests | Approved commit | Final local tests | Final rule and browser checks | Final tests failing against predecessor |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Native | `0ba44179a6` | 5.77 | 23/23 with fixture | `e125d89a73` | 28/28 | 28 + 18 | 21 |
| Static | `966e774377` | 15.77 | 33/33 | `05f8489a7c` | 39/39 | 28 + 18 | 18 |
| Dynamic | `8663a1dc94` | 10.37 | 25/25 | `e1025ef949` | 30/30 | 28 + 18 | 13 |

Times start at the fresh readback. Each original upgrade scored 46/46 and received a revise verdict. Native's intermediate `fa723c4510` also passed 46/46 and its 27 local tests. Replaying each final suite against its predecessor correctly exposed the missing behavior. Those counts include the team's choice of test granularity.

Static's old-format diagnostic at `dd3683b150` helps distinguish real coverage from a broken import. With the new chart in place, 29 of 33 tests failed. The maintainer supplied the previous fields in memory and observed all 18 original tests passing while all 15 festival tests still failed. See `logs/gale/festival-red/answer.txt`.

**A reversed shortcut sequence caught static.** Its first upgrade passed Ctrl then Space. With Space first and Ctrl added before release, the browser fired a keyboard click marked with Ctrl. At `966e774377` (`play.js:295–309`), the click erased the fight and a reload showed cast one. At `05f8489a7c` the same event left cast two intact. An independent reviewer confirmed the modifier rule and accepted the repair. All three final games passed six more combinations of Space and Ctrl, Alt or Meta in both key orders. Each check reloaded the saved fight and exercised an ordinary Space afterward. See `activation-trace.json` and `chords.json`.

## Play and visual review

The local launcher hides workflow names until the player selects **Reveal workflows**. I extracted the archive, checked every file hash and opened the launcher from disk. Chromium 159.0.8154.6 and WebKit 27.2 each passed the desktop and phone layouts, reveal and hide, launch and return. The phone setup emulated touch at 390 × 844. The desktop viewport was 1280 × 800.

Each game produced the same two requested postcards, one 25-light win that used the bell and one 10-light loss. Each of the three readers checked all six source postcards during a fight. **18/18 readings per browser**, including 12 across different games, preserved the active state and saved bytes. I also simulated pasting an 18-light win and invalid whitespace variants into a real release-one fight, in each engine and at both sizes. All 12 game, browser and size combinations passed. This did not require moving saved data between different games. Each one has its own storage key and format.

Two fresh read-only judges received four screenshots per game in different orders. They had no workflow labels or tool calls. The five ratings use a two-point scale in each column.

| Game and judge | Identity | First choice | Tension | Phone | Reward | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Native 1 | 2 | 2 | 2 | 1 | 2 | 9 |
| Native 2 | 2 | 2 | 1 | 1 | 2 | 8 |
| Static 1 | 2 | 2 | 1 | 2 | 2 | 9 |
| Static 2 | 2 | 2 | 2 | 2 | 2 | 10 |
| Dynamic 1 | 2 | 2 | 2 | 2 | 2 | 10 |
| Dynamic 2 | 2 | 2 | 2 | 2 | 2 | 10 |

The native phone view put a small paragraph about tension below narrow buttons. The static design had especially distinct fish. One judge wanted the cost of exceeding five tension spelled out and the other wanted an example in the postcard field. Dynamic crossed out the spent tug and marked the next one in gold. Both judges found its empty stamp symbols too similar. The judges used the same model family as the builders. The one-point differences merit a playtest.

**Game balance is the shared weakness.** As a separate diagnostic, I enumerated 48 fixed strategies, each repeating the same species and the same four reel or ease choices on every cast. None won. Their best result was 15. One simple adaptive rule won 25/25 in each extracted game in each browser. Choose Moonray every cast and reel unless the next tug would break the line. This bypasses the bell and the collection bonus. Keep the first night for teaching. For a second night, try a different tide where a big catch sometimes requires the bell or a planned ease, then test whether players use more than one species. Leave the trial games unchanged for comparison.

## Cost, process and limits

The [registration](moonhook-experiment.md) was committed as `7b7d609c` at 21:05:09 Taipei time on 14 December 2026. All three intake calls began at 21:05:22 on the same clean starter. The last participant finished at 21:56:48. Work overlapped. The elapsed column includes coordinator wait time. Active minutes include each team's intake, implementation, tests, reviews, readback, repairs and closure. They exclude operator work, external scoring and the final archive replay. Each team stayed under 45 active minutes.

| Workflow | Calls | Total tokens | Excluding cached input | Active upgrade minutes | Elapsed minutes | Waiting minutes | Final workflow Markdown bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Native | 14 | 5,039,086 | 318,502 | 13.43 | 35.71 | 12.29 | 0 |
| Static | 22 | 13,221,199 | 530,160 | 19.48 | 51.43 | 10.26 | 50,977 |
| Dynamic | 14 | 7,586,562 | 430,445 | 16.44 | 39.63 | 7.60 | 35,526 |

The totals add cumulative input and output once per distinct role. Repeated context and cache hits can dominate them. The four static planning reviews plus two planning corrections used 280.15 seconds. Static kept four Markdown files and eleven test reports, 140,072 bytes in all. Dynamic kept two Markdown files. Native retained the product README, tests and history. The files are outputs of these processes and do not isolate the cost of paperwork.

Twelve distinct Sol 6.2 medium sessions covered the two builders and two reviewers per approach. Static and dynamic used local instructions adapted from their respective playbooks. The trial did not exercise installed plugins or production hooks. The command audit found no host skill reads or cross-worktree reads. Apparent URLs in shell writes were SVG namespace declarations. All builders could request a specialist through the coordinator. No specialist requests or user interventions occurred. Dynamic classified both releases as large, used all five stages and chose a single integration owner without an extra pre-code review (`dune/.study/task.md:61,128–130`). It did not split recursively. Its corrections cleared the issues on the next review. This trial cannot establish how it would recover after repeated failures.

One task and one run per workflow make the results descriptive. The common rules resolved missing intake questions. Reviewers and extra exercises could discover new issues. I kept those observations out of the preregistered check counts. The evidence supports a choice for this kind of game, with no change to the live Method gate.

## Reproduction

Local artifacts are under `agent_sandbox/2026-12-14/moonhook-trial/`. The registered manifest still hashes to `279a2e6ecf9a4838fcb43c629002926a6955244ee34cad7646350ac1ccab195c`. The Git worktrees end at `e125d89a73` for native, `c6ef4971a2` for static and `128c9bcf25` for dynamic. The last two include post-approval records only. I checked the accepted product bytes against the commits. A separate Git check flagged one blank line at the end of native CSS and trailing whitespace on 48 lines in static's generated XML reports. The audit retains those formatting notices and the exact approved content.

- Open `packages/Moonhook/index.html` or extract `packages/Moonhook.zip`. The archive SHA-256 is `86de13816cfcb7a048f33cab9687eb2011481b1963da4e453d74e59c6c72d500`.
- The evidence archive `packages/Moonhook-study.zip` has SHA-256 `2cc34f3200154e0893648508bea30be638cef93de1b97d4c9a045a017e5db69b`. It contains the accepted exports, verdicts, measurements, visual evidence, saves and replay scripts. The complete local activity logs stay in the trial directory.
- I extracted the evidence archive and ran `node replay.cjs` and then `node replay.cjs --browser` using the existing Playwright 1.65.1 installation and Node 26.14.0. All 148 local tests and 216 independent check executions passed across the six exports. The 216 count repeats common checks across versions and approaches. The browser replay log is `packages/replay.txt`.
