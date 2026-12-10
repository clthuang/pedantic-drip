# Retro: Apply Floor checks across the task tree

<!-- Drafted from the native pd:retro-facilitator review. The conductor checked the claims against the work-item log and pinned test receipts. -->

## Trigger

The Criteria cap at 2026-12-09 12:11 +08:00 deferred sign-off on B1–B12. The third Calvin review had three remaining clarifications about writer identity, child edits and redesign. The owner approved proceeding at 13:35 with the revised Criteria at `93e6e33a`. [Work-item log](log.md)

## Aims

Apply Floor to the task doing the work. Record tree changes and cap responses, require current independent proof from child completion through root merge, and report usage with measurement gaps across descendants. [Criteria](shape.md#requirements)

## Outcomes

- Eight tasks merged with independent proof. Their integrated replay exercised 177 distinct cases. [Task proof history](log.md)
- Verify found four source issues involving recorded evidence, check names, merge destinations and status fields. It also uncovered seven inherited hook regressions and 26 fixture import failures that appeared under full collection. The final battery passed all 1,885 pytest cases at `8232f70d`, with 342 installed legacy hook cases, 1,409 copied standalone cases and ten matching parity IDs. [Verify evidence](log.md)
- The native security review approved the signed shape and full branch diff with zero findings. The work-item token total is unknown. [Finish evidence](log.md)

## Reflections

The second Criteria cycle carried 13 earlier findings forward and added 11. The explicit dispositions for the third cycle pointed to existing Floor definitions and left three clarifications for the owner. Reviewers need the dispositions to distinguish an unresolved clause from a revised one. [Criteria review history](log.md)

Independent task runs exercised the new contracts. Full collection also exercised their interaction with the existing hooks and fixture modules. The Q2 replay retained all 26 failing case IDs and reproduced the wrong fixture binding only when the repository collected its other test modules. [QA evidence](log.md)

## Takeaways

- Exercise both successful and failed terminal delivery during a target lookup error. The checks added at `344d291d` and fixed at `8d7c2863` verify preserved receipts and exactly one observation after recovery. [Terminal recovery checks](../../../../plugins/pd/floor/tests/test_floor_tree_bindings.py#L604)
- Exercise module collection when checking fixture imports. The existing full battery catches changed fixture binding under repository-wide collection, and `8232f70d` binds Floor helpers during collection in the three affected files. [Full battery](../../../../scripts/test-all.sh) · [Fixture import](../../../../plugins/pd/floor/tests/test_floor_tree_bindings.py#L10)

## Actions

None.
