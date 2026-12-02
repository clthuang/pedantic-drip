<!-- Append-only history of 2026-12-02-yolo-baseline-on-a-real-item. Entry shapes: plugins/pd/references/log-entries.md. Example:
## 2026-10-14 09:12+08:00 decision
Q: criteria signed off?
A (user, verbatim): "Yes."
-->

## 2026-12-02 15:57+08:00 decision
Q: Hard stop: turn YOLO on for this session?
A (user, verbatim): "Yes, turn YOLO on"
Session: 9f1ff135-1b72-46be-8b73-3b9bfc3013b6

## 2026-12-02 15:58+08:00 decision
Q: what depth and risk tags does this promoted backlog item take?
A (conductor, on the user's behalf): standard depth, no risk tag; no stage skipped, so no triage entry.
Session: 9f1ff135-1b72-46be-8b73-3b9bfc3013b6
Stage: production
Pros/cons: express needs a known pattern and one proving command, but the cause of the empty JUnit report is unknown; small needs an estimate of at most 3 tasks, which can't be made before the cause is found; standard costs every stage but is what secretary prescribes when unsure.
Trade-off: gives up the cheaper small path if the fix turns out to be one line.
Implications: the item runs Criteria, Contracts, Plan, Execute, Verify and Finish; the roadmap's baseline measures pd at full depth. No security surface or migration, so no risk tag.
Premortem: the cause could be outside pd-proof (pytest or the worktree setup), making the criteria hard to state as observable outcomes; Criteria shows it if no expectation can name the first proof run's JUnit test count.
