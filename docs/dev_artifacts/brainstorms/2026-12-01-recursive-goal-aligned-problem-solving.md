---
id: 2026-12-01-recursive-goal-aligned-problem-solving
type: brainstorm
title: Recursive goal-aligned problem solving with decision logs
status: active
---
# Recursive goal-aligned problem solving with decision logs

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Problem Statement

pd runs every piece of work through a fixed sequence of stages, at a depth chosen once at triage, and sends questions to the owner when a technical event happens.

- **The owner finds this "too choreographed and rigid".** All four rigidities hurt: fixed phase order, fixed depth, gate overhead and escalation friction. — Evidence: User input (decision@2026-12-01 21:12+08:00)
- **Questions don't help the owner decide.** Questions "required further chats to get the useful details", and the owner is "not sure if I am making better quality decisions or not". — Evidence: User input (decision@2026-12-01 21:12+08:00)
- **The logs agree.** The four current-format work item logs hold 61 owner answers. 46 took the option marked "(Recommended)" and 6 were plain approvals. — Evidence: the `^A \(user, verbatim\)` lines in `docs/dev_artifacts/workitems/2026-11-03-*/log.md` and `2026-11-26-stage-yolo-decisions-secretary-entry/log.md`, excluding each log's line 4, which is a template example (note@2026-12-01 21:42+08:00)
- **Nobody knows whether a ruling helped.** No work item log has a `defect` entry, the only kind that records a problem found after merge. — Evidence: a `^## .* defect` grep over `docs/dev_artifacts/workitems` matches nothing

The research argues that this bundles two problems. That is a judgment for the owner to weigh, not a ruling:

- **Delegated authority:** what the owner decides, how questions reach them, and whether their rulings help. This is the pain the logs measure. — Evidence: the figures above
- **Work shape:** fixed phase order and fixed depth, which is what recursion addresses.
  - **The logs show no size failures.** None of the 16 backward moves in the four logs cites task size. — Evidence: the `(back)` entries in the four logs; their `Reason:` lines name review gates, calvin, a wrong test baseline, contract changes and post-finish review findings
  - **But the logs can't show them.** An executor has no way to report "too big", so that absence is partly blind. — Evidence: `plugins/pd/workflows/implement-tasks.js:38-39`

## Goals

1. **Agents decide in line with the owner's goals,** not the owner's technical judgment. — Evidence: User input
2. **Every decision and every branching is logged:** each split, re-split, escalation and combine. — Evidence: User input
3. **Depth comes from the problem,** not from a choice made once at triage. — Evidence: User input ("Depth fits the problem")
4. **Every branching is a tracked ticket.** When its children finish, the branching node verifies and runs QA on their combined work, and pushes back when changes are needed. — Evidence: User input (decision@2026-12-01 21:19+08:00)
5. **A default constitution** exists for projects that have none, and is kept current as the project evolves. — Evidence: User input
6. **Every question that reaches the owner carries** clear context, implications, a premortem summary and a recommendation. — Evidence: User input

## Success Criteria

The owner chose these at decision@2026-12-01 21:15+08:00. The measures attached to them are proposals for the Criteria stage to confirm.

- **SC1. Every decision is logged.** Each decision that meets the logging rule (open question Q2), and each split, re-split, escalation, combine and push-back, has a log entry with its rationale. `pd-lint` fails a branching that has no entry. — Assumption: needs verification (the logging rule isn't defined yet)
- **SC2. Depth fits the problem.**
  - **A change that fits one session completes as one node,** with no separate specify, design or plan stage.
  - **A node that fails as a leaf is split without asking the owner.**
  - **Measure:** review calls and tokens per one-file change, compared with today's express path. — Assumption: needs verification
- **SC3. Quality holds.** Backward moves and post-merge defects per work item are no worse than the baseline.
  - **Backward-move baseline:** 2, 6, 4 and 4 per item. — Evidence: the `(back)` entries in the four logs
  - **Defect baseline:** none exists, because no `defect` entries exist. — Evidence: a `^## .* defect` grep over `docs/dev_artifacts/workitems` matches nothing
  - **So outcome recording has to start before the redesign ships.**
- **SC4. Each question can be decided in one read.** Every question to the owner carries Context, Implications, Premortem and Recommendation, checked mechanically the way the `Hard stop:` prefix is checked today. — Evidence: User input; the existing check is `plugins/pd/hooks/pd-yolo-guard.sh:181`
- **SC5. A default constitution is in place.**
  - **Installed** when a project has none;
  - **read** by every node before it splits;
  - **amended** with a date and a reason on each change. — Evidence: User input

## User Stories

- **As the owner,** I state a goal and what done means. Agents work out the depth, the split and the technical choices, and I read their decision log afterwards.
- **As the owner,** when a question reaches me, the question alone is enough to decide: the context, what each option implies, how it could fail, and the agent's recommendation.
- **As the owner,** I can see the tree: which node split into what, which nodes are open, which pushed back on a child, and why.
- **As a branching node,** when my children finish, I combine their work, verify it against my definition of done, and send a child back with a reason when it falls short.
- **As a leaf node,** when my task turns out bigger than one session, I report "split me" with proposed children instead of spending three fix cycles failing.

## Use Cases

1. **Small fix.** The owner asks for a fix. The root node is clear and fits one session, so it does the work and verifies it. That produces one decision entry and no stage ceremony.
2. **Feature.**
   - **Split:** the root is clear but too big. It reads the constitution and splits into three children, each with an intent, a definition of done, its interfaces to its siblings, and an order.
   - **Combine:** the children run as leaves. The root combines their work, verifies it, and pushes one child back. The child fixes its part, and the root passes.
3. **Wrong size guess.** A leaf tries, fails, and reports `split` with proposed children. Its parent splits it again, logs the re-split, and the work continues.
4. **Unclear child.** A child can't make its definition of done measurable, so it escalates to its parent. The parent answers from its own context or the constitution. Only a conflict between goals, or a one-way door, becomes an owner question, in the full format.
5. **New project.** A project with no constitution gets the default one before its first split.

## Edge Cases & Error Handling

- **Runaway depth.** Use a depth cap and a budget cap, and require each child to be strictly smaller than its parent. — Evidence: `agent_sandbox/2026-12-01/recursive-problem-solving/assessment.md` ("Wrong size guess"); ADaPT caps depth at 3 or 4 (https://arxiv.org/abs/2311.05772)
- **A leaf overrates its own success.** The doer's "done" isn't trusted: someone other than the doer verifies it. — Evidence: ADaPT App. F, "slightly over-estimates its overall task success" (https://arxiv.org/html/2311.05772)
- **Endless push-back.** A parent may reject a child at most three times; after that, the question escalates one level up. — Evidence: pd's three-cycle cap, `plugins/pd/workflows/verify-change.js:96`
- **A parent's check misses defects at the seams.** pd's one whole-branch verify let blockers through to later reviewers four times on one work item. — Evidence: `docs/dev_artifacts/workitems/2026-11-26-stage-yolo-decisions-secretary-entry/log.md:540,592,673,744`; MAST: "the presence of a verifier is not a silver bullet" (https://arxiv.org/html/2503.13657v3)
- **Siblings make conflicting decisions without saying so.** Siblings need to read each other's decision entries, so the log also coordinates siblings, not only audits them. — Evidence: Cognition, "Actions carry implicit decisions" (https://cognition.com/blog/dont-build-multi-agents)
- **Intent drifts down the tree.** Each node carries its ancestors' definitions of done verbatim, by pointer. — Evidence: CLAUDE.md "Author-restated literals drift across artifacts" (features 119 and 126)
- **Tickets go stale.** Tickets get left open, and tracking decays. A ticket's state is computed from files and logs, never stored separately. — Evidence: field report, "issues that never got closed" (https://dev.to/frankiey/herding-coding-agents-with-beads-5a32); thin-pd plan: "Project tracking goes stale" (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:551`)
- **Parallel siblings edit the constitution at once.** Only the root writes the constitution; other nodes propose amendments. — Assumption: needs verification
- **An owner question in the middle of a run ends the run.** — Evidence: "No mid-run user input" (https://code.claude.com/docs/en/workflows)
- **The decision log grows too long to audit.** Today the conductor settles 32 to 52 calvin questions per plan without writing an entry for each one. — Evidence: `docs/dev_artifacts/workitems/2026-11-03-worktree-management-pd/log.md:192` and the two other 2026-11-03 logs

## Constraints

**Behavioral**
- **The owner owns goals, non-goals and risk appetite; agents own technical choices.** — Evidence: User input
- **The owner leans toward thoroughness.** Of the 9 answers in the owner's own words, 4 asked for more than the agent proposed: "Run a 4th calvin cycle", "One more re-review", "Fix all four", "Fix all three before merging". Agents deciding alone must apply that appetite. — Evidence: `docs/dev_artifacts/workitems/2026-11-03-codebase-explorer-uses-codegraph/log.md:74`, `2026-11-03-commit-guard-sees-wrapped-commits/log.md:97`, `2026-11-03-worktree-management-pd/log.md:372`, `2026-11-26-stage-yolo-decisions-secretary-entry/log.md:671`
- **The repo's standing rules apply:** no backward compatibility, plugin portability, project-aware paths, uv. — Evidence: CLAUDE.md "Key Principles"
- **Whether one-way doors always reach the owner is open** (Q4).

**Technical**
- **Not a constraint: staying on the existing stack.** — Evidence: User input (decision@2026-12-01 21:19+08:00)
- **No user input during a workflow run.** — Evidence: https://code.claude.com/docs/en/workflows
- **`workflow()` nests one level deep;** calling it inside a child workflow throws. — Evidence: the Workflow authoring reference, loaded 2026-12-01 ("Nesting is one level only: workflow() inside a child throws")
- **Resume replays calls by position.** When one node's prompt changes, every agent call after it runs again. — Evidence: https://code.claude.com/docs/en/workflows
- **Workflow scripts have no filesystem or shell access.** — Evidence: https://code.claude.com/docs/en/workflows
- **pd caps subagent spawn depth at 1.** — Evidence: `plugins/pd/scripts/pd-init:47` (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`)
- **Workflows and agents never write state; the conductor does.** — Evidence: `plugins/pd/skills/workflow-transitions/SKILL.md:8`
- **Three scripts parse the log entry shapes:** `pd-lint`, `pd-status` and `phase-gate.sh`. — Evidence: `plugins/pd/references/log-entries.md:3`

## Requirements

**Functional**
- **FR1. Node.** A node is a unit of work with:
  - an intent;
  - a definition of done;
  - a pointer to its parent;
  - pointers to its ancestors' definitions of done;
  - a status.

  Every node is a ticket. — Evidence: User input
- **FR2. Clarity check.** Every node checks that its intent and definition of done are clear and measurable. A node that fails escalates to its parent; only the escalation rule (FR8, Q4) lets a question through to the owner. — Evidence: User input
- **FR3. Split.** A split produces children that each pass FR2, with their interfaces and their order: a dependency graph, not a list. The splitting node reads the constitution first. — Evidence: User input; assessment "Children are born clear"
- **FR4. Leaf.** A leaf does the work and verifies it against its definition of done. It may instead report `split` with proposed children. — Evidence: `plugins/pd/workflows/implement-tasks.js:38-39` has no such status today
- **FR5. Combine.** When all of a node's children are done, the node:
  - integrates their work;
  - verifies it and runs QA against its own definition of done;
  - pushes a child back with a reason when it falls short, up to three times before escalating. — Evidence: User input (decision@2026-12-01 21:19+08:00)
- **FR6. Branching log.** Each split, re-split, escalation, combine and push-back is a log entry linked to its parent and its children. — Evidence: User input
- **FR7. Decision log for every decision.** A decision that meets the logging rule gets a decision record, whether the owner or an agent made it and whether YOLO is on or off.
  - **Fields kept from today's record:** Pros/cons, Trade-off, Implications, Premortem (`DECISION_RECORD`, `plugins/pd/scripts/pd_common.py:24`).
  - **Fields added:** Context, Recommendation, and a superseded status. — Evidence: MADR template (https://github.com/adr/madr/blob/develop/template/adr-template.md); Nygard, "mark it as superseded" (https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- **FR8. Owner question format.** Every question to the owner carries Context, Implications for each option, a Premortem summary and a Recommendation, enforced mechanically. — Evidence: User input
- **FR9. Default constitution.**
  - **pd ships one,** and installs it when a project has none.
  - **Amendments are versioned.**
  - **Every node reads it before splitting.**
  - **Only the root writes it;** other nodes propose amendments.

  — Evidence: User input; Spec Kit's constitution is written only by its own command and read by the others (https://github.com/github/spec-kit/blob/main/templates/commands/constitution.md)
- **FR10. Tree view.** `pd-status` shows the node tree, its open nodes and its push-backs. The view is computed from files and logs, never stored separately. — Evidence: `plugins/pd/scripts/pd-status:44` computes roadmap progress this way today
- **FR11. Outcome records.** A defect found after merge gets a `defect` entry, so SC3 can be measured. — Evidence: the `defect` kind exists (`plugins/pd/references/log-entries.md:146-152`), but no log has used it

**Non-functional**
- **NFR1. Cost scales with the problem:** a change that fits one session costs one node. — Evidence: assessment.md ("Cost on small work")
- **NFR2. State is text in git, with no database.** — Evidence: thin pd retired the registry; "Without the database, its state is gone" (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:548`)
- **NFR3. Tracking is computed, never kept by hand.** — Evidence: the retired tooling had "no caller" and its tracking went stale (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:509-512,551`)
- **NFR4. A node's gates scale with its risk.** — Evidence: assessment.md ("Hypothesis about what 'rigid' means")
- **NFR5. Termination is guaranteed:** a depth cap, a budget cap, and children strictly smaller than their parent. — Evidence: assessment.md ("Wrong size guess")

## Non-Goals

- **A database-backed tracker,** such as Beads on Dolt or the retired `entities.db`. — Evidence: https://github.com/steveyegge/beads ("powered by Dolt"); `CHANGELOG.md:233`
- **Logging every small decision,** such as each calvin adjudication. This waits on the logging rule (Q2). — Evidence: `docs/dev_artifacts/workitems/2026-11-03-worktree-management-pd/log.md:192`
- **Backward compatibility with the current phase sequence.** — Evidence: CLAUDE.md "Key Principles"
- **Fewer questions as a goal in itself.** The owner didn't choose it. — Evidence: User input (decision@2026-12-01 21:15+08:00)

## Research Summary

One `research-fanout` run produced 27 findings (run@2026-12-01 21:42+08:00).

**What pd has today**
- **Splitting:** an executor can't report that a task is too big. The only exits are `wrong-test`, which sends the task back to Plan, and a hard stop after three fix cycles. — Evidence: `plugins/pd/workflows/implement-tasks.js:36-39,67`; `plugins/pd/skills/implementing/SKILL.md:32`
- **Depth:** triage sets it once, and it didn't predict cost. The two small items cost 5.2M and 8.4M tokens; the two standard items cost 9.6M and 16.4M. — Evidence: the `metrics` entries at `docs/dev_artifacts/workitems/2026-11-03-codebase-explorer-uses-codegraph/log.md:269`, `2026-11-03-commit-guard-sees-wrapped-commits/log.md:501`, `2026-11-03-worktree-management-pd/log.md:504` and `2026-11-26-stage-yolo-decisions-secretary-entry/log.md:650`
- **Tickets:** no work item has a parent. A roadmap plan is a one-level parent with `after:` dependencies, and its progress is computed. It can't nest, and at finish it never verifies its children's combined work. — Evidence: `plugins/pd/scripts/pd-new:4-8`; `plugins/pd/scripts/pd-status:43-64`; `plugins/pd/skills/finishing-branch/SKILL.md:23`
- **Retired ticket tooling:** pd built parent/child, dependency and ready-task tooling before. The owner retired it on 2026-10-14 (ruling D9, "Retire all") because 22 of its 43 MCP tools had no caller and its tracking went stale. — Evidence: `docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:509-512,551,1099`; `CHANGELOG.md:378`
- **Decision log:** `log.md` has 12 entry kinds, and none of them is split, re-split, escalation or combine. The six-label decision record applies only to decisions made on the owner's behalf, and none has been recorded yet: YOLO is unused. — Evidence: `plugins/pd/references/log-entries.md:7,28`; `plugins/pd/scripts/pd_common.py:24`; note@2026-12-01 21:42+08:00
- **Decisions inside a run:** agents in a workflow run have nowhere to record a decision. — Evidence: `plugins/pd/skills/workflow-transitions/SKILL.md:8`
- **Owner questions:** the only rules are the `Hard stop:` prefix and a preview under 20 lines. No rule requires context, implications, a premortem or a recommendation. — Evidence: `plugins/pd/skills/workflow-transitions/SKILL.md:45-46`
- **Hard stops:** they're chosen by technical event (a merge conflict, a cap, the token cap) rather than by reversibility or by the owner's goals. — Evidence: `plugins/pd/skills/workflow-transitions/SKILL.md:45`
- **Constitution:** an inert `docs/dev_artifacts/knowledge-bank/constitution.md` holds five principles, and no tooling reads it. CLAUDE.md does the job in practice. — Evidence: that file; CLAUDE.md "Gotchas"
- **Combine step:** `verify-change` is pd's only combine step, and it runs once per work item. Its parts could be reused per node: the three-cycle loop, the Codex-first review, and the token cap. — Evidence: `plugins/pd/workflows/verify-change.js:3,96`

**Prior art**
- **ADaPT** splits a task only after the executor fails at it, recursing to a depth of 3 or 4. It was tested on game and shopping benchmarks, not on software, and its executors overrate their own success. — Evidence: https://arxiv.org/abs/2311.05772
- **Beads** is an issue tracker built for coding agents. It has parent/child ids, `blocks` dependencies, a ready queue and an audit trail. Its store of record is Dolt, it has no decision log, and field reports say agents leave issues open. — Evidence: https://github.com/steveyegge/beads; https://dev.to/frankiey/herding-coding-agents-with-beads-5a32
- **ADR and MADR** map almost line for line onto pd's decision record; pd's lacks only Context and a superseded status. Both formats log selected, significant decisions, not every decision. — Evidence: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions; https://adr.github.io/madr/
- **GitHub Spec Kit's constitution** is one versioned file. Only its own command writes it, other commands read it, and it's enforced through gates in the plan template. Practitioners report agents both ignoring it and over-applying it. — Evidence: https://github.com/github/spec-kit/blob/main/templates/commands/constitution.md; https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- **Delegation:**
  - **One-way versus two-way doors** sorts decisions by how reversible they are. — Evidence: https://www.sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm
  - **Mission command** pairs a short statement of intent with disciplined initiative. — Evidence: https://www.army.mil/article/215297/mission_command_requires_sharp_commanders_intent (search summary only)
- **Question format:**
  - **The premortem** comes from Klein. — Evidence: https://www.mckinsey.com/capabilities/strategy-and-corporate-finance/our-insights/bias-busters-premortems-being-smart-at-the-start
  - **Sources disagree on where the recommendation goes:** BLUF puts it first, SOCCR puts it last. — Evidence: https://jacobian.org/2021/jan/30/soccr
  - **Automation bias** — people follow a recommendation even when it's wrong — rests on search summaries only. — Assumption: needs verification
- **Multi-agent risks:**
  - **MAST** lists incorrect and incomplete verification as failure modes.
  - **Cognition** recommends a single-threaded agent, because parallel agents make conflicting implicit decisions.
  - **Anthropic** reports multi-agent runs cost about 15 times the tokens of a chat, and says coding parallelizes less well than research.

  — Evidence: https://arxiv.org/html/2503.13657v3; https://cognition.com/blog/dont-build-multi-agents; https://www.anthropic.com/engineering/multi-agent-research-system

**Contradictions, stated rather than averaged**
- **The owner's sketch checks size up front; ADaPT splits on failure.** pd's own triage estimates didn't predict cost (see Depth, above).
- **The owner asked for "a total rethink" and a ticket per branch.** All three advisors advise testing cheap assumptions first. Thin pd itself is unmeasured: four work items exist, and its own comparison needs about twenty (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:1074`).
- **The owner asked for a recommendation in every question.** The weak evidence on automation bias suggests a prominent recommendation gets rubber-stamped.

## Strategic Analysis

The advisors returned findings without an `evidence_quality` field, so each grade below is the conductor's, judged from the advisor's cited sources.

### Pre-mortem
- **Core finding:** the most likely failure is that verifying at every branching node multiplies the token cost and the caution the owner already objects to. pd would feel heavier, not more flexible. — Evidence: owner, "the /workflow mode uses a lot of token and normaly being too cautious with each step" (`docs/dev_artifacts/workitems/2026-11-26-stage-yolo-decisions-secretary-entry/log.md:11`)
- **Key risks:**
  - **The retired tooling grows back.** Parent/child tracking was retired seven weeks ago.
  - **Ticket state decays** because agents skip the bookkeeping.
  - **Split decisions rest on inflated self-judgment.**
  - **A parent's check misses seam defects,** as on the stage-yolo item four times.
  - **Intent drifts down the tree.**
  - **Agents deciding alone under-deliver** on the owner's thoroughness unless the risk appetite is written down.
  - **"Every decision logged" produces more text than the owner will audit.**
  - **A constitution nothing reads changes nothing,** and pd already has one in that state.
  - **The size of a "total rethink" is underestimated.** The last, much smaller autonomy change logged four caps, four backward moves and 16.4M tokens.
- **Recommendation:** write down the risk appetite, define which decisions get logged, and compute ticket state from files before building any recursion.
- **Evidence quality:** high for the repo claims (file:line); moderate for the prior art (primary papers, partly read); low for automation bias (search summaries).

### Opportunity-cost
- **Core finding:** the cost of delaying a total rethink looks low, and the cost of committing now looks high. The current method was itself rebuilt on 2026-10-14, has four work items of evidence, and competes with 39 open backlog lines. — Evidence: `docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:1074`; `docs/dev_artifacts/backlog.md`
- **Existing capabilities cover part of the ask:**
  - **YOLO plus its decision record** covers much of the delegation;
  - **a roadmap plan** is already a one-level parent ticket;
  - **the decision record** already holds most of the fields the owner wants on questions.
- **Minimum experiments,** in order:
  1. **Run one real work item with YOLO on,** then have the owner read the decision records.
  2. **Require the decision-record lines,** plus Context and Recommendation, on every `Hard stop:` question.
  3. **Add a `split` executor status,** handled like `wrong-test`.
- **Recommendation:** run the experiments in that order. They produce the data the redesign lacks. They're a sequence, not a substitute for the full ask.
- **Evidence quality:** high for the repo claims; moderate for Beads, Spec Kit and ADaPT (fetched primary pages); the anchoring caveat rests on the assessment alone.

### First-principles
- **Core finding:** the problem bundles delegated authority, which is measured, with work shape, which isn't. The recursion rests on four unvalidated assumptions:
  1. **Work is mis-sized,** but the logs record wrong contracts and late findings instead.
  2. **A node can judge its size up front,** but ADaPT splits on failure and pd's triage didn't predict cost.
  3. **A parent's check catches defects at the seams,** but MAST and pd's four late blockers say otherwise.
  4. **Tickets will stay current,** but the retired tooling went stale.
- **Reframing:** mission command solves "decide in line with the owner's goals" with an intent document and a rule for who decides what, and doesn't need recursion.
- **Recommendation:**
  - **Write the goals-and-risk-appetite constitution,** then replay it against the 9 answers in the owner's own words and count how many it would have settled.
  - **Apply the decision-record lines to owner questions.**
  - **Start recording outcomes.**
  - **Run the one-status `split` test** to learn whether splits are common.
- **Evidence quality:** high for the repo claims; moderate for ADaPT, MAST and Cognition; low for mission command and automation bias (search summaries).

## Open Questions

- **Q1. A total rethink, or staged?** The owner said "a total rethink", and all three advisors say test the cheap assumptions first. This is the owner's call, asked at promotion.
- **Q2. What's the logging rule?** Which decisions count toward "every decision logged"? Logging every one would produce 30 to 50 records per plan.
- **Q3. What triggers a split?** An up-front size estimate, as in the owner's sketch, or failure as a leaf, as in ADaPT?
- **Q4. Do one-way doors always reach the owner?** That covers data loss, releases, merges to main, and anything outside the repo.
- **Q5. Where do nodes live?**
  - **Route A, child work items:** durable, but heavy, and a child's branch must merge into its parent's branch.
  - **Route B, a tree file inside one run:** light, but any owner question ends the run, and nesting stops at one level.
- **Q6. What's different from the retired parent/child tooling this time?** The candidate answer is tickets computed from files and logs instead of stored state.
- **Q7. How prominent should the recommendation be,** given the risk that it gets rubber-stamped?
- **Q8. Does the default constitution start from the inert `docs/dev_artifacts/knowledge-bank/constitution.md`?**

## Next Steps

- **The owner decides Q1 at promotion:** a roadmap plan of several work items (staged), one work item (the total rethink), or parking the brainstorm.
- **On promotion,** Criteria runs calvin over this PRD and settles Q2 to Q8.

## Now

Next: calvin cycle 1 on this PRD (ledger: agent_sandbox/2026-12-01/recursive-problem-solving/calvin-cycle-1.md), then revise, then a merit study by agents. Promotion waits until after the merit study.

## Links

- Starting input: agent_sandbox/2026-12-01/recursive-problem-solving/assessment.md (merit and feasibility assessment, owner's answer, decision tally)

## Log

## 2026-12-01 21:12+08:00 decision
Q: what is the problem?
A (user, verbatim): "I find it's currently still a bit too choreographed and rigid."
A (user, verbatim): "Fixed phase order, Fixed depth, Gate overhead, Escalation friction, also the questions come up required further chats to get the useful details so that I can decide, and honestly, I am not sure if I am making better quality decisions or not. So, I want to make sure agents are empowered to solve problems flexible and make decisions that are aligned with my goal but not relying on my technical capability."
A (user, verbatim): "pd should also keep a decision logs in general and also with the recursion approach, each branching should be logged."

## 2026-12-01 21:12+08:00 note
Who it affects: the owner, the only user of pd (personal tooling across their projects).
Tried already: YOLO mode (agents decide on the owner's behalf with decision records, off by default, per session); triage depths standard, small and express; backward phase moves (wrong-test, rejected verify finding, risk tag).
Baseline, counted from `A (user` and `(back)` lines in the 4 work item logs that use the current format: owner rulings per item 6, 11, 13 and 39; backward moves per item 2, 6, 4 and 4. 46 of 66 owner rulings took the option marked "(Recommended)" and 11 more were plain approvals.

## 2026-12-01 21:15+08:00 decision
Q: which of these count as success: fewer, better questions (at most 3 per work item); every decision logged; depth fits the problem; quality holds?
A (user, verbatim): "Every decision logged, Depth fits the problem, Quality holds, quality of the how each question is presented to me. They should have clear context, implications, premortem summary and your recommendation. Also, we need to create a default constitution "

## 2026-12-01 21:19+08:00 decision
Q: which constraints bind the design: existing stack only; no backward compat; keep per-node invariants; one-way doors reach the owner?
A (user, verbatim): "we need to have a way of tracking the branching and and how the recurssion unwraps. I imagine each branching needs to have a ticket or something and then the when the bottom layer completes, the branching node should be responsible to verify and QA and push back if changes are required. This probably require a total rethink."

## 2026-12-01 21:19+08:00 note
The owner selected none of the four proposed constraints and answered with a requirement and "This probably require a total rethink", so "existing stack only" is not a constraint. The repo's standing rules still bind (CLAUDE.md "Key Principles": no backward compatibility, plugin portability, project-aware paths, uv). Whether one-way doors always reach the owner stays an open question for the PRD.
Research: research-fanout, because the question spans the codebase, prior art on the web and existing skills. Lenses: pre-mortem, opportunity-cost, first-principles (the owner expects a total rethink).

## 2026-12-01 21:42+08:00 run research-fanout — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 7. Tokens: 226468. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_b9d6b9f8-48a/journal.jsonl
Reason: the question spans the codebase, prior art on the web and existing skills. Lenses: pre-mortem, opportunity-cost, first-principles. 27 findings, stopped: none.

## 2026-12-01 21:42+08:00 note
Corrections from the research run, re-derived by the conductor:
- The baseline in note@2026-12-01 21:12+08:00 counted line 4 of each log, a template example `A (user, verbatim): "Yes."`. Recount of `^A \(user, verbatim\)` over the four logs: 65 lines, less 4 template lines, gives 61 owner answers: 46 "(Recommended)", 6 plain approvals (4 "Signed off", 2 "Met"), 9 in the owner's own words. 52 of 61 (85%) added nothing beyond the recommendation.
- "Tried already: YOLO mode" overstates it: no decision answered `A (conductor, on the user's behalf):` exists under docs/dev_artifacts. YOLO shipped in 8.1.0 (CHANGELOG.md:21) and is unused in this repo, not a failed trial.
- pd has an inert constitution: docs/dev_artifacts/knowledge-bank/constitution.md, which no tooling reads.

## 2026-12-01 21:49+08:00 decision
Q: how should the recursive, goal-aligned pd move forward: a staged roadmap, one work item, park, or drop?
A (user, verbatim): "Firstly deploy calvin to review the doc and then revise and then deploy agents to help me to investigate the idea and study its merit first."
