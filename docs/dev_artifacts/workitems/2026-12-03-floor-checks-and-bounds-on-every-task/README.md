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

Back in design for the fourth security review's S9-S11. Task 24's rule: xargs only (the assessor's narrowing at capped@2026-12-07 19:32+08:00); any shell named after xargs refused (decision@2026-12-07 23:05+08:00; approved at review@2026-12-07 23:34+08:00). Calvin's two cycles on Task 24 are answered (cycle 2: no blocker). By the owner's rulings, every xargs in the call's text is searched, read quote-blind (decision@2026-12-07 23:43+08:00) and as written, so ANSI-C after xargs refuses in a call that doesn't parse (decision@2026-12-08 00:05+08:00); prototype 12, 29 corpus refusals. Next: one scoped re-review of the edits since cb7ce3d5, then implement, Verify pass 14, the security re-check, Finish, re-push PR #53.

## Links

- [log](log.md)
