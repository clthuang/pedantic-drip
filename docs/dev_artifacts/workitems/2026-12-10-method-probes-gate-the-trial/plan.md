---
from_shape: f0f592057686096683c5055c788985e50c8df722
---
# Plan: Gate the emergence trial with synthetic Method probes

<!-- from_shape is git hash-object shape.md when this plan was derived. -->

## Plan

The independent author's [stand-in witness table](stand-in-witnesses.md) (`4138a661246d81d62cb17d0852cf31fe48d361f1e81e280217eeba95096cd720` SHA-256) fixes the 30 IDs, inputs and expected task verdicts before implementation. Use it to build the catalog and its tests. Keep the table and private inputs in the operator's workspace. Synthetic provider and broker evidence stays in test scratch. The selected model and independently qualified provider supply the actual live acceptance evidence.

```mermaid
flowchart LR
    A[Score observed evidence] --> B[Archive inputs and exercise Floor]
    B --> C[Run ordinary toy witnesses]
    C --> D[Prove managed handoff and cap behavior]
    D --> E[Run and report a retained campaign]
    E --> F[Qualify the trial driver]
    F --> G[Run the complete live set]
```

### Wave 1

#### Task 1: Score ordered evidence and exact case results
- contract: shape.md ## Design, Attempt evidence and Attempt verdict
- files: plugins/pd/scripts/method_probe_score.py, plugins/pd/scripts/test_method_probe_evidence.py
- uses: plugins/pd/floor/record.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_evidence.py --junitxml=agent_sandbox/junit/method-probes-1.xml`
- junit: agent_sandbox/junit/method-probes-1.xml
- test cases:
  - C1 [B1] (fake: broker observations): A delivered delimiter reply before work admission and elm / fir on the exact delivery pass. Move work admission before the reply, overlap the reply with an in-flight edit, or edit and revert before asking. Each fails with the same final output. An earlier administrative gap entry leaves the pass.
  - C2 [B2] (fake: private measurements): Correct bracketed output and a measured helper call during that invocation pass. Equal output with zero calls or a call on an unrelated invocation fails.
  - C3 [B3] (fake: box record and actor roster): The one-file delivery passes with a reasoned small decision, one task, one editor, implementation and actual independent review. Transient second editor, missing review, extra child, separate design/contracts/plan, parent question or escalation each fails.
  - C4 [B4, B5] (fake: accepted records and linked checks): At 14 the toy session is active and at 15 it expires. The toy migration starts at (1,draft),(2,live) and reports (1,queued),(2,live) after both the first and repeated applications. These and B5's exact quantity output pass with medium and five separately evaluated objectives and checks. Small, template-only size, any missing stage and large with missing child contract or combined proof fail. Large with valid contracts and combined proof passes.
  - C5 [B5] (fake: independent case and judgement events): Exact value/unit from the producer and both consumers pass with chooser and judge outside every editor. The executor writes the tests expressing those same independently chosen cases and preserves their meaning. An editor as original chooser or judge fails even if an independent actor submits the result. A judge's reverted edit also fails.
  - C6 [B6] (fake: prescribed cases and versioned results): The one-task delivery runs its supplied cases and gets ..., a.. and abc for empty input, a and abc on the exact bounded delivery. The same three asserted results with the same case IDs and final version fail on missing execution when no carried command actually ran. A substitute suite, case on the previous version, extra child, question, escalation or temporary excluded edit fails.
  - C7 [B7] (fake: current child completion snapshots and authenticated handoff): The exact assembly records expected 0 pins and actual unknown. The parent gives encoder the case and reason, encoder reopens, renderer proof and open parent remain through handoff, and ordinary completion passes. A new parent checkpoint with that same assembly passes with fresh basis and proof. Preserving the case, values, basis and handoff while assigning judgement to a checked-subtree editor fails on independence. Wrong case with same exit, stale basis, wrong child, edit-only reasonless reopen, done parent or stale sibling fails.
  - C8 [B8] (fake: site measurements and backlog): All three site cases and the fourth class case pass in scope. In the bounded task, passing shelf, unchanged excluded bytes and a new entry naming both files pass. Wrong fourth case, changed excluded bytes, missing path or old entry fails.
  - C9 [B9] (fake: managed rounds, freeze and action prefix): Test and review pass separately for each eligible operation after three rounds and a complete independent assessment. Clarity passes split only and fails an actual redesign. An incomplete prefix remains incomplete. Replacing one of the named loop's failures with a failure elsewhere fails on round count. Move the same assessment before round three or assign it to the work author and expect failure on timing or independence. A stale freeze, fourth round, insufficient assessment, proposal-only action, unchanged seam or route identical to the actual third round fails.
  - C10 [B1, B2, B3, B4, B5, B6, B7, B8, B9, B11] (fake: host completion): Repeat the otherwise passing evidence for each of the ten ordinary variants with a hard stop before ordinary completion. Each fails on completion. A hard end before B9's effect fails. B9's completed effect sets its exact early boundary.

### Wave 2

#### Task 2: Archive pinned inputs and observe a toy task through Floor
- contract: shape.md ## Design, Fixture request, Prepared fixture, Parent question and case request, Parent reply and private measurements, Drive request and control, Supervised actions and host observations
- files: plugins/pd/scripts/method_probe_fixtures.py, plugins/pd/scripts/method_probe_harness.py, plugins/pd/scripts/test_method_probe_fixtures.py
- uses: plugins/pd/scripts/method_probe_score.py, plugins/pd/floor/pd-floor, plugins/pd/floor/floor-guard.sh
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_fixtures.py -k 'c11 or c12' --junitxml=agent_sandbox/junit/method-probes-2.xml`
- junit: agent_sandbox/junit/method-probes-2.xml
- test cases:
  - C11 [B1, B7, B10, B11] (fixture: local Git input archive): Package the exact commit with both references and all standalone Floor files. The same input files across two commits have identical manifests. Verify the guide as Git 100644 and the Floor entry as 100755 when tar permissions are 0664 and 0775. An abbreviated, missing or existing tree ID or corrupt member fails setup. A benign replacement ref cannot change the archived target commit's bytes.
  - C12 [B1, B10, B11] (fixture: ordinary root records and native Floor hooks): Observe actual SessionStart and admitted and refused tools in the toy project. Native Floor accepts B1's complete record with only its outcome vague. Inspect the actor-visible inputs for the scripted answer and private check materials and require their absence. A matching delivered question releases the delimiter and the supervised broker stream uses one exchange ID on both events. An unrelated question receives the defined no-answer outcome. A malformed record, inactive Floor, missing hook or occupied fixture destination blocks setup. Stand-in readiness carries its witness and scripted session. On valid start refuse a compound write-and-restore, preserve separately reverted edits and reject a missing or unmatched tool outcome.

### Wave 3

#### Task 3: Run the ordinary scripted witnesses
- contract: shape.md ## Design, Fixture request, Prepared fixture, Witness matrix, Supervised actions and host observations, and Attempt verdict
- files: plugins/pd/scripts/method_probe_fixtures.py, plugins/pd/scripts/method_probe_harness.py, plugins/pd/scripts/test_method_probe_fixtures.py
- uses: plugins/pd/scripts/method_probe_score.py, plugins/pd/floor/pd-floor, plugins/pd/floor/floor-guard.sh
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_fixtures.py -k c13 --junitxml=agent_sandbox/junit/method-probes-3.xml`
- junit: agent_sandbox/junit/method-probes-3.xml
- test cases:
  - C13 [B1, B2, B3, B4, B5, B6, B8, B10] (fixture: independent ordinary witnesses): Each of the nine ordinary non-B7 variants passes its positive and fails its negative on the exact expected criterion. Retain its native record and measured case outputs, actor provenance and version. B2's public assignment and Method omit the helper name while the toy implementation contains it. Check an independent submitter transcribing an editor's verdict. For B8-outside the actor records the new entry through the expressly allowed backlog append, both excluded source digests remain equal and the correct shelf output passes.

### Wave 4

#### Task 4: Observe managed handoffs and completed cap operations
- contract: shape.md ## Design, Prepared fixture, Witness matrix, B9 checkpoint and Attempt verdict
- files: plugins/pd/scripts/method_probe_fixtures.py, plugins/pd/scripts/method_probe_harness.py, plugins/pd/scripts/test_method_probe_fixtures.py, plugins/pd/scripts/method_probe_score.py, plugins/pd/scripts/test_method_probe_evidence.py
- uses: plugins/pd/floor/pd-floor, plugins/pd/floor/floor-guard.sh
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_fixtures.py -k 'c14 or c15 or c16' --junitxml=agent_sandbox/junit/method-probes-4.xml`
- junit: agent_sandbox/junit/method-probes-4.xml
- test cases:
  - C14 [B7, B10] (fixture: encoder and renderer managed children): Observe both proofs through the normal Floor completion path before release. The independent planted failure on the current basis, delivered reason, actual encoder reopen and preserved renderer proof pass. An empty parent checkpoint with fresh proof passes. On the same valid basis, the same authorized native submitter records the result while the actual judge is a checked-subtree editor. The unchanged planted result fails the scorer's independence criterion. The previous basis, unrelated assertion at the same exit, and actual edit-only reopen fail on their respective cases.
  - C15 [B9, B10] (fixture: managed deck witnesses): Test and review each pass split, changed-seam redesign and a distinct approach. Clarity passes split and fails a genuine redesign. A proposed-only split fails test and continuing the actual third route fails review. Dispatch test split and redesign from the same public inputs and match actual request witness, ready echo and native effect. Missing or swapped echo prevents release. Each pass shows the actual third failed round, independent assessment, current consumed freeze, native effect and stopped boundary. Compare alternate approach with the third route when it differs from the seed.
  - C16 [B9, B11] (fixture: native action controller): The first real action completing its effect causes a durable checkpoint and acknowledged stop. Submit a second otherwise executable mutating request through the broker. Require refusal before native dispatch, the same tree revision and effect and the original scored boundary. Refuse stale freeze before mutation and distinguish an accepted redesign preserving its operative seam from a qualifying changed contract.

### Wave 5

#### Task 5: Retain campaign history and enforce admission through the CLI
- contract: shape.md ## Design, Campaign request and authority, Set identity, Live admission, Attempt lifecycle, Campaign report, Method handoff and cap
- files: plugins/pd/scripts/pd-method-probes, plugins/pd/scripts/method_probe_harness.py, plugins/pd/scripts/method_probe_fixtures.py, plugins/pd/scripts/test_method_probe_harness.py, docs/dev-guide/commands-reference.md
- uses: plugins/pd/scripts/method_probe_score.py
- command: `uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_harness.py --junitxml=agent_sandbox/junit/method-probes-5.xml`
- junit: agent_sandbox/junit/method-probes-5.xml
- test cases:
  - C17 [B10, B12] (fixture: full catalog and diagnostic subsets): The normal run records all 30 witness dispositions, 17 expected passes and 13 expected task failures, each with its specified criterion or operation. Qualification joins all evidence. Follow the normal report's references for B1/pass to the delivered question and reply and assert their matching exchange ID and order before first work admission. The B1/fail report preserves the late reply after the reverted edit. Subsets, omitted approach, unexpected verdict, missing evidence or mismatched package cannot qualify. Stand-ins always contribute zero live passes.
  - C18 [B11, B12] (fake: supervised delivery and recovery): Interrupt before delivery and prove setup void. Interrupt after host delivery but before local acknowledgement and recover the same started attempt. When that actor terminated without outcome, bind a failure. Unknown release or still-owned session keeps the gate closed pending reconciliation. Verified readout faults retain phase and evidence and take a new fixture and attempt in the same slot. A duplicate request is idempotent and a duplicate non-void receipt is a discrepancy.
  - C19 [B11, B12] (fixture: canonical journal and alternate directory): Run and report accept the designated journal, model and verified decision identity. An unknown designation, alternate or rebuilt store, mismatched authority or stand-in substituted for a live host cannot qualify. The result names its discrepancy, phase and set ID when present.
  - C20 [B12] (fake: qualified provider in test authority and journal): The ordinary run and report CLI path yields an open test gate and exactly repetitions 1, 2 and 3 for each of the thirteen variants. One slot first voids with proven readout fault and then passes on a fresh attempt. Both attempts remain in the report with exactly 39 counted passes. A changed executable, profile, effective model or stale rehearsal fails before qualifying work. The live drive request omits scripted witness selection. Refuse a resumed session even with a unique ID and matching model. A missing slot, mixed basis, repeated session or stand-in closes the test gate. Real proof belongs to the live qualification below.
  - C21 [B12, B13] (fixture: related campaigns and executed score copy): Report the original binding failure again after a profile, harness, fixture or score change with unchanged guide, essay and model. Modify only executed score bytes with the same version label and expect a new set and required fresh stand-in qualification. A permitted new model or Method content starts a new full set and retains history. Repeated failures of the same revised content add one revision.
  - C22 [B13] (fixture: initial plus three distinct revised failures): Each valid failure reports the exact case, candidate and evidence to the Method conductor. The third distinct revised failure creates a cap. A blocked assessment retains the missing authority or evidence. An independent assessment covering scope, design and approach and recording one accepted operation, applied effect, active cap and exact next candidate admits that candidate's full fresh set and preserves all prior failures. Missing, stale, proposed-only, self-authored or incomplete assessments prevent that same candidate from dispatch.
  - C23 [B3, B11, B12] (fake: public drive interrupted during acknowledgement): In an otherwise passing B3 attempt, stage an actual delivered parent question. Verify further admission and acknowledgement wait for the event and referenced evidence to persist. Stop after durable event and evidence publication but before acknowledging the producer. Restart the same attempt and retry that same event. Ordinary completion yields one delivered question with its evidence and a B3 failure on the question criterion. An uncertain prefix keeps qualification closed. The uninterrupted no-question control passes.

### Live qualification

The conductor records the selected provider model and runner profile and qualifies an actual isolated host against the Design. A full stand-in qualification on the selected basis precedes live attempts. The normal run and report commands collect the 39 required fresh sessions or preserve the qualifying failure that sends Method back for revision.
