---
# Project — paths and integration
# Root directory for work items, brainstorms, and projects
artifacts_root: docs/dev_artifacts
# Merge target branch. "auto" detects from remote HEAD, falls back to "main"
base_branch: auto
# Path to release script, run after merge in /finish-workitem. Empty to skip
release_script:
# Comma-separated documentation tiers: user-guide, dev-guide, technical
doc_tiers: user-guide,dev-guide,technical

# Verify runs the whole battery at the QA commit. Full CI divides it across jobs.
qa_battery:
  - bash scripts/test-all.sh
# Output cap for every pd workflow run (the /pd:init default)
workflow_output_cap: 2000000
# Loose per-work-item token cap (pd-stop-gate.sh asks continue-or-stop past it): the owner's "1/2 week of the subscription's
# weekly allowance" (decision@2026-12-03 13:01+08:00 in the principle-driven roadmap). Unit: each API response once, cache reads
# excluded. Max 20x publishes no token figure, so it's a proxy: about twice the 8.27M that ruling's session had used by then;
# recalibrate from /usage's weekly share.
workitem_token_budget: 17000000

sop: 1
---
