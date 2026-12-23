<!-- Append-only history of 2026-12-23-count-stop-gate-tokens-once. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-23 12:19+08:00 note
Request (verbatim):
> summarise the findings and proposal from the harness audit
> Design, plan properly all changes at once and then use a subagent to premortem the design and plan and iterate up to three times. Don't implement yet
> ok, proceed with your proposal

The second message produced a draft design and plan for all nine audit changes, kept in agent_sandbox/2026-12-23/harness-audit-fixes/ (not committed). Codex premortemed them in three rounds: 5 blockers, 3 blockers, 1 blocker. The last blocker was fixed and not reviewed again, so the proposal was to split the work. The third message accepted it.

## 2026-12-23 12:19+08:00 decision
Q: Split the work in two (the defects first, then the agent instructions), set the token budget to 17 million, and remove the Unicode guard now although that restarts the CI timing trial?
A (user, verbatim): "ok, proceed with your proposal"
