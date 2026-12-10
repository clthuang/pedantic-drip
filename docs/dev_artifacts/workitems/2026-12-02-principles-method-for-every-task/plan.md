---
from_shape: 8ec53e0b407e7aea4d9424b76026365ddcacce1d
---
# Plan: One principle-based method every task follows, at any size

## Plan

The Guide and essay can be read from an isolated plugin archive. The Method review evidence is recorded on the integrated candidate after the tasks land. A rehearsal uses an invented log, a disposable repository and a fixture QA command. Its receipts prove the evidence comparison and transition paths.

```mermaid
flowchart LR
    Pair["1. Publish and check the Method pair"] --> Reopen["2. Record and rehearse reopening"]
    Reopen --> Refine["3. Clarify the two record references"]
    Refine --> Verify["Verify the integrated candidate against B1–B4"]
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

C6 and C7 prove the preserved report-mode evidence procedure for a genuine future reopening.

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

### Wave 3

#### Task 3: Clarify the two task-record references
- contract: shape.md ## Design, Initial B3 directions
- files: plugins/pd/references/workflow-method.md, plugins/pd/scripts/test_workflow_principles.py
- uses: docs/workflow-principles.md
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_workflow_principles.py -k 'method_contract_example or method_performed_stage' --junitxml=agent_sandbox/junit/method-two-references.xml`
- junit: agent_sandbox/junit/method-two-references.xml
- test cases:
  - C8 [B3] (fixture: the published task-ready section): the guide identifies the worked parent-case example as the task contract's required example and its `## Why` location or named reference. The tests-first commit sees this direction missing in the original prose.
  - C9 [B3] (fixture: the published stage section): the guide locates a performed stage's objective in the named stage's entry under the task record's `## Stages`. It sends a missing objective to the assigner before the reader relies on it. The tests-first commit detects the missing direction.

### Verify

Repeat all three proving commands and the configured repository battery. Extract the marketplace source from the proof commit into a temporary directory and compare both files to their committed bytes. The C4–C7 receipts retain their purpose for future B4 reopening and evidence selection.

For B1, ask an independent reader to apply the Method with only the two documents and an invented task record. Capture every required input or action the reader cannot supply from those materials. Give that observation, the signed K1–K19 rubric and the pinned Floor contracts to the independent auditor. Record every clause and all supporting spans, and account for every Method section. At a B1 cap, record the independent assessment of scope, design and approach under principle 11. Record the literal B2 search on the same full commit.

For this closure’s B3 reading, select a fresh reader who authored neither document nor fixtures and has seen neither the expected observations nor earlier answers. Give only the frozen pair, four records under neutral names and one neutral question per variant. Ask the reader to supply their own Method citations. The two example variants retain child case 1 and the unrelated background example. The two stage variants retain root case 1 and the implementation stage being performed.

Store the full candidate commit in the actual reading receipt with the supplied files, exact questions, original answers, cited Method lines and comparison to the signed table. Select the actual latest reading set. Compare the receipt's full commit with its log entry, approved B1 review and B2 scan. A missing or wrong identity, answer or supporting citation leaves Verify open and the log names the failed check. Retain the original capped Method B3 report and assessment. After a genuine B4 reopening, use the original report-mode Calvin count and evidence comparison.

At merge review, give the owner the disclosure in Requirements and the actual examples with their stated sources at the proposed PR head. Obtain the owner's judgment at that head before merging.
