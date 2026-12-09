# Retro: Amend the essay for one-agent tasks and capped loops

<!-- Written at finish when log.md records a retro trigger. Format: plugins/pd/references/doc-format.md. -->

## Trigger

The 2026-12-09 12:05 +08:00 Criteria cap deferred the response to a repeated cap on a parentless root for the owner's ruling. [Work-item log](log.md)

The PR review also sent the essay back to Verify twice, at 14:38 and 15:12 +08:00. The revised proof covered both terminology and the termination conditions. [Work-item log](log.md)

## Aims

Give one agent the task contract with parent-authored cases and an independent verdict. Route exhausted loops through independent assessment and a permitted operation while preserving decisions reserved for the owner. [Criteria](shape.md)

## Outcomes

- The owner chose independent full-redesign assessment for a repeated root cap. The conductor supplies the prior cap record, and the workflow applies one permitted operation after its invariants pass. [Owner decision](log.md)
- The two task merges at `714f8527` and `b97dad31` had matching red and green test blobs. All seven focused cases passed after the second merge. The in-place run produced no workflow journal and token use is unknown. [Task proof history](log.md)
- Independent Verify found that the essay still routed ordinary caps to a person. The strengthened C6 failed at `232fff57` and all seven focused cases passed at `e3407d97`. The full battery passed at the corrected commit, including 1,678 pytest cases. [Verify evidence](log.md)
- The PR review asked readers to be able to identify Calvin and the project's owner-reserved decisions from the essay. C3 and C6 failed at `c846564`; all seven focused cases and the full battery passed after the definitions at `1b99a7e`. [PR review and recheck](log.md)
- The second PR review identified two missing stopping conditions and an incorrect cross-reference. Five focused cases failed their new assertions at `b2a2f05`. The same test blob passed all seven at `fd359a4`, including the shared-budget and absent-operation cases. The full battery passed again at that commit. [PR warning and Verify](log.md)

## Reflections

The earlier C6 checked the explicit owner-decision route. A later sentence in principle 13 still assigned a person to every stop. Follow an ordinary cap across both principles to see where the instruction sends it. [Independent review](log.md)

## Takeaways

- Check every passage that routes a changed decision. C6 in `232fff57` rejects the unconditional referral and requires the human-judgment condition supplied by `e3407d97`. [C6](../../../../plugins/pd/scripts/test_workflow_principles.py#L91)

## Actions

None.
