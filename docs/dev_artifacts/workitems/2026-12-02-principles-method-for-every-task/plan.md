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
  - C2 [B1] (fixture: copies of the package with one packaging fault at a time): the pair check names a missing companion, a one-byte essay mismatch and an empty Method. With both reference files still present, edit each README link and the Method link in turn to point to a different existing file. The check identifies each wrong target. The complete package passes the same check.
  - C3 [B2] (fixture: the shipped Method and a synthetic file): the shipped Method has zero matches for the signed pattern. Put `/pd:` followed by whitespace, `pd:a` and `plugins/pd` on three known lines in the synthetic file, with an unmatching control line. The search returns exactly the three matching line numbers and texts. An absent or unreadable Method file fails the check.

### Wave 2

#### Task 2: Record the reopen procedure and prove exact evidence selection
- contract: shape.md ## Design, Reopen at Verify and Method review evidence
- files: CLAUDE.md, plugins/pd/scripts/test_workflow_principles.py
- uses: plugins/pd/scripts/pd_common.py, plugins/pd/scripts/phase-gate.sh, plugins/pd/references/workflow-method.md
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k 'method_reopen or method_evidence' --junitxml=agent_sandbox/junit/method-reopen.xml`
- junit: agent_sandbox/junit/method-reopen.xml
- test cases:
  - C4 [B4] (fixture: the repository guidance, an invented done Method item and a distinct branch for the work item making the change): apply the documented procedure for three independent changes, to a Method file, to an indirectly relied-on essay rule and to an artifact-only Floor value used by Method. Capture the change-making commit with the dependency edit, active Verify frontmatter and the appended backward entry. Bring that commit into the canonical Method branch and prove it is an ancestor of each matching candidate used in C5 and C6. Check the exact dependency, backward entry, reason, invalidation and byte-identical prior log on that branch. An unrelated edit leaves the fixture closed.
  - C5 [B4] (fixture: an old passing QA entry and the watched and artifact-only C4 candidates): after the watched Method edit, the existing Verify gate refuses the old QA receipt and identifies its commit and the changed path. After the artifact-only Floor value change, the gate accepts the same old receipt. The Method evidence comparison refuses the old B1, B2 and B3 commits in both cases. A matching set of newly reviewed evidence passes the comparison.
  - C6 [B1, B2, B3, B4] (fake: independent reports and a recorded scan for two full commit IDs): give each evidence entry the same candidate identity, then independently put each field back on the old commit. Each stale entry names the offending proof and leaves the check open. The matched case uses the restarted B3 count after the recorded reopening.
  - C7 [B3] (fake: chronological Calvin reports within one scope): the current version passes at a clean cycle from one through three. An edit after a clean first cycle reuses the count and passes at a clean second cycle. A latest blocking report, a missing report or a fourth cycle refuses. After cycle three, an edit leaves the next version unapproved even if a new report claims cycle one. Observe the cap entry with the spent count and the independent assessment outcome. C6's post-closure reopening supplies the control that can begin a new count.

### Verify

Repeat both proving commands and the configured repository battery. Extract the marketplace source from the proof commit into a temporary directory and compare both files to their committed bytes.

For B1, first ask an independent reader to apply the Method with only the two documents and an invented task record. Capture every required input or action the reader cannot supply from those materials. Use that observation, the signed K1–K19 rubric and the pinned Floor contracts for the independent B1 audit. Record every clause and all supporting spans, and account for every Method section. If the B1 review reaches its cap, record the independent assessment of scope, design and approach under principle 11.

Give Calvin in report mode the same reader materials and the signed review boundary. On a scoped rerun provide the current count and the disposition of each prior question along with the changed candidate. Record the result and the full commit each cycle read. At the cap, record the spent count and independent assessment outcome, and leave the candidate unapproved. The live Calvin count uses reports on Method prose.

Run the literal B2 search on the same candidate. Keep B1, B2 and the latest B3 evidence together and use the Method evidence comparison to check that all three name the integrated candidate.

At merge review, give the owner the disclosure in Requirements and the actual examples with their stated sources at the proposed PR head. Obtain the owner's judgment at that head before merging.
