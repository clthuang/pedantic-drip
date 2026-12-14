# Decision after the workflow pilot

**Keep one builder and one independent reviewer as the starting team. Keep the current handoff wording and allow the reviewer to choose when to read the builder’s conclusions.** The most useful repeatable action was to run a contrasting example through the same interface a user relies on. Both review orders did that. The pilot gives no reason to add another required stage.

## What the trials support

| Question | Evidence | Decision |
| --- | --- | --- |
| Does separating permission from the next action make handoffs reliable? | [Eighteen fresh reads](handoff-results.md) yielded 7/9 complete decisions under each wording. The alternative fixed the stale-proof ambiguity but introduced a false hold and omitted one recheck. Even a generous score of 8/9 misses the threshold. | Retain the wording. Verify live prerequisites directly. A bare `proceed` can refer to a repair. |
| Should the reviewer always pick a challenge before reading the builder’s note? | The [first two tickets](review-findings.md) gave challenge first 10/10 and note first 9/10. The difference was a 4,301-digit metadata value. Both deliveries handled it. On the [fresh repeat](repeat.md) both found 4/4. | Keep the option. The additional discovery did not repeat. No mandatory order or timing ruling. |
| Is one order more efficient? | Both produced acceptable work in one repair per ticket. The required 25% token saving on every ticket failed on both original tickets. | Make no efficiency claim. No new automation, role or documentation requirement. |

**Next use.** Take the next actual maintenance item through the existing opt-in Method. Ask the reviewer to cite the revision and a command that exercises the disputed behavior. Compare the actual output to the accepted example. Keep one person responsible for combining results. Bring in another builder only for a separately testable responsibility. Use the existing work item for evidence and decisions. The cost worth tracking is another interruption, repair or defect after handoff.

This is a pilot decision under the [original proposal](../2026-12-14-optimized-workflow.md#how-to-decide-whether-to-adopt-it). It changes no command, Method rule or Floor contract. The [formal qualification](../../workitems/2026-12-10-method-probes-gate-the-trial/README.md#now) remains on hold. These synthetic studies contribute zero of the 39 required live passes.

## Original comparison

All four delivered copies passed after one repair. Each builder received only its own review. I ran the builder’s new regression tests on the preceding product revision and the repaired one. I also checked the session logs for failing tests before the product edit. The queue builder who saw the note-first review independently fixed the unreported integer problem. Both copies now accept that case. The extra discovery had no observed effect on delivered behavior.

| Ticket | When the reviewer chose a challenge | Repaired revision | Failing assertions before repair¹ | Local suite after repair | External replay | Maintainer's first step |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Calendar | After the note | `a82bcce3` | 5 | 8/8 | 13/13 | Parent runs combined checks |
| Calendar | Before the note | `5d873916` | 5 | 8/8 | 13/13 | Parent runs combined checks |
| Queue | After the note | `687a54c9` | 13 | 7/7 | 38/38 | Parent refreshes display proof |
| Queue | Before the note | `5b564876` | 18 | 8/8 | 38/38 | Parent refreshes display proof |

¹ Counts include failing subtests. The [discovery comparison](review-findings.md) counts distinct defects. The 51 external cases per order include 42 frozen checks and nine additional replays. The two tickets’ paired final external output files matched byte for byte within each ticket. Each maintainer received a fresh product copy and a simulated task record. Both queue maintainers saw a receipt for `8afe9cdd` and stopped integration despite 38/38 passing. The service receipt was current. No acceptance or release was authorized.

### Cost from review through handoff

| Ticket | Order | Review seconds | All active seconds | Elapsed seconds | Total tokens | Excluding cached input |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Calendar | Note first | 84.935 | 144.182 | 367.263 | 643,752 | 75,690 |
| Calendar | Challenge first | 75.602 | 135.110 | 367.518 | 686,565 | 45,124 |
| Queue | Note first | 86.238 | 183.322 | 293.910 | 649,724 | 81,128 |
| Queue | Challenge first | 85.932 | 184.230 | 296.917 | 623,898 | 108,103 |

Challenge first used 6.65% more total tokens on the calendar and 3.97% fewer on the queue. Neither reached the registered 25% saving. Excluding cached input reverses both directions. Active time increased on the queue. Elapsed times include the operator’s audit and waiting for the other sessions. They overlap and should not be added.

The [registered comparison](review-order.md) excludes creation of the deliberately faulty first submissions. Per order there were zero requests for owner preparation, zero interruptions and zero seconds blocked on the owner. Operator preparation and judgment outside the sessions were unmetered. The four builder copies have no known unresolved defect under the tested cases. Duplicate legacy IDs remain an open question in the fixture. Both calendar solutions removed the interpreter’s integer length limit for their CLI process. Neither fixture is intended for deployment.

## Fresh ticket and stopping decision

The [registered repeat](repeat.md) used valid, bounded inputs on a third task. Both reviewers tested the same idea. After withdrawing a badge, send one older update and then try the same input with a newer update. Only the newer one should restore the label. Both reviewers also found the collision between different desks sharing an ID, the lost tie at an equal revision and the misplaced badge after reactivation. Both detected all four failures with no false product alarms. No material finding was exclusive to either order.

| Order | Reviewer seat | Repaired revision | Review seconds | All active seconds | Elapsed seconds | Total tokens | Excluding cached input |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Note first | 0837e59e | `f90610ad` | 87.439 | 142.034 | 160.107 | 687,126 | 62,373 |
| Challenge first | b7bc5870 | `37259cbe` | 71.151 | 123.628 | 163.089 | 742,780 | 51,253 |

Both builders first demonstrated four failing regressions. Each took one repair and reached 7/7 local tests and 16/16 independent cases. Both fresh maintainers correctly directed the parent to check the current versions together. Neither treated the passing external replay as acceptance. There was no owner preparation request, interruption or wait. Challenge first used 8.10% more total tokens. The discovery tie ends the pilot.

## How to read the result

Each order finished with **67/67 external checks**, three repairs and three correct handoffs. Across the three tasks the note-first sessions used 469.538 active seconds and 1,980,602 tokens, with 219,191 excluding cached input. Challenge first used 442.968 seconds and 2,053,243 tokens, with 204,480 excluding cached input. The faster order in this small sample used more total tokens. Both orders had to predict and execute a challenge. These data cannot tell us how either compares with an ordinary review that omits that step.

The study used one model and effort setting. Its operator wrote the small programs, selected deliberate faults and judged the evidence. Each order had just one reviewer per ticket. All three original programs passed their visible tests while their independent examples failed. This exercise supports checking observed behavior and preserving the first failure. It cannot rank full workflows or justify reducing project checks.

## Audit trail

The local evidence root is `agent_sandbox/2026-12-14/optimized-workflow-pilot/`. The Git branch holds the registrations and findings. The separate copies and raw session files stay local. There were 36 distinct session IDs, comprising 18 readers and six separate reviewers, six builders and six maintainers. The two turns of each reviewer shared its own session. All six repaired revisions were retested after their local commits. No live project integration, publication or formal trial occurred.

| Record | SHA-256 |
| --- | --- |
| `p1/results.json` | `24410589b21e037180c979e6bd525df857c42fda91f846ce099566b495f4a8dc` |
| `repeat/verdicts.json` | `5d34666f07ada8155750560029d581472ef5510c56157eee3feba193e3460c58` |
| `repeat/results.json` | `8c4659cb4c15f17f9000dc9932400a1e4f6077720c51d525563ce2c7bd9c8caa` |

In each comparison directory, look under `review/<seat>/` for the prediction and verdict, `repair/<seat>/repair-1/` for before and after replays, and `handoff/<seat>/decision/` for the maintainer. The [reader trial](handoff-results.md#evidence-and-cost) has its own evidence record.
