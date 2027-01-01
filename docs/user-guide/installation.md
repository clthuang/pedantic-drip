---
last-updated: '2026-12-15T13:03:35Z'
source-workitem: '2026-12-10-method-probes-gate-the-trial'
---

# Installation

## Prerequisites

| What you want to run | What you need |
| --- | --- |
| Native with Secretary in Codex | Codex, a Git checkout with a commit, Python 3.14 or newer in the client's shell and the [Secretary skill](#optional-secretary-pilot) linked to a complete pd plugin. You can skip `/pd:init`. |
| Full in Claude Code | Claude Code with the [pd plugin](#install), Git, Python 3.14 or newer as `python3`, `jq` for session context and `uv` for document previews. [Set up the project](#set-a-project-up) before creating a work item. |
| Dynamic Method | The assigned checkout, an open Floor task, installed Floor hooks, `floor_checks: on`, the authorized record writer and an independent reviewer who can submit results. Use `/pd:method` in Claude Code or a Secretary client that can verify all these capabilities and run Method. |

Native Codex also works directly without pd. The linked skill adds optional routing and recovery.

**Check Claude Code’s Python before installing.** Run `python3 --version` in the shell you use to launch Claude Code. If a project pins an older version, pd's hooks look for Python 3.14 or newer at `/opt/homebrew/bin/python3`, `/usr/local/bin/python3` and `/usr/bin/python3`, in that order. Scripts you run yourself, such as `pd-status`, still use the project's `python3`. The Floor guard uses the chosen executable to locate the target project for every `Write`, `Edit` and `NotebookEdit`. If the guard cannot start, Claude Code blocks these calls even when Floor is disabled.

### Optional

- The [Codex reviewer plugin](https://github.com/openai/codex-plugin-cc) gives Claude Code a reviewer for Contracts, Plan and Verify. Claude handles the review if Codex is missing, fails twice or is disabled by `**Codex reviewer: DISABLED**` in `CLAUDE.md`. The Codex Secretary skill has its own installation below.
- The [calvin skill](https://github.com/clthuang/calvin) challenges proposed criteria. Without it, `/pd:specify` asks whether you want to sign off anyway.
- CodeGraph lets the codebase explorer look up symbols, callers and call paths when the project has a `.codegraph/` index and the session has the MCP tool.
- Install and authenticate `gh` if Finish will open and merge a GitHub pull request.

## Optional Secretary pilot

Use a disposable Git checkout to try routing and recovery. Start at the project root with a complete copy of the pilot plugin. Keep the skill, commands, references and scripts together.

**In Codex**, set `PD` to the absolute directory containing the plugin’s `scripts/` folder. For a source checkout, that directory is `plugins/pd` inside the pd repository. Check both Python names and use an installed Python 3.14 or newer for the helper. The example uses `python3.14`. Leave any existing skill or symlink in place.

```bash
PD=/absolute/path/to/pd
python3 --version
python3.14 --version
mkdir -p .agents/skills
if [ ! -e .agents/skills/secretary ] && [ ! -L .agents/skills/secretary ]; then
  ln -s "$PD/codex/skills/secretary" .agents/skills/secretary
fi
python3.14 "$PD/scripts/pd-route" --installation "$PWD/.agents/skills/secretary/SKILL.md"
```

Check that the result reports version `1` and the same plugin directory. If either check fails, restore the complete installation and check the link before continuing. Open a fresh Codex session and type `$secretary --explain continue`.

**In Claude Code**, load the matching pd plugin and type `/pd:secretary --explain continue`. You can use the direct phase commands without the Codex link. See [Resume with Secretary](usage.md#resume-with-secretary) for a worked example.

To disable the pilot, remove only a link you created with `unlink .agents/skills/secretary`. In Claude Code, switch back to the previous plugin version. Keep your private continuations and project records.

## Install

In Claude Code, install the release channel with `#stable`.

```text
/plugin marketplace add clthuang/pedantic-drip#stable
/plugin install pd@pedantic-drip-marketplace
```

## Update

Update both the marketplace and the plugin in a terminal, then restart Claude Code.

```bash
claude plugin marketplace update pedantic-drip-marketplace
claude plugin update pd@pedantic-drip-marketplace
```

If you added the marketplace without `#stable`, it follows `main`. Check `claude plugin marketplace list` for `clthuang/pedantic-drip@stable`. To switch to releases, run `claude plugin marketplace remove pedantic-drip-marketplace` and repeat both [Install](#install) commands.

## Set a Project Up

For a new Full project, run `/pd:init` once in Claude Code. For an older pd project with `docs/features/` and no `sop: 1` in `.claude/pd.local.md`, run `/pd:adopt` instead.

Choose the project stage (`production` or `mvp`) and review the paths and QA commands in `.claude/pd.local.md`. The file also sets the artifacts root, base branch and budgets. Full workflow runs need `workflow_output_cap` and Verify needs a working `qa_battery`.

Review the proposed `.claude/settings.json` changes before accepting them.

- `worktree.baseRef: "head"` starts task worktrees from the work item's branch.
- `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` prevents nested agent launches.
- Allow rules for `git merge`, `git worktree` and the QA commands reduce permission prompts during goal runs.

`/pd:init` also creates the backlog and updates `.gitignore`. Review and commit the setup changes.

## Check It Works

1. Start a new Claude Code session in the project and ask for `pd_artifacts_root` and `pd_base_branch`. The session hook puts them in Claude's context.
2. From the project root, run the installed version's status script. Looking up the installation path avoids picking an older cached version.

   ```bash
   "$(jq -r '.plugins["pd@pedantic-drip-marketplace"][0].installPath' ~/.claude/plugins/installed_plugins.json)/scripts/pd-status"
   ```

Expect work items, plan progress, blockers and retrospectives due. An old-layout project gets a prompt to run `/pd:adopt`.
