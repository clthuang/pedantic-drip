# Moonhook trial results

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
