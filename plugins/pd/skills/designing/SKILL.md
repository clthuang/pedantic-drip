---
name: designing
description: "The Contracts stage's playbook — shape.md ## Design with its Architecture diagram, one contract block per module and the Test strategy, reviewed by the review call. Use when a work item is in phase design, or when writing or reviewing `## Design`."
---

# Designing

The Contracts stage (`phase: design`) removes one unknown: what crosses each boundary? It hands down `shape.md` `## Design`: documents only, no code. Shared mechanics: the `workflow-transitions` skill.

## Steps

1. **Phase entry** per `workflow-transitions`.
2. **Ground it:** dispatch `codebase-explorer` for the modules, patterns and callers the change touches. Its report is claims; check the ones the design rests on at file:line.
3. **Write `## Design`** in `shape.md` under the existing `## Requirements`, using `${CLAUDE_PLUGIN_ROOT}/templates/shape.md`. The bar is the checklist below.
4. **Review:** the review call per `${CLAUDE_PLUGIN_ROOT}/references/review-call.md`, with a versioned pointer to this skill's `## Review checklist` and references to `shape.md`, read access to the code, and the work item's open assumptions from `pd-status`. Commit the draft and each revision before dispatch, including joint reviews. Pin that commit. Up to three review-revise cycles:
   - **revise** for each blocker; a finding you can refute at file:line gets a `Rejects:` line instead, and only the user accepts it;
   - **re-review scoped** to the earlier findings and the edit that answered them (`pd-review-filter --range <reviewed commit>..HEAD` drops new findings outside the edit);
   - **the loop ends** at the first pass with no blocker, whatever its warnings say. Still open after the third: a `capped` entry, then ask the user.
5. **Exit check:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/phase-gate.sh design <work item dir>` (`## Design`, its mermaid diagram, `### Test strategy`, no duplicate contract block). Then phase exit per `workflow-transitions` (`phase design -> create-plan`).

**Entries this stage writes:** `review` (one per review call, with every finding as an issue line), `decision` (each user ruling, each accepted rejection), `capped` (at the cap), `phase`.

**Small mode** (`mode: small`): write `## Design` and `plan.md` in one sitting, then make one joint review call carrying this checklist and the `planning` skill's, over both artifacts; its cycles count once. Both phases are still recorded: run this stage's exit check and append `phase design -> create-plan`, then finish with the `planning` skill's exit.

## Review checklist

- **Architecture:** `### Architecture` holds one `mermaid` block of the modules, the data flowing between them, and a contract name on each edge. Every edge carries a contract and every contract sits on an edge; an edge without one is an unpinned seam. The diagram never restates a signature. Even a one-module change draws its module and its callers.
- **Contracts pinned once:** under `### Contracts`, one code block per module: its `modules:` line first (the paths it owns), then its interface (signatures, payload shapes, event names, config keys, migration steps), its errors and its invariants. Every interface appears in exactly one code block across `shape.md` and `plan.md`; prose links to it.
- **The expectations are reachable:** each `B<n>` in `## Requirements` is produced by some module's contract, through the contract surface a test can call.
- **Nothing unrequested:** the inverse of the line above. Every element of a contract block (module, interface, field, config key, error, invariant, abstraction) is needed: removing it would break a `B<n>`, a named edge case or must-not, an evidenced risk's mitigation, or a constraint cited at file:line or URL; anything else is cut. Compatibility code (a kept alias, a deprecated field, a dual read or write, a shim, a version flag, a fallback for an old format) is needed only for a public endpoint whose external consumers are shown by evidence: a published package, API or CLI, a route called from outside the repository, a file format other tools read, or a named consumer outside the repository. Otherwise the old path goes, and its callers move in the same change. Every new module path names the existing module it could have extended and why it couldn't, or that no existing code does that job.
- **Decisions with rationale:** per choice, what was decided, the alternatives rejected and why, the principle it serves (KISS, YAGNI, DRY, single responsibility), and its evidence: file:line, a documentation URL, or first-principles reasoning. A choice with no rejected alternative is a description, not a decision.
- **Risks, each with evidence:** a table of risk, blast radius and mitigation, written as if the work item had already failed. Each row names the contract or decision that broke and carries evidence, its own or its decision's: file:line, a documentation URL, a reproduced failure, or an input that would make a named `B<n>` fail; first-principles reasoning alone is not evidence. The mitigation is a test, a sharper contract, or the least code that removes the risk. A risk without evidence is a one-line note under the table, never a module, code path or test. A design spanning two or more files names its cross-file invariants (atomic commit, identity after a symbol moves, no new import cycle), each with the command that proves it.
- **Test strategy:** `### Test strategy` names the runner with its JUnit option (pytest `--junitxml=PATH`), where fixtures live, each fake and what it stands in for, and which real resources tests may touch (none unless named). A new code path beside an existing fallback needs a test asserting a fact true only on the new path; "no exception raised" holds on the fallback too.
- **One design, no contradictions:** no two parts of `## Design` (a decision, a contract block, a risk's mitigation, the diagram) state incompatible things; a decision that changes an interface changes it in its contract block, and a decision that rejects a `## Requirements` Scope In item moves it to Out in the same edit, with the user's sign-off as a `decision` entry.
- **No code:** the design is semantic and contract-level; nothing under the source paths changes in this stage.
- **Assumptions checked:** each open assumption handed in is confirmed or flagged, with file:line.
- **External output parsed:** each git or CLI output a contract parses names the input variants it was probed against, with the command and tool version (for refs: a same-named tag, a symbolic ref and a chain of them, a `/` in the name, a last line whose trailing field is empty).
- **Strict reply shapes have a parser:** a contract that pins an agent's reply as exact (the JSON object alone, a closed value set) names the code that parses it, or the Verify step that parses saved replies; with neither, it is pinned as its reader (the conductor) reads it.
- **Renames and store moves list their surfaces:** a rename or a store move (a file, config key or table moving where its state lives) lists every surface it touches, from a call-graph query of the changed symbol (`codegraph_explore`, or `codegraph explore` from a shell, when `.codegraph/` exists) plus a grep for each old name; the artifact records the query and grep commands with their hits (file:line), each marked a surface to change or history left as it is (a released CHANGELOG section, a done or abandoned work item, a retro, an archive; anything else, the open backlog and `[Unreleased]` included, is a surface). The reviewer re-runs the greps, and the query where its tools allow, and checks each recorded hit at file:line; a surface in its output that the list lacks is a blocker, and a disputed mark is a finding like any other.

A blocker is an item above that the design fails, or a `B<n>` it doesn't deliver, shown by a named input, call sequence or caller, or by the element at fault. A "what if" that names none of these is a note. Every finding cites file:line; a missing piece cites the `B<n>` or section it belongs to.
