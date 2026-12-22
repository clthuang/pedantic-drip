---
description: Migrate an old-layout pd project — dry run, your review, then a pd-adopt branch
argument-hint: "[--workspace=<uuid>]"
---

# /pd:adopt

**Purpose:** the one-time migration of an old-layout pd project (a `features/` directory under the old artifacts root, `.meta.json` files and the entity registry) to the files-only layout (plan Part B §12, "An existing pd project").

**Scope:** only the repository the user named. Never run `pd-adopt` against a project the user didn't name, and never on your own initiative.

**Steps:**
1. **Confirm the target:** show the repository's path (`git rev-parse --show-toplevel`) and its current branch. Ask through AskUserQuestion: "Adopt this repository" or "Stop". Stop on anything but the first.
2. **Dry run first:** run `${CLAUDE_PLUGIN_ROOT}/scripts/pd-adopt`, without `--apply`. Pass `--workspace <uuid>` only when the user gave one. The dry run works in a throwaway worktree and changes nothing here. It prints its notes (`MAP BY HAND`, `MOVE BY HAND`, `RENAME BY HAND`, `NOT DONE`, `CHECK`, `UNCLASSIFIED`), one commit subject per step that changes something and the full diff. A refusal ends the command; relay it with its remedy. Both modes refuse a dirty tree, `sop: 1` already set, an existing `pd-adopt` branch, a gitignored `.claude/pd.local.md`, a non-empty registry `-wal` file, a tracked symlink out of the repository, an `artifacts_root` or config path that leads out of it, or a submodule in the old layout.
3. **Show the dry run:** the notes first, then `git diff --stat`'s summary from the output, then where to read the full diff. List the branches open now, for their owners: `git branch --no-merged <base branch>`.
4. **Ask for the user's review** through AskUserQuestion: "Apply on a pd-adopt branch" or "Stop". Apply only on that answer.
5. **Apply on the `pd-adopt` branch:** run `${CLAUDE_PLUGIN_ROOT}/scripts/pd-adopt --apply`. It creates `pd-adopt` from HEAD and commits each of plan §12's steps 0–8 that changes something, with `sop: 1` last; step 5 only prints notes. It builds the branch in a throwaway worktree too, and switches this repository to it only when every step has passed: after a failure nothing here has changed, so relay the error. The project's commit hooks don't run on these commits. Of the gitignored files it converts or clears away only pd's own state (`.meta.json`, `.review-history.md`, `.qa-gate*`, the generated backlog) and Finder's `.DS_Store`, and keeps the originals in `agent_sandbox/<date>/pd-adopt/originals/`. Any other stays where it is, as does everything in a directory ignored as a whole, and a note lists them. Then run `${CLAUDE_PLUGIN_ROOT}/scripts/pd-lint` on the branch, and show its result. For each lint error, show the user the file and line and ask what it should say, then commit the answers on `pd-adopt`. An error in something `pd-adopt` wrote is a pd bug: say so.
6. **Hand the branch over.** List the notes still to do by hand; the `MOVE BY HAND` commands run on their own branch, after `pd-adopt` is merged into it. The user reviews the branch with `git log -p <base branch>..pd-adopt` and merges it to the base branch themselves. Never merge, push or delete the branch.
