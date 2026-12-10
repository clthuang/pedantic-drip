# Shape: One principle-based method every task follows, at any size

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`, Order item 1a-ii, the owner's rulings and the Definition of done;
- **audit:** the blind audit's two principles, in the roadmap's note@2026-12-02 22:29+08:00;
- **capped loop:** principles 11 and 13 of `docs/workflow-principles.md`;
- **essay:** `docs/workflow-principles.md`, including the amendments merged in PR #54;
- **secretary:** today's depth rules, `plugins/pd/commands/secretary.md:21`.

**This item's place in 1a.** The owner's scope decisions are recorded in log.md at 2026-12-03 04:15, 09:50 and 10:25 +08:00.
- **1a-i, `floor-checks-and-bounds-on-every-task`:** the root Floor checks and task record format, merged in PR #53. The record format names the sizes, stages and decision log entry kinds.
- **`amend-essay-for-one-agent-tasks-and-capped-loops`:** the essay's hand-off and capped-loop rules, merged in PR #54.
- **1a-ii, this item:** the method's text extends the published essay. Its expectations check that agents can use the text to act.
- **1a-tree, `floor-checks-across-the-task-tree`:** the mechanical Floor for children, combined work, the depth cap and the freeze before an assessment.
- **1a-iii, `method-probes-gate-the-trial`:** checks that agents following the method do what it says. A probe failure reopens this item.

Whether the method works is for 1a-iii and the trial to show. The trial's own tests stay in the roadmap's Definition of done.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (note@2026-12-03 04:09+08:00).

The owner judges this exposure at sign-off and again at merge review, when the method's examples are visible.

### Goals

The method covers the clauses listed under B1, and this document fixes two of them so that the method can't set its own bar:
- **Minimum depth for security and data-migration work.** The minimum is `medium`, with all five stages. Principle 2 also calls for full depth for schema migrations, changes across many files, unfamiliar domains and tasks whose success criteria cannot be stated as observable outcomes.
- **The depth cap:** when 1a-tree refuses a split at its cap, the method calls for stopping that split and recording an escalation.

### Non-goals

- **Root and task-tree Floor:** checks, mechanical stops and bounds, and task record formats.
- **Essay amendments:** the approved rules are inputs to the method.
- **1a-iii's part:** the probe harness and the probes.
- **1b's part:**
  - full decision records, the owner's question format and one-way doors;
  - who decides at a cap during a run;
  - the constitution and the goals statement.
- **Retirement:** removing any phase, mode or gate (item 3).
- **The trial:** running it, restating its tests, and whether calvin is in its clean room.

### User stories

- As an agent given a task, I can tell from the essay, the method and my task record alone why the task exists, when it is done, how big it is, and whether to split it. 1a-iii's probes test this.
- As 1a-iii's probe writer, I can read from the method which behaviour each rule asks for, in the task record's own terms.

### Expectations

**Terms.**
- **The method:** the files named in Design that installed pd ships beside the essay.
- **The version under check:** one commit containing the method, the essay it extends and its applicable Floor record format. B1 to B3 must pass on that same version.
- **Independent reviewer:** an agent who did not author any part of the method under check.

**The clauses the method covers.**
- **K1-K4, the task contract:**
  - K1: the why;
  - K2: the measurable DoD;
  - K3: the principles and examples the task works from;
  - K4: clarifying upward when any of these is missing.
- **K5-K6, stages:**
  - K5: each stage's objective;
  - K6: each stage's check, whose cases its executor never writes.
- **K7-K10, sizing:**
  - K7: explicit sizing rules;
  - K8: the minimum depth for security and data-migration work, as fixed in Goals;
  - K9: after a failure, apply the sizing rules to the scope the failure exposed. Split within the permitted bounds when that scope exceeds the chosen size;
  - K10: apply principle 1's hand-off for the actual planner and executor roles. One agent uses the task contract with parent-authored cases. Different agents use a separate plan hand-off.
- **K11-K15, splitting and combining:**
  - K11: when a task stops splitting;
  - K12: stop the refused split and record an escalation at the depth cap;
  - K13: each split gets its own record;
  - K14: the parent verifies and runs QA on the children's combined work against the parent's definition of done;
  - K15: the parent pushes back when a child's work needs changes.
- **K16-K17, the capped-loop rule:**
  - K16: a third clarity-check cycle with a blocker stops the loop for an independent assessment of scope and one permitted breakdown when responsibilities can separate;
  - K17: a pre-code review or post-code fix cap stops work for an independent assessment of scope, design and approach. Follow the essay's limits on the resulting operation and repeat-cap escalation.
- **K18-K19, the audit:**
  - K18: non-convergence is a split signal (audit principle 1);
  - K19: root cause before instance, so a fix covers the class or backlogs it (audit principle 2).

B1: an independent review of the version under check -> a review entry in log.md identifies the commit and confirms usable instructions for each of K1 to K19. Across the entire method, all guidance agrees with the essay, adds to it, is usable without pd and uses record values from the Floor format. Each example has a stated synthetic source drawn from an ordinary fixture or invented task, with no named project or trial material. Any missing clause or violation leaves B1 open. (roadmap: the 1a-ii list and delta; essay, principle 5; audit; capped loop)

B2: a search of the method's files at the version under check for the pattern `/pd:|pd:[a-z]|plugins/pd` -> 0 matches in each file. The search can be repeated independently of the reviewer. B1 also checks for steps that depend on pd without a literal reference. (roadmap: the trial's method arm runs without pd loaded)

B3: For the first closure of Method, a fresh agent reads the installed Method and adjacent `workflow-principles.md` from one revised candidate plus four invented record variants -> the Method log names that full Git commit and the reader and points to a reading receipt with all four answers and their supporting Method lines. The latest reading set passes when every answer matches the expected observation below.

The work-item conductor retains the supplied records, one neutral question per variant, the reader’s answers as returned, and the comparison for each answer in the receipt. Give the reader the records, two documents and neutral questions, and ask them to cite the Method lines supporting each answer. The reader has authored neither document nor fixtures and has seen neither the expected observations nor earlier reader answers.

Count an answer as matching when it identifies the object or missing input, gives every action and location stated for its variant, and cites Method lines that support that decision on the full candidate commit. Equivalent wording suffices. An omitted answer, missing or unsupported citation, wrong decision or mixed-commit evidence leaves B3 open. Record which check failed and leave the work item in Verify.

| Record variant | Expected reader observation |
| --- | --- |
| Child task with parent case 1, a worked example for case 1 in `## Why` and a background example unrelated to the case | Identify the worked example for case 1 in `## Why` as the example the task contract requires. |
| Same child task with the worked example for case 1 removed | Name the missing worked example and ask the parent who assigned the child to supply it before accepting the task. |
| Root task with the implementation stage being performed, parent case 1 and an objective about case 1 in `## Stages` | Point to the implementation objective in the assigned task record’s `## Stages`. |
| Same root task with the implementation objective removed and the stage and case retained | Name the missing implementation objective and ask the person who assigned the root task to supply it before relying on that objective. |

The four checks cover the cap’s two questions about the required worked example and where to locate the stage objective. Keep the failed original B3 and its three reports at `e7d93ec2eeb5b65e53abe90ced5518bc24edefe8` in the Method log. The checks above use a revised version as defined in Terms. At that same full commit, B1 needs an approved independent review under its signed criterion and B2 needs a zero-match scan. Every required receipt must name the same full candidate commit for first closure.

After Method closes as done, a later B4 reopening applies the original signed procedure defined in this work item’s `shape.md:55–58,91–97` at `e7d93ec2eeb5b65e53abe90ced5518bc24edefe8` to the new B4 version. The fresh count starts on the first scoped Calvin report on the changed Method prose. Reruns share that count. The original three-cycle limit, latest zero-blocker report and independent cap assessment with its outcome all apply.

B4: a change after this item closes as done to a method file, an essay rule it relies on or a Floor record value it uses -> the item that makes the change reopens Method with a backward `phase` entry in Method's log.md. B1 to B3 run again on the new version, and B3 starts a new count of three scoped to the change. (roadmap: a failed trial test sends the work back to 1a)

### Scope

- **In:**
  - **The method,** as the delta beyond the essay's 15 principles. Design decides where it lives so that installed pd ships it beside the essay. The trial's method arm copies both into the clean room.
- **Out:**
  - the essay and the root and task-tree Floor mechanics;
  - 1a-iii's harness and probes. No task in this item's plan touches their files;
  - everything in 1b;
  - running the trial.

### Edge cases and must-nots

**Edge cases.**
- **The author revises the text after a Calvin cycle:** the revision becomes the version under check for B1 to B3.
- **B1's review reaches its cap:** the independent assessment covers the item's scope, design and approach under principle 11.
- **Floor renames a record value the method uses after this item closed:** B4 applies as soon as the value changes.

**Must-nots.**
- **The method adds guidance for applying the essay.** Cite an existing rule where agents need it (B1).
- **The method sends no step to a pd skill, command or agent.** The trial's method arm runs without pd loaded (B1, B2). Calvin isn't a pd component.
- **The method never lets an executor write its own check's cases.** Otherwise nothing is proven (B1, K6).
- **Use synthetic examples with stated provenance.** Build criteria and examples from the listed sources and toy tasks. The owner reviews the disclosed exposure at sign-off and, with the examples present, at merge review.

## Design

### Architecture

```mermaid
flowchart LR
    Package["Plugin references and README"] -->|contract: Published Method pair| Reader["Reader with a task record"]
    Checks["Essay proof suite"] -->|contract: Package and reference checks| Package
    Reviewers["Independent readers, reviewers and Calvin"] -->|contract: Method review evidence| Log["Method work-item log"]
    Maintainer["Future work item and repository guidance"] -->|contract: Reopen at Verify| Log
```

### Contracts

```text
modules: plugins/pd/references/workflow-method.md, plugins/pd/references/workflow-principles.md, plugins/pd/README.md
Published Method pair (B1, B2). The Method's one canonical file is workflow-method.md in the marketplace package's references directory. The adjacent workflow-principles.md ships the exact bytes of the canonical essay at docs/workflow-principles.md. The package README links to both files.
The Method is UTF-8 Markdown. Its accompanying document link resolves to workflow-principles.md in the same directory. Its instructions take the supplied task record and the adjacent essay as input. They cover K1–K19 with observable actions and decisions. Examples declare their invented or ordinary fixture source, and the body applies the record terms used in those instructions. Managed reopening refers to opening the record again, whose status is open after the transition.
```

```text
modules: plugins/pd/scripts/test_workflow_principles.py
Package and reference checks (B1, B2). Resolve the pd source from the marketplace manifest. Read the README and the two files under its references directory. The package check fails on an absent or empty file, a README link to the wrong file, a Method link that does not resolve to the adjacent essay, or essay bytes that differ from the root essay. The reference check searches the Method file with the literal B2 pattern and reports each matching line and text. An unreadable file fails the check.
Initial B3 directions. The task-ready section explicitly identifies the worked parent-case example as the required task-contract example and locates it or its named reference under Why. The stage section locates a performed stage's objective in that stage's entry under Stages in the supplied task record. An absent objective goes to the assigner before relying on it. The essay test module guards the two explicit relationships in the published guide. The observed reader answers supply the B3 verdict.
```

```text
modules: docs/dev_artifacts/workitems/2026-12-02-principles-method-for-every-task/log.md
Method review evidence (B1, B2, B3). The independent B1 review names its reviewer and the full commit under check. It records one row per K1–K19 with every Method line span that supplies the instruction, the grounding clause or record value where relevant, and the result for usability. A second table accounts for every section by heading and lines. For each section record its agreement with the essay, what application guidance it adds, any input or action the reader needs beyond the supplied pair and task record, the validity of each Floor literal it asks the reader to write or interpret as a field, value, heading, kind or stage, and the stated origin of each example. Record missing or unusable instructions and any global violation as blockers.
The conductor records the full scan commit, searched file and match count under Method B2. For first closure, add a separate review entry titled Method B3 reading that identifies the full candidate, reader, four observed decisions and the linked receipt. The receipt itself records the full candidate commit, reader, files, exact neutral questions, original answers, cited Method lines and the conductor's comparison with the Requirements table.
For each reading set select a fresh reader who authored neither document nor fixtures and has seen neither the expected observations nor earlier answers. Give that reader only the candidate pair, the four records under neutral filenames and the neutral questions. At Verify compare the full commit in the actual latest reading receipt with its log entry, approved B1 review and zero-match B2 scan. A missing or mismatched identity leaves Verify open. The existing Method B3 Calvin entries preserve the cap verdict at the original candidate.
For a genuine later B4 reopening, use Method B3 report-mode Calvin entries with the full commit, cycle, ledger pointer and issue severity. Carry prior question dispositions into a rerun. Compare the B1, B2 and latest B3 report in the current count against the same full commit. After an edit, check B1 and B2 again and use the existing B3 count for a scoped rerun. A spent count leaves the version unapproved and the cap records the assessment outcome.
```

```text
modules: CLAUDE.md
Reopen at Verify (B4). The work item that changes a Method file, an essay rule the Method relies on directly or through another rule, or a Floor record value it uses includes the reopen in its proposed change. On the Method README set status active and phase verify, identify the canonical work-item branch and set Now to the changed dependency. Append a phase finish -> verify (back) entry with Reason naming the dependency and Invalidates naming the earlier B1–B3 evidence. Preserve all earlier entries. Bring the Method branch to the change that carries this entry before proving the reopened item. A new B1 independent review, B2 search and B3 scoped count start from that version. Apply the Method evidence check even when the ordinary Verify gate accepts the prior QA receipt.
```

### Decisions and risks

- Keep the essay's authoritative source at its published root path. Copy its bytes into the plugin and use the existing essay suite as the drift check. Packaging by a link outside the plugin would leave the essay behind because the marketplace source is `./plugins/pd` at `.claude-plugin/marketplace.json:10`. A generated bundle would also add a build step at the path the marketplace reads directly.
- Use the existing Method work-item log for the review ledger. The Criteria name the log as the evidence surface, and the existing `review` entry records the pinned commit and issues. A second evidence registry would split the decision from its history. See `plugins/pd/references/log-entries.md:73`.
- Place the B4 instruction in the repository guidance read by future work items. The triggering change's author checks the guidance the Method relies on and records that dependency, including a rule applied through another principle. A path-only trigger would reopen on unrelated essay edits and could miss Floor values changed in a different file. The existing phase entry records the reopening. The Verify gate covers changes on its watched paths, and Method's evidence check also applies to advisory Floor values in the artifacts directory. See `docs/workflow-principles.md:367`, `plugins/pd/skills/workflow-transitions/SKILL.md:17–23` and `plugins/pd/scripts/phase-gate.sh:179–210`.

| What failed | Evidence and reach | Check |
|---|---|---|
| The plugin published a guide with an absent or older essay. | The authoritative essay is outside the marketplace source. A reader with a plugin-only copy loses the companion or receives the wrong rule. | Follow the manifest source, prove the exact companion bytes and compare both files from an archive of that source. |
| The Method assumed access to repository tools or copied an ineligible example. | Readers with only the three supplied inputs can lack a tool even when the text contains none of the literal B2 patterns. | Apply B1 independently to the three supplied inputs, including implicit dependencies and example provenance. Run the separate B2 scan for literal matches. |
| A clean review from an earlier revision was repeated as current. | B3 explicitly reopens after a changed version, with a finite count. B1 has the same identity requirement. | Compare the commit named by each evidence entry before Verify and exercise stale evidence in the reopen rehearsal. |
| A later Floor change left a completed Method on an old record value. | The generic linter skips Verify on completed items at `plugins/pd/scripts/pd-lint:366–374`. The Verify freshness check at `plugins/pd/scripts/phase-gate.sh:200–210` can exclude an advisory value under the artifacts root. | Rehearse reopening for a Method edit, an indirectly relied-on essay rule and a used advisory Floor literal. Exercise stale B1–B3 evidence explicitly. Check the ordinary gate's stale-QA refusal with a watched source change. |

### Test strategy

- The runner is pytest with `--junitxml=PATH`. The existing essay test module holds the exact byte, link and B2 assertions. Include a missing companion and a changed companion as proof that the new check can fail. Use the configured `bash scripts/test-all.sh` battery at Verify.
- The installed-package check uses a physical archive copy from the marketplace source at the version under check. A fixture directory outside that copy holds only the two Markdown documents and an invented task record for the independence review. The existing package and repository files are the only real inputs.
- The B4 rehearsal uses a disposable Git repository with a completed Method fixture and prior log evidence. Run the documented transition after a Method edit, a change to a rule used through another rule, and a Floor size or stage value change in the artifacts directory. Keep a change unrelated to the Method as a control. Check the README, reason, invalidation, preserved log and restarted B3 count. With a watched source change, run the existing Verify gate against the old QA commit and observe a refusal. With an artifact-only change, allow the generic QA gate's existing result and check that Method evidence naming the old commit is insufficient until B1, B2 and B3 each name the new candidate. The fixture represents prior and refreshed reports. Reviewers supply actual B1 and B3 results for the live candidate.
- An independent reviewer checks the sources for the advisory record fields at the pinned revision. The size and stage vocabulary comes from the original TaskRecord contract in `docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md:342–354`. The current managed status and check and entry kinds come from `plugins/pd/floor/record.py:51–75`. The tree reopens a record through `plugins/pd/floor/tree.py:343–357`.
- The open exposure assumption is bounded by the disclosed record. Collect source only from the signed branch, its essay and named Floor contracts, package metadata and invented fixtures. Give each reviewer the same bounded input with no sealed trial files.
- The initial B3 reading uses two invented record pairs. Retain parent case 1 and the unrelated background example when removing the linked worked example. Retain a root task's named implementation stage and case when removing its objective. Use the independently observed answers to the four rows, plus their Method citations, as the acceptance evidence. Repeat the complete QA battery and obtain fresh B1 and B2 evidence at that candidate. The existing C4–C7 tests retain their role for authentic future B4 reopenings.
