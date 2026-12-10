---
from_shape: cbd9d4f6f7545ed5b19c0bbbbcfd6e239d982bab
---
# Plan: One principle-based method every task follows, at any size

## Plan

The Guide and essay can be read from an isolated plugin archive. The Method review evidence is recorded on the integrated candidate after the tasks land. A rehearsal uses an invented log, a disposable repository and a fixture QA command. Its receipts prove the evidence comparison and transition paths.

```mermaid
flowchart LR
    Pair["1. Publish and check the Method pair"] --> Reopen["2. Record and rehearse reopening"]
    Reopen --> Verify["Verify the integrated candidate against B1–B4"]
    Verify --> Probes["Method probe gate after merge"]
```

### Wave 1

#### Task 1: Ship the portable Method beside the canonical essay copy
- contract: shape.md ## Design, Published Method pair and Package and reference checks
- files: plugins/pd/references/workflow-method.md, plugins/pd/references/workflow-principles.md, plugins/pd/README.md, plugins/pd/scripts/test_workflow_principles.py
- uses: .claude-plugin/marketplace.json, docs/workflow-principles.md
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k 'method_package or method_reference' --junitxml=agent_sandbox/junit/method-package.xml`
- junit: agent_sandbox/junit/method-package.xml
- test cases:
  - C1 [B1] (fixture: the marketplace source and root essay): find both reference files beneath the package source, follow the README links to those files, and follow the Method's adjacent essay link. Verify both files have content and the shipped essay equals the canonical essay byte for byte.
  - C2 [B1] (fixture: a copied package with its companion missing or one essay byte changed): the pair check names the missing companion or byte mismatch. The complete package passes the same check.
  - C3 [B2] (fixture: the Method file and three synthetic text variants): the shipped Method has zero matches for the signed pattern. A variant with each forbidden form reports the actual matching line and text. The search reports a missing file as a failure.

### Wave 2

#### Task 2: Record the reopen procedure and prove exact evidence selection
- contract: shape.md ## Design, Reopen at Verify and Method review evidence
- files: CLAUDE.md, plugins/pd/scripts/test_workflow_principles.py
- uses: plugins/pd/scripts/pd_common.py, plugins/pd/scripts/phase-gate.sh, plugins/pd/references/workflow-method.md
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k 'method_reopen or method_evidence' --junitxml=agent_sandbox/junit/method-reopen.xml`
- junit: agent_sandbox/junit/method-reopen.xml
- test cases:
  - C4 [B4] (fixture: the repository guidance and an invented done Method item): the future work item's author can find the three reopening conditions and the target item in the guidance. Apply that procedure to a Method edit, to an indirectly relied-on essay rule and to an artifact-only Floor value used by the Method. Observe active Verify state on the canonical Method branch, an appended backward entry with its reason and invalidation, and byte-identical prior log history. An unrelated edit leaves the fixture closed.
  - C5 [B4] (fixture: an old passing QA entry and two distinct reopened candidates): the existing Verify gate refuses the old receipt after a watched Method edit and accepts it after an artifact-only Floor value change. The Method evidence comparison refuses the old B1, B2 and B3 commits in either case. A matched, newly reviewed candidate passes the comparison.
  - C6 [B1, B2, B3, B4] (fake: independent reports and a recorded scan for two full commit IDs): give each evidence entry the same candidate identity, then independently put each field back on the old commit. Each stale entry names the offending proof and leaves the check open. The matched case uses the restarted B3 count after the recorded reopening.
  - C7 [B3] (fake: chronological Calvin reports within one scope): the current version passes at a clean cycle from one through three. A latest blocking report, a missing report or a fourth cycle refuses. A clean report for older bytes fails when the candidate changed after the third cycle.

### Verify

Repeat both proving commands and the configured repository battery. Extract the marketplace source from the proof commit into a temporary directory and compare both files to their committed bytes. Give the independent B1 reviewer and Calvin only the two documents, approved Floor vocabulary and a synthetic task record. B1 records all clause spans and every section. Run the literal B2 search at the same commit. Keep the exact B1, B2 and latest B3 evidence together and use the Method evidence comparison to check that all three name the integrated candidate. Rehearsal counts do not enter the live Calvin count.
