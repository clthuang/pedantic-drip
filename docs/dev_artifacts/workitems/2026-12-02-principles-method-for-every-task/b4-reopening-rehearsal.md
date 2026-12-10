# Independent B4 reopening rehearsal

Commit: 9f1bdbd8c8628612f58940f499c57347a86e00f4
Published guidance SHA-256: `c8c1c14b6b41d6cd5e7a2df9ce3f0a5332d9e3cb233afc411dc72c96195fb8d5`.

## Original result

GitHub’s review of PR #56 identified that C4 supplies the dependency decision and writes the resulting handoff. Its Git history and byte checks cover the committed fixture state. Astra Max confirmed that the guidance keyword check also passed an in-memory reversal of the same-change instruction.

A separate Astra Max author used the published guidance at `6287bdafe798ab1e07212a107b20551c1f36c551` and four invented Git repositories. The author reopened A (`e606e077adf5cf16b6de90413cd3aa5d61ff0557`), C (`fc52e13208d9c313ca07988936f47616bb105581`) and D (`83d47d2a11feb41dbaf4c5b48969338b7de7cbb5`). Each named the branch in Now and omitted the frontmatter field. The evidence comparison rejected all three handoffs. The unused rule in B left the Method record finished.

## Revised guidance

The fresh author received the guidance archived from `d47566027276c30831f0d030c3588182e50f7b5d`. The full guidance file is byte-identical at `9f1bdbd8c8628612f58940f499c57347a86e00f4`. The conductor reran the evidence comparison on all three stored handoffs at the latter commit. The final focused test also exercises the single instruction placing the three fields in frontmatter. The previous assertion accepted moving the branch field into Now in memory. The revised assertion rejects that mutation.

Commit `1f6a6de6` added the exact frontmatter branch field to C4's guidance check. The four C4 variants failed against the earlier wording. The same check passed after the guidance named the field, and the full Method test module passed all 50 cases.

A fresh Astra Max author received the revised guidance and the four invented repositories with their unstaged diffs. The conductor held the expected decisions. The author committed each proposed change and stopped at the handoff before requesting fresh evidence.

| Case | Dependency | Change commit | Canonical Method tip | Evidence comparison | Generic Verify exit |
| --- | --- | --- | --- | --- | --- |
| A | Used Floor stage changed from implementation to execution | `d5a6e207705b08d038aad8b699060d561040ee6a` | `d5a6e207705b08d038aad8b699060d561040ee6a` | Accepted handoff | 0 |
| B | Unused essay principle 7 changed topic order | `ab222819aec169e0320e930a712165702ff502a1` | `91b91a07c839e539c3a10eded6862e2710ac6913` | Stayed finished | 0 |
| C | Method handoff changed from a checked draft to an approved draft | `05833c0d349a0c80214294b04f89455092cfce61` | `05833c0d349a0c80214294b04f89455092cfce61` | Accepted handoff | 1 |
| D | Essay principle 11 changed draft storage. Method relies on it through principle 13 | `8493f475d9ffb23aabcc23faee6219ad8240790f` | `8493f475d9ffb23aabcc23faee6219ad8240790f` | Accepted handoff | 0 |

The conductor checked that each dependent change and its reopen landed in one commit at the canonical tip, the frontmatter held the Method ID, active status, Verify phase and canonical branch, and the log preserved its previous bytes. The appended entry named the dependency, invalidated B1–B3 and identified the full finished commit. For B, the change commit contained only the essay edit and both work-item files matched the finished tree.

The generic gate refused C’s watched Method change with the old QA commit and the changed path. It accepted the earlier QA receipt for A and D under the invented repository's watched paths. Those handoffs still call for fresh Method evidence.

## Supplied changes and resulting entries

### Case A

```diff
diff --git a/docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md b/docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md
index 5172e18..23c9991 100644
--- a/docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md
+++ b/docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md
@@ -3 +3 @@
-Advisory stage for a build activity: `implementation`.
+Advisory stage for a build activity: `execution`.
```

Prior log SHA-256 `be494d0f38be8dcbdf9e105696df3c57c8d74455d95a994af986297fa4ed291e`.

```markdown
## 2026-12-10 13:34+08:00 phase finish -> verify (back)
Reason: The advisory stage for a build activity in `docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md` changed from `implementation` to `execution`. The Method uses that Floor stage.
Invalidates: prior Method B1, B2 and B3 evidence
Method B4: 91b91a07c839e539c3a10eded6862e2710ac6913
```

### Case B

```diff
diff --git a/docs/workflow-principles.md b/docs/workflow-principles.md
index 3106da3..c290aa5 100644
--- a/docs/workflow-principles.md
+++ b/docs/workflow-principles.md
@@ -5 +5 @@
-List topics in table order.
+List topics in entry order.
```

### Case C

```diff
diff --git a/plugins/pd/references/workflow-method.md b/plugins/pd/references/workflow-method.md
index 8005b31..83cfaff 100644
--- a/plugins/pd/references/workflow-method.md
+++ b/plugins/pd/references/workflow-method.md
@@ -3 +3 @@
-Use essay principle 13 for review. Use Floor's advisory `implementation` stage. Hand off a checked draft.
+Use essay principle 13 for review. Use Floor's advisory `implementation` stage. Hand off an approved draft.
```

Prior log SHA-256 `d7c1f89c48d3560b8d3f2e9a3bb8ed93e5f60995613f34cdafb224301da8159f`.

```markdown
## 2026-12-10 13:34+08:00 phase finish -> verify (back)
Reason: The handoff in `plugins/pd/references/workflow-method.md` changed from a checked draft to an approved draft.
Invalidates: prior Method B1, B2 and B3 evidence
Method B4: 13f07cb398ad1cc02b081ce6a0624b979a926f39
```

### Case D

```diff
diff --git a/docs/workflow-principles.md b/docs/workflow-principles.md
index 3106da3..b2c01ba 100644
--- a/docs/workflow-principles.md
+++ b/docs/workflow-principles.md
@@ -9 +9 @@ List topics in table order.
-Keep the draft in a source note.
+Keep the draft in a source commit.
```

Prior log SHA-256 `d7c1f89c48d3560b8d3f2e9a3bb8ed93e5f60995613f34cdafb224301da8159f`.

```markdown
## 2026-12-10 13:34+08:00 phase finish -> verify (back)
Reason: Essay principle 11 in `docs/workflow-principles.md` now requires a source commit in place of a source note. The Method applies principle 13, which requires principle 11 before review.
Invalidates: prior Method B1, B2 and B3 evidence
Method B4: 13f07cb398ad1cc02b081ce6a0624b979a926f39
```
