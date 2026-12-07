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

Back in design for the fourth security review's S9-S11. Task 24's design+plan review capped after three fix cycles (capped@2026-12-07 19:32+08:00, R11 open); the independent assessor's narrowing is applied (xargs only; a shell -c script xargs starts is refused whatever it holds; prototype 7, 17 corpus refusals). The control review (review@2026-12-07 21:08+08:00) found R1, a -c option spelling the shell rule missed; prototype 8 widens the option and shell patterns. Its re-reviews found R2 (ksh --c=1) and R3 (ksh -o c, and options from xargs's data); by the owner's rulings, prototype 10 refuses any shell named after xargs (24 corpus refusals). Next: one scoped re-review of R3's fix, then implement, Verify pass 14, the security re-check, Finish, re-push PR #53.

## Links

- [log](log.md)
