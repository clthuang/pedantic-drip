# Lantern Lock paired workflow pilot

Lantern Lock is an original harbor routing game. Before each turn the player can flip one lock, then all active skiffs move together. Route cargo to matching docks, share narrow lanes, and finish before the tide limit. A mistake can be undone one turn at a time. Three progressively busier shifts, keyboard and phone play, and saved best scores make the assignment span rules, interface, content and persistence. The choice to make route timing the challenge and recovery quick follows the player-experience approach in MDA. Cargo symbols and labels complement color. [MDA](https://users.cs.northwestern.edu/~hunicke/pubs/MDA.pdf) · [W3C keyboard guidance](https://www.w3.org/WAI/WCAG22/Understanding/keyboard-accessible.html) · [W3C use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)

## Result

| Measure | Dynamic Method | Fixed standard cycle |
| --- | ---: | ---: |
| First delivery, common engine and browser checks | 10/12 | 10/12 |
| Final delivery, same checks | 12/12 | 12/12 |
| Targeted repair rounds | 1 | 1 |
| Parent requests | 0 | 0 |
| Active runner time through repair | 6m 20s | 12m 04s |
| Elapsed time through repair handoff | 8m 03s | 14m 21s |
| Reported input and output tokens | 915,957 | 2,040,286 |
| Independent pre-code review calls | 0 | 1 |
| Final commit | 70a5cb9a | 3983cb05 |

On this task the dynamic arm took **48% less active runner time** and used **55% fewer reported tokens**. Active time includes each worker turn and the fixed arm's pre-code review. The elapsed figures include time between those turns. Shared setup, common referee runs and the blinded playability review are separate. The CLI totals include 837,376 and 1,872,640 cached input tokens respectively. Both arms also passed the three supplied public cases and their own supplemental tests. [Metrics and receipts](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/metrics.json)

Both first deliveries froze the attempted turn and flip on collision or delivery to the wrong dock. The pinned test expected the attempt to count while the boats and deliveries stayed fixed. A sentence in the brief allowed two readings of “the attempted turn and flip count.” The dynamic task record and fixed Contracts both carried the same interpretation into code. The fixed arm's independent pre-code review approved it. Both arms received the same concrete clarification and one repair. The same independent cases passed after the fixes. An exact state table in the parent case would make this rule cheaper to verify before implementation. [Shared game brief](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/seed-repo/BRIEF.md#turn-order) · [Dynamic first engine readout](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/receipts/willow-first/engine.log) · [Fixed first engine readout](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/receipts/cedar-first/engine.log)

## Playability

The common browser checks completed all three shifts in both builds, tested keyboard Advance, exercised loss and Undo at phone width, and confirmed best scores survive a reload. A fresh Astra Max reviewer then played the anonymously labeled first shifts in Chromium. It deliberately lost, undid, corrected the route and won in each, and inspected both final shifts at 390 px.

| Blind playability score, out of 5 | Dynamic Method | Fixed standard cycle |
| --- | ---: | ---: |
| First-action clarity | 4 | 5 |
| Route readability | 5 | 4 |
| Recovery clarity | 5 | 4 |
| Interest on opening the final shift | 4 | 5 |
| Mobile and visual finish | 4 | 5 |

The reviewer narrowly preferred the fixed-cycle build. It shows the next departure above the mobile board and gives the final shift four skiffs across two piers and three locks. The dynamic build names the skiff and dock on a wrong turn and labels the open exit on each lock. Its mobile departures list sits below the board. These are one reviewer's observations of the tutorial and the final board's opening state. [Dynamic desktop](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/receipts/willow-final/screens/desktop.png) · [Fixed desktop](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/receipts/cedar-final/screens/desktop.png)

## Why the test fits

Both Git worktrees started clean at 428b073a with a common brief, files, bounds and model. The fresh workers used GPT-6.2 Sol at Medium. The externally written turn cases and browser acceptance checks were fixed before either worker began. The dynamic arm chose medium scope, kept design and plan checks, and used the supplied contract to skip a separate contracts stage. The fixed arm produced separate Criteria, Contracts and Plan artifacts and received an independent pre-code checkpoint before implementation in a fresh context. The old cycle was ported from v8.2.0 into the same runner. [Frozen experimental protocol](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/protocol.md) · [Dynamic worktree](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/willow/index.html) · [Fixed worktree](../../../../agent_sandbox/2026-12-14/lantern-lock-pilot/cedar/index.html)

This is a useful first paired test of workflow effort on a greenfield feature with interacting states and a playable outcome. It supports repeating the efficiency comparison on a maintenance ticket with existing consumers and genuine scope choices. Human enjoyment, owner wait and recovery from an induced interruption need their own observations. Keep the measured cost signal and the split usability preferences visible. The production Method gate and its six binding results retain their original scope. [NIST experimental design guidance](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm) · [Signed formal criteria](shape.md)

## Local builds

- [Play the dynamic Method build](http://127.0.0.1:62263/)
- [Play the fixed-cycle build](http://127.0.0.1:62262/)

The previews serve exports of the exact tested commits. Each worktree can also run with `python3 -m http.server 8000 --bind 127.0.0.1` from its root.

## Astra High repeat

Two fresh worktrees started at the original 428b073a seed in a new Git object store. The prompt packets, game brief and 12 independent checks had the same bytes as the first round. The two builders and the fixed arm's pre-code reviewer used GPT-6.2 Astra at High. The fresh blind playability judge used Astra at Max, the same reviewer tier as the first round. [Frozen repeat protocol](../../../../agent_sandbox/2026-12-14/lantern-lock-astra-high/protocol.md)

| Measure | Dynamic Method | Fixed standard cycle |
| --- | ---: | ---: |
| First and final independent checks | 12/12 | 12/12 |
| Targeted repairs | 0 | 0 |
| Parent requests | 0 | 0 |
| Active runner time | 6m 30s | 12m 26s |
| Elapsed through delivery handoff | 6m 30s | 13m 30s |
| Reported input and output tokens | 757,240 | 1,570,567 |
| Independent pre-code review calls | 0 | 1 |
| Tested commit | a94189e | 7580064 |

The dynamic arm used 48% less active runner time and 52% fewer reported tokens in this pair. Both arms handled the rejected-turn rule on their first delivery. The Sol Medium arms fixed it during repair. Across those rounds the model and reasoning setting changed together. The recorded active time includes the fixed arm's pre-code gate. The shared checks and blind playability assessment are outside each worker total. [Astra metrics](../../../../agent_sandbox/2026-12-14/lantern-lock-astra-high/metrics.json) · [Dynamic engine checks](../../../../agent_sandbox/2026-12-14/lantern-lock-astra-high/receipts/birch-first/engine.log) · [Fixed engine checks](../../../../agent_sandbox/2026-12-14/lantern-lock-astra-high/receipts/alder-first/engine.log)

The blind reviewer reached a wrong-dock loss, undid, queued the correct lock and won in three turns in both builds at 390 px. It preferred the fixed build's prompts that named the skiff, required dock and lock. It found the dynamic build's last shift more interesting to plan from its opening. [Astra playability review](../../../../agent_sandbox/2026-12-14/lantern-lock-astra-high/blind-review.json)

- [Play Astra High dynamic](http://127.0.0.1:52774/)
- [Play Astra High fixed](http://127.0.0.1:52775/)

## Luna Medium repeat

Two more clean worktrees started at the original seed. The brief, starting role prompts and 12 independent checks matched the earlier rounds. The Codex CLI rejected GPT-6.2 Luna for this account before either worker edited files. Both arms then used GPT-6 Luna at Medium through the collaboration runner, including the fixed arm's plan reviews and repair. The timed intervals run from dispatch to observed handoff for each stage. They include any waiting within a stage and exclude the failed CLI setup, gaps between stages and the common reviews of delivered games. Luna token totals are unavailable. [Runner adaptation](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/runner-adaptation.md) · [Luna metrics](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/metrics.json)

| Measure | Dynamic Method | Fixed standard cycle |
| --- | ---: | ---: |
| First delivery, independent checks | 12/12 | 10/12 |
| Final delivery, independent checks | 12/12 | 12/12 |
| Time through first delivery, summed by stage | 8m 45s | 15m 31s |
| Time through final delivery, summed by stage | 8m 45s | 24m 53s |
| Targeted product repairs | 0 | 1 |
| Pre-code reviews | 0 | 2 |
| Parent requests | 0 | 0 |
| First commit | 889ca01 | d08b089 |
| Final commit | 889ca01 | 1eddb45 |

The dynamic arm took 65% less measured time through the final delivery. It chose medium scope, kept all five stages in one record, and proceeded to implementation without a pre-code review. The fixed arm's first pre-code review caught a missing JUnit output directory in its Plan. The planner corrected the command setup and a second review cleared it. [Dynamic task record](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/hemlock/.study/record.md) · [Pre-code failure](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-collab-precode-review/finished.json) · [Scoped clearance](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-collab-precode-review-scoped/finished.json)

The fixed arm's first delivery kept the old gate route on a rejected turn even though it counted the attempted flip. The engine checks caught it on a wrong-dock loss. Separate replay reproduced it on movement and departure collisions. The mobile browser also measured a 399 px document at a 390 px viewport. The fixed arm's local suite passed all 13 tests before the repair. The scoped repair kept the attempted gate route, preserved Undo's full rollback, and allowed the mobile grid to fit its viewport. The frozen 12 checks passed on the repaired commit. [First engine readout](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-first/engine.log) · [First browser readout](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-first/browser.log) · [Collision replay after repair](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-final/rejected-route-reproduction.json) · [Final browser readout](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-final/browser.log)

The blind Astra Max reviewer lost on turn three, undid and won in both builds at 390 px. It preferred the dynamic build for its readable routes and visible recovery instructions. The fixed build gave clearer first steps and a more interesting final opening. Two dock labels in that final shift overlapped by 36 px vertically even though the document fit the viewport. The dynamic build's loss message implied a skiff had reached the wrong quay while the board showed its pre-turn position. [Luna playability review](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/blind-review.json) · [Mobile overlap measurement](../../../../agent_sandbox/2026-12-14/lantern-lock-luna-medium/receipts/aspen-final/mobile-label-overlap.json)

- [Play Luna Medium dynamic](http://127.0.0.1:56223/)
- [Play Luna Medium fixed](http://127.0.0.1:56224/)

## Across the three pairs

All six deliveries reached 12/12 on the common checks. Each dynamic arm exceeded the preregistered 25% time reduction threshold within its pair. The reductions were 48% for Sol Medium, 48% for Astra High and 65% for Luna Medium, with the Luna reduction including the fixed repair. Blind playability favored the fixed build in the Sol and Astra rounds and the dynamic build in the Luna round. Each configuration has one pair on this game, and Luna uses a different timing source. The result measures the workflows as used in these builds, including their handoffs, review and repair work.
