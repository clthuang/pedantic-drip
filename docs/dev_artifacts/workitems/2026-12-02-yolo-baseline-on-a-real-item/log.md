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

## 2026-12-02 16:04+08:00 note
Cause found (evidence for Criteria; no RCA report). The merger built proving commands through shell variables that bash splits but zsh, the Bash tool's shell here, doesn't. A multi-path command became one missing path; pytest wrote a 0-test report and exited 4, and the merger had sent stdout, stderr and the exit status to /dev/null.
Transcripts: ~/.claude/projects/-Users-terry-projects-pedantic-drip/c9b24375-514b-4e65-867c-d8156a1a427a/subagents/workflows/wf_b9dda323-e03/
- agent-a20a4f1d41b3ccf8e.jsonl (merge task 7): `a="<3 paths>"` ... `uv run --project plugins/pd pytest $a --junitxml=agent_sandbox/junit/task-$n-post7.xml >/dev/null 2>&1`. Tasks 1 and 3 (several paths) had no tests in the report; tasks 2 and 4-7 (one path each) passed. The re-run typed the paths literally and passed (43, 14).
- agent-ac3fc2463a1d69fab.jsonl (merge task 10): `for pair in "first a73c7d29" "head c1a0b56b"; do set -- $pair; ...`, which left `agent_sandbox/junit/task-10-first a73c7d29.xml` and `task-10-head c1a0b56b.xml`, both 251B, tests="0".
- Same pattern in task 12's merger (`pytest $a`, `run(){ ... a="$a plugins/pd/$f" ... pytest $a ...}`) and in a `pytest $T` loop; the post5 runs used `pytest "$@"` and passed.
Probes (zsh 5.9, 2026-12-02):
- `$ a="one two"; printf '[%s]\n' $a` → `[one two]`
- `$ uv run --project plugins/pd pytest plugins/pd/scripts/test_does_not_exist.py --junitxml=nf.xml` → exit 4, nf.xml `tests="0" errors="0" time="0.001"` (the 251B shape)
- `$ a="plugins/pd/scripts/test_pd_yolo.py plugins/pd/scripts/test_severity_note.py"; uv run --project plugins/pd pytest $a --junitxml=zsh.xml` → exit 4, tests="0"; the same line under `bash -c` → exit 0, tests="13"
Scope check: the logs' only "no tests in" hits are the origin item's three flake notes (log.md:338, 341, 344). The implementer reads its own console (agents/implementer.md:34); QA reports each qa_battery command verbatim, and verify-change matches it (workflows/verify-change.js:59, 76). The merger alone reads only the JUnit (agents/merger.md:22).
