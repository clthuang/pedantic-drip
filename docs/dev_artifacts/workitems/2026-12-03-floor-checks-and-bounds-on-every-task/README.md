---
id: 2026-12-03-floor-checks-and-bounds-on-every-task
type: workitem
title: Floor checks and bounds on every task
status: active
phase: design
mode: standard
stage: production
risk: [security]
branch: workitem/2026-12-03-floor-checks-and-bounds-on-every-task
---
# Floor checks and bounds on every task

<!-- State lives only in the frontmatter above; history only in log.md (plugins/pd/references/log-entries.md). Format: plugins/pd/references/doc-format.md. -->

## Now

goal: 2026-12-03-floor-checks-and-bounds-on-every-task target finish session 7532aef4-05ce-47f6-8491-9e326e1062f9

Back in design for Verify pass 12's Q1 (a PR merge through `gh api` isn't recognised) and Q2 (an unreadable-from-start transcript leaves the record "- complete"); the owner chose to fix both on this PR. The design review of eed0d7c0 (Codex R1-R6, calvin's 39 rows) is answered: Task 22 now covers gh's flags before its subcommand words, and Task 23 files an unknown-start gap under each task its session called into (session_task facts). Next: the scoped re-review (fix cycle 1), then implement Tasks 22-23, Verify pass 13, Finish, re-push.

## Links

- [log](log.md)
