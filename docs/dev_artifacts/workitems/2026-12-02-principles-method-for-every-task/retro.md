# Retro: One principle-based method every task follows, at any size

## Trigger

The work-item log records Criteria caps, the original Method B3 cap at 2026-12-10 10:59 +08, and the replacement Criteria cap at 11:14 +08. The owner-approved change moved the item from Verify back to Specify at 11:17 +08.

## Aims

Ship the Method with its adjacent essay, establish that a reader can use its instructions on the reviewed candidate, and preserve a way to reopen it when its dependencies change.

## Outcomes

- Task 1 packaged the guide and the byte-identical essay with eight proof cases at `94040943`.
- Task 2 demonstrated dependency handoff and exact evidence selection with 33 cases at the final post-merge replay. The local task merge is `f3b9c19a`. The independent disposable rehearsal used the real Verify gate and preserved the old QA receipt.
- The original live Calvin reviews found 18, 11 and 2 blockers. The final review and independent cap assessment pinned `e7d93ec2`. The replacement Criteria reports found 14, 7 and 1 blocker. The owner signed the narrowed criterion at digest `b8a53c28981b`, applied in `efeea447`.
- Task 3 made both references explicit and added two regression cases. The tests failed first at `6070b565`, passed at `b36ea48b`, and passed again after merge `2bd440f2`.
- Verify at `7c89dc0b219840f2cc3a086b3cc5e75c4be44a68` records approved B1 against all 19 clauses, a B2 scan with zero matches and four passing independent B3 readings. The same-candidate comparison identifies the original B3 failure in the retained history.
- The full QA battery passed at `7c89dc0b219840f2cc3a086b3cc5e75c4be44a68` with 1928 pytest cases. Codex Desktop interrupted the first run at this candidate during the standalone Floor replay. The complete retry and the earlier partial log are recorded in the work-item log.
- PR #56's review exposed a gap in C4's coverage. A fresh author put the branch in Now and the evidence comparison refused three dependent changes. The explicit frontmatter direction and its focused regression closed that gap. At `9f1bdbd8c8628612f58940f499c57347a86e00f4`, a fresh rehearsal produced three accepted handoffs and one correctly closed control. The revised full battery passed all 1,928 pytest cases.

## Reflections

The recurring clarity questions asked which record item or actor an instruction referred to. The final stage-objective question survived all three live reports. The narrow repair identified the actual record entry, assigned the missing input to its owner and provided an example directly linked to a parent case. The independent reader found both references when supplied and requested the missing references from the appropriate role.

The prospective replacement kept the failed original review and gave the two outstanding references explicit observations. A separate author retained the answer key until the fresh reader returned its own answers and Method citations. Verify compared the actual receipt’s commit with the log entry, B1 and B2. Future B4 reopenings use the original review procedure.

Three full battery attempts were interrupted while the reviewed Method was changing. The log records 131, 104 and 1,000 pytest passes before interruption at the corresponding candidates. These receipts drove the choice to run a complete battery at the candidate that passed the final reading and source checks.

## Takeaways

- Make a recurring reference question point to a named record location and an owner. Guide and C8–C9 checks in `b36ea48b`.
- Carry the original count across revisions, keep its cap result, and require an actual prior closure before a B4 restart. Repository guidance and tests in `65c39dda`.
- For the first-closure reading, withhold expected answers, retain the raw answers with the actual receipt commit, and compare the latest receipt with B1 and B2. Evidence design in `2b0b299f` and proof at `7c89dc0b219840f2cc3a086b3cc5e75c4be44a68`.

## Actions

- Use the recorded owner exposure and example review on the proposed Method PR head.
- Continue with the existing roadmap work item `method-probes-gate-the-trial` after Method merges.
