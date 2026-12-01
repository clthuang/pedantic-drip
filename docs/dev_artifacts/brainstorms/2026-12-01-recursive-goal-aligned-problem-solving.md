---
id: 2026-12-01-recursive-goal-aligned-problem-solving
type: brainstorm
title: Recursive goal-aligned problem solving with decision logs
status: active
---
# Recursive goal-aligned problem solving with decision logs

<!-- State lives only in the frontmatter above; history only in ## Log (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

Next: write the PRD from the research run's findings, then ask promote, park or drop.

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
