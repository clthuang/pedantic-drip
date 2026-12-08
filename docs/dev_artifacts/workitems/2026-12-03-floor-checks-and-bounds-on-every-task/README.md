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

Back in design for the fourth security review's S9-S11. At Task 24's second cap the independent assessor split it (decision@2026-12-08 09:30+08:00): Task 24 lands S10 and S11 only (prototype 15: 1049 passed, no release, no corpus change); S9, the xargs rule, is the pending Task 25 on this PR, with no mechanism approved. Next: the owner's ruling on S9's mechanism and its corpus cost (a goal conflict: each rule measured leaks or costs past 27), then Task 25's block, implement Tasks 24 and 25, Verify pass 14, the security re-check, Finish, re-push PR #53.

## Links

- [log](log.md)
