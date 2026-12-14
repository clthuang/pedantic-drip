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
