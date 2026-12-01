---
id: 2026-12-01-recursive-goal-aligned-problem-solving
type: brainstorm
title: Recursive goal-aligned problem solving with decision logs
status: done
---
# Recursive goal-aligned problem solving with decision logs

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Problem Statement

The owner's request, inspired by recursion, is a general way to solve problems (note@2026-12-01 23:20+08:00 quotes it verbatim):

- **Clarify:** is the intent and success criteria clear and measurable? If not, push upward, to the human or to the agent that issued the work.
- **Split:** if it's clear but too big for one session, check the existing docs and code for architecture, structure and design conventions; create a basic constitution if none exists; then break the work down.
- **Do:** if it's clear and small enough, do it and verify it against the definition of done.

pd already does part of this, but the owner finds it "still a bit too choreographed and rigid". — Evidence: User input (decision@2026-12-01 21:12+08:00)

- **Four rigidities hurt:** fixed phase order, fixed depth, gate overhead and escalation friction. — Evidence: User input (decision@2026-12-01 21:12+08:00)
- **Questions don't help the owner decide:** they "required further chats to get the useful details", and the owner is "not sure if I am making better quality decisions or not". — Evidence: User input (decision@2026-12-01 21:12+08:00)
- **The logs are consistent with that doubt, but they can't prove it.** The four current-format work item logs hold 61 owner answer lines:
  - **46 took the option marked "(Recommended)".**
  - **6 were plain approvals.**
  - **Picking the recommended option may reflect its position rather than agreement.**

  — Evidence: the `^A \(user, verbatim\)` lines in `docs/dev_artifacts/workitems/2026-11-03-*/log.md` and `2026-11-26-stage-yolo-decisions-secretary-entry/log.md`, excluding each log's line 4, which is a template example (note@2026-12-01 21:42+08:00)
- **No outcome is recorded for any ruling.** No log has a `defect` entry, so nobody can tell whether a ruling helped. That doesn't mean no defects happened: post-merge problems may sit in backlog lines or retros instead. — Evidence: a `^## .* defect` grep over `docs/dev_artifacts/workitems` matches nothing

**The owner's four problems** (decision@2026-12-02 00:28+08:00):

1. **Small problems run the whole workflow:** "running the full workflow on small problems that may not need it."
2. **The same principles and rigor at every size:** "dynamically scale the problem solving principles consistently across different problems sizes while keeping the same rigor while working with multiple agents." The first principle: "every agent is clear on the why and the definition of done of the delegated task", so the breakdown below it "remains aligned, architecturally consistent and maintainable".
3. **Principles that let decisions be delegated:** "further deepen and advocate the principle driven problem solving so that decisions can be delegated and decentralised since the metrics and principles are all specified".
4. **The direction:** "ultimately, I'm trying to move towards a more and more autonomous problem solving framework".

**The two parts of the problem, as the research sees them.** This is a judgment for the merit study to test, not a ruling:

- **Delegated authority:** what the owner decides, how questions reach them, and whether their rulings help. The decision tally above is the only measure here.
- **Work shape:** fixed phase order and fixed depth. Recursion is the owner's proposed remedy.
  - **The logs show no size failures.** None of the 16 backward moves in the four logs cites task size; their `Reason:` lines name review gates, calvin, a wrong test baseline, contract changes and post-finish review findings. — Evidence: the `(back)` entries in the four logs
  - **The logs couldn't show size failures:** an executor has no way to report "too big". — Evidence: `plugins/pd/workflows/implement-tasks.js:38-39`
  - **The logs are a pre-selected sample.** The owner scopes work to fit pd's current limits before handing it over, so the logs can't show failures on work pd was never given. — Evidence: User input (decision@2026-12-02 00:28+08:00)
  - **Whether recursion improves anything measurable** is the merit study's main question.

## Goals

The owner's words come first in each goal; anything the conductor added is marked "Proposal".

1. **Agents make decisions "aligned with my goal but not relying on my technical capability".** — Evidence: User input (decision@2026-12-01 21:12+08:00)
2. **"Every decision logged",** and "each branching should be logged". — Evidence: User input (decisions@2026-12-01 21:12 and 21:15+08:00)
   - **Branchings named by the owner:** splits; a re-split is a split.
   - **Proposal:** escalation, combine and push-back are logged as branchings too.
3. **"Depth fits the problem."** — Evidence: User input (decision@2026-12-01 21:15+08:00)
4. **"Each branching needs to have a ticket or something".** "When the bottom layer completes, the branching node should be responsible to verify and QA and push back if changes are required." — Evidence: User input (decision@2026-12-01 21:19+08:00)
   - **Conductor's reading:** "the bottom layer" is the branching node's own children.
5. **"A default constitution":** the project's architecture, structure and design conventions. If none exists, create a basic one; it "needs to be maintained and updated as the project evolves". — Evidence: User input (note@2026-12-01 23:20+08:00; decision@2026-12-01 21:15+08:00)
6. **Every question that reaches the owner has "clear context, implications, premortem summary and your recommendation".** — Evidence: User input (decision@2026-12-01 21:15+08:00)
7. **The same principles and rigor at every size, and every delegated agent is clear on the why and the definition of done.** — Evidence: User input (decision@2026-12-02 00:28+08:00)
   - **The rigor floor every node keeps, whatever its size** (the owner's ruling, decision@2026-12-02 00:34+08:00):
     - a clear why and a measurable definition of done, checked before work starts;
     - an independent check against that definition;
     - every decision logged;
     - full review, QA and security at merge.
   - **Ceremony scales with size and risk:** separate design and plan stages and their reviews.
   - **Calvin is not ceremony:** "Calvin is orthogonal to the problem solving workflow… Calvin should still be ran on everything cross context." It runs on every handoff between contexts. — Evidence: User input (decision@2026-12-02 00:34+08:00)

**Proposal: the owner's goals and risk appetite in writing.** Goal 1 needs them recorded somewhere agents can read; today they aren't (Q1). The owner set one default (decision@2026-12-01 23:20+08:00): be thorough at sign-off and keep the steps in between light.

## Success Criteria

The owner chose SC1, SC2, SC3 and SC4 at decision@2026-12-01 21:15+08:00 and named the constitution in the same answer. Every measure is a proposal for the Criteria stage to settle.

- **SC1. Every decision is logged, and so is every branching.**
  - **Mechanical check:** a child node names its parent, and `pd-lint` fails a child whose parent has no split entry naming it.
  - **What counts as "a decision"** is open (Q2); the criterion stays as the owner gave it.
- **SC2. Depth fits the problem.**
  - **A change that fits one session completes as one node,** with no separate specify, design or plan stage.
  - **A node that turns out too big is split without asking the owner,** whatever triggers the split (Q3).
  - **Measure:** fewer review calls and fewer tokens than today's express path for comparable changes. The threshold is open.
- **SC3. Quality holds:** rework and post-merge defects are no worse than the baseline.
  - **The baseline is thin:** four items, with 2, 6, 4 and 4 backward moves, too few to tell a real change from noise.
  - **The redesign needs a larger baseline:** older items, or the next items run under today's pd.
  - **Outcome recording must start first.**
  - **"Rework" in a tree** (re-splits, push-backs, backward moves) is open (Q4).

  — Evidence: the `(back)` entries in the four logs
- **SC4. A question can be decided in one read.**
  - **Required labels:** every question to the owner carries Context, Implications, Premortem and Recommendation, and a check refuses one that lacks a label.
  - **Measure (proposal):** the share of questions the owner marks "needed more". Labels being present doesn't prove a question is decidable.
- **SC5. Proposal: decision quality becomes visible.** Each `defect` entry names the decision entry it traces to, so the owner can see which rulings, theirs or an agent's, led to rework. — Evidence: User input ("not sure if I am making better quality decisions")
- **SC6. The constitution is in place.**
  - **Owner's words:** a project with none gets a basic one, and it's kept current.
  - **Proposal:** each split entry cites the constitution version it read, so reading it is observable.

## User Stories

- **As the owner,** I state a goal and what done means. Agents work out the depth, the split and the technical choices in line with my goals, and every decision they make is logged.
- **As the owner,** when a question reaches me, the question alone is enough to decide: the context, what each option implies, a premortem, and the agent's recommendation.
- **As the owner,** I can see the tree: which node split into what, which nodes are open, which pushed back on a child, and why.
- **As a branching node,** when my children finish, I verify and run QA on their combined work against my definition of done, and push a child back when changes are needed.
- **As a node that turns out too big,** I report that I need splitting, with proposed children.

## Use Cases

1. **Small fix.** The root node is clear and fits one session, so it does the work and runs its proving command. An agent other than the doer verifies it; a root has no parent, so that's an independent verifier, as Verify is today. Its decisions are logged.
2. **Feature.**
   - **Split:** the root is clear but too big. It reads the constitution and splits into children, each with an intent, a definition of done, its interfaces to its siblings, and an order.
   - **Combine:** the children finish. The root verifies and runs QA on their combined work, and pushes one child back with a reason. The child fixes its part, and the root passes.
3. **Wrong size guess.** A node reports that it needs splitting. Its parent splits it again and logs the re-split.
4. **Unclear child.** A child can't make its definition of done measurable, so it escalates to its parent. The parent answers from its own context or the constitution. If it can't, the question moves up the chain. At the root, it reaches the owner only when the escalation rule (FR8, Q5) lets it through, and in the full question format.
5. **New project.** A project with no constitution gets a basic one before its first split.

## Edge Cases & Error Handling

- **Runaway depth.** A depth cap, a budget cap, and each child strictly smaller than its parent. The cap values, who sets them (proposal: `.claude/pd.local.md`, like the other budgets) and the measure of "smaller" are open (Q6). — Evidence: assessment.md, "The size check is a guess"; ADaPT caps depth at 3 or 4 (https://arxiv.org/abs/2311.05772)
- **A node overrates its own success.** An agent other than the doer verifies the work: the parent for a child, an independent verifier for a root. — Evidence: ADaPT App. F, "slightly over-estimates its overall task success" (https://arxiv.org/html/2311.05772). Whether this carries over from game and shopping benchmarks to software is an assumption the merit study checks.
- **Endless push-back.** Proposal: a parent pushes back on each child at most three times, then the question escalates. A root that hits the cap asks the owner. The owner said only "push back if changes are required"; the cap is borrowed from `plugins/pd/workflows/verify-change.js:96`.
- **A parent's check misses defects at the seams.** pd's one whole-branch verify let blockers through to later reviewers four times on one work item. With the owner's appetite, the full review and QA run at sign-off, and a node's check is lighter. Whether that catches the seams is a merit-study question. — Evidence: `docs/dev_artifacts/workitems/2026-11-26-stage-yolo-decisions-secretary-entry/log.md:540,592,673,744`; MAST, "the presence of a verifier is not a silver bullet" (https://arxiv.org/html/2503.13657v3)
- **Siblings make conflicting decisions without saying so.** Proposal:
  - **Dependent siblings run in the order the split entry gives,** and a later one reads the decision entries of those before it.
  - **Only siblings that share no decision run in parallel.**

  — Evidence: Cognition, "Actions carry implicit decisions" (https://cognition.com/blog/dont-build-multi-agents)
- **Intent drifts down the tree.** Each node points to its ancestors' definitions of done and reads them as written, never paraphrased. When an ancestor's definition changes, its descendants are invalidated, the way `Invalidates:` works today. That drift happens down a tree, as it did between pd's stage artifacts, is an inference. — Evidence: CLAUDE.md, "Author-restated literals drift across artifacts" (features 119 and 126)
- **Tickets go stale.** A ticket's state is computed from the node files and their log entries, never stored separately. — Evidence: field report, "issues that never got closed" (https://dev.to/frankiey/herding-coding-agents-with-beads-5a32); thin-pd plan, "Project tracking goes stale" (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:551`)
- **Two nodes amend the constitution at once.** Several work items, and so several roots, can be in flight. Who writes amendments is open (Q7).
- **An owner question ends a workflow run,** and what happens to siblings still in flight is open (Q8). — Evidence: "No mid-run user input" (https://code.claude.com/docs/en/workflows)
- **The decision log grows too long to read.** Today the conductor settles 32 to 52 calvin questions per plan without writing an entry for each. How the owner reads a long log is open (Q2). — Evidence: `docs/dev_artifacts/workitems/2026-11-03-worktree-management-pd/log.md:192` and the two other 2026-11-03 logs
- **The node's job is to make the problem clear,** as in exploratory work and bug hunting, where the clarity check fails by design. Proposal: the clarity check gets a third outcome, investigate. — Evidence: assessment.md, "Where 'general' stops"

## Constraints

**Behavioral**
- **Agents decide "aligned with my goal but not relying on my technical capability".** — Evidence: User input
- **Risk appetite:** thorough at sign-off, light in between. Full review and QA happen where work is signed off or merged; inside the tree, each node runs its proof and its parent's combine check. — Evidence: User input (decision@2026-12-01 23:20+08:00)
- **Calvin runs on every cross-context handoff,** whatever the node's size. It catches "accidental assumptions or unspecified assumptions being passed on" and is separate from the workflow's ceremony. — Evidence: User input (decision@2026-12-02 00:34+08:00)
- **The repo's standing rules apply:** no backward compatibility, plugin portability, project-aware paths, uv. — Evidence: CLAUDE.md "Key Principles"

**Technical**
- **The owner hasn't ruled on the stack.** The first message said "It feels like we should be able to" build this with loop engineering, graph engineering and the existing stack. A later message said "This probably require a total rethink". — Evidence: note@2026-12-01 23:20+08:00; decision@2026-12-01 21:19+08:00
- **Platform facts that bind any design running inside Claude Code**, which pd does as a plugin:
  - **A workflow run takes no user input.** — Evidence: https://code.claude.com/docs/en/workflows
  - **`workflow()` nests one level deep;** calling it inside a child workflow throws. — Evidence: the Workflow authoring reference, loaded 2026-12-01
  - **Resume replays calls by position.** When one node's prompt changes, every agent call after it runs again. — Evidence: https://code.claude.com/docs/en/workflows
  - **Workflow scripts have no filesystem or shell access.** — Evidence: https://code.claude.com/docs/en/workflows
- **pd caps subagent spawn depth at 1,** so a node agent can't start its own children. The conductor or a workflow script has to drive the recursion. — Evidence: `plugins/pd/scripts/pd-init:47` (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`)
- **Today, workflows and agents never write state:** an agent returns its decisions as part of its result, and the conductor writes the entries. — Evidence: `plugins/pd/skills/workflow-transitions/SKILL.md:8`
- **Three scripts parse the log entry shapes:** `pd-lint`, `pd-status` and `phase-gate.sh`. — Evidence: `plugins/pd/references/log-entries.md:3`
- **The YOLO guard runs only while YOLO is on.** It exits at once without the session's `.yolo` flag file, so no check applies to owner questions today. — Evidence: `plugins/pd/hooks/pd-yolo-guard.sh:11`

## Requirements

"Proposal" marks a requirement the conductor drew from the owner's sketch rather than from the owner's words.

**Functional**
- **FR1. Branching nodes are tickets.** A node is a unit of work with:
  - an intent;
  - a definition of done;
  - a pointer to its parent;
  - pointers to its ancestors' definitions of done.

  Every branching node is tracked as a ticket ("a ticket or something"). Its status is computed from its log entries. Whether leaves are tickets too is open (Q9). — Evidence: User input
- **FR2. Clarity check.**
  - **Every node checks** that its intent and definition of done are clear and measurable, using today's rule: every expectation names an observable outcome (`plugins/pd/scripts/phase-gate.sh:77`).
  - **A node that fails escalates** to the agent that issued its work. — Evidence: User input ("pushing upwards (to human or the work issuing previous agent)")
  - **Proposal:** a third outcome, investigate, for nodes whose job is to make the problem clear.
- **FR3. Split.** The splitting node checks the docs, the code and the constitution for architecture, structure and design conventions, then chooses the axis to split along. — Evidence: User input
  - **Proposal:** each child is born with an intent, a definition of done, its interfaces and its order relative to its siblings: a dependency graph, not a list.
  - **Each child runs FR2 when it starts.**
- **FR4. Do and verify.** A node that fits one session does the work and verifies it against its definition of done, and an agent other than the doer checks it. — Evidence: User input; assessment.md
  - **Proposal:** a node may report that it needs splitting, with proposed children. When it may do so depends on Q3.
- **FR5. Combine.** When a branching node's children finish, it verifies and runs QA on their combined work, and pushes a child back when changes are needed. — Evidence: User input
  - **Verify** means review: judging the code against the definition of done.
  - **QA** means running the code and reporting evidence, as today.
  - **The push-back cap is a proposal** (see Edge Cases).
- **FR6. Branching log.** Each split and re-split is a log entry naming the parent and the children; the owner asked for these. — Evidence: User input
  - **Proposal:** escalation, combine and push-back get entries too.
- **FR7. Every decision logged,** whether the owner or an agent made it. — Evidence: User input
  - **Fields kept from today's record:** the four content fields, Pros/cons, Trade-off, Implications and Premortem, plus the metadata lines Session and Stage (`DECISION_RECORD`, `plugins/pd/scripts/pd_common.py:24`).
  - **Fields added:** Context and Recommendation, from the owner's question format.
  - **Superseding:** a later entry's `Supersedes: decision@…` line marks an earlier decision superseded, the way `Closes:` works, so the log stays append-only. — Evidence: Nygard, "mark it as superseded" (https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
  - **What counts as a decision is open** (Q2).
- **FR8. Escalation routing.** A question moves up the chain of issuers until a node can answer it from its context or the constitution. At the root, it goes to the owner. Which questions the root may settle without the owner is open (Q5). — Evidence: User input ("to human or the work issuing previous agent")
- **FR9. Owner question format:** Context, Implications for each option, a Premortem summary and a Recommendation, with a check that applies whether YOLO is on or off. Proposal: a question that fails the check goes back to the agent to rewrite. — Evidence: User input; `plugins/pd/hooks/pd-yolo-guard.sh:11` shows today's check is YOLO-only
- **FR10. Constitution.** pd ships a basic default. When a project has none, the first split creates one from the default and the project's docs and code. It's kept current as the project evolves, and each amendment is a dated entry with a reason. — Evidence: User input
  - **Proposal:** start the default from the inert `docs/dev_artifacts/knowledge-bank/constitution.md`.
- **FR11. Tree view.** `pd-status` shows the node tree, its open nodes and its push-backs, computed from the node files and log entries. — Evidence: `plugins/pd/scripts/pd-status:44` computes roadmap progress this way today
- **FR12. Proposal: outcome records.** A defect found after merge gets a `defect` entry naming the decision it traces to.
  - **Who writes it:** the conductor, whenever a later review, work item or the owner finds the defect.
  - **The `defect` kind already exists** (`plugins/pd/references/log-entries.md:146-152`), but no log has used it.

**Non-functional**
- **NFR1. Cost scales with the problem:** a change that fits one session costs one node. — Evidence: assessment.md, "Cost on small work"
- **NFR2. State is text in git, with no database.** — Evidence: "Without the database, its state is gone" (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:548`)
- **NFR3. Tracking is computed, never kept by hand.** — Evidence: the retired tooling's tracking went stale (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:509-512,551`)
- **NFR4. Checks follow the owner's appetite:** full review and QA at sign-off, a node's proof plus its parent's combine check in between. How a node's risk is judged is open (Q10); today, triage sets `risk:` tags. — Evidence: User input (decision@2026-12-01 23:20+08:00); `plugins/pd/commands/secretary.md:20-21`
- **NFR5. Termination is guaranteed:** a depth cap, a budget cap, and children strictly smaller than their parent. — Evidence: assessment.md, "The size check is a guess"

**Which requirements answer which rigidity** (this is a proposal, for the merit study to test):

| Rigidity the owner named | Requirements that answer it |
|---|---|
| Fixed phase order | FR2 to FR5: each node runs clarify, split or do, then combine, in place of fixed stages |
| Fixed depth | FR3 and FR4: depth comes from splitting |
| Gate overhead | NFR1 and NFR4: checks scale with the problem and the owner's appetite |
| Escalation friction | FR8 and FR9: questions climb the chain first, and reach the owner ready to decide |

## Non-Goals

- **A database-backed tracker,** such as Beads on Dolt or the retired `entities.db`. — Evidence: https://github.com/steveyegge/beads ("powered by Dolt"); `CHANGELOG.md:233`
- **Backward compatibility with the current phase sequence.** — Evidence: CLAUDE.md "Key Principles"

## Research Summary

One `research-fanout` run produced 27 findings (run@2026-12-01 21:42+08:00).

**What pd has today**
- **Splitting:** an executor can't report that a task is too big. The only exits are `wrong-test`, which sends the task back to Plan, and a hard stop after three fix cycles. — Evidence: `plugins/pd/workflows/implement-tasks.js:36-39,67`; `plugins/pd/skills/implementing/SKILL.md:32`
- **Depth:** triage sets it once. It ordered cost correctly: both small items cost less than both standard items (5.2M and 8.4M tokens against 9.6M and 16.4M). But "small" still meant millions of tokens, with 2 and 6 backward moves. — Evidence: the `metrics` entries at `docs/dev_artifacts/workitems/2026-11-03-codebase-explorer-uses-codegraph/log.md:269`, `2026-11-03-commit-guard-sees-wrapped-commits/log.md:501`, `2026-11-03-worktree-management-pd/log.md:504` and `2026-11-26-stage-yolo-decisions-secretary-entry/log.md:650`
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
- **The owner's sketch checks size up front; ADaPT splits on failure.** pd's own triage ordered cost correctly but didn't keep small items small (see Depth, above).
- **The owner said "This probably require a total rethink" and asked for "a ticket or something" per branching.** All three advisors advise testing cheap assumptions first. Thin pd itself is unmeasured: four work items exist, and its own comparison needs about twenty (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:1074`).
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
  2. **A node can judge its size up front,** but ADaPT splits on failure, and pd's "small" items still ran to 5 to 8 million tokens.
  3. **A parent's check catches defects at the seams,** but MAST and pd's four late blockers say otherwise.
  4. **Tickets will stay current,** but the retired tooling went stale.
- **Reframing:** mission command solves "decide in line with the owner's goals" with an intent document and a rule for who decides what, and doesn't need recursion.
- **Recommendation:**
  - **Write the goals-and-risk-appetite constitution,** then replay it against the 9 answers in the owner's own words and count how many it would have settled.
  - **Apply the decision-record lines to owner questions.**
  - **Start recording outcomes.**
  - **Run the one-status `split` test** to learn whether splits are common.
- **Evidence quality:** high for the repo claims; moderate for ADaPT, MAST and Cognition; low for mission command and automation bias (search summaries).

## Merit Study

The questions and criteria below were fixed before launch (note-2@2026-12-01 23:24+08:00). It's a desk study: nothing was run. The agents' full reports are in `agent_sandbox/2026-12-01/recursive-problem-solving/merit-study/`, and the conductor checked the code claims marked "verified" at the cited lines.

**Overall verdict.** As a general way to solve problems, the owner's recursion holds up: pd already runs it, unrolled to a fixed three levels. As a redesign of pd, the evidence says recursion isn't what fixes the measured pain.

- **Where the rework actually comes from:** contract and spec defects, plus gate overhead.
- **What the goals need:** five of the six goals need no recursion, and the sixth is satisfied by its own premise.
- **The strongest design is feasible and light,** but the evidence supports building it last, behind a test.

**Re-scored after the owner's correction (decision@2026-12-02 00:28+08:00).** The owner pre-scopes work to fit pd's limits, so the usage logs are a pre-selected sample. Verdicts that rest on them change; the others stand.

- **S2 and S3: from Against to Can't tell.** Few sizing failures in logs of pre-cut work say nothing about work pd was never given. The one large request handed over uncut, item 114's "Do them all in one go", was over-ambitious. — Evidence: `docs/dev_artifacts/workitems/114-pd-data-model-hardening/retro.md:43`
- **S5, goal 3: from Against to Can't tell,** for the same reason. S5's other readings are logical, not drawn from usage, and stand.
- **S1 stands, and supports problem 1.** The bias doesn't touch it: that work was already small, and it still ran the whole chain.
  - **Review load:** the two small-mode items ran 12 and 21 review rounds by S1's count, with 4 calvin review entries each.
  - **Tokens:** 5,172,211 and 8,441,493.
  - **No express item:** none of the four measured items ran express.

  — Evidence: `docs/dev_artifacts/workitems/2026-11-03-codebase-explorer-uses-codegraph/log.md:269`; `docs/dev_artifacts/workitems/2026-11-03-commit-guard-sees-wrapped-commits/log.md:501`; the logs' `review` entries
- **S4 and S6 stand:** neither uses pd's logs.
- **New code fact for problem 2 (verified).**
  - **What a plan-mode executor reads:** its task block, the plan's shared terms and its contract in `## Design`.
  - **Its definition of done:** its test cases and proving command, each case tagged with the requirement it proves (`[B1]`).
  - **What it is never told to read:** `## Requirements`, which holds the why. An express executor is told to read it.

  — Evidence: `plugins/pd/workflows/implement-tasks.js:45-47`; `plugins/pd/templates/plan.md:12-19`
- **The old step 4 can't fire as written.** Its trigger, a split child needing its own split on real work, needs work the owner didn't pre-cut. The trial has to be a problem the owner would normally cut down, handed over uncut.

The table keeps the verdicts as first scored, before the correction.

| Question | Verdict against the fixed criteria | Key evidence |
|---|---|---|
| S1 Cost by stage | **Partly for** | Overhead is real but small, and recursion isn't needed to cut it (details below). |
| S2 Backward moves | **Against** | Of 16 moves, the node flow avoids 2, both from one optional simplification review; moves 1 earlier, weakly; keeps 13. |
| S3 Older history | **Against** | Sizing trouble is rare, and contract and spec trouble dominates. |
| S4 Prior art | **Against: unproven** | No measured gain from recursive decomposition on software tasks. |
| S5 Each goal | **Against** | No goal needs recursion except by its own premise. |
| S6 Strongest version | **For, in its light form** | Fits Claude Code's limits without re-growing the retired tracker. Leaves the fixed phase order in place. |

**S1, cost by stage.**
- **What changed nothing:**
  - 18 of 78 review rounds (23%);
  - 7 of 18 QA runs (39%);
  - at least 19 of 61 owner answers (31%), which ratified a recommendation and changed no artifact.
- **Where the waste sits:** in scoped re-reviews that confirmed an earlier fix at create-plan, and in finish re-checks. The project CLAUDE.md already calls a zero-finding confirmatory rerun an anti-pattern.
- **What it doesn't touch:** none of the 16 backward moves came from a round that changed nothing.
- **Tokens can't be split by stage.** The gate files hold one total per item (verified: `~/.claude/pd/gate/35d90c4f9cf7bb47/2026-11-03-codebase-explorer-uses-codegraph.json`). Workflow runs account for 1.8% to 5.2% of each item's total, and every one of them fixed something.

**S2, the 16 backward moves.**
- **Avoided: 2.** codegraph:133 and worktree:178, both from one optional simplification review that approved with no blocker (verified: `2026-11-03-codebase-explorer-uses-codegraph/log.md:129-134`).
- **Moved earlier: 1, weakly** (yolo:744).
- **Kept: 13.** These are real defects that plan review, calvin, Verify, the security review and PR review caught, and the owner's "thorough at sign-off" keeps those same gates.
- **What the node flow would add:** a Verify at each branching level re-signs a leaf's contract change at every ancestor.
- **Seven of the 16 moves came before any code ran.** Six of those were caught by plan-stage reviews: three by the simplification review and three by calvin on the plan. The seventh came from a sibling item's plan review, which found the same baseline bug in commit-guard's C25.

**S3, older history.**
- **Sizing is a small minority.** Of about 26 retros with a keyword hit, 6 describe real sizing or decomposition trouble, and none led to a backward move or mode change.
- **The biggest case was owner-driven.** Item 114, "Do them all in one go", was over-ambitious because of the owner's own request (verified: `docs/dev_artifacts/workitems/114-pd-data-model-hardening/retro.md:43`). Item 003's 31 tasks were merged into 18 inside one phase (verified: `003-workflow-orchestration/retro.md:11`).
- **The rest is contract trouble.** Retros with no hit report spec-code mismatches, half-sweeps, restated literals and missed blast radius.

**S4, prior art on software work.**
- **RDD (arXiv 2505.02576)** is about reasoning tasks, not software.
- **A manager/worker split on SWE-bench Lite** scored 62% against 60% for the strong model alone, and only with a strong manager. A weak manager scored 42% against 44%. — Evidence: https://arxiv.org/abs/2603.26458 (abstract)
- **Agentless,** a fixed three-phase pipeline, is competitive with agent systems. — Evidence: https://arxiv.org/abs/2407.01489
- **MAST** finds that multi-agent gains are "often minimal". — Evidence: https://arxiv.org/abs/2503.13657
- **Scoped context per sub-task helps on non-coding tasks:** TDP used up to 82% fewer tokens. — Evidence: https://arxiv.org/abs/2601.07577

**S5, each goal.**
- **Goals 1, 5 and 6** (decisions in line with the owner's goals, a default constitution, the question format) are fixes to today's single-level flow.
- **Goal 2** (every decision and branching logged) is blocked today because agents' result schemas have no decision field. That's not a recursion problem. Its branching half assumes branching exists.
- **Goal 3** (depth fits the problem): today's express path already runs a change as a single node, and one level of discovered depth needs only a new executor status. Deeper recursion would matter only past three levels, which nothing records, since executors can't report "too big".
- **Goal 4** (a ticket per branching, with combine) is satisfied by its own premise.
- **Missing recorders:** four failure observations have none, namely too big, a question that needed more, a reversed decision, and outcomes (`defect` exists but has never been used).

**S6, the strongest version.**
- **Shape:** the conductor acts as the call stack, and the tree lives inside one work item.
  - **Children:** they're task blocks in the same `plan.md`, with flat integer ids.
  - **Parentage:** only a new `split` entry kind records it.
  - **What it avoids:** no database, no child work items, no nested `workflow()`.
  - **Rules that keep the retired tracker from growing back:** no stored node status, no new item type, no parent pointer between work items, every new line read by a script, and a line budget.
- **A split can't reuse the `wrong-test` backward move:** a second backward move triggers a retro (verified: `plugins/pd/scripts/pd_common.py:483-485`). The implement gate also requires every plan task to be merged (verified: `plugins/pd/scripts/phase-gate.sh:120-123`).
- **Size:** a desk estimate of a few hundred to about 1,000 lines, against base scripts of 1,000, 626, 294, 280 and 316 lines (verified). Deleting phases or modes is a thin-pd-scale rewrite and needs new owner rulings, since thin pd's D8 kept design and planning as separate stages (`docs/dev_artifacts/plans/2026-10-14-thin-pd-native-design.md:1097`).
- **The light check between levels has four candidate forms.** Thinning the plan-stage reviews would push their seven pre-code catches to sign-off.

**What the study recommends, revised for the owner's four problems (decision@2026-12-02 00:28+08:00):**
1. **One node contract for every size (problems 1 and 2).** Every delegated agent gets:
   - the why, meaning the problem and the owner's goals;
   - its definition of done;
   - the principles, meaning the constitution and the goals-and-appetite statement;
   - pointers to its ancestors' definitions of done, read as written.

   The rigor floor is the same at every size; ceremony scales.
2. **Principles and decision records (problem 3):**
   - every decision recorded, with Context and Recommendation;
   - an always-on question-format check;
   - `Supersedes:`;
   - a decision trace on `defect`;
   - a "needed more" marker.
3. **Small problems run as one node (problem 1):** the clarity check, the work, an independent check against the definition of done, then the full review at merge, with no separate design or plan stage.
4. **Split as needed:** a `split` executor status that re-plans into the same `plan.md`, logged as a `split` entry, never as a backward move.
5. **An autonomy trial (problem 4):** one problem the owner would normally cut down, handed over uncut, with YOLO on. The owner reads the decision log afterwards. Nested depth and a combine check at each node get built only if that trial needs them.

**Not verified:**
- **Anything run:** nothing was.
- **The manager/worker and BOAD figures:** only the abstracts were read.
- **Older retros:** the history agent's search listed only 100 of the 136 retros.
- **Mid-implement edits:** whether `pd-lint` accepts a `plan.md` edit during implement without a backward move.

## Open Questions

For the merit study, and then for Criteria:

- **Q1. Where are the owner's goals written?** And what do they say beyond the risk appetite?
- **Q2. What counts as "a decision" for "every decision logged"?** And how does the owner read a long log?
- **Q3. What triggers a split?** The owner's sketch has each node judge up front whether the work fits "1 session"; ADaPT splits on failure. And what is "one session": one agent context without compaction?
- **Q4. What counts as rework in a tree,** for SC3: re-splits, push-backs, backward moves?
- **Q5. Which questions may the root settle without the owner?** For example, do one-way doors (data loss, a release, a merge to main, anything outside the repo) always reach the owner?
- **Q6. What are the depth and budget caps?** And by what measure is a child "smaller" than its parent?
- **Q7. Who writes constitution amendments** when several roots are in flight?
- **Q8. Where do nodes live?**
  - **Route A, child work items:** durable, but heavy, and a child's branch must merge into its parent's branch.
  - **Route B, one run with a tree file:** light, but a question to the owner ends the run, and `implement-tasks` and `verify-change` can't run as nested workflows below the first level.
  - **Either way:** what happens to siblings still in flight when a run ends?
- **Q9. Are leaves tickets too,** or only branching nodes?
- **Q10. How is a node's risk judged?**
- **Q11. Do pd's per-node invariants apply at every node?** These are tests before code, contracts pinned in one place, and verification by someone other than the doer. The owner didn't select this as a constraint.
- **Q12. What's different from the retired parent/child tooling?** Computing tickets from files answers the staleness half. The "no caller" half needs the node steps themselves to write the tickets.
- **Q13. What role does YOLO keep** when agents decide by default?
- **Q14. When the owner disagrees with a logged decision afterwards,** what happens to work already built on it?
- **Q15. How prominent should the recommendation be,** given the risk that it gets rubber-stamped?

## Next Steps

1. **Merit study: done** (see Merit Study). The owner has asked for it (decision@2026-12-01 21:49+08:00).
2. **Re-scored after the owner's correction** (decision@2026-12-02 00:28+08:00): the verdicts that rest on usage logs are now Can't tell, and the recommendation is reordered around the owner's four problems.
3. **The owner's rulings** (decision@2026-12-02 00:34+08:00 and decision-2): the principles floor, calvin on every cross-context handoff, and a staged roadmap.
4. **On promotion,** Criteria writes `shape.md` from this PRD and runs calvin on it. That's a second calvin run: this cycle ran on the PRD.

## Now

Promoted → plans/2026-12-02-principle-driven-problem-solving-every.md.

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

## 2026-12-01 23:20+08:00 note
The owner's first message of the session, which started this brainstorm. Request (verbatim):
> brainstorming! I want to explore the idea that I got inspired by recurssion and expand that into problem solving that pedantic-drip is kind of doing, but I find it's currently still a bit too choreographed and rigid. I am not sure if this needs a new structure or we can already achieve this through ideas such as loop engineering, graph engineerin, and the existing tech stack. It feels like we hsould be able to but I don't have the full architecture yet. Here is what I have roughly and help me to assess its merit as a general problem solving steps and if it has merit and feasible then we will move onto the next stage.
> - assess the prompr/input on: is the intent and success criteria clear and measurable?
>     - If not, then clarify it either through pushing upwards (to human or the work issuing previous agent).
>     - If so, is the problem scope small enough that I can complete in 1 session?
>         - if not, then break it down. How to break it down? We will apply a principled approach. Firstly check exisiting documentations and code base for architecture, structure, and design conventions, to ensure we are consistent and maintainable. If none-exists, then firstly create a basic constitution for the project (needs to be maintained and updated as the project evolves), and then start breaking it down.
>         - if so, then do it (i.e. equivalent to the base state of a recurrsion) and verify against the definition of done.

## 2026-12-01 23:20+08:00 decision
Q: when thoroughness and token cost pull in different directions, what should agents favor by default: thorough at sign-off (full review and QA where work is signed off or merged, light checks in between), thorough everywhere, or lean and fix after?
A (user, verbatim): "Thorough at sign-off (Rec.)"

## 2026-12-01 23:20+08:00 review calvin cycle 1 — calvin-runner
Ledger: agent_sandbox/2026-12-01/recursive-problem-solving/calvin-cycle-1.md (113 rows, each answered in its Author's answer column).
To the owner: 3 rows (65, 66, 105), answered by decision@2026-12-01 23:20+08:00.
Resolved by revision: the PRD now quotes the owner's words, marks every conductor extension "Proposal", fixes the triage-cost claim (row 102), the Route B nesting claim (row 108), the citations (rows 48, 63, 75, 84, 86) and the Next Steps (rows 107, 110-113), and adds the trace from the four rigidities to the requirements (row 99).
Answered from evidence: rows 16 and 34 (the owner's first message, note@2026-12-01 23:20+08:00), row 33 (`plugins/pd/hooks/pd-yolo-guard.sh:11`: the guard runs only with YOLO on), row 74 (`plugins/pd/scripts/phase-gate.sh:77`).
Left open as Open Questions Q1-Q15, for the merit study and then Criteria: the rows on the logging scope, split trigger, caps, rework, escalation, node storage, tickets for leaves, risk, invariants, retired tooling, YOLO, after-the-fact disagreement and recommendation prominence.

## 2026-12-01 23:24+08:00 note
Calvin cycle 1 outcomes, kept here because the ledger file is gitignored: resolved rows 1-8, 10-20, 24-25, 27, 31-36, 39-43, 48-51, 53-59, 63-78, 80-81, 84-89, 91-93, 96-97, 99-105, 107-113 (87); open rows 9 (Q1), 21 and 62 (Q2), 22-23, 38 and 79 (Q3), 28-30 (Q4), 44-47 (Q6), 60 (Q7), 61 and 90 (Q8), 94-95 (Q10), 98 (Q11), 82-83 (Q13), 37 (Q14), 26 (Criteria), 52 (the merit study) (25); dismissed row 106 (1).

## 2026-12-01 23:24+08:00 note-2
Merit study plan, fixed before launch per the owner's ruling (decision@2026-12-01 21:49+08:00). It's a desk study: no script runs, so any feasibility verdict is a desk verdict. Briefs quote the owner's sketch and rulings from this Log and treat the PRD's Research Summary and Strategic Analysis as claims to test.
- S1 Cost by stage: in the four current-format items, how much of the tokens, owner questions and backward moves came from stages or review rounds that changed nothing? For merit: a material share did, so fixed phase order costs something a node flow could cut. Against: the costly stages are the ones that caught the rework.
- S2 The 16 backward moves: for each, would a node flow (the owner's sketch, thorough at sign-off) avoid it, keep it, or move it earlier? For: most are avoided or moved earlier. Against: most are kept, or the node flow adds rework.
- S3 Older history: across the 136 retros and the knowledge bank, how often does splitting or re-planning trouble appear, compared with contract and spec trouble? For: it recurs. Against: it's rare.
- S4 Prior art on software work, starting with RDD (arXiv 2505.02576): does recursive or as-needed decomposition improve outcomes on software tasks? For: measured gains on coding tasks. Against: no gains, or a single-thread agent doing as well.
- S5 Each owner goal: for each of the PRD's six goals, does the owner's method deliver it, is recursion needed for it, and what observation would show it failing? For: at least one goal only recursion delivers. Against: every goal can be delivered without recursion.
- S6 Strongest version: the best design of the owner's method inside Claude Code's limits and the owner's appetite, with what it would cost and break. For: it delivers the goals without re-growing the retired tracker or adding gates. Against: the limits force something heavier than today's pd.
Dispatch: S1, S2 and S3 to investigation-agent, S4 to internet-researcher, S5 and S6 to one research-fanout run with the lenses feasibility and working-backwards.

## 2026-12-01 23:42+08:00 run research-fanout — finished
Session: 7532aef4-05ce-47f6-8491-9e326e1062f9  Agents: 6. Tokens: 218574. Journal: ~/.claude/projects/-Users-terry-projects-pedantic-drip/7532aef4-05ce-47f6-8491-9e326e1062f9/subagents/workflows/wf_af7773a4-142/journal.jsonl
Reason: merit study questions S5 and S6 (note-2@2026-12-01 23:24+08:00). Lenses: feasibility, working-backwards. 19 findings, stopped: none.

## 2026-12-01 23:42+08:00 note
Merit study complete. S1, S2 and S3 ran as investigation-agent dispatches (subagent tokens 218374, 98848, 59024) and S4 as an internet-researcher dispatch (32969). Reports: agent_sandbox/2026-12-01/recursive-problem-solving/merit-study/. Verdicts against the fixed criteria: S1 partly for, S2 against, S3 against, S4 against (unproven), S5 against, S6 for in its light form; the PRD's Merit Study section gives the evidence.

## 2026-12-02 00:28+08:00 decision
Q: (unprompted, after the merit study) what does the owner make of the findings?
A (user, verbatim): "Existing usage data cannot be fully relied on as I normally already scoped the problem to suit pd's current design limitations. Some of the problems that I want to address are:
1) running the full workflow on small problems that may not need it.
2) dynamically scale the problem solving principles consistently across different problems sizes while keeping the same rigor while working with multiple agents. The first principle is that every agent is clear on the why and the definition of done of the delegated task. This ensures the subsequent task breakdown remains aligned, architecturally consistent and maintainable.
3) further deepen and advocate the principle driven problem solving so that decisions can be delegated and decentralised since the metrics and principles are all specified
4) ultimately, I'm trying to move towards a more and more autonomous problem solving framework"

## 2026-12-02 00:28+08:00 note
Merit study re-scored after the decision above.
- **Changed:** S2, S3 and S5's goal-3 reading go from Against to Can't tell, because they rest on usage logs of pre-cut work.
- **Unchanged:** S1, S4, S6 and S5's other readings, which don't rest on usage.
- **Checked against the code:**
  - the two small-mode items' metrics lines (codegraph log:269, commit-guard log:501);
  - a plan-mode executor is not pointed at ## Requirements (`plugins/pd/workflows/implement-tasks.js:45-47`, `plugins/pd/templates/plan.md:12-19`).
- **Edited:** the PRD's Problem Statement, Goals (goal 7), Merit Study (re-scoring block, revised recommendation), Next Steps and Now.
- **Memory:** the correction is saved as `feedback_usage_data_preselected.md`.

## 2026-12-02 00:34+08:00 decision
Q: what must every node keep, however small? (Options: a principles floor with calvin only above small; calvin at every node; calvin at the root only.)
A (user, verbatim): "Go with 1 but Calvin is orthogonal to the problem solving workflow. Calvin is purely there to catch communication sloppinesses. So Calvin should still be ran on everything cross context. It is to ensure no accidental assumptions or unspecified assumptions being passed on."

## 2026-12-02 00:34+08:00 decision-2
Q: how should this move forward: a staged roadmap of the five revised steps, one work item first, or park?
A (user, verbatim): "Staged roadmap (Recommended)"

## 2026-12-02 00:35+08:00 note
Promoted → plans/2026-12-02-principle-driven-problem-solving-every.md, a roadmap of five work items, per decision-2@2026-12-02 00:34+08:00. Each work item branches from main once this brainstorm and the plan reach main.
