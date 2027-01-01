# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [9.2.1] - 2027-01-01

### Fixed

- When a project's `python3` is older than 3.14, pd's hooks use the one from Homebrew, `/usr/local/bin` or `/usr/bin` if it is new enough. When a project pinned a version that wasn't installed, pyenv ran macOS's Python 3.9, and the Floor guard crashed and blocked every Write and Edit. A refusal now names the Python that ran.
- `pd-method-probes` refuses to run on a Python older than 3.14, where the hooks would skip its launcher and write probe records to the real `~/.claude/pd`.

## [9.2.0] - 2026-12-23

### Changed

- The Stop gate counts each API response's tokens once. It used to add them again for every transcript line that repeats the response, so a count came out two to three and a half times too high. If you set `workitem_token_budget` from the old count, lower it: the same number is now two to three and a half times as loose. This repository's own budget goes from 50 million to 17 million.
- `research-fanout` and `rca-fanout` return `unanswered`, the agents that returned nothing or never started at the cap. A cause whose refuter was lost is kept with the new verdict `unchecked` instead of being dropped.
- The root-cause-analysis and brainstorming skills report each lost agent: a hypothesis as untested, a cause as unchecked and not a root cause until it's checked, a source or lens as not covered. The report template has the verdicts Untested and Unchecked.

### Fixed

- The Stop gate follows a transcript total that went down, so the next response is charged in full. It used to charge nothing until the total passed its old high.
- Session start says when `pd-status` failed, with its exit code and the command that shows the error. It used to look like a project with no items.

### Removed

- The Unicode guard hook (`pre-edit-unicode-guard`). It only warned on stderr, where neither Claude nor the user saw it.

## [9.1.0] - 2026-12-22

### Fixed

- `/pd:adopt` refuses a gitignored `.claude/pd.local.md` before it writes anything, and says how to fix the ignore rule. It used to stop half way on a new `pd-adopt` branch.
- `pd-adopt --apply` builds its branch in a throwaway worktree, so a failure changes nothing in the project. It keeps the originals of the gitignored state files it converts, and an earlier run's sandbox. The project's commit hooks no longer run on its commits.
- `pd-adopt` refuses an `artifacts_root` that leads out of the project. With an absolute path, even a dry run moved the project's files into its temporary copy and deleted them.
- `pd-adopt` no longer commits or moves gitignored documents, or anything in a directory ignored as a whole. It leaves them where they are and lists them.
- `pd-adopt` matches a registry project keyed by its number alone (`P001`) to its directory, so its work items keep their origin and the plan its recorded status.
- Legacy review entries keep the time in their heading, so `log.md` is in order.
- `pd-adopt` maps `superseded` to `abandoned` and keeps its reason in `log.md`, maps `in_progress` to `active`, and treats `archived` as no recorded status. It lists statuses on which `.meta.json` and the registry disagree.
- The dry run refuses a dirty tree and an existing `pd-adopt` branch, as `--apply` does.
- `pd-lint` asks for `shape.md` and `plan.md` on an unfinished legacy work item. It used to send you back to `/pd:adopt`, which refuses.
- `pd-adopt` removes the config fields of the retired memory system, UI server, backfill and doctor.

### Added

- `pd-adopt` lists files that only an unmerged branch has under the old directories, with the command that moves them, and old paths left in prose, code and ignore lines.
- `pd-lint` warns about work items left under `docs/features/` after adoption.

## [9.0.2] - 2026-12-18

### Changed

- GitHub CI compares the full validation suite with a parallel run on the same Python patch. It checks completed test cases, Method history and the installed and standalone Floor suites. The existing validation gate and release publisher remain in control.

## [9.0.1] - 2026-12-17

### Changed

- GitHub CI runs common checks on Ubuntu and divides the remaining Python tests among four parallel Ubuntu jobs. Edits limited to approved guides get a shorter PR check. Release PRs and all pushes to `main` keep full validation. Local checks still support macOS.

## [9.0.0] - 2026-12-16

### Upgrade

- **Check `python3 --version` before updating.** Use Python 3.14 or newer in the shell that launches Claude Code. The Floor guard checks the target project even when Floor is off. If the guard cannot start, file edits are blocked. See [installation](docs/user-guide/installation.md#prerequisites).
- **Update any scripts that call `pd-proof`.** The old `pd-proof first` and `pd-proof head` commands that accepted XML files are gone. Use `pd-proof run first <workitem-id> <task-number> <commit> <copy>` and `pd-proof run head <workitem-id> <task-number> <commit> <copy> --first <first-copy>`. The helper reads the command and report path from the task. For `green-only` tasks use just the head run without `--first`. See the [API reference](docs/technical/api-reference.md).

### Added

- The opt-in Secretary pilot adds read-only previews and local recovery across Native Codex, assigned Dynamic Method work and Full pd phases. Use `$secretary --explain continue` with the linked Codex skill or `/pd:secretary --explain continue` in Claude Code.
- `/pd:method` uses an existing Floor task with one builder, an independent reviewer and optional specialists. Handoffs reference the current record and evidence.
- [The workflow guide](docs/user-guide/usage.md) shows how to choose a workflow, pause after an edit and resume at the remaining check. Automatic routing stays off.
- `pd-method-probes` runs scripted and live checks for the Method guide. [Campaigns](docs/dev-guide/commands-reference.md#method-probe-campaigns) preserve previous failures and separate stand-ins from fresh sessions.
- `pd-review-prompt --references` gives reviewers versioned locations for checklists, stage bars and the return schema. New Verify runs pin the reviewed commit after the run marker.

- **Floor checks each task against its assignment.** Set `floor_checks: on` in a project's `.claude/pd.local.md` to enable checks.
  - **`floor-guard` hook:** pd registers it through a wrapper on SessionStart, PreToolUse, PostToolUse and PostToolUseFailure. If the guard cannot start, `Write`, `Edit` and `NotebookEdit` are blocked even in projects with Floor disabled. See [the Python prerequisite](docs/user-guide/installation.md#prerequisites).
  - **Start check:** no Write, Edit, NotebookEdit or writing Bash call runs until the active task's `task.md` has a why and a definition of done.
  - **Bash exemptions:** a Bash call gets a no-task read-only or merge-only exemption only when its whole text is plain (no quotes, `$`, comments or newlines).
  - **One task per call:** a task change can share a plain shell call with read-only commands and harmless redirections. Task changes support `git -C` and the read-safe Git global options.
  - **Done and merge:** `pd-floor done` sets a task done only after its checks pass, judged by agents who didn't edit the code. A merge of a root task into the base branch is refused until the task is done with no edit since. The floor also refuses merge-looking `gh api` calls and text after `xargs` that contains a git, gh or shell name, ANSI-C quoting, or a replace option with `merge`. This includes some harmless commands, such as `xargs git add`.
  - **Token use:** each task's token use is measured from the session transcripts and written into its record, with gaps stated rather than counted as zero. An unreadable transcript leaves token accounting incomplete for every task its session worked on.
  - **`pd-floor`:** `done`, `result`, `log`, `tokens` and `settings`.
  - **Managed task trees.** `pd-floor tree` enrolls a repository and manages root and child tasks. Completion attaches independent evidence to the exact checked commit. Parents integrate the current completed child work. Changes to that work reopen affected ancestors, and usage reports include each task's own, live-subtree and spent totals.

### Fixed

- Secretary gives each new operation a private claim. Another coordinator can inspect pending work and must confirm the original workers stopped and account for their effects before taking over.
- Method handoffs preserve the `Now` and `Links` headings when pasted text contains unusual line breaks.
- The Method probe runner returns a recorded refusal for malformed questions and file writes. A participant can correct the request in the same attempt, even after a restart.
- **The merger runs the recorded test command.** `pd-proof run` reads the task definition, runs the test at the requested commit and checks the JUnit report. An empty report fails the proof. A first run that already passes is flagged for Verify.

## [8.2.0] - 2026-11-29

### Changed

- **Finish reads the PR review before every merge.** Outside YOLO too, `/pd:finish-workitem` reads the PR's review comments once the checks pass and stops on an actionable one. Both paths merge with `--match-head-commit`, so a push after the review fails the merge instead of landing unreviewed.
- **A release publishes only after CI passes.** Publishing is now CI's `publish` job, which runs once `validate` has passed on the pushed commit, instead of a separate workflow racing CI.

### Fixed

- **Three skill and command descriptions were cut short.** An unquoted ` ##` in `description:` starts a YAML comment, so Claude saw only "…playbook — shape.md" for `designing` and `specifying`, and "…commit WIP, write" for `wrap-up`. The values are quoted, and `validate.sh` now errors on an unquoted ` #` in any skill, command or agent frontmatter value, continued and nested values included. Its description checks also read a quoted description without its quotes, so quoting no longer skips the length and third-person checks.

## [8.1.0] - 2026-11-27

### Added

- **`/pd:secretary` is the single entry point again.** After it creates a work item it offers a goal run to finish, so the `Stop` gate carries the work through every stage. `--stage mvp|production` and `--yolo` pass through to the item.
- **Stage: mvp or production.** A `stage:` config key (asked by `/pd:init`, default `production`) and a work item's `stage:` frontmatter, set with `pd-new --stage` or `/pd:secretary --stage`. At mvp only `risk: security` and `risk: migration` force standard depth, and reviewers block only on a failing expectation, lost or exposed data, or a security hole; everything else becomes a harden-later warning that lands on the backlog before finish. Moving an item from mvp to production past Criteria sends it back to Criteria; a done item's stage can't change.
- **YOLO mode.** `/pd:secretary --yolo` asks once, as a "Hard stop:" question, then the session decides for you: each decision is a `decision` entry with `Session:`, `Stage:`, `Pros/cons:`, `Trade-off:`, `Implications:` and `Premortem:`. A new `pd-yolo-guard` hook refuses any other question and the destructive commands (`gh pr merge`, a push to the base branch, force pushes, branch and foreign worktree deletes, `rm -r` outside `agent_sandbox/`, `reset --hard`, `clean`). `pd-yolo on|off|status` sets it per session. Under YOLO, finish opens the PR, waits with the new `pd-pr-checks`, answers check failures and review comments, and asks you before the merge.
- **A main-session read budget.** With `main_read_budget` set, the new `pd-read-budget` hook refuses the main session's read calls past the budget in one turn and points at `pd:codebase-explorer`, so research runs in cheaper agents; subagents are never limited.

### Changed

- **A release names its bump.** `scripts/release-pr.sh` requires `patch`, `minor` or `major` and no longer defaults to `patch`; the bump follows semver.

- **Reviewers name the stage they applied.** `pd-review-prompt` builds the review prompt with its `Stage:` line and the stage's bar, the review schema gains `stage`, and `verify-change` takes the stage. The reviewer agents' third severity is `note`, in place of `suggestion`.
- **The `Stop` gate holds brainstorm and RCA goals** until they are promoted, and the gate resets the read budget's counter each turn.

## [8.0.4] - 2026-11-15

### Changed

- **The `advisor` runs on Fable.** Its frontmatter sets `model: fable` in place of `sonnet`. `research-fanout` dispatches `pd:advisor` without a model, so the frontmatter decides, and an advisor's output is judgment work.

## [8.0.3] - 2026-11-05

### Added

- **`pd-worktrees` lists and removes a work item's task worktrees.** It removes the clean and gone ones and the stray `worktree-wf_*` branches that lose no commit, never forcing, unlocking or deleting a task branch. Shared worktree parsing moved into `pd_common`.

### Changed

- **The `codebase-explorer` asks CodeGraph first.** It falls back to Glob, Grep and Read when CodeGraph is unavailable, and reports how it searched in `search`. A design or plan that renames something or moves a store lists its surfaces from a call-graph query plus a grep for each old name (backlog #078).
- **The commit guard sees wrapped commits.** `commit_target.py` finds a `git commit` behind `timeout`, `sudo`, `env`, `nice`, `stdbuf` and the other wrappers, and inside `bash -c` scripts at any depth; a bare trailing `--` after `git checkout <branch>` reads as the switch.
- **Two more review checklist lines.** Designing's checklist asks for one design with no contradictions between its decisions, contract blocks, risks and diagram. Planning's asks that a claim of absence ("no caller left") name the search that would find a counterexample, and its scope.

## [8.0.2] - 2026-11-02

### Added

- **The conductor offers a goal run once the plan is approved.** The planning stage's exit asks whether to run the work item to `finish` as a goal run; on yes, the conductor writes the `goal:` line. Before, nothing offered one, so a goal run started only when the user asked.

### Changed

- **The `Stop` gate drives goal runs; pd prints no `/goal` command.** The gate arms as soon as the `goal:` line is committed and holds every stop from then on (it yields only while a workflow or subagent runs in the background), so the user never got the prompt back to type the printed `/goal`.
- **A work item's title is a name of at most 80 characters.** `pd-new` refuses a longer one, and `/pd:create-workitem` keeps a longer request verbatim, quoted line by line, as `log.md`'s first `note` entry. Before, the whole request became the title and heading (about 500 characters in the bake-off probe).

### Fixed

- **The commit reminder judges the branch the commit lands on.** `pre-commit-guard` read the branch before the command ran, so `git checkout -b workitem/<id> main && git commit`, as every new work item does, drew "Committing directly to 'main'", while `git checkout main && git commit` from a work item branch drew nothing. It also took the text `git commit` in a grep pattern or a quoted string for a commit. It now shares `pd-commit-lint`'s shell-word parser (`hooks/lib/commit_target.py`), which also follows a `git checkout` or `git switch` earlier in the command, in the same repository.
- **`pd-commit-lint` lints commits it used to miss.** Its parser ignored a `git commit` after a newline or inside `if …; then`, and gave up on any command whose heredoc held an apostrophe, such as a commit message saying "don't", so `pd-lint --staged` never ran on those commits. A comment line, or an arithmetic `$((1<<2))` read as a heredoc, before the commit also hid it. The parser also reads a heredoc inside `"$( … )"`, Claude Code's usual commit form, so a `"` in the message doesn't hide the commit. The shared parser drops comments and heredoc bodies, treats newlines as separators and skips a leading `if`, `then` or `!`.
- **The merger never moves the main checkout.** It ran a task's HEAD by checking it out in the main checkout, detaching the conductor's working tree for a few seconds. Every run before the merge now goes in a detached worktree under `agent_sandbox/`. It also lost the first commit's JUnit when it removed that worktree: it now copies each run's JUnit into `agent_sandbox/junit/task-<n>-<first|head>.xml`, and its `reason` names each run with its result and first failure message.
- **A cost overrun counts at finish without a goal run.** `retro_triggers` read the original budget only from a goal's first `run` entry, so a work item that spent 3,070,148 tokens against a 50,000 budget passed finish with "No retro trigger". The `metrics` entry now records the gate's original budget as `Budget: workitem_token_budget=<n|unset>`, and `retro_triggers` reads it there too.
- **Finish removes task worktrees before deleting their branches.** `git branch -d` refuses a branch a leftover `.claude/worktrees/` worktree has checked out.
- **A retro on a post-merge defect reads the merge commit.** The work item's branch is deleted by then, so `retrospecting` uses `<merge>^1..<merge>^2`.

## [8.0.1] - 2026-10-21

### Fixed

- **A finished roadmap plan reads `done`.** `pd-status` lists an active plan as `done` once every roadmap entry is done or dropped, since `pd-lint` keeps `done` out of a roadmap plan's `status:`; session start leaves such plans out, rows and roadmap lines alike, instead of listing them as active work in every session.

## [8.0.0] - 2026-10-19

### Changed

- **Breaking: the "feature" item is now a "work item".** pd tracks bug fixes, chores and docs changes in the same item, so the name no longer presumes product work. Every user-facing name moves:

  | pd 7 | pd 8 |
  |---|---|
  | `/pd:create-feature`, `/pd:finish-feature`, `/pd:abandon-feature` | `/pd:create-workitem`, `/pd:finish-workitem`, `/pd:abandon-workitem` |
  | `--feature=<id>` | `--workitem=<id>` |
  | `pd-new feature` | `pd-new workitem` |
  | `<artifacts root>/features/<id>/`, `type: feature` | `<artifacts root>/workitems/<id>/`, `type: workitem` |
  | branch `feature/<id>` | branch `workitem/<id>` |
  | roadmap item `feature: features/<id>` | `workitem: workitems/<id>` |
  | config `small_feature_tasks`, `feature_token_budget` | `small_workitem_tasks`, `workitem_token_budget` |
  | log line `Budget: feature_token_budget=` | `Budget: workitem_token_budget=` |
  | workflow argument `feature_id`; doc key `source-feature:` | `workitem_id`; `source-workitem:` |

  **An adopted project migrates by hand:** `git mv` the `features/` directory to `workitems/`, set each item's `type: workitem`, rename the two config keys, the `Budget:` lines, any `features/` path in a `## Now` line or roadmap, and any open item's branch (`git branch -m feature/<id> workitem/<id>`, and its `branch:` line). pd reads neither old name, so until then an adopted project that still has either one gets a `pd-lint` error, a `Migrate` section at the top of `pd-status` and a session-start warning. `/pd:adopt` writes the new names, also when the artifacts root is already `docs/dev_artifacts`, and prints a `git branch -m` line for each open item whose old branch exists.
- **The security reviewer applies Anthropic's security-review criteria.** `pd:security-reviewer` now reads `references/security-review.md` for its categories, severity and confidence scoring and its false-positive filtering, and reports only findings at confidence 8/10 or higher. It drops its generic checklist and the rule to verify a claim with WebSearch or Context7, tools a reviewer doesn't have.
- **Brainstorming offers the `data-science` lens,** and each advisor's brief carries the brainstorming base directory, so the domain advisors find their reference files in an installed plugin, not only in the pd repository. `data-science-analysis` becomes a standalone assessment; it no longer describes a brainstorming step that was removed.
- **The roadmap template is the format spec brainstorming points to:** `templates/plan-roadmap.md` lists the item kinds (`planned:`, `workitem:`, `dropped:` with `reason:`, and `after:`) instead of pointing at `doc-format.md`, which never described them, and brainstorming's several-work-items step links it.
- **`updating-docs` passes the documentation agents what they expect:** the content of `references/doc-schema.md`, and `/pd:generate-docs`'s mode and tier timestamps.

### Removed

- **Promptimize:** the `promptimize` skill, the `/pd:promptimize` and `/pd:refresh-prompt-guidelines` commands, `batch-promptimize.sh`, its content test and the edit reminder. No local session from 2026-09-18 to 2026-10-19 ran them, the rubric scored against the component style thin pd replaced, and `validate.sh` already covers part of it.
- **Brainstorming domain skills:** `structured-problem-solving`, `crypto-analysis` and `game-design`, with the crypto and game-design advisors. No stage loaded them since the brainstorming rewrite; `data-science-analysis` stays.
- **Leftovers:** `test-worktree-dispatch.sh` (git commands for the retired `.pd-worktrees/` dispatch), and unused fixtures, templates and an empty migration marker.

### Security

- **`pre-commit-guard` no longer approves Bash commands.** It answered `permissionDecision: "allow"` on every Bash call, and a PreToolUse `allow` skips the user's permission prompt, so installing pd auto-approved every Bash command no settings deny or ask rule covered. It now prints nothing on pass-through, and its two commit reminders (a commit to `main`/`master`; run the tests) reach Claude as `additionalContext`, with no permission decision.

## [7.0.11] - 2026-10-18

### Changed

- **`/pd:adopt` maps `promoted` and `analyzed` to `abandoned`.** A promoted brainstorm or an analyzed rca isn't done, so it isn't labelled `done`; before, both were left for the user to map by hand, and `pd-lint` failed on them after apply.
- **An abandoned legacy feature no longer asks to be converted.** `pd-lint` and `/pd:adopt` told every legacy feature not `done` to convert before work resumes; abandoned work won't resume.

## [7.0.10] - 2026-10-18

### Changed

- **A release needs a green `main`.** `scripts/release-pr.sh` refuses unless CI's run for the `main` commit being released passed, so a red `main` blocks the next release instead of shipping in it.
- **Verify's args fit inline.** `verify-change` takes `log`, the feature's `log.md`, and its reviewer reads each task's `case_map` from the `run implement-tasks` entries, instead of the conductor inlining every task's proofs (5 KB in the bake-off). The conductor can launch `pd:verify-change` by name instead of a generated copy (bake-off F7).
- **The risk-tag question quotes the hits.** When a risk signal has no matching tag, Verify's question to the user quotes each hit verbatim with its file:line, never a summary of what it might mean (bake-off F8).
- **The `Stop` gate yields on what Claude Code actually sends.** Captured `Stop` input shows background entries as `{type: workflow|subagent|shell, status: running}`, and a finished task leaves the list; the gate now yields on exactly a running workflow or subagent.

### Fixed

- **`/pd:adopt` runs to the end on pedantic-drip, and its backlog passes `pd-lint`.** The dry run crashed on registry rows whose metadata is JSON-encoded twice (117 here) and on a tracked sidecar directory (`.qa-gate/`); both are now handled. The backlog export wrote line forms its own `pd-lint` rejects: an `active` row is now open work, a promoted row with no feature is `promoted → (no feature recorded): <title>`, and any other closed status is `dropped: closed as <status> in the registry, with no feature: <title>`.
- **The reminder on commits to `main` also covers `git -C <dir> commit` and `git -c <key>=<value> commit`.** `pre-commit-guard` matched only `git commit`, so a commit run with those options never got the protected-branch reminder. A quoted `-C` path containing spaces still isn't matched.

## [7.0.9] - 2026-10-18

### Changed

- **Releases go through a PR, and installs follow a `stable` branch.** `main` is the trunk: every change reaches it through a PR, and rulesets require the `validate` check. `scripts/release-pr.sh [patch|minor|major]` opens the release PR (the version bump and the CHANGELOG promotion). Merging it lets the Publish workflow tag the release and fast-forward `stable`. Add the marketplace as `clthuang/pedantic-drip#stable` to get released versions only; an existing one has to be removed and added again. `release.sh`, `release.yml`, the `develop` branch and `-dev` versions are gone, and `plugin.json` holds the only version.
- **`/pd:finish-feature` merges through a PR when the base branch requires one.** When the base branch's rules require a pull request, the finish pushes the branch, opens the PR, waits for its checks and merges it, instead of a local merge the remote would refuse.
- **Verify's later QA runs re-check carried issues** (shipped in 7.0.8, left out of its notes). Run 2 and later re-check each issue of the last run before keeping it, re-running a `QX` warning's command, so a fixed warning isn't echoed back to you.

## [7.0.8] - 2026-10-17

### Changed

- **The risk scan skips pd's own records and test code.** Every run entry writes `Tokens:` into the feature's `log.md`, and error-case tests carry `Permission denied`; both raised a false security signal on the bake-off feature. Everything else is still scanned, migration directories included.
- **Configured directories are matched however they're spelled.** `./src/` or `docs/../records` never matched git's `src/x` paths, so `phase-gate verify` passed with source changed since the QA commit, and the isolation and risk scans missed their directories. One helper, `pd_common.dir_prefix`, normalizes them.

## [7.0.7] - 2026-10-17

### Changed

- **Verify's loop runs only on what can be fixed.** The loop runs on blockers alone. QA's `ran` keeps the battery lines: a failing battery command becomes blocker `QB<n>`, and a failing check QA put in `ran` beside them becomes warning `QX<n>`, which reaches you without starting a cycle. QA's own issues (lint, probes) keep the severity QA gives them. A contract-pinned `pd-lint --isolation` error kept the bake-off's QA failing, so two fix cycles ran with no open blocker (bake-off F5).
- **The fixer changes code and tests only.** A fix that needs a criteria or contract change goes to the user as a rejection naming the change; a removal a contract asks for does too. Accepting one moves the feature back to `specify` or `design`. In the bake-off, a fixer extended signed criterion B36 while fixing a warning (F6).

## [7.0.6] - 2026-10-17

### Changed

- **`implement-tasks` passes each task as a pointer, not its block.** The executor reads `#### Task n` from the committed `plan.md` in its worktree, after the terms under `## Plan` above `### Wave 1` that every task shares (express: `shape.md` `## Requirements`, with `plan: null`). Five tasks' blocks made 31 KB of args, too much for the conductor to pass inline; the bake-off's conductor launched a generated script copy instead (bake-off findings F1, F2).

## [7.0.5] - 2026-10-16

### Changed

- **The design checklist asks for nothing unrequested and for evidence behind every risk.** Every contract element traces to a `B<n>`, an edge case or must-not, an evidenced risk row, or a cited constraint; a new module names the existing one it couldn't extend. Risks are written as if the feature had failed, and a risk without evidence (file:line, a documentation URL, a reproduced failure, or an input that breaks a `B<n>`) is a note, never code.
- **Each stage's checklist ends with its blocker bar:** at Contracts and Plan, a failed checklist item or an undelivered `B<n>`, shown by a named input or the element at fault; a "what if" naming neither is a note. Verify's bar adds a removal: code no contract asks for, or compatibility code with no external consumer in evidence, even where a contract asks for it. The bar travels with the checklist, so a reviewer dispatched directly applies it too.
- **No backward compatibility without external consumers.** A compatibility criterion, contract element or code path (an alias, a deprecated field, a dual read or write, a shim, a version flag) needs evidence of a public endpoint with external consumers; otherwise the old path goes and its callers move. Stated in specifying, designing, the implementer and verifying.
- **Verify fixes a removal finding by deleting code, with no new test;** QA checks the deletion. Plan §A2 designed this path, but `verify-change` never had it.

### Fixed

- **The fallback reviewers return the pinned schema.** `design-reviewer`, `plan-reviewer` and `code-quality-reviewer` each defined a private output format, a `suggestion` severity and their own blocker rule; they now return the JSON the prompt pins, or the review call's schema from `workflow-results.md` when dispatched directly. `design-reviewer` and `plan-reviewer` also lose private checklists that conflicted with the stage checklists (a mandatory Prior Art Research section, Why-this-item rules). Their unread `backward_to` fields and iteration rules are gone, and `workflow-results.md` states that `approved` needs no blocker.

- **`pd-html` no longer warns on a backtick between `<code>`, `<kbd>` or `<samp>` tags,** where it is meant literally.
- **`pd-html` reads tags by CommonMark's own grammar** (markdown-it's), so a stray quote in an unquoted attribute can't carry later markup through unescaped.
- **`pd-html` cards survive a code span wrapped across the lead line or a backtick inside an HTML attribute;** only a line a code span runs into or out of stays text.
- **`pd-html` warns on a split code span with an escape between the halves** (`` `grep 'a `\*`' f` ``), and a `&#10;` entity no longer shifts warning line numbers.

## [7.0.4] - 2026-10-16

### Added

- **`pd-html` warns on markdown that renders garbled,** naming the line: an unpaired backtick, a quoted string whose inner backtick split a code span in two (a regex or shell command in single backticks), and a backtick left unpaired in a table cell, usually a `|` inside backticks. It reads the CommonMark parser's tokens, so fences, indented code, HTML, lists, entities and frontmatter don't raise false alarms, and each warning names the line it is on. The conductor fixes each warning before showing a page; `references/doc-format.md` gives the authoring rules.

### Fixed

- **`pd-html` shows placeholders.** A bare `<path>` or `<feature id>` parsed as an HTML tag and vanished from the page. A tag now stays HTML only when it names a common HTML element (`pd-html`'s list) and, unless void, the document closes it; anything else renders as text, in HTML blocks too. A tag is read whole, quoted attributes included, so text inside an attribute never becomes markup.
- **`pd-html` expectation cards** are built from the parser's paragraphs: a longer fence holding a `B<n>:` line stays code, a double-backtick span keeps its arrow, a lead line stays a paragraph, reference links resolve, cards keep their blockquote or list, and a code span running across lines is never cut into a card.
- **`cleanup-stale-versions`'s header** said it deleted older versions; it deletes every version but the active one and those in use. `scripts/rename-to-pd.sh` no longer names the deleted sync-cache hook.
- **Two garbled code spans in pd's own docs** (`references/risk-patterns.md`, `skills/verifying/SKILL.md`) used a backslash to escape a backtick inside a code span.

## [7.0.3] - 2026-10-16

### Changed

- **Long content opens in the browser.** When the user must read more than about half a terminal (20 lines) to answer a question, such as a long `shape.md` at the criteria sign-off, the conductor renders it with `pd-html.py --open` and keeps the question's preview to a summary; the terminal cuts longer previews. Shorter content stays in the question (`workflow-transitions`).
- **`pd-html` renders expectations as cards.** A run of `B<n>: <input> -> <outcome>` lines was one paragraph, since Markdown joins consecutive lines; each now renders as its own card, with the id, the input and the outcome on separate lines, anchored as `#B<n>`.

### Fixed

- **`cleanup-stale-versions` no longer deletes a version a running session uses.** It skips a cached version whose `.in_use/<pid>` marker names a live process, so updating pd while another session runs no longer removes that session's hooks and scripts.

## [7.0.2] - 2026-10-16

### Removed

- **`sync-cache`: the SessionStart hook, its script and `/pd:sync-cache`.** A session started in this repository's main checkout copied the checked-out branch's plugin over the installed copy, so the installed pd stopped being the GitHub release. The installed copy now changes only through a release. To try local changes, run `claude --plugin-dir plugins/pd`, which loads this checkout's plugin in place of the installed one for that session. `common.sh` loses `may_publish_plugin_cache`, and the hook tests no longer publish into the plugin cache under `$HOME`.

## [7.0.1] - 2026-10-16

### Changed

- **The README describes thin pd.** The seven stages, the three depths, `/pd:init` and `/pd:adopt`, the current commands and where state lives, with a simplified workflow diagram; `docs/workflow-canonical.mmd` stays the full reference. `plugins/pd/README.md` now gives the old-layout test as `docs/features/` without `sop: 1`, and adds the marketplace from GitHub.

## [7.0.0] - 2026-10-15

### Changed

- **Thin pd: state lives in committed files.** A feature is a folder under `{pd_artifacts_root}` whose `README.md` frontmatter carries its status and phase, with `shape.md`, `plan.md` and an append-only `log.md` beside it. Skills, agents and commands run on Claude Code's native features: plugin workflows, worktree isolation, hooks and `/goal`.
- **The stages run as workflows.** `implement-tasks` (one implementer per plan task, each in its own worktree, landed by the `merger` after a `pd-proof` check, with up to three fix cycles), `verify-change` (the review call beside QA, then up to three fix cycles), `research-fanout` and `rca-fanout`.

### Added

- **Scripts** (stdlib Python, each with `--self-test`): `pd-lint` (the artifact checker, and the commit hook's `--staged` mode), `pd-proof` (tests-first proof from JUnit XML), `pd-new`, `pd-status`, `pd-init`, `pd-adopt` (migrates an old-layout project, dry run by default), `pd-review-filter` and `pd-html`.
- **Hooks:** `pd-session-start` (status, and the `{pd_*}` values), `pd-stop-gate` (token charging and the `/goal` gate), `pd-commit-lint` and `pd-agent-write-guard`.
- **Commands:** `/pd:init` and `/pd:adopt`.

### Removed

- **The entity registry** (`entities.db`) and every MCP server, the engine, the UI server and Kanban board, YOLO mode, `/pd:doctor`, `.meta.json` state files, and the skills, agents, commands and hooks that served them. An old-layout project (`docs/features/` without `sop: 1`) is told to run `/pd:adopt`; until then `pd-lint` leaves it alone.

## [6.0.0] - 2026-07-25

### Removed

- **Doctor sheds the dual-truth era: 10 checks + 10 fix fns retired, healthy workspace = 0 warnings (feature 133, P004 cluster 6)** — `CHECK_ORDER` lands at **10** (19 → briefly 20 with the new marker check → 10 in task 3's one atomic sweep): the ten retirees (`check_feature_status`, `check_workflow_phase`, `check_brainstorm_status`, `check_backlog_status`, `check_branch_consistency`, `check_entity_orphans`, `check_workspace_uuid_consistency`, `check_unknown_workspace_orphans`, `check_audit_counter_write_path`, `check_audit_emit_failed_count`) all policed either .meta.json↔DB dual-truth drift (dead since 126-128 made the DB sole truth and 127 locked the projection read-only), the pre-108/118 identity era, or an inert audit counter (132 deleted its increment path) — the PRD's "12" = these 10 + 2 already shipped at 131/129. TEN `_fix` fns + the orphaned helper `_read_workspace_json_file_uuid` retire with them (D2's RETIRE table = 11 entries; def-diff verified 10 fns + 7 survivors = the old 17), `_SAFE_PATTERNS` pruned with first-match-wins order pinned by a synthetic-overlap regression (the old order-pin test was proven order-INSENSITIVE by mutation), `META_JSON_WRITER_ALLOWLIST` 4→2 and its unenumerated sibling `BACKLOG_MD_WRITER_ALLOWLIST` 2→1, ~1,600 lines of test surface partitioned by SYMBOL against the retire/survive table (the by-symbol rule saved a 12th survivor test sitting past the enumerated :594 fence, and the contract's `test_check_audit_counter_write_path.py` deletion entry proved PHANTOM — the file never existed in any commit). RETAINED: `check_referential_integrity`, `check_missed_cascade`, and the seven non-dual-truth checks, all byte-untouched. ADDED: `check_v2_cutover_window` — reads 132's cutover marker via the WRITER's own path fns (lazy in-function import; fields read as written, expiry never recomputed; non-string `old_file` hardened into the malformed branch red-first at the battery), four pinned states (no marker → silent; fresh → info naming expiry; past-expiry + v1 file present → warning; malformed → warning), registered LAST and deliberately NOT in `_ENTITY_DB_CHECKS` (runs even DB-less). Carry-forwards: `reconcile_check` threads `workspace_uuid` through all three layers (additive-optional; the two other drift callers byte-identical) and `export_entities_json` gains a workspace filter (DB method only, parameterized, AND-composition mutation-verified). test_schema_v2's guard premise re-scoped from the dead "ships-dark until cutover" to the live sanctioned-importers contract (`TestSchemaV2ShipsDark`→`TestSchemaV2SanctionedImporters`, teeth byte-identical). SC1 is the PRD's headline made executable: a hermetic healthy workspace now reports **0 errors + 0 warnings** through the real orchestrator, non-vacuity proven by TWO cross-family fault controls (the prior healthy-project test asserted the always-true `total_issues >= 0`). Suite 3947 → **3864** (−107 retired tests per-file reconciled, +24 added incl. 11 mutation-verified deepener tests); hooks 67/67; validate 0 errors; doctor docs re-counted 21/19→10 with the CHECK_ORDER position literal de-numbered (kills that drift class). Battery approved ×3 with ZERO blockers (quality's 4 dead-import warning + security's type-gap suggestion absorbed in-gate); 18 artifact-phase blockers / 14 review rounds entering implement (tasks lane closed at cap; the relevance gate caught SC7's own gate-grep colliding with ~9 unenumerated matches — the 4th recurrence of the grep-exception class, closed with a four-class exception enumeration); backlog #087 filed (pre-existing `check_missed_cascade` silent `sqlite3.Error` swallow, surfaced by the deepener).

### Added

- **v1→v2 rebuild tool + live dual-write: the cutover machinery lands (feature 132, P004 cluster 5)** — new `entity_registry/rebuild_tool.py` (CLI: `--staging-only`/`--swap`/`--report-dir`/`--marker-dir`) builds a fresh v2-generation DB by REPLAYING the v1 migration chain 1→19 (exact live DDL by construction), selectively seeding the v2 event core (events + views + 122's vocab triggers, active from birth — NOT a wholesale bootstrap_v2, whose IF-NOT-EXISTS would silently skip chain-shaped tables), then stamping `schema_generation='v2'` (+ #062's schema_version upsert); `_migrate()` gains the generation guard making every later open a no-op on v2 files (phantom-migration-20 probed, v1 positive-controlled). Backfill imports the live census with fresh uuid7 re-mint + ONE atomic old→new remap (old uuid preserved in the entity_created payload), per-entity ascending domain-timestamp event streams (so MAX(uuid) latest-per-axis resolves to the latest domain event), dedup/normalization as LISTED report anomalies — never silent skips — a counts+checksum report (committed summary carries COUNTS ONLY), a pre-import vocab diff that aborts with ZERO writes on mismatch, per-kind×workspace `sequences` seeding at census max, and a WAL-safe rename swap (checkpoint both sides; old file chmod a-w + dated marker; the live DB is untouched except via explicit `--swap`). Post-cutover live writes DUAL-WRITE v2 events fail-closed: `_emit_v2_event` (generation-gated) through append_phase_event's funnel, update_entity (emit moved IN-transaction; the fail-open `audit_emit_failed_count` swallow deleted), and create_workflow_phase establishment — where the battery's quality lane caught a REAL post-implementation blocker: the one writer without a `transaction()` wrapper left its v1 INSERT pending on emit failure, to be silently persisted by the next unrelated commit while the caller saw failure (red-proven, then fixed to the same wrapper shape as the other writers + SC8 rollback test). #080's cascade double-fire collapsed (entity_engine's second call site deleted; verified structurally — idempotence masks any behavioral discrimination). Two structural findings pinned honestly instead of forced: `delete_entity` v2 events are IMPOSSIBLE under 119's own NOT-NULL-FK + immutability-trigger design (→ backlog #081, regression-pinned) and FR132-5b's project_id-kwarg drop measured **64 files / 1,348 call sites** when its thrice-deferred enumeration finally ran at implementation (→ #082; the M11 wrapper IS deleted with resolution re-homed on the surviving primitives, entity_server's register-path tool param dropped, the six DB methods keep the kwarg). Deletions: `derive_kanban` retired (zero tracked tokens; the six producer call sites carry byte-identical parity-pinned local mappings), `_resolve_workspace_uuid_kwargs` + `_atomic_write_workspace_mapping` (both M11 shims), `LEGACY_VALUE_REMAP` (UI passthrough verbatim), entity_server's project-kind allocator guard (create-project.md now allocates atomically), #075's moved-legacy validators (router-wide `get_machine(kind).validate()`). Suite 3890 → **3946** (+15/+28/+19/−27/−3 per task — the −27 is test_kanban.py's mandated wholesale deletion; every step's delta exact — +21 deepener, +3 battery absorption); hooks 67/67; validate 0 errors. Battery: implementation+security approved round 1, quality approved round 2 after its blocker absorbed; 21 artifact-phase blockers / 17 reviewer rounds entering implement (the retro's dispatch-enumeration corrected the 18 recorded at create-plan close); backlog #081–#084 filed. **THE LIVE CUTOVER IS MANUAL AND HAS NOT RUN** — the tool ships ready; `~/.claude/pd/entities/entities.db` remains v1 schema 19 until the tool is explicitly invoked post-merge. The QA gate DRESS-REHEARSED it against a copy of the real census: machinery green end-to-end (exact 552→552 parity, byte-identical idempotent re-runs, dual-write + battery-fix rollback verified on real data), and the pre-import vocab diff correctly REFUSES the raw census — 127 legacy out-of-vocab phase rows across 41 features (54 retired `create-tasks` + 73 char-exploded corruption rows) → cleaning pre-pass required before the real run (backlog #085; the char-explosion's live writer vector root-caused and guard-fixed in this same change, #086 — `skipped_phases` now shape-checked before any write, red-proven).

### Changed

- **One dependency store with a live blocked→ready cascade (feature 124, P004 cluster 3)** — `entity_dependencies` is GONE: **Migration 18** unifies it into `entity_relations(kind='blocks', from_uuid=blocker, to_uuid=blocked)` in one BEGIN IMMEDIATE (copy-rename CHECK widen to `('fixes','blocks')` preserving UNIQUE+FKs+indices; `depends_on_features` metadata materialized with orphan/self-edge filters; table dropped; forward-only, absent-table fingerprint; the live DB auto-migrated mid-implementation and was integrity-verified). The 5 DB methods rewired with FROZEN return shapes (`query_dependencies` still yields `entity_uuid`/`blocked_by_uuid` dicts). The shipped cascade (`cascade_unblock` — F052 lineage, found live at spec-i1 after the PRD's `_cascade_unblock` literal grep missed the public name) is MODIFIED, not authored: flip target `blocked→ready` (was `planned`), edges SURVIVE completion (was tombstoned — `remove_dependencies_by_blocker` deleted as dead code at battery), each flip is one re-entrant transaction writing `update_entity(status='ready')` + a `cascade_ready` `phase_events` row (actor `system:cascade`) — **Migration 19** widens the event-type CHECK for it (an artifact-chain escape caught at implement: without it every flip would have rolled back and the feature shipped inert). The per-kind resolved-status table (`_RESOLVED_STATUSES`: 5D/feature `completed`; task +`closed`; bug `closed/resolved/wont_fix`; brainstorm `promoted/abandoned`; backlog `promoted/dropped`) closes a latent live gap — closes=-closed tasks/bugs now trigger the cascade (the old `=='completed'` guard never fired for them) — and is consumed by all FOUR canonical sites incl. entity_engine's deliver-gate (now raises only on UNRESOLVED blockers), plus task_promotion's dual gates as a fifth, indirect consumer (`ready` tasks are promotable). `delete_entity` drops its manual edge DELETE (FK ON DELETE CASCADE + a pre-captured post-commit flip evaluation; zero remaining blockers ⇒ flip). `register_entity`/`upsert_entity` auto-materialize `depends_on_features` into blocks rows (direction-asserted, self-edge-filtered; cross-workspace uuid refs are FR-9-sanctioned). Doctor: orphan-edge check + fix action RETIRED (FKs preclude orphans); stale-edge check REPLACED by `check_missed_cascade` (CASE-over-kind SQL, fires only when every blocker is resolved — kills the multi-blocker false-positive class) with `_fix_missed_cascade`. Suite 3810 → **3890** (+16 M18 tests, +36 semantics, +6 doctor/SC7, +23 deepener incl. M19's first-ever coverage, −1 dead-test deletion); hooks 67/67; validate 0 errors. Battery iteration-1 clean ×3 (**13th consecutive**); 17 artifact-phase blockers (campaign high — 9 of them one enumeration class, fenced by an authoritative flip-inventory + grep gates); 0 implement blockers.

### Changed

- **One per-kind transition router; 5D mutations fail loud; project `.meta.json` clobber fixed (feature 123, P004 cluster 2)** — new `workflow_engine/router.py` owns every machine-bearing kind's transition RULES in one module: `MACHINE_REGISTRY` over 8 kinds (feature + initiative/objective/key_result/task/project + brainstorm/backlog; `bug` stays status-only), `GraphDescriptor` on all machines, `validate()` on FiveDMachine (the extracted `:478-546` template/membership/ordering rules — `_fived_transition`'s hand-rolled block is DELETED, one `get_machine(kind).validate()` call replaces it) and LifecycleMachine (the old `ENTITY_MACHINES` graphs, moved with `entity_lifecycle.py`'s deletion; **brainstorm `reviewing` now maps to `wip`** — the last live `agent_review` producer retires, closing 125's handoff; `LEGACY_VALUE_REMAP` is defensive-only until 132). FeatureMachine is descriptor-only — the frozen engine remains the feature validator (dispatch stays the two MCP surfaces; no new function). **128's deferral closes:** BOTH 5D silent-tolerate shapes (`degraded=True` returns AND `_fived_complete`'s `None`+stderr) now `raise db_unavailable_error(...)` with rollback; `TransitionResponse.degraded` is GONE (field, `:925` guard, transition-envelope key — the read-side `get_phase` degraded signal stays per FR-10; the 5D complete DB-error envelope changes `completion_failed`→`db_unavailable`). **The latent project clobber dies at the root:** `_project_meta_json` kind-dispatches (feature byte-identical; project shape recovered from DB entity metadata incl. `features`/`milestones` — red-first proved all three entry points clobbered, and complete_phase outright CRASHED on 5D phase names; other kinds are a structured no-op), name preserved so 127's exact-4 writer allowlist is untouched. Bonus latent-bug fix (git-verified at the merge-base): the old 5D backward path returned success WITHOUT persisting — the unified path writes, matching the frozen engine's G-18 shape. Suite 3737 → 3810 (+37 router graph-diff harness with value-set derivation oracles, +8 red-first/collapse/spy, +27 deepener, +1 protocol smoke); validate warnings 11→9. Battery iteration-1 clean ×3 (12th consecutive); backlog #072 filed (pre-existing generic-handler `str(exc)` hygiene).

### Changed

- **Kanban UI reads the v2 execution-status axis (feature 125, P004 cluster 7)** — the board, entities list, and entity-detail surfaces now group/render by `execution_status` (122's 7-value `EXECUTION_STATUSES` vocabulary, imported — `COLUMN_ORDER` is no longer a hand-copied list) and badge by `pipeline_phase`, read through two ADDITIVE `list_workflow_phases` SELECT aliases (`wp.kanban_column AS execution_status`, `wp.workflow_phase AS pipeline_phase` — physical columns rename at 132; `get_workflow_phase` and its ~18 non-UI callers byte-untouched). The dropped v1 review columns die at the display layer via ONE shared helper (`ui/routes/helpers.resolve_execution_status` + `LEGACY_VALUE_REMAP {agent_review→wip, human_review→wip}` — agent_review has a LIVE producer, brainstorm `reviewing`, until 123 retires it; the remap deletes at 132's backfill): board renders 7 columns with `ready` third (`badge-secondary`), and unknown stored values now bucket to `backlog` with ONE stderr warning per row (`!r`-escaped) instead of being silently dropped (FR125-4 inverts the old drop test). entity_detail reads the aliased list (unscoped first-match — verified equivalent to the prior `get_workflow_phase` semantics) and deliberately keeps its "Workflow Phase" row on `workflow_phase` (FR125-3 scopes the rename to the card badge). SC2 holds: zero `kanban_column` occurrences in UI production code/templates (the only tests-side survivors are DB-seed write sites — or seed-adjacent comments — naming the physical pre-132 column). Suite 3718 → 3737 (+6 D7 spec tests — SC1 vocabulary-order, SC4 differing-marker template-KEY pin, SC6 executable producer-union over `derive_kanban`'s input space ∪ `ENTITY_MACHINES` — +13 deepener: human_review end-to-end, list/detail legacy remap + verbatim-unknown asymmetry, one-warning-per-row/no-memoization, case-exact matching, `next()`-filter correctness). Battery iteration-1 clean ×3 (11th consecutive); zero production findings.

### Changed

- **`.meta.json` is now a deny-by-default read-only projection (feature 127, P004 cluster 4)** — the data-file-guard's decision module drops the DEGRADED PERMIT (sentinel missing/stale → allow) that predated 128's fail-loud contract: `decide()` is now two branches — the `PD_META_JSON_WRITE_ALLOWED` break-glass env (manual emergency ONLY, zero programmatic consumers) or DENY, with a reason naming the sole sanctioned writer (`_project_meta_json`), the bypass env, and the 128 recovery route (/pd:doctor). The permit's own history is honest: it was the 2026-03-18 deadlock RCA's PRESCRIBED fix, superseded by 128 (mutations fail loud, reads serve the projection) — post-128 it was purely the split-brain vector. The doctor write-audit's `META_JSON_WRITER_ALLOWLIST` is pinned to its exact 4-member set (set-equality test — any new writer symbol in the audited trees is red without an explicit allowlist edit). NEW MCP tool `reproject_meta_json(feature_type_id|ref)` (22 tools now, README re-counted not incremented) re-renders one feature's `.meta.json` from DB state via the existing allowlisted writer — `/pd:abandon-feature` rewired onto it (update_entity → reproject; its direct-Write instruction DELETED; fails loud, never hand-writes; dated 132 handoff). PRD NFR-3's verification half is DONE with a GO for 132's cutover: DB-direct walk-equivalent p95 29 ms ≤ 31 (126's recorded walk baseline) and workspace-lookup 29 ms ≤ 32, own-process basis mirroring the spawn-dominated baseline, at seeded censuses 22/220/533 (new committed harness `bench-db-direct-read.sh`; artifact `db-read-latency-verification.md` with EXPLAIN plans — 132 told to build the real resolver on the per-entity `entity_axis_state` primitive, whose predicate pushes down, not the join shape, which full-scans; MAX(uuid) latest-event semantics must be pinned before cutover). Suite 3684 → 3718 (+7 task tests, +27 deepener cases incl. dispatcher end-to-end config-routing for BOTH Write+Edit, the projected:false branch, bypass truthiness vocabulary, and OQ-1 creation-vs-edit deny parity made executable). Security battery: core deny structurally unconditional, no SQLi, bench touches only scratch DBs; two PRE-EXISTING defense-in-depth gaps filed as backlog #069 (dispatcher fnmatch path normalization/anchoring) and #070 (`artifact_path` containment in the projection writer).

### Changed

- **Degraded mode is now read-only — mutations fail loud (feature 128, P004 cluster 4)** — the workflow engine's DB-unavailable MUTATION paths raise the new `WorkflowDBUnavailableError` (a `sqlite3.OperationalError` subclass carrying operation + feature ref + a doctor/cleanup-locks recovery hint; the underlying cause CHAINS via `raise ... from`, never string-embedded — so `sqlite_retry.is_transient()` can never mistake the permanent failure for a transient lock) instead of silently writing `.meta.json`. The fallback writer `_write_meta_json_fallback` is DELETED with both call sites (PRD FR-10: a degradation path that writes reopens the dual-truth hole), and the doctor write-audit no longer allowlists it — the audit's teeth now red-flag ANY engine `.meta.json` writer (proven by a seeded-offender probe). `transition_phase`'s silent success-shaped degraded returns raise the same error; the MCP surface envelopes it as `db_unavailable` through the EXISTING decorator (zero new server code — the subclassing choice), with rollback guaranteed by the existing per-request transaction (pinned by a finish-phase fault-injection test). Degraded READS are unchanged: `get_state` and the list operations still serve the last `.meta.json` projection. entity_engine's cascade-skip-on-degraded branch died with its last producer; the 5D direct paths' own silent degrades are KNOWN FR-10 violations explicitly deferred to feature 123 (the retained MCP transition guard — now carrying a dated handoff comment — is their loudness until then). Suite 3682 → 3684 net, campaign measurement scope hooks/lib+mcp+ui (−16 deleted old-contract tests, 9 inverted 1:1, +18 added = 8 task + 10 deepener pins — among them the OQ-1 regression pin: a healthy-DB-at-call-time mutation with a stale degraded state STILL raises, guarding any future re-probe from silently writing).

### Added

- **Two-axis phase/status schema (feature 122, P004 cluster 2)** — dark-shipped `entity_registry/axes.py`: the canonical v2 vocabularies as frozen ordered tuples — `PIPELINE_PHASES` (6: brainstorm→finish) and `EXECUTION_STATUSES` (7: the six reachable `derive_kanban` outputs PLUS `ready` per PRD FR-8, inserted after `prioritised` as feature 124's cascade target; the dead `agent_review`/`human_review` pair stays dead) — with exported frozenset views and per-axis DB-resident vocabulary enforcement: two `BEFORE INSERT` triggers whose expression-RAISE messages name BOTH the axis and the offending value via `quote(NEW.to_value)` (SQLite ≥ 3.47.0, typed-RuntimeError-guarded at registration; empirically probed on 3.53.2). The trigger DDL is REGISTER-ON-DEMAND (`register_vocab_ddl()`/latch-free `is_vocab_registered()`, distinct `"axes_vocab_triggers"` owner) — never at import, so sibling suites' snapshot/RESTORE bootstraps structurally cannot gain the triggers (pinned by a leak-detection test; 119/120/126 test files untouched). The lifecycle axis stays vocab-free (renames carry type_ids). Also ships `entity_phase_status` — the FR-6-named view (`pipeline_phase`/`execution_status` + `*_at`) as a thin rename over 120's `entity_state`, zero new aggregates. 48 test cases (13-probe exhaustive acceptance parametrized over the constants; rejection matrix incl. cross-axis and wrong-case both directions; quote()-doubling and empty-string≠NULL edge pins; self-verifying six⊂seven `derive_kanban` compatibility subset) + 3 seeded-offender dark-guard teeth. Suite 3631 → 3682 (baseline re-derived at merge-base; corrected 2026-07-12 at the QA gate — the earlier 3671 was arithmetic extrapolation that skipped the deepener's +11, lanes B/C both measured 3682). Security battery filed #068 (pre-existing `INSERT OR REPLACE` immutability bypass, 119-owned) and pinned a 132 handoff: sanitize `quote()`-rendered control chars when live consumers surface trigger errors at cutover.

### Added

- **UUIDv7 identity foundation (feature 118, P004 cluster 1)** — new dark-shipped `entity_registry/schema_v2.py`: v2 core DDL (`workspaces`, `entities`, `entity_relations`, `sequences`) with uuid TEXT primary keys throughout, no uniqueness constraints on human-readable fields (PRD FR-4), CASCADE relation FKs with a structural dedup index, one schema-version write site (FR-12), and a DDL registry extension point for the sibling features (119 events, 120 views, 122 axes). New `entity_registry/uuid7.py` — `generate_uuid7()` over stdlib `uuid.uuid7()` with an import-time Python-floor guard. Nothing live reads the v2 module yet; cutover is feature 132.

### Added

- **Append-only event log foundation (feature 119, P004 cluster 1)** — dark-shipped `entity_registry/events.py`: the v2 `events` table (uuid7 PK; plain-`REFERENCES` entity FK — audit rows outlive intent-to-forget; three-axis CHECK `pipeline|execution|lifecycle`; non-empty `event_type`/`actor` CHECKs) registered into 118's DDL registry, with DB-resident immutability (`BEFORE UPDATE`/`DELETE` triggers per PRD NFR-4), a single-writer `append_event` (composes into a caller's `BEGIN IMMEDIATE` via `conn.in_transaction`, or standalone under the shared `with_retry`; raw `COMMIT`/`ROLLBACK` SQL — the connection methods are documented no-ops under `autocommit=True`), `read_events` (one query = full per-entity history), and the `connect_v2` factory (per-connection `busy_timeout`/WAL/`foreign_keys=ON` — the pragma set does not carry over between connections). Nothing live reads it until the 132 cutover; the ships-dark guard now allowlists dark v2 siblings while still failing on live wiring, with seeded-offender teeth tests for both import spellings.

### Added

- **Atomic display-id allocation (feature 121, P004 cluster 3)** — new `allocate_entity_id` MCP tool (entity-registry server, 19→20 tools): atomic, workspace-scoped `{seq:03d}-{slug}` allocation via the existing `BEGIN IMMEDIATE` sequence counter, with a loud `kind_deferred` gate for the project kind (P-format ids stay scan-derived until the 132 cutover — backlog #054(c)) and no-consumption input validation (blank or unslugifiable names are rejected BEFORE a number is burned). The racy filesystem-scan allocators are DEAD: `create-feature.md` and the decomposing skill's Stage 5 both route through the tool (tool slug authoritative — the two divergent local slug rules are deleted; STOP-on-error, no scan fallback). Registration now validates non-empty names at the DB layer across all three name-writing paths (`register_entity`/`upsert_entity`/`update_entity`, one shared message constant referenced by the MCP envelope too). Dark v2 (guard-allowlisted until 132): `entity_registry/display.py` — `next_display_seq` (MAX + update-all convergence over the deliberately non-UNIQUE `(workspace_uuid, kind)` sequences; write-lock compose precondition docstring-pinned) and `rename_entity` (display-field update + `renamed` lifecycle event in ONE transaction, NULL-explicit conditionals both directions).

### Added

- **Lossless .meta.json projection (feature 126, P004 cluster 1)** — dark-shipped `entity_registry/meta_projection.py`: `project_meta(conn, entity_uuid)` derives the FULL live feature `.meta.json` shape from the entities row + the v2 event stream — including the three fields a naive FR-11 reading misses (`backward_context`/`backward_return_target` from feature 073, `phase_summaries` from 075) and `skippedPhases` as a shape-preserving PASSTHROUGH (both live shapes — 119/130's on-disk JSON-string form AND the writer-test native-array form — reproduced byte-identical per shape, no normalization). Status derives via a DENYLIST event_type fold (`renamed`/`phase_started`/`phase_completed`/`phase_backward` excluded; 121's rename event can never leak a type_id into `status`; exact membership pinned by test — 127 asserts its vocabulary against it). Top-level `completed` = finish-phase completion timestamp PRIMARY, terminal-lifecycle FALLBACK, never wall-clock. Feature-kind ONLY (project shape is 123's). Proven by 7 golden fixtures byte-frozen from real files, a 200-case seeded replay property test (independent spec-fold oracle), a `PRAGMA query_only` canary (engine-enforced zero-write proof), and 16 deepener tests. The FR-11 payload registry gains the three 073/075 keys and its consumer attribution is corrected (126, not 120). Ships with PRD NFR-3's populated-state baseline: walk 29/31 ms p50/p95 at the recorded N=22 (40/42 at 10×), glob no-match 29/32 — captured by a drift-proof two-component harness (sentinel-extracted from session-start.sh, exit-3 self-guarding) plus a deterministic census-scale DB seeder (533 entities/5,644 events/7 workspaces in 0.113 s) that feature 127 re-runs at the same seeds for its DB-direct comparison.

### Added

- **State-projection views (feature 120, P004 cluster 1)** — dark-shipped `entity_registry/views.py`: two SQLite views over 119's append-only event log — `entity_axis_state` (latest event per `(entity, axis)` via `GROUP BY` + `MAX(uuid)`; "latest" is MAX(uuid7) BY DEFINITION, with the bare-column idiom's two load-bearing preconditions pinned as an in-docstring CONTRACT: exactly one MAX aggregate, no ties because `events.uuid` is the PK) and `entity_state` (one pivoted row per entity FROM `entities` — zero-event entities appear with all-NULL state; column names are axis-generic `pipeline_value`/`execution_value`/`lifecycle_value` + `*_at`, leaving the live vocabulary names to feature 122). Correctness rests on a 200-case seeded replay property test (every stochastic draw from a per-case `random.Random`; ~half the cases raw-INSERT pre-minted uuids in SHUFFLED order so insertion order ≠ uuid order — a rowid-latest rewrite fails, `MAX(uuid)` passes) plus six deterministic fixtures and 6 view-write-rejection pins. `append_event` now REQUIRES a `connect_v2` connection (backlog #061 closed): a `PRAGMA foreign_keys` probe as the function's first statement raises `ValueError` before any write on both transaction paths — the raw-INSERT orphan surface stays documented via the preserved `test_events.py` pin. Ships with a session-start latency baseline artifact (227/228 ms medians, empty-HOME overhead scope — NFR-3's populated p50/p95 capture is feature 126's). Nothing live reads the views until the 132 cutover (guard-allowlisted, three needle spellings, seeded-offender teeth).

### Added

- **Workspace switcher in the web UI (feature 130, P004 UI track)** — the Kanban board and entity-list pages gain a header dropdown listing every populated workspace (`basename(project_root)` labels with uuid-prefix disambiguation on collision, entity counts, "All workspaces"). Selection is carried by a 30-day `httponly`/`lax` cookie set via a new `GET /workspace/select` route (303 back to a sanitized referer path — protocol-relative and backslash-bearing destinations rejected); the effective scope resolves cookie-first with fallback to 129's startup default, and a shaped-but-unknown selection renders truthfully as an empty board with a transient "unknown workspace" option. Entity detail routes stay unscoped (cross-workspace links keep working); the HTMX poll partials never pay the workspace-listing query. One new read method, `EntityDatabase.list_workspaces_with_entities()` (INNER JOIN — zero-entity junk rows stay invisible).

### Fixed

- **Concurrent `bootstrap_v2` race (118 retro action 2)** — bootstrap is now serialized via a sidecar advisory flock (`{db_path}.bootstrap.lock`; kernel-released on process death, no stale-lock cleanup path). Two processes racing bootstrap previously failed with `sqlite3.OperationalError` ("database is locked") in 27/30 trials; the new 30-trial regression harness passes 30/30. Side effect (dark path only): a missing parent directory now fails as `FileNotFoundError` at the lock open rather than sqlite's later `OperationalError`.

### Removed

- **Cross-workspace enforcement surface (feature 129, P004 cluster 1)** — cross-workspace entity links are now ordinary permitted operations. Deleted all five members: the DB-layer gate (`CrossWorkspaceError`, `_assert_same_workspace_pairwise`, the 3 gate calls in `add_dependency`/`set_parent`/`add_okr_alignment` and their catch/envelope sites), the two inline MCP gates (`issue_spawn` parent check incl. its dead workspace-resolution inputs; `complete_phase` closes workspace-inequality branch), and the doctor surface:
  - `check_cross_workspace_parent_uuid` (check count 20→19)
  - the `_fix_triage_cross_workspace_link` triage fixer
  - its private validator block (`_normalize_and_validate_fix_hint` et al.)
  - the callerless trigger-dance helper (both call sites lived inside the deleted fixer) The `cross_workspace_allowlist` table is left inert (frozen Migration 17; dropped at feature 132's rebuild). Reversal tests re-scoped to positive round-trips.

### Changed

- **LIST/SEARCH surfaces are workspace-scopable (feature 129)** — `list_workflow_phases` gains keyword-only `workspace_uuid` with an orphan-retaining predicate; engine `list_by_phase`/`list_by_status` and `query_ready_tasks` thread it end-to-end (dependency edges stay unscoped — a cross-workspace blocker still blocks); MCP `list_features_by_*` handlers push scope down instead of post-filtering (`_filter_states_by_workspace` deleted); `query_ready_tasks` MCP tool gains `project_id` (`'*'` = all workspaces) with an isolated `invalid_project_id` envelope; the web UI resolves the workspace once at startup via a read-only connection (never the minting resolver) and scopes the board + entity-list routes (single-entity detail reads stay unscoped). Declared behavior changes: orphaned `workflow_phases` rows now appear on the scoped path; cross-workspace links permitted. Doctor's two orphan checks adopt the shared `_lookup_workspace_uuid_by_project_root` helper (no output drift). Pre-existing UI test rot repaired (42 failures + 25 errors from stale fixtures).

- **Python floor raised to 3.14** (PRD NFR-2) — `requires-python >= 3.14` in `pyproject.toml`/`uv.lock` (which also reconciled 51 orphaned lock entries from the knowledge-bank teardown), and every external floor consumer migrated: `mcp/bootstrap-venv.sh` interpreter discovery, `scripts/doctor.sh` version check, CI `python-version`. Prevents bootstrapping a venv on 3.12/3.13 whose entity-registry imports would crash at runtime.
- **Entity/workspace uuid minting is now time-ordered uuid7** — the 4 runtime `uuid4` mint sites route through `generate_uuid7()`; the two uuid4 sites inside frozen v17 migration functions are deliberately untouched. Both `_UUID_V4_RE` validators widened to `_UUID_RE` (versions 1-7; RFC 9562 variant pinned), so minted uuid7 values round-trip entity lookup, `resolve_ref`, and frontmatter validation; `_WORKSPACE_UUID_RE`'s variant nibble tightened to `[89ab]` for parity.

## [5.0.1] - 2026-07-10

### Fixed

- **Documentation accuracy audit** — all living docs re-verified against the implementation and corrected. Phantom components removed everywhere they were documented: the `code-simplifier` agent (never shipped), the `meta-json-guard` hook (replaced by `data-file-guard` in feature 110), and the deleted `emit_hook_json` helper (guidance now teaches `safe_emit_hook_json`'s real semantics — EPIPE-safe raw emission, no `hookEventName` auto-wrap, `trap '' PIPE` co-requirement). MCP tool inventories corrected across all tiers (workflow engine 15/17→21 tools incl. `get_notifications`, `promote_task`, `query_ready_tasks`, `get_progress_view`, `record_backward_event`, `query_phase_analytics`; entity registry 9/8→19). Hooks tables rebuilt from `hooks.json` (6/6/2/1 registrations, 17 scripts). Agent rosters re-tallied to the 29 shipped agents (added missing `relevance-verifier`). Implement-loop facts corrected (four reviewers, 3-iteration cap). The retired `create-tasks` phase removed from every diagram and prose sequence (6 canonical phases; merged into create-plan in feature 073). Install snippets unified to `pd@pedantic-drip-marketplace`. The 12-check environment `doctor.sh` un-conflated from the 21-check `/pd:doctor`. Rotted per-suite test counts removed from dev guides (fresh counts via `pytest --collect-only -q`). `docs/technical/api-reference.md` signatures verified against the servers (`complete_phase` gains the `closes` param; DB-layer methods explicitly labeled as not MCP tools). Defunct dev→prod prefix-conversion section in the component authoring guide rewritten to single-plugin reality.

### Added

- **Doc-drift gate** — new `scripts/check-doc-drift.sh` wired into `validate.sh`: asserts filesystem-derived component/MCP-tool counts against README tables and prose, cross-checks `hooks.json` ↔ disk ↔ README_FOR_DEV.md, and blocks stale strings (`meta-json-guard`, `code-simplifier`, `my-local-plugins`, boundary-safe `emit_hook_json`). Self-tested: one seeded failure per check fails `./validate.sh`; clean run green.

### Removed

- **Stale rendered diagram PNGs** — `docs/workflow-overview.png` and `docs/architecture-overview.png` deleted along with their README embeds. Both duplicated live mermaid blocks rendered natively by GitHub and had rotted independently (old TASKS gate, torn-down memory subsystem, 11-hook/28-agent era counts).

## [5.0.0] - 2026-06-20

### Removed

- **Knowledge-bank / semantic-memory subsystem (full teardown)** — removed the entire engineering-memory feature so that cross-session memory is now orthogonal to pd, delegated to native Claude Code memory or an external memory plugin. Deleted: the `semantic_memory/` engine (~18.5k LOC: embedding/retrieval/ranking/decay/influence/refresh), the `pattern_promotion/` package, the `memory-server` MCP and its tools (`store_memory`, `search_memory`, `delete_memory`, `record_influence`, `record_influence_by_content`), the legacy `hooks/lib/memory.py`, the three capture hooks (`capture-on-stop`, `capture-tool-failure`, `tag-correction`), the `/pd:remember` and `/pd:promote-pattern` commands, and the `capturing-learnings` & `promoting-patterns` skills. All `memory_*` config keys and embedding-provider extras (gemini/voyage/openai/ollama) were dropped from `pyproject.toml` and the config templates. Session-start memory injection/decay, the doctor `check_memory_health` check (now 21 checks), the reconciliation `kb_import` task, and the migration tool's `memory.db` handling were all removed. Net: **−42k lines across 167 files.**
- **`read_config` config seam extracted** — the shared config parser that the entity-registry, workflow-engine, and doctor imported from `semantic_memory.config` was moved to a new memory-independent `plugins/pd/hooks/lib/pd_config/` package, keeping the core (`brainstorm→finish`) workflow, entity registry, workflow engine, and doctor fully functional after the teardown.

### Note

- The retrospective process is preserved but now writes a plain-markdown `retro.md` artifact only (no DB/MCP/influence persistence). `docs/knowledge-bank/*.md` are retained as inert reference markdown with no tooling reading or writing them. The cross-project `~/.claude/pd/memory/memory.db` store is left in place — remove it manually (`rm -rf ~/.claude/pd/memory`) if desired.

### Fixed

- **`pd doctor --fix` cross-workspace re-attribute** (feature 117) — the `_fix_triage_cross_workspace_link` helper now drops the `enforce_immutable_workspace_uuid` trigger, applies the `UPDATE entities SET workspace_uuid = ?` re-attribute, then recreates the trigger from the captured SQL — all inside a `with conn:` transaction with `try/finally` restore. Previously this raised `sqlite3.IntegrityError: workspace_uuid is immutable` on production DBs.
- **Doctor stale-version false errors eliminated** (feature 117) — `ENTITY_SCHEMA_VERSION` and `MEMORY_SCHEMA_VERSION` constants in `doctor/checks.py` replaced with `max(MIGRATIONS.keys())`-based helpers. Schema version checks now track migrations automatically; future migrations no longer require manually updating constants.

### Added

- **`check_severity_vocab` doctor check** (feature 116) — AST audit that verifies all doctor checks emit severity from the closed set `{error, warning, info}`. Brings doctor check count to 20. Runs at session-start; CI enforcement via `validate.sh`.
- **`severity_summary` rollup field on `DiagnosticReport`** (feature 116) — doctor JSON output now includes a top-level `severity_summary: {error: N, warning: N, info: N}` field aggregated across all check issues. Existing `error_count`/`warning_count` fields preserved for backwards compatibility.

### Changed

- **`check_cross_workspace_parent_uuid`** (feature 116) — moved from `doctor/checks.py` to its own standalone module `doctor/check_cross_workspace_parent_uuid.py` per F115 T2b.6 plan. CHECK_ORDER position preserved byte-identical; behavior unchanged.

## [4.18.2] - 2026-05-17

### Added

- **FR-C-115.1 atomic same-commit invariant** (feature 115) — `complete_phase` and `close_entity` now emit the `entity_status_changed` row in the same transaction that mutates `entities.status`; the F111 manual emit site is removed. Enforced post-merge by `scripts/dev/check_fr_c_115_atomicity_postmerge.sh` (wired into `validate.sh`).
- **Cross-workspace integrity gates** (feature 115) — `set_parent`, `add_dependency`, and `add_okr_alignment` reject cross-workspace links via `_assert_same_workspace_pairwise`. Violations surface as `CrossWorkspaceError` and are translated to a structured MCP error envelope on the boundary.
- **`check_cross_workspace_parent_uuid` doctor check** (feature 115) — LEFT JOIN based scan against the new `cross_workspace_allowlist` table (M17) for legitimately-allowed cross-workspace parent links.
- **`check_audit_counter_write_path` doctor check** (feature 115) — AST-based lint pinning `audit_log.counter` mutation to a single writer (M15 init + the atomic emit path).
- **`check_audit_emit_failed_count` doctor check** (feature 115) — health probe surfacing `audit_log` entries with `operation='entity_status_changed_emit'` AND `success=0`. Brings doctor check count to 19.
- **Triage tool for cross-workspace links** (feature 115) — interactive `doctor.fix_actions._fix_triage_cross_workspace_link` with 4-decision branching (allowlist add / reparent / detach / skip).
- **`apply_quality_gates()` single source of truth** (feature 115) — `semantic_memory/quality_gates.py` consolidates description-length (>=20 chars), near-dup (0.95 threshold), and dedup-merge (0.90 threshold) gates used by both the writer CLI and the MCP `store_memory` path.
- **`semantic_memory.recompute_source_hash` CLI** (feature 115) — `--report` / `--dry-run` / `--apply` modes for canonicalizing entry `source_hash` values to `SHA-256(description)[:16]`.
- **Migrations M15, M16, M17** (feature 115) — M15 initializes `audit_log.counter` baseline; M16 is the no-op stub preserving runner contiguity; M17 adds the `cross_workspace_allowlist` table.
- **M6 (entities.db DELETE + hash unify) and M7 (semantic_memory observation reset)** (feature 115) — bounded-count + identity spot-check (95% temporal anchor) gates with fresh-DB no-op semantics.

### Changed

- **`doctor.fix_actions` is now a sub-package** (feature 115) — promoted via `git mv fix_actions.py fix_actions/__init__.py`; the new `_interactive.py` helper module hosts `_interactive_triage_loop`. All existing `from doctor.fix_actions import ...` imports continue to resolve.

### Removed

- **F111 manual `entity_status_changed` emit site** (feature 115) — removed in favor of the atomic same-commit insertion. The manual emit is now structurally impossible (audit invariant enforced by the AST check).

## [4.18.1] - 2026-05-16

### Added

- **`issue_spawn(parent_uuid, kind, summary)` MCP tool** (feature 111) — spontaneously capture mid-flight bugs and tasks as child entities linked to a parent feature/backlog/project; appends `spawned_child` phase event on parent without modifying parent workflow state.
- **`complete_phase(..., closes=[uuid...])` — atomic closure linkage** (feature 111) — `complete_phase` now accepts an optional `closes` list; each referenced entity is transitioned to its kind-appropriate terminal status (`bug`/`task` → `closed`, `backlog` → `dropped`) and an `entity_relations(kind='fixes')` row is written, all in a single transaction. Idempotent on replay; cross-workspace closure is rejected.
- **`check_no_free_text_status_parsers` doctor check** (feature 111) — AST-based lint that prevents re-introduction of free-text status-suffix parsers at the 3 production sites (`backfill.py`, `doctor/checks.py`, `entity_status.py`). Brings doctor check count to 16.
- **`entity_relations` table** (feature 111) — Migration 14 adds `entity_relations(id, from_uuid, to_uuid, kind, created_at)` with composite `UNIQUE(from_uuid, to_uuid, kind)` and 3 indices.

### Changed

- **Schema** (feature 111) — `entities.(type, kind)` CHECK widened to admit `kind='bug'`; `phase_events.event_type` CHECK widened to admit `'spawned_child'`; existing `kind='task'` rows remapped from `lifecycle_class='work_flow'` to `'task_flow'`.

### Removed

- **Free-text closure parsers** (feature 111) — removed prose-marker suffix parsers from `entity_registry/backfill.py`, `doctor/checks.py`, and `reconciliation_orchestrator/entity_status.py`. DB state (`entities.status` + `entity_relations` rows) is now the sole source of truth for closure detection.

## [4.18.0] - 2026-05-15

### Added

- **`entity_display` table** (feature 110) — new SQLite table `entity_display(uuid, seq, slug)` separates identity from display metadata. Migration 13 adds the table atomically; `register_entity` and `register_entities_batch` INSERT into it on every entity registration.
- **`_project_backlog_md` projection function** (feature 110) — MCP-side function that deterministically projects `docs/backlog.md` from `entity_type='backlog'` DB rows. Output is byte-identical on repeated calls against the same DB state.
- **`data-file-guard.sh`** (feature 110) — config-driven guard replacing `meta-json-guard.sh`. Dispatches deny rules from `data_file_guards.json`; new guard patterns are added via config without a new shell script.
- **`pd_state_diff.py`** (feature 110) — local pd-state diff generator wired into the pre-commit hook. Produces `pd-state.diff.md` (gitignored) showing entity state changes vs base branch for PR review.
- **`EntityIdFormatError`** (feature 110) — `register_entity` now raises `EntityIdFormatError` when `entity_id` does not match `^\d+-.+`. Malformed IDs are rejected at registration time.

### Changed

- **`docs/backlog.md` and `.meta.json` files are now gitignored** (feature 110) — both are deterministic projections of DB state. Regenerating either produces byte-identical output. Direct writes to these paths are denied by `data-file-guard.sh`; use MCP tools (`complete_phase`, `transition_phase`, `register_entity`, `update_entity`) to mutate entity state.
- **Doctor `.meta.json` autofix** (feature 110) — drift correction now routes through MCP (`complete_phase`/`transition_phase`) instead of direct file writes (TD-11). Autofix no longer bypasses the write guard.
- **Migration 13 pre-flight gate** (feature 110) — session-start migration aborts if the live DB is pre-Migration-12. Includes mismatch audit, env-gated bypass (`PD_MIGRATION_SKIP_PREFLIGHT`), and forensic `migration_audit_log` table for post-migration inspection.

### Removed

- **`plugins/pd/hooks/meta-json-guard.sh`** (feature 110) — replaced by the generalized `data-file-guard.sh` with `data_file_guards.json` config.
- **133 tracked `.meta.json` files and `docs/backlog.md`** (feature 110) — removed from the git index. Both are now gitignored projections.

## [4.17.3] - 2026-05-13

### Added

- **`upsert_entity` MCP tool** (feature 109) — idempotent insert-or-status-update for entity registry; three-branch semantics: create if absent, update status if changed, no-op if identical. Use this when callers want pre-feature-109 silent-insert behavior.
- **`promote_entity` MCP tool** (feature 109) — atomic entity-lifecycle promotion with parent-rewrite. Replaces caller-side parent-rewrite chains.
- **`check_status_write_path` doctor health check** (feature 109) — AST-based enforcement that `status` and `workflow_phases` writes only go through `append_phase_event`. Brings the total doctor check count from 14 to 15.

### Changed

- **`register_entity` conflict behavior** (feature 109) — now raises `EntityExistsError` on `(workspace_uuid, type_id)` conflict instead of silently ignoring the insert (`INSERT OR IGNORE`). Callers that want idempotent behavior should switch to `upsert_entity`.
- **Polymorphic entity taxonomy** (feature 109) — entities are now typed via `type` + `kind` + `lifecycle_class` discriminators; the `entity_type` column has been dropped. Workspace isolation is enforced by a `UNIQUE(workspace_uuid, type_id)` composite constraint.
- **`phase_events` schema** (feature 109) — extended with `workspace_uuid` and `metadata` columns; `phase` column made nullable; CHECK constraint widened to cover 7 event types (previously 4), including the new `entity_promoted` type.

### Removed

- **12 SQLite triggers** (feature 109) — `enforce_immutable_entity_type` and `enforce_immutable_type_id` (6 sites each) removed. Immutability is now enforced at the Python layer.

## [4.17.2] - 2026-05-12

### Added

- **Feature 113 — Feature 112 QA-gate followups** (closes backlog #00391–#00401):
  - **FR-1**: New `plugins/pd/hooks/lib/qa_gate/` package with canonical `emit_qa_gate()` emitter. Validates per-entry `status` against `STATUS_ENUM = frozenset({"passed", "deferred", "n_a", "conditional_skipped"})`, enforces `evidence ≤500 chars`, requires non-empty `condition` when `status == "conditional_skipped"`. `head_sha` idempotency: re-emit with same HEAD is a no-op. `finish-feature` Step 5b (via `docs/dev_guides/qa-gate-procedure.md`) now uses the emitter instead of inline `.qa-gate.json.tmp` heredoc.
  - **FR-2**: New `plugins/pd/hooks/tests/bash-version-capture.sh` produces AC-12 evidence in canonical 3-section format (host bash, /bin/bash, /bin/bash test-hooks.sh exit code) with `trap '' PIPE` + EPIPE-safe wrappers.
  - **FR-3.0**: `_resolve_list_handler_workspace_filter` normalizes `project_id == ""` → `None` at entry, treating empty string as default-workspace.
  - **FR-3.2/3.3**: `_resolve_list_handler_workspace_filter` raises `ValueError` on invalid legacy hex (previously silent None → cross-workspace fallback). Both `list_features_by_phase` and `list_features_by_status` wrap with `try/except ValueError → _make_error(error_type="invalid_project_id")`.
  - **FR-4.1**: `db.update_workflow_phase` gains `workspace_uuid: str | None = None` kwarg with read-side assertion. When non-None, SELECTs the stored workspace_uuid and raises `ValueError("workspace_uuid mismatch for {type_id}: stored={existing!r}, provided={workspace_uuid!r}")` on mismatch. Column is NOT added to UPDATE SET (immutable post-Migration-11).
  - **FR-4.2**: `WorkflowStateEngine.transition_phase` and `complete_phase` (non-terminal path) now forward `workspace_uuid` to `db.update_workflow_phase`. Mismatch ValueError propagates past the narrow `except sqlite3.Error:` catch.
  - **FR-5/5.2**: `transition_entity_phase` unconditionally adds `workspace_uuid` to the `update_kwargs` dict, achieving symmetric forwarding to both `db.update_entity` and `db.update_workflow_phase`.
  - **FR-6**: Inline doc comments at `workflow_state_server.py` lines 657 + 1280 document the `_workspace_uuid or None` MCP-boundary normalization. 2 parametrized boundary tests pin the mutation.
  - **FR-7**: `_filter_states_by_workspace` narrows `except (json.JSONDecodeError, Exception)` to `except json.JSONDecodeError` + `except sqlite3.OperationalError` (returns `_make_error("db_unavailable", ...)`). Other exceptions propagate (RuntimeError no longer swallowed).
  - **FR-8**: `server_helpers.py` parent-resolution narrows `except Exception:` to `except sqlite3.OperationalError as exc:` with stderr warning + `import sys`. RuntimeError propagates.
  - **FR-9**: `_process_create_key_result` adds explicit `if parent_entity is None: raise ValueError(f"Parent entity not found: {parent_type_id!r}")` check (was: silent orphan via ternary).
  - **FR-10**: `entity_status.py` 4 `db.update_entity` call sites (lines 47, 72, 189, 320) now use conditional kwarg pattern `project_id=project_id if workspace_uuid is None else None, workspace_uuid=workspace_uuid` — eliminates `DeprecationWarning` on the post-FR-2 happy path.
  - **FR-11**: `apply_workflow_reconciliation`, `scan_all`, `_process_reconcile_apply`, `_process_reconcile_frontmatter`, `_process_reconcile_status`, and the 3 async MCP handlers all thread `workspace_uuid` through. `scan_all` scopes its `db.list_entities` call to the workspace; `apply_workflow_reconciliation` forwards to both `db.update_workflow_phase` call sites.
  - **AC-12 (regression baseline)**: zero net-new pytest failures vs feature-branch root commit; +33 new tests added (5 emitter, 4 FR-3.3, 5 FR-4.3, 1 FR-5.2, 2 FR-6, 2 FR-7.2, 2 FR-8.2, 1 FR-9.2, 4 FR-10.2 parametrized, 7 FR-11.5).

### Removed

- `.gitignore:63` line `docs/features/**/.qa-gate.json` (FR-1.4 — QA-gate JSON files are now committable evidence at `docs/features/{id}-{slug}/.qa-gate.json`). Existing `.qa-gate.json` files for features 096, 108, 112 added to git in their legacy schemas (informational only; not migrated to canonical schema per design TD-8).

## [4.17.1] - 2026-05-12

### Changed

- **workflow_state_server MCP** (feature 112 / FR-2) — `_workspace_uuid` lazy
  global is now forwarded to engine functions (`init_feature_state`,
  `init_project_state`, `activate_feature`, `init_entity_workflow`,
  `transition_entity_phase`, `complete_phase`, `transition_phase`,
  `promote_task`) and to inline `db.update_entity` calls inside
  `_process_complete_phase` / `_process_transition_phase`. Writes now route
  through the canonical workspace_uuid path instead of relying on the
  database-layer `project_id` deprecation shim.
- **`list_features_by_phase` / `list_features_by_status`** MCP tools default
  to single-workspace results (current `_workspace_uuid`). Pass
  `project_id="*"` for the legacy cross-workspace behavior; pass a specific
  12-char project_id to JOIN-resolve through `workspaces.project_id_legacy`
  for backward compat.
- **`register_entity` call sites** (feature 112 / FR-4 partial) —
  `task_promotion.py`, `server_helpers.py`, and `entity_server.py`
  (`_process_create_key_result`) converted from `parent_type_id=` to
  `parent_uuid=`. Remaining alias-drop and 30-site test migration deferred
  to backlog #00390.
- **`session-start.sh` workspace affiliation** (feature 112 / FR-6) — reads
  `workspace_uuid` from `.meta.json` (not legacy `project_id`); exports
  `workspace_uuid_short` (first 8 chars) for the session header line.

### Removed

- `ENTITY_PROJECT_ID` env-var override (feature 112 / FR-3). Use
  `ENTITY_WORKSPACE_UUID` instead — consulted by `resolve_workspace_uuid`
  per the workspace identity precedence chain.
- **`parent_type_id` references in command prompts** (feature 112 / FR-5) —
  14 stale `parent_type_id` references removed from `create-feature.md`,
  `secretary.md`, and `create-project.md`. Commands now pass `parent_uuid`
  to `register_entity`.

## [4.17.0] - 2026-05-11

### Added

- **Workspace identity foundation** (feature 108) — entity registry now scopes
  all writes via `workspace_uuid` (UUIDv4) persisted in
  `.claude/pd/workspace.json` per project. `UNIQUE(workspace_uuid, type_id)`
  enforces cross-project isolation at the DB level. New
  `resolve_workspace_uuid` 4-step precedence chain (env var → file → DB
  recovery → fresh write with `fcntl.flock` atomic synchronization). New
  `ensure_workspace_uuid` shell helper sourced by `session-start.sh` and
  `meta-json-guard.sh`, exporting `WORKSPACE_UUID` for subprocess
  inheritance.
- **Migration 11 — reversible schema migration** introducing the
  `workspaces` table, rebuilding `entities` with `workspace_uuid NOT NULL`,
  and adding the `wp_autofill_workspace_uuid` + `wp_reject_orphaned_insert`
  trigger pair on `workflow_phases`. Forward+reverse migrations verified
  byte-identical via `migration-11-schema-diff.txt`. New `MIGRATIONS_DOWN`
  dispatcher pattern (first reversible migration in the repo).
- **`doctor` workspace consistency check** (FR-17) —
  `check_workspace_uuid_consistency` validates `.claude/pd/workspace.json`
  matches the `workspaces` DB row, reporting drift severity per
  AC-20/21/22.

### Changed

- **Entity registry API** — `register_entity` and related write methods
  now accept `workspace_uuid` kwarg; legacy `project_id` kwarg retained as
  deprecation alias during transition (emits `DeprecationWarning` when
  both are supplied). `parent_type_id` kwarg replaced by `parent_uuid`
  (production `parent_type_id` sweep deferred to backlog #00363/#00364).
- **`doctor` referential integrity check** — rewritten to flow through
  `parent_uuid` joins exclusively (Migration 11 dropped the
  `parent_type_id` column). `_fix_parent_uuid` fixer deleted
  (parent_type_id-based recovery no longer meaningful);
  `_fix_self_referential_parent` simplified to NULL `parent_uuid` only.
- **`doctor` schema-version expectation** — `ENTITY_SCHEMA_VERSION`
  bumped from 9 to 11 to match post-Migration-11 production schema.

### Fixed

- Doctor referential integrity check no longer crashes against
  post-Migration-11 databases (`SELECT parent_type_id FROM entities`
  against the dropped column raised `sqlite3.OperationalError`).

## [4.16.17] - 2026-05-10

### Fixed

- **SessionStart hook broken-pipe failure** (feature 107) — `plugins/pd/hooks/session-start.sh` no longer surfaces `SessionStart:startup hook error / Failed with non-blocking status code: No stderr output` when Claude Code closes the hook's stdout (during `/clear`, `/compact`, or specific bootstrap paths in CC v2.1.x). The two `cat <<EOF` heredoc emission sites are replaced with the new `safe_emit_hook_json` helper (printf-based, EPIPE-guarded via `{ ...; } 2>/dev/null || true`), and `install_session_start_traps` adds an EXIT trap that emits a fallback `{}` only on failure paths. `trap '' PIPE` is retained at line 13 (now documented as co-load-bearing). RCA: `docs/rca/20260508-110928-sessionstart-skills.md`. Performance: 42 ms FASTER than baseline (escape_json skipped on jq path).

### Added

- **`plugins/pd/hooks/lib/session-start-helpers.sh`** — new helper library: `safe_emit_hook_json`, `pd_log_diagnostic` (TSV diagnostic log with bash-side rotation at 1 MB), `pd_log_session_start_diagnostic`, `install_session_start_traps`, ERR/EXIT trap handlers with defensive `set +e`. Honors `PD_SESSION_START_LOG` env var (default `$HOME/.claude/pd/session-start.log`). Bash 3.2 compatible (uses `${!varname}` indirect expansion, not `eval`).
- **`docs/dev_guides/hook-development.md`** — new section "Broken-pipe handling for hooks emitting structured output" documents the `set -e` + `cat <<EOF` failure mode, why `trap '' PIPE` alone is insufficient, and the canonical `safe_emit_hook_json` + `install_session_start_traps` pattern.
- **`plugins/pd/hooks/tests/check-no-unsafe-writes.sh`** — FR8 static guard: forbids line-leading `cat <<` heredoc in `session-start.sh`. Uses POSIX `[[:space:]]` (BSD-portable on macOS).
- **`plugins/pd/hooks/tests/test-session-start-broken-pipe.sh`** — 9 sub-tests covering closed-stdout pre-write/mid-write/AND-stderr (FR1–FR3), happy-path JSON shape (FR4), log schema + rotation (FR5/FR5b), JSON encoding parity (R1), `PD_FORCE_BUILD_CONTEXT_FAIL` recovery (R7), first-run directory creation (AC12), and recovery-of-recovery (FR5).
- **Bench harness** (`plugins/pd/hooks/tests/bench-session-start.sh`) — NFR2 latency budget verification using `git worktree add` against merge-base for apples-to-apples comparison.

## [4.16.16] - 2026-05-06

### Changed

- **QA findings batch cleanup** (feature 106, closes #00310-#00319) — closes
  10 deferred QA findings from features 104+105 in a single batch.
  - `capture-on-stop.sh` test-injection seam now gated by `CLAUDE_CODE_DEV_MODE=1`
    (defense-in-depth; production behavior unchanged when flag unset).
  - 3 hook test scripts (`test-tag-correction.sh`, `test-capture-on-stop.sh`,
    `test-session-start.sh`) now run as part of `bash plugins/pd/hooks/tests/test-hooks.sh`.
  - `test-session-start.sh` consolidated with the deleted
    `test_session_start_cleanup.sh` (6 tests covering both
    `cleanup_stale_correction_buffers` and `cleanup_stale_mcp_servers`,
    sed-extract pattern applied to both function extractions).
  - `test_category_mapping` split into per-branch hermetic functions.
  - `validate.sh` log_info ordering corrected (exclusion success now prints
    before allowlist success, matching the actual check order).
  - `secretary.md` R-8 note no longer hardcodes a stale line number.
  - `docs/dev_guides/component-authoring.md` gains a "Committed vs gitignored
    evidence paths" subsection (process learning from feature 105).
  - Feature 104 design.md TD-2 amended to canonicalize the test-injection seam.

## [4.16.15] - 2026-05-06

### Changed

- **Codex reviewer routing coverage extended** (feature 105) — added the
  `## Codex Reviewer Routing` preamble to 5 additional dispatch sites that
  were missed in feature 103's initial rollout: `commands/secretary.md`
  (dispatches `pd:secretary-reviewer`), `commands/taskify.md`
  (dispatches `pd:task-reviewer`), `commands/review-ds-code.md`
  (dispatches `pd:ds-code-reviewer`), `commands/review-ds-analysis.md`
  (dispatches `pd:ds-analysis-reviewer`), and `skills/decomposing/SKILL.md`
  (dispatches `pd:project-decomposition-reviewer`). When the
  `openai-codex/codex` plugin is installed, these reviewers now route via
  Codex; when not installed, they fall back to the standard pd reviewer
  Task. `pd:security-reviewer` continues to dispatch via standard
  Task pattern (Anthropic) at all sites for safety calibration.
  All 11 dispatch sites (existing 6 + new 5) now have the routing
  preamble. `validate.sh` tightens its codex-routing exclusion guard
  (else-branch `log_warning` → `log_error` + counter increment) and
  adds an allowlist+count assertion that catches drift in either direction
  (added file, removed file, or path substitution).

## [4.16.14] - 2026-05-06

### Added

- **Batch B test-hardening for feature 102** (feature 104, backlog #00298–#00306) —
  3 bash integration test scripts (`test-tag-correction.sh`, `test-capture-on-stop.sh`,
  `test-session-start.sh`) and 1 pytest module (`pattern_promotion/test_main.py`)
  closing 9 deferred test-coverage items from the feature 102 QA gate. New tests
  cover FR-1 hook regex set + 20-sample precision corpus (≥9/10 corrections, ≤2/10
  noise — verified 10/10 + 0/10 on first run), FR-2 Stop-hook orchestration
  (10 ACs incl. transcript-join truncation, category mapping, cap+overflow,
  log rotation), FR-1.5 stale-buffer cleanup, and pattern_promotion CLI seam
  (FR-7 enumerate JSON contract + FR-8 argparse tolerance).
- **`validate.sh` Hooks.json Registration Contract section** — 4 jq/grep
  assertions guarding the hooks.json shape feature 102 depends on
  (UserPromptSubmit length, Stop length + 2nd entry async/timeout, retrospecting
  SKILL.md `extract_workarounds` reference).

### Changed

- **`capture-on-stop.sh`** — added optional test-injection seam
  (`PD_TEST_WRITER_PYTHONPATH` / `PD_TEST_WRITER_PYTHON` env vars) so tests
  can route the writer dispatch to a stub. No behavior change in production
  (env vars unset by default).

### Fixed

- **`tag-correction.sh:20`** — header comment corrected from
  `'12-pattern regex set'` to `'8-pattern regex set'` (matches the actual
  `patterns=()` array; `#00305` verified already mitigated).
- **`session-start.sh`** — removed vestigial single-line comment misidentifying
  `cleanup_stale_correction_buffers` (`#00304`).

## [4.16.13] - 2026-05-03

### Added

- **Codex reviewer routing** (feature 103) — when the `openai-codex/codex`
  plugin is installed, all pd reviewer dispatches **except**
  `pd:security-reviewer` route through Codex's `task --prompt-file`
  instead of the in-process pd reviewer Task. Security review stays on
  Anthropic Claude (safety-calibration reasons). New shared reference
  `plugins/pd/references/codex-routing.md` documents the detection
  helper (with realpath-under-cache-root path-integrity check),
  foreground/background dispatch patterns (temp-file delivery via
  single-quoted heredoc — no argv-interpolation injection), the
  codex→pd JSON field-mapping table, and graceful fallback to pd
  reviewer Task on detection failure or schema mismatch.
  Reviewer-dispatching commands carry routing preambles.
  `validate.sh` enforces the security-reviewer exclusion via a
  per-file regression guard.

## [4.16.12] - 2026-05-03

### Added

- **Memory pipeline capture closure** (feature 102, backlog #00052 + #00064-66) —
  closes the capture-side gap in feature 101's memory flywheel by adding two
  new hooks and three surgical promote-pattern improvements:
  - **`tag-correction.sh`** (new UserPromptSubmit hook) — regex-tags user
    prompts containing corrective phrasing ("no don't", "stop", "revert",
    preference statements) into a per-session JSONL buffer. Bash + jq, <10ms.
  - **`capture-on-stop.sh`** (new Stop hook, async:true, timeout:30) — reads
    correction buffer at session end, joins each tag with the next assistant
    response from the transcript, emits candidate KB entries via
    `semantic_memory.writer` with `confidence: low`, `source: session-capture`.
    Cap of 5 candidates per Stop tick (configurable via new
    `memory_capture_session_cap` key in `pd.local.md`); overflow logged to
    `~/.claude/pd/capture-overflow.log`.
  - **`session-start.sh::cleanup_stale_correction_buffers`** — sweeps
    correction-buffer JSONL files older than 24h to prevent disk pollution
    from crashed sessions.
  - **`extract_workarounds.py`** (new standalone Python) — invoked at retro
    skill runtime to deterministically extract workaround patterns from
    `implementation-log.md` (decision-followed-by-≥2-failures heuristic) and
    inject them as candidates into the retro-facilitator dispatch prompt.

### Changed

- **`/pd:promote-pattern` classifier** — `decide_target` now requires
  `max_score >= 2` for the keyword path to win (was `>= 1`); single-keyword
  matches now correctly trigger LLM fallback. Fixes the 3/4 misclassification
  observed on the dogfood corpus where entries containing only "reviewer"
  were misclassified to `agent`.
- **`/pd:promote-pattern enumerate`** — output JSON now uses top-level
  `entries` key with new per-entry fields `enforceability_score` (deontic-modal
  density) and `descriptive` (boolean, score==0). Entries with
  `descriptive: true` are excluded by default; pass `--include-descriptive` to
  include them. Output array is sorted by `enforceability_score` DESC.
- **`pattern_promotion` CLI argparse** — replaced `parse_args` with
  `parse_known_args` per subparser. Unknown args now emit a stderr warning
  and exit 0 instead of `SystemExit(2)`. Recognized typos (e.g.
  `--entries`) get a suggestion to invoke via `/pd:promote-pattern`.

## [4.16.11] - 2026-05-02

### Added

- **Memory flywheel loop closure** (feature 101, backlog #00053) — wired
  the existing memory-subsystem infrastructure into a self-improving loop
  across 6 FRs:
  - **FR-2 FTS5 self-heal:** new `--rebuild-fts5` CLI subcommand in
    `semantic_memory.maintenance`; session-start integrity check
    auto-detects empty `entries_fts` and rebuilds; diagnostic JSON at
    `~/.claude/pd/memory/.fts5-rebuild-diag.json` with refire history.
  - **FR-3 mid-session recall tracking:** `search_memory` MCP now
    bumps `recall_count` for returned entries (set-deduped, best-effort
    on locked DB).
  - **FR-4 confidence upgrade path:** new `_recompute_confidence` (in
    new `semantic_memory._confidence` module), `MemoryDatabase.scan_upgrade_candidates`
    + `MemoryDatabase.batch_promote` public methods, `upgrade_confidence`
    wrapper called after `decay_confidence` in `--decay` flow, inline
    hook in `merge_duplicate`. OR-semantics over observation gate +
    use gate (with `influence_count >= 1` outcome floor to prevent
    rich-get-richer popularity promotion).
  - **FR-5 source_project filter at influence recording:**
    `record_influence_by_content` MCP now filters candidate entries by
    current `_project_root`; null-project bypass with stderr warning.
  - **FR-1 prose-block restructure (14 sites):** unconditional
    `record_influence_by_content` invocation at all reviewer-return
    points across `specify.md`, `design.md`, `create-plan.md`,
    `implement.md` with HTML-comment markers (`s1`-`s14`) and
    `Influence recorded: N matches` output line.
  - **FR-6 promote-pattern adoption trigger:** new Step 4c.1 in
    retrospecting skill enumerates qualifying KB entries via
    `pattern_promotion enumerate --json` subprocess and surfaces
    `/pd:promote-pattern` with YOLO auto-chain.
- **`memory_promote_use_signal` config key** (default 5) for FR-4 use-gate
  threshold. `K_OBS_HIGH` / `K_USE_HIGH` auto-derived as `K_* * 2`.
- **`semantic_memory.audit` CLI** for per-feature SC-1 dogfood validation.
- **`check_block_ordering.py`** validates FR-1 marker positioning across
  all 4 command files (2/2/3/7 distribution).

### Changed

- **`MemoryDatabase`** gained `scan_upgrade_candidates` and `batch_promote`
  helpers (parallel to existing `scan_decay_candidates` / `batch_demote`)
  to close the direct-`db._conn` access anti-pattern.
- **`session-start.sh`** runs `check_fts5_integrity` before decay so memory
  injection sees a populated keyword-search index.

### Notes

- RED tests for FR-2/3/4/5/6 are deferred per qa-override.md (high-leverage
  upstream rigor traded against test-debt; live FR-2 rebuild verified
  end-to-end on user's DB). FR-1 sidecar JSONL capture mechanism not yet
  wired in the 14 prose blocks (audit chain follow-up). All deferred items
  documented in `docs/features/101-memory-flywheel/qa-override.md`.

## [4.16.10] - 2026-04-30

### Changed

- **Backlog cleanup** (feature 100, AUDIT-ONLY) — closed 15 backlog items: 7 HIGH already-shipped (#00139→089, #00140→088, #00141→089, #00142→refactored-away, #00143→089, #00146→089, #00172→091, all code-level verified), 6 testability HIGH already-shipped via feature 097's TestIso8601PatternSourcePins (#00247-#00252), 2 architectural close-with-rationale (#00144 circular over-defensive on test infrastructure, #00145 LOC accounting process artifact). Plus 5 fully-closed sections archived to `backlog-archive.md` via `/pd:cleanup-backlog --apply`. Net: active backlog 153 → 142, **0 HIGH-severity items now open**. Zero functional code change.

## [4.16.9] - 2026-04-30

### Added

- **Preventive hooks/checks/commands** (feature 099) — eight preventive measures derived from features 097-098 retrospective weakness review:
  - **`/pd:cleanup-backlog`** — new command + Python script. Archives fully-closed per-feature sections from `backlog.md` to `backlog-archive.md`. Modes: `--dry-run` (default), `--apply`, `--count-active`. Skip-on-path-override prevents commit pollution from fixture-based runs.
  - **`/pd:test-debt-report`** — new read-only aggregator. Scans `*.qa-gate.json` + active testability backlog tags; produces 4-column markdown table sorted by open-count.
  - **`pre-edit-unicode-guard`** — new PreToolUse hook (Write/Edit matcher). Warns (non-blocking) on tool input containing codepoints > 127. Catches Edit-tool Unicode-stripping at call site instead of via downstream AC-grep failure.
  - **Doctor "Project Hygiene" section** — three new checks: `check_stale_feature_branches` (severity-split: warn for completed/cancelled/abandoned/archived; info for no-entity/unknown; silent for active or merged), `check_tier_doc_freshness` (awk-based frontmatter parser, no PyYAML), `check_active_backlog_size` (subprocess to `cleanup_backlog.py --count-active`).
  - **QA gate test-only-mode** — `qa-gate-procedure.md` §4 `bucket()` extended with `is_test_only_refactor` kwarg. When the diff touches only test files (`.py` anchored), test-deepener gaps with `mutation_caught=false` and no cross-confirm auto-downgrade HIGH→LOW (instead of HIGH→MED). Prevents recursive test-hardening backlog accumulation.
  - **Spec-reviewer additions** — two new challenge categories in `spec-reviewer.md` + `specifying/SKILL.md` Self-Check: "Recursive Test-Hardening" (flags FRs referencing test classes without architectural rationale) and "Empirical Verification" (judgment-based: load-bearing stdlib runtime claims need `>>> expr → result` lines).

### Changed

- `bucket()` in qa-gate-procedure.md §4 — extended signature with default-False `is_test_only_refactor` kwarg; backward-compat preserved.
- `hooks.json` — added `pre-edit-unicode-guard.sh` to PreToolUse Write/Edit matcher (coexists with existing `meta-json-guard.sh`).

## [4.16.8] - 2026-04-29

### Changed
- **Documentation: tier-doc frontmatter sweep** (`#00289`, feature 098) — refreshed 6 tier docs (`docs/user-guide/{overview,installation,usage}.md`, `docs/technical/{architecture,workflow-artifacts,api-reference}.md`) using parallel audit subagents (5+1 batches). Fixes include: phase sequence (`plan → tasks` → `create-plan`), MCP server name (`workflow-state` → `workflow-engine`), deprecated `/pd:secretary mode yolo` → `/pd:yolo on`, MCP signature corrections (complete_phase, transition_phase, get_lineage, search_memory), expanded hook table 6→16, recent-feature index update. Zero code change.

## [4.16.7] - 2026-04-29

### Changed
- **Test hardening: `TestIso8601PatternSourcePins` v2 refactor** (`#00278`, feature 097) — refactored source-pin tests to use exact-string equality, component-flag assertions, AST-walk open-set call-site discovery (immune to comment/docstring false-fails), curated 13-script Unicode-Nd parametrize, and identity-pin across `database`/`_config_utils`. Net pytest +14 cases (224→238 narrow). Zero production behavior change. Closes 8 sub-items consolidated from #00278-#00285. THIRD production exercise of feature 094 pre-release QA gate.

## [4.16.6] - 2026-04-29

### Changed
- **Architectural: `_ISO8601_Z_PATTERN` co-located with producer** (`#00277`, feature 096) — moved the ISO-8601 Z-suffix regex validator from `semantic_memory/database.py` (consumer) to `semantic_memory/_config_utils.py` (producer, alongside `_iso_utc`). Closes the recursive test-hardening pattern flagged across features 091/092/093/095. Zero behavior change. Convention seeded in-source: format validators live with their producing module.

## [4.16.5] - 2026-04-29

### Added
- **Test-hardening sweep for `_ISO8601_Z_PATTERN` mutation-resistance gaps** (feature 095 closes backlog #00246-#00252): 17 new parametrized assertions in `plugins/pd/hooks/lib/semantic_memory/test_database.py` pinning source-level structural invariants. New `TestIso8601PatternSourcePins` class with 5 methods using stable Python public attributes (`pattern.pattern`, `pattern.flags & re.ASCII`) for character-class + flag pins (advisor consensus: prefer over `inspect.getsource()` text-grep where signal is equivalent), plus `inspect.getsource()` only for call-site `.fullmatch()` source pin where call-form IS the contract. Cross-call-site rejection parity extended (#00251) and partial Unicode-injection coverage added at all datetime field positions (#00252) for both `scan_decay_candidates` and `batch_demote`. Pytest baseline: 197 → 214 (exact +17 delta).

### Tests
- Test-only feature; zero production code changes (`database.py` unchanged). Catches 4 mutation classes that all 18 prior behavior tests miss: (1) swap `[0-9]` → `\d`, (2) drop `re.ASCII` flag, (3) single-call-site `.fullmatch()` → `.match()` revert, (4) mid-string single Unicode-digit substitution.

### Process
- **First production exercise of feature 094's pre-release adversarial QA gate** (Step 5b in `/pd:finish-feature`). Gate dispatched 4 reviewers in parallel against feature 095's diff before merge; all 4 returned APPROVED (security: 0 findings; code-quality: 1 import-ordering MED fixed inline; implementation: 0 blockers; test-deepener: 3 HIGH meta-mutation gaps remapped to MED via AC-5b narrowed-remap because no cross-confirm by other reviewers). Final aggregate: 0 HIGH / 9 MED / 3 LOW → gate PASS. 8 MEDs auto-filed to backlog as #00278-#00285 per FR-7a. Closes feature 094 deferred-verification AC-13b empirically (`+++ b/test_database.py` confirmed in dispatch context).

## [4.16.4] - 2026-04-29

### Added
- **Pre-release adversarial QA gate (Step 5b in `/pd:finish-feature`)**: dispatches the 4 existing reviewer agents (`pd:security-reviewer`, `pd:code-quality-reviewer`, `pd:implementation-reviewer`, `pd:test-deepener` Step A only) in one parallel `Task()` batch against the feature branch diff before merge to develop. Severity rubric: HIGH-blocks merge (override via `qa-override.md` ≥ 50 chars trimmed-count), MED auto-files to backlog with per-feature section heading, LOW writes to `.qa-gate-low-findings.md` sidecar (folded into retro.md by the retrospecting skill). HEAD-SHA-keyed `.qa-gate.json` cache provides idempotency with atomic-rename writes + corruption recovery. YOLO mode does NOT auto-override HIGH findings — gate stops autonomous flow with non-zero exit, no `AskUserQuestion`. Closes structural gap surfaced across features 091/092/093 post-release adversarial QA cycles where the same 4 reviewers caught 3 HIGH production bugs after merge that they could have caught pre-merge (feature:094 FR-1..FR-12, backlog #00217).
- **`docs/dev_guides/qa-gate-procedure.md`** (NEW): full procedural reference for the gate — 12 sections covering dispatch prompts (§1), test-deepener Step A invocation (§2), `python3 -c` JSON parse contract with stdlib-only schema validation (§3), severity bucketing two-phase logic with `normalize_location()` cross-confirmation (§4), per-feature backlog sectioning + ID extraction with empty-fallback (§5), LOW sidecar format (§6), idempotency cache with atomic-rename + corruption handling (§7), override path with per-section trimmed-count via awk pipeline (§8), incomplete-run policy (§9), YOLO surfacing (§10), large-diff fallback at >2000 LOC (§11), and override-storm warning at ≥3 overrides (§12).

### Changed
- **`pd:retrospecting` skill** now folds `.qa-gate.log` (audit + telemetry) and `.qa-gate-low-findings.md` (LOW findings) sidecars from feature dirs into `retro.md` under a `## Pre-release QA notes` H2 section, then deletes the consumed sidecars (FR-7b).

### Tests
- **3 new anti-drift tests** in `test-hooks.sh`: `test_finish_feature_step_5b_present` (12 grep assertions), `test_finish_feature_under_600_lines` (size constraint), `test_qa_gate_procedure_doc_exists` (procedure doc + FR markers). Test count: 111 → 114 PASS.

## [4.16.3] - 2026-04-29

### Fixed
- **`sync-cache.sh` now detects any pd marketplace install**: the SessionStart hook's grep at `plugins/pd/hooks/sync-cache.sh:21` was hardcoded to `my-local-plugins/pd/`, so installs under any other marketplace (e.g. `pedantic-drip-marketplace`) silently exited 0 without syncing — every session-start hook fired as a no-op. The grep now matches `.../cache/<marketplace>/pd/<version>` and the marketplace.json target is derived from the matched installPath, giving a single source of truth for both sync targets. Two regression tests added to `test-hooks.sh` (`test_sync_cache_detects_arbitrary_marketplace`, `test_sync_cache_marketplace_json_target_derives`).

## [4.16.2] - 2026-04-24

### Fixed
- **Unicode-digit bypass in `_ISO8601_Z_PATTERN`**: pattern now uses `[0-9]` literal + `re.ASCII` flag instead of `\d`. Python 3's bare `\d` on `str` patterns accepts Unicode digit codepoints (Arabic-Indic `٠١٢`, Devanagari `०१२`, fullwidth `０１２`) — an attacker-crafted `not_null_cutoff` like `'２０２６-04-20T00:00:00Z'` passed validation but produced undefined SQLite lex ordering (feature:093 FR-1, #00219 HIGH).
- **Trailing-newline bypass via `$` anchor**: call sites now use `re.fullmatch()` instead of `re.match()`. Python's `$` anchor (non-multiline) matches before a trailing `\n`, so `'2026-04-20T00:00:00Z\n'` passed validation — log-injection vector (feature:093 FR-2, #00220 MED).
- **`batch_demote` now validates `now_iso` format symmetrically**: same hardened `_ISO8601_Z_PATTERN.fullmatch()` as `scan_decay_candidates`. The 092 `not now_iso` truthy check caught empty strings only — whitespace-only, newline-only, zero-width-space, and 5-digit year (`'10000-01-01T00:00:00Z'`) silently passed, with the 5-digit year case inverting SQLite lex ordering on the idempotency guard. Empty-ids short-circuit preserved (feature:093 FR-3, #00221 MED).

### Changed
- **Error message repr bounded to 80 characters** (`{!r:.80}`) in both `scan_decay_candidates` stderr warning and `batch_demote` ValueError message — defense-in-depth log-leak mitigation (feature:093 FR-6, #00226 co-landed).

## [4.16.1] - 2026-04-24

### Fixed
- **DoS vector in `MemoryDatabase.scan_decay_candidates`**: `scan_limit < 0` is now clamped to 0 before SQL binding. SQLite `LIMIT -1` = unlimited, which on populated knowledge banks could materialize the entire `entries` table — documented behavior said "yields zero rows" but was factually wrong for negatives (feature:092 FR-1, #00193).
- **`MemoryDatabase.scan_decay_candidates` format validation**: Malformed `not_null_cutoff` (e.g., `+00:00` suffix, empty, non-ISO) now logs a stderr warning and returns an empty generator instead of silently executing SQL with wrong data. Production caller (via `_iso_utc`) never triggers the warning path (feature:092 FR-5, #00197).
- **`MemoryDatabase.batch_demote` empty `now_iso` validation**: Raises `ValueError` when `ids` is non-empty but `now_iso` is empty (empty-ids short-circuit preserved) to prevent `updated_at=""` corruption (feature:092 FR-8, #00200).
- **Filesystem-root write hazard in AC-22b/c test harness**: `test-hooks.sh` fault-injection tests now use single-quoted `trap` body + triple `mktemp -d` guards (failure / non-empty / is-directory) so a `mktemp` failure can no longer lead to creating `/semantic_memory` at filesystem root (feature:092 FR-2, #00194).
- **AC-4d production-file invariant was a silent no-op**: test-hooks.sh AC-22b/c now use `git -C "$(git rev-parse --show-toplevel)"` for the mutation check, so it actually fires when production `maintenance.py` is dirty. Verified via manual fire-test (feature:092 FR-3, #00195).
- **Symlink-follow vector in `cp -R`**: changed to `cp -R -P` (no-dereference) so planted symlinks in the source tree can't redirect the fault-injection copy (feature:092 FR-4, #00196).

### Changed
- **`_run_maintenance_fault_test` helper** extracted in `test-hooks.sh` — consolidates ~55 lines of duplicated scaffold between AC-22b (SyntaxError) and AC-22c (ImportError). Parametrized by `inject_mode` (append/prepend) + payload (feature:092 FR-7, #00199).
- **AC-22b/c PASS markers**: test-hooks.sh now emits explicit `AC-22b PASS: ...` / `AC-22c PASS: ...` lines from inside the subshell (where `raw_exit` is in scope) so grep-based DoD checks match actual output (feature:092 FR-9, #00201).
- **Feature 091 spec clamp values corrected** from stale `[1000, 500000]` to actual `[1000, 10_000_000]` at two locations in `docs/features/091-082-qa-residual-cleanup/spec.md` (feature:092 FR-6, #00198).

## [4.16.0] - 2026-04-20

### Added
- **`MemoryDatabase.scan_decay_candidates`** public method — encapsulates the decay-candidate read path previously inlined at `maintenance._select_candidates`. Closes the "Direct `db._conn` Access" anti-pattern (feature:091 FR-4, #00078).
- **`test-hooks.sh` AC-22b / AC-22c blocks** — SyntaxError and ImportError fault-injection tests for `run_memory_decay` using a temp-PYTHONPATH subshell harness. Extends AC-22 coverage beyond the file-missing case (feature:091 FR-3, #00077).

### Changed
- **Decay semantic-coupling warning predicate** — `memory_decay_medium_threshold_days <= memory_decay_high_threshold_days` now emits the stderr warning (previously only `<`). Warning text updated to reflect the inclusive semantics (feature:091 FR-2, #00076).
- **`docs/backlog.md` closure markers** — 22 previously-fixed items from 082/088/089 and 1 partial (#00116) now carry explicit `(fixed in feature:N — ...)` markers. Aligns backlog with actual remediation state (feature:091 FR-1).

### Fixed
- **Dead `updated_at IS NULL` SQL branch** removed from `MemoryDatabase._execute_chunk`. Schema enforces `NOT NULL` on `updated_at`; the branch was unreachable (feature:091 FR-5, #00079).
- **Test isoformat drift** — `TestSelectCandidates.test_partitions_six_entries_across_all_buckets` now uses the test-local `_iso()` helper (Z-suffix) instead of `.isoformat()` (`+00:00` suffix). Eliminates silent SQL boundary divergence between test fixtures and production (feature:091 FR-6, New-082-inv-1).

## [4.15.11] - 2026-04-19

### Added
- **Shared `emit_hook_json` helper** in `plugins/pd/hooks/lib/common.sh` — guarantees every `hookSpecificOutput` block includes the CC-required `hookEventName` field. Hook authors should prefer this over hand-rolled JSON emission.
- **`cleanup-stale-versions.sh` SessionStart hook** — deletes cached `pd/X.Y.Z/` directories that don't match the active version in `~/.claude/plugins/installed_plugins.json`. Silent no-op when no stale dirs exist. Prevents long-running sessions from picking up pre-fix hook scripts.
- **`validate.sh` hook-schema scanner** — every `"hookSpecificOutput":` emission must have `hookEventName` in the same file, else CI fails. Emitter-only detection (skips `tests/` consumers and `lib/` helpers).
- **Hook JSON schema documentation** in `docs/dev_guides/hook-development.md` — covers the `hookEventName` contract, CC's cross-event error attribution gotcha, stale-cache cleanup guidance, and preferred helper usage.

## [4.15.10] - 2026-04-19

### Security
- **ReDoS hardening** in `pattern_promotion/generators/hook.py`: `_is_complex_regex` now detects nested-quantifier patterns like `(a+)+b` via `_NESTED_QUANTIFIER_RE`, preventing attacker-authored KB regexes from hanging `/pd:promote-pattern` via catastrophic backtracking (CWE-1333)

### Changed
- **Influence debug log atomic 0o600 creation** now uses `os.fchmod(fd, 0o600)` after `os.open` instead of `os.umask(0)` manipulation. The prior pattern leaked umask=0 to unrelated `os.open` calls in concurrent asyncio coroutines; fchmod-on-fd is race-free and does not touch process-global state
- **Rotation failure isolated from write failure** in `_emit_influence_diagnostic`: transient `os.rename` failures now emit a one-shot rotation warning and continue to append to the oversized log, rather than permanently silencing all subsequent diagnostic writes
- **`memory_dedup_threshold` routed through `resolve_float_config`** for bool-rejection / type-coercion / clamp / warn-once parity with other memory-server thresholds
- **Hook generator test stubs** now construct JSON bodies via `json.dumps` (compact separators) and wrap bash assignments with `shlex.quote`; previously-raw f-string interpolation could produce malformed JSON for samples containing shell/regex metacharacters (CWE-116 correctness hole)

### Added
- Regression tests: caller-passed threshold bypass (FR-6 #00087), 10 MB rotation boundary off-by-one cases (#00092), ReDoS classifier cases (#00085), JSON/shell quoting roundtrip (#00088), end-to-end bash subprocess roundtrip (#00093)

### Fixed
- Backlog items #00085-#00094 (feature 080/085 post-release QA findings) addressed in feature 086-memory-server-qa-round-2. #00090 verified as already mitigated.

## [4.15.9] - 2026-04-19

### Added
- Docs-sync regression guards in `validate.sh`: block `threshold=0.70` literal in non-test Python files; require >= 3 `memory_influence_*` references in README_FOR_DEV.md
- Circular-import smoke test in `validate.sh` covering `semantic_memory.config_utils` and `ranking` boundaries
- Golden-file snapshot tests for `_render_block` + `insert_block` outputs (regression oracle for future pattern-promotion changes)

### Changed
- Extracted shared `resolve_float_config()` helper to `semantic_memory/config_utils.py`; eliminates ~80 LOC of near-duplicate float-config resolution between `mcp/memory_server.py` and `hooks/lib/semantic_memory/ranking.py`; preserves `[0.01, 1.0]` threshold clamp
- `_emit_influence_diagnostic` influence log file now created with mode `0o600` atomically (previously inherited process umask, typically 0o644)
- `_emit_influence_diagnostic` rotates `influence-debug.log` to `.1` at 10 MB (previously unbounded growth)
- `_process_record_influence_by_content` now returns `tuple[str, float]` carrying the resolved threshold to the MCP wrapper, eliminating a redundant second resolution
- `_render_block` in `pattern_promotion/generators/_md_insert.py` rejects `entry_name` containing `-->`, `<!--`, or triple-backtick (prevents HTML comment marker corruption)
- Hook generator test stubs for `file_path_regex` / `content_regex` check kinds now embed actual `check_expression` for simple regexes; inject a manual-review comment for complex regexes (lookahead, backreference, inline flag)

### Removed
- Redundant `recorded` field from `_emit_influence_diagnostic` JSON output (was identical to `matched`)

### Fixed
- Backlog items #00067-#00074 (feature 080 QA bundle) closed in feature 085-memory-server-hardening

## [4.15.8] - 2026-04-19

### Fixed
- SessionStart resume hook error after /clear or /compact: ignore SIGPIPE so the hook exits cleanly when CC closes stdout early

## [4.15.7] - 2026-04-19

### Fixed
- Hook validation errors: added missing `hookEventName` field to `post-enter-plan.sh` and `post-exit-plan.sh` (latent bug surfaced by Claude Code enforcement change)

## [4.15.6] - 2026-04-18

### Fixed
- Migration 10 backfill: non-dict `phase_timing` values no longer crash the entire migration (type guard added)
- Migration 10 backfill: `skipped_phases` stored as string no longer produces char-by-char garbage rows (type guard added)
- Migration 10: uses `CREATE TABLE IF NOT EXISTS` for crash recovery on partial re-runs
- `query_phase_analytics` iteration_summary: events with `iterations=0` no longer silently dropped (falsy check fixed to `is not None`)
- `query_phase_events` limit: negative values no longer bypass the 500-row safety cap

## [4.15.5] - 2026-04-18

### Added
- Structured workflow execution data — new `phase_events` table (migration 10) records every phase transition as an immutable event. Enables cross-feature analytics without JSON parsing.
- Two new MCP tools: `record_backward_event` for tracking backward phase transitions, `query_phase_analytics` for querying phase durations, iteration summaries, backward frequency, and raw events.
- Automatic backfill of historical phase_timing data from existing entities on first migration.

## [4.15.4] - 2026-04-18

### Added
- Confidence decay for semantic memory — entries that go unrecalled automatically demote from high → medium → low confidence over configurable time windows. Decay runs on session start and is opt-in (disabled by default).
- Five new `memory_decay_*` config fields in `.claude/pd.local.md`:
  - `memory_decay_enabled` (default: false) — opt-in to enable decay on session start
  - `memory_decay_high_threshold_days` (default: 30) — days without recall before high → medium
  - `memory_decay_medium_threshold_days` (default: 60) — days without recall before medium → low
  - `memory_decay_grace_period_days` (default: 14) — grace period after creation before a never-recalled entry is eligible for decay
  - `memory_decay_dry_run` (default: false) — report what would be demoted without modifying the database

## [4.15.3] - 2026-04-16

### Added
- `memory_refresh_enabled` (default true) + `memory_refresh_limit` (default 5) config fields. At each `complete_phase` MCP call, the orchestrator now receives a compact memory digest (top-K medium/high-confidence entries relevant to the next phase) as a new `memory_refresh` field in the response. Eliminates session-start staleness for long multi-phase features.
- `memory_refresh` diagnostic event appended to `~/.claude/pd/memory/influence-debug.log` when `memory_influence_debug: true` (reuses 080's log file and debug flag).

### Changed
- `_process_search_memory` internal refactor: retrieval + ranking extracted into a shared `hybrid_retrieve()` helper so `memory_server` and the new workflow-state-side refresh path share the exact same ranking pipeline (no drift possible).

## [4.15.2] - 2026-04-16

### Fixed
- `RankingEngine` now rejects bool values for `memory_vector_weight`, `memory_keyword_weight`, and `memory_prominence_weight` config fields. Previously these used plain `float(config.get(...))`, which silently coerced `true` to `1.0` (Python bool is an int subclass). All four weights now go through `_resolve_weight` for consistent validation. Surfaced by post-080 adversarial QA pass.

## [4.15.1] - 2026-04-16

### Added
- Three `memory_influence_*` config fields in `.claude/pd.local.md` (and template): `memory_influence_threshold` (default 0.55), `memory_influence_weight` (default 0.05), `memory_influence_debug` (default false). Expose ranking-engine influence tuning that was previously hardcoded.
- Opt-in per-dispatch influence hit-rate diagnostics written to `~/.claude/pd/memory/influence-debug.log` (one JSON line per `record_influence_by_content` call). Enables measuring whether injected memory entries actually influence subagent output.

### Changed
- `record_influence_by_content` default cosine similarity threshold lowered from 0.70 → 0.55 to widen the match window. All 14 command-file callers migrated to let the new default take effect.
- `RankingEngine._prominence` coefficient for influence now config-driven (was hardcoded `0.05`); behavior unchanged at default.

## [4.15.0] - 2026-04-16

### Added
- `/pd:promote-pattern` command and `promoting-patterns` skill — converts a high-confidence knowledge-bank entry into an enforceable hook, skill, agent, or command. Keyword-scored target classification with bounded LLM fallback; atomic 5-stage apply with rollback and baseline-delta validation; idempotent KB marker prevents re-promotion.
- `pattern_promotion` Python package under `plugins/pd/hooks/lib/` — deterministic helpers (`enumerate`, `classify`, `generate`, `apply`, `mark` CLI subcommands) with 146 tests covering KB parsing, classifier regex tables, per-target generators (hook/skill/agent/command), apply rollback scenarios, and CLI serialization contract.
- `memory_promote_min_observations` config field (default: `3`) in `.claude/pd.local.md` — threshold for qualifying a KB entry for promotion.

## [4.14.19] - 2026-04-15

### Added
- `doctor_schedule` config field in `.claude/pd.local.md` — schedules automatic doctor health checks via CronCreate on session start
- Worktree parallel dispatch in `/pd:implement` — tasks now run in parallel via git worktrees (`.pd-worktrees/`); falls back to per-task serial on worktree failure, full-serial on SQLite BUSY, and halts on merge conflict
- `/security-review` pre-merge step in `/pd:finish-feature` and `/pd:wrap-up` — runs security review before merge; skipped gracefully when the command is unavailable
- Two new doctor checks: `check_security_review_command` (warns if `.claude/commands/security-review.md` is missing) and `check_stale_worktrees` (detects orphaned `.pd-worktrees/` entries)
- Bundled `plugins/pd/references/security-review.md` reference from upstream `anthropics/claude-code-security-review`

### Changed
- Doctor check count increased from 12 to 14

## [4.14.18] - 2026-04-12

### Changed
- `specifying` skill now separates Happy Paths from Error & Boundary Cases in spec template, with optional Truth Tables for complex branching
- `spec-reviewer` relaxes Truth Table mandate from hard blocker to optional recommendation
- `reviewing-artifacts` accepts legacy spec format alongside new Happy/Error structure for backward compatibility
- `breaking-down-tasks` replaces time-based sizing (5-15 min) with single-responsibility verification, adds Global Subagent Context header, and caps sequential chains at 15 tasks while allowing unlimited parallel scaling
- `task-reviewer` challenge patterns updated for subagent context verification, structural DoD validation, and dependency-aware batch limits
- Task count ceiling (3-50) removed across all reviewing agents to support uncapped agentic throughput

## [4.14.17] - 2026-04-12

### Fixed
- `pre-push-guard` hook no longer emits spurious JSON on every Bash call — eliminates "Hook output JSON validation failed" errors that appeared in sessions when push-guard checks ran against unrelated tool calls

## [4.14.16] - 2026-04-07

### Added
- `capture-tool-failure` hook (PostToolUseFailure event) — automatically captures Bash, Edit, and Write tool failures as knowledge bank entries for future sessions

### Changed
- Reviewer iteration cap in `/pd:implement` reduced from 5 to 3 — tighter review cycles prevent runaway iteration loops
- `capturing-learnings` skill now handles only user corrections; tool failure capture is delegated to the new `capture-tool-failure` hook

## [4.14.15] - 2026-04-03

### Added
- `store_memory` MCP tool now accepts an optional `source` parameter — callers can tag where a memory originated (e.g., `retrospective`, `implementation`, `review`) for traceability
- `record_influence_by_content` MCP tool — records memory influence using embedding similarity against stored content rather than requiring a memory ID; input text is chunked into paragraphs and matched independently
- Constitution category import — entries tagged with the `constitution` category in the knowledge bank are now searchable via `search_memory` alongside regular learnings
- Tier 1 quality gates on `store_memory` — entries shorter than a configurable minimum length are rejected at capture time; near-duplicate entries (above cosine similarity threshold) are also rejected before storage
- `reviewer_feedback_summary` field in Phase Context blocks — backward transitions now include a concise summary of the reviewer's feedback, giving the receiving phase agent a tighter signal on what to fix

### Changed
- Memory ranking weight for `influence` score redistributed from 0.20 to 0.05 — reduces over-promotion of frequently cited entries relative to recency and semantic relevance
- Review learnings threshold lowered to 1+ iterations — retrospectives now capture implementation learnings after a single review cycle rather than requiring multiple iterations
- Injection limit for memory entries at session start aligned with `max_memories` config — previously the limit was applied inconsistently across injection paths
- `source` field on memory entries validated against an allowlist — unrecognised source values are rejected at write time to keep provenance tags consistent
- All 14 influence tracking call sites migrated to use embedding-similarity matching — influence is now recorded based on content relevance rather than exact ID lookup

## [4.14.14] - 2026-04-03

### Added
- Knowledge bank entries from features 074 and 075 retrospectives — vocabulary resolution patterns, pseudocode-depth design, atomic commit boundaries, entity registry gotcha checklist

## [4.14.13] - 2026-04-02

### Changed
- Backward phase transitions now inject a `## Phase Context` block into the destination phase's prompt — contains summaries of all prior phases and the reviewer's referral reason, so the receiving phase agent has full context on what was tried and why work was sent back

## [4.14.12] - 2026-04-02

### Added
- Backlog entity sync — backlog items are now registered in the entity registry with status derived from inline annotations (`closed`, `promoted`, `fixed`, `already implemented`); previously backlog items were invisible to lineage and Kanban
- Brainstorm missing-file detection — brainstorm entities whose `.prd.md` file no longer exists are automatically archived during reconciliation

### Changed
- Entity reconciliation is now a single unified pass covering features, projects, brainstorms, and backlogs — one failure in any entity type no longer blocks the others from syncing

## [4.14.11] - 2026-04-02

### Added
- `/pd:taskify` command — standalone task breakdown; breaks any existing plan.md into tasks.md without running the full create-plan flow
- `relevance-verifier` agent — pre-implementation coherence check that validates the full artifact chain (spec→design→plan→tasks) before implementation begins; runs as part of the 360 QA verification sequence
- Backward travel system — reviewers can now send work back to an earlier phase (e.g., design back to spec) when fundamental issues are detected, not just reject the current artifact
- 360 QA — three-level sequential verification during implement: task-level compliance, spec-level alignment, and standards-level quality; each level must pass before the next runs
- Relevance gate in YOLO mode — coherence check between artifact chain and implementation scope runs automatically before implementation starts in autonomous mode

### Changed
- `/pd:create-plan` now produces both plan.md and tasks.md in a single 6-phase sequence — `create-tasks` is no longer a separate workflow step
- Workflow phase sequence reduced from 7 phases to 6: specify → design → plan (includes tasks) → implement → finish

### Removed
- `/pd:create-tasks` as a standalone workflow phase — functionality merged into `/pd:create-plan`; command file retained as deprecated stub for backward compatibility

## [4.14.10] - 2026-03-31

### Added
- `/pd:subagent-ras` command — research, analyze, and summarize any topic using parallel agents (codebase-explorer + internet-researcher), with synthesis via ras-synthesizer producing a structured decision-ready summary

## [4.14.9] - 2026-03-31

### Changed
- Upgraded secretary-reviewer agent from haiku to opus for more accurate routing decisions at the highest-uncertainty stage of the pipeline

## [4.14.8] - 2026-03-31

### Fixed
- `register_entity` now applies `parent_type_id` when re-registering an entity that previously had no parent — the prior INSERT OR IGNORE silently dropped the parent linkage
- `finish-feature` Step 6a now commits `.meta.json` after `complete_phase("finish")` — previously the file was left unstaged and excluded from the feature's final commit

## [4.14.7] - 2026-03-31

### Added
- Phase completion summary displayed before each phase transition prompt — shows iteration count, reviewer outcome (approved on first pass / after N iterations / review cap reached / approved with notes), artifacts produced, and any remaining reviewer feedback with `[W]`/`[S]` severity prefixes

## [4.14.6] - 2026-03-31

### Fixed
- Backlog items annotated with `(promoted →)`, `(closed:)`, `(fixed:)`, or `(already implemented)` now have their entity status correctly synced during backfill — previously these items remained in `open` status regardless of annotation
- Doctor `check_backlog_status` now detects items annotated as closed, fixed, or already-implemented that still carry an incorrect entity status, and auto-repairs them with `--fix`

## [4.14.5] - 2026-03-27

### Changed
- Brainstorm entities are automatically promoted to `promoted` status when a feature is created from them — prevents brainstorms from appearing as open/unresolved after promotion
- Doctor brainstorm status check now detects brainstorms linked to active features (previously only checked completed features)

## [4.14.4] - 2026-03-27

### Changed
- Reviewer fresh dispatches no longer embed full artifact content — reviewers read files via Read tool, reducing prompt size by 50-80%

## [4.14.3] - 2026-03-27

### Removed
- Secretary `mode` subcommand and `activation_mode` config field — YOLO autonomy now controlled solely by `/pd:yolo`
- `aware` mode injection in `inject-secretary-context.sh` — redundant with YOLO mode context injection

## [4.14.2] - 2026-03-27

### Changed
- Replaced custom `pd:code-simplifier` agent with Claude Code's native `/simplify` skill in implement command Step 5

### Removed
- Deleted `plugins/pd/agents/code-simplifier.md` — superseded by native skill

## [4.14.1] - 2026-03-27

### Added
- Event-driven dependency cascade — `update_entity(status="completed")` automatically unblocks dependents at DB layer
- Doctor `check_stale_dependencies` check with `--fix` auto-repair for stale `blocked_by` edges
- Reconciliation task `dependency_freshness` — cleans stale dependency edges at session start

## [4.14.0] - 2026-03-26

### Added
- Project scoping for the global entity registry — each entity is now associated with the project it was created in, enabling cross-project isolation and per-project entity queries
- `list_projects` MCP tool — lists all projects registered in the entity DB with their git metadata
- All entity MCP tools now accept an optional `project_id` parameter for cross-project entity lookup
- `add-to-backlog` now uses DB-backed sequential IDs — IDs are assigned from the `sequences` table rather than parsed from the backlog file, eliminating race conditions and file-parse fragility
- Doctor `check_project_attribution` check — detects entities missing project attribution and auto-backfills them with `--fix`

### Changed
- Entity DB schema migrated to version 8: new `project_id` column on entities, new `projects` table (git-aware registry), new `sequences` table for project-scoped sequential ID generation, and a `UNIQUE(project_id, type_id)` composite constraint replacing the former uniqueness constraint

## [4.13.25] - 2026-03-26

### Fixed
- `release.sh` now checks for stale remote tags before releasing and uses atomic push to prevent non-atomic releases

## [4.13.24] - 2026-03-26

### Added
- Memory search results are now embedded directly inside subagent Task prompt fields across all 5 workflow commands (specify, design, create-plan, create-tasks, implement) — past learnings are available to the subagent as part of its context rather than as a preamble outside the Task block
- Post-dispatch influence tracking — all 5 workflow commands call `record_influence` after each dispatch to improve future memory ranking based on what was actually used
- `memory_auto_promote` config option — enables automatic confidence promotion in `merge_duplicate()` when duplicate evidence exceeds the configured threshold (default: off)
- `memory_promote_low_threshold` and `memory_promote_medium_threshold` config options — control the evidence thresholds for auto-promoting low→medium and medium→high confidence entries
- `backfill-keywords` CLI action — retroactively extracts and stores keywords for existing memory entries; new entries start at 0% empty (was 97% empty before this run)
- `test-deprecation-warning.sh` and `test-memory-pattern.sh` — integration tests for the legacy memory injection deprecation path and memory pattern embedding behavior

### Changed
- Legacy `memory.py` session injection path deprecated — replaced by MCP-based injection with a 1-release escape hatch before removal

## [4.13.23] - 2026-03-25

### Added
- MCP servers (entity and workflow state) now start in degraded mode when the SQLite DB is locked and recover automatically once the lock is released — no manual restart required
- Session start now kills orphaned/stale MCP server processes that hold database write locks, preventing lock contention from a previous session

### Fixed
- `pd:doctor` lock diagnostic now identifies which process holds the write lock on the entities DB, making it easier to resolve lock conflicts

## [4.13.22] - 2026-03-25

### Added
- Shared `sqlite_retry` module (`with_retry` decorator + `is_transient` classifier) for consistent retry coverage across all MCP servers
- Concurrent-write integration tests validating multi-process SQLite contention handling

### Changed
- Entity server: 10 write handlers now have `@with_retry("entity")` retry coverage
- Memory server: 3 write handlers now have `@with_retry("memory")` retry coverage
- `MemoryDatabase` `busy_timeout` standardized from 5000ms to 15000ms (matching entity DB)
- `_run_cascade()` Phase B operations (cascade_unblock + rollup_parent) are now atomic within a single transaction
- `transaction()` context manager is now re-entrant (safe for nested calls)

### Fixed
- Silent partial commits under concurrent MCP server access — multi-statement writes now use `BEGIN IMMEDIATE`
- Entity server handlers with narrow exception clauses (ValueError only) now catch all exceptions for structured error responses

## [5.0.0] - 2026-03-25

### Added
- Project-scoped memory search — `search_memory` and session injection now filter by project with two-tier blend
- Recall dampening with 14-day time decay — stale frequently-recalled entries lose ranking advantage
- Notable catch capture — single-iteration blocker issues now stored as medium-confidence learnings
- `pd:doctor` command — 10 data consistency checks across entity DB, memory DB, workflow state, git branches, and filesystem with cross-project safety and backward-transition awareness
- Tiered keyword extraction for memory entries — regex heuristics extract keywords on capture; Gemini LLM fallback used when heuristic yields too few terms, improving future search recall
- Semantic deduplication at capture time — new memories are compared against recent entries using cosine similarity; entries above the `memory_dedup_threshold` (default 0.90) are suppressed to prevent redundant storage
- `record_influence` MCP tool — records when a retrieved memory influenced a subagent dispatch, incrementing an influence counter used by memory ranking
- `backfill-keywords` CLI action on the memory writer — retroactively extracts and stores keywords for existing memory entries that were captured before keyword extraction was available
- `memory_dedup_threshold` config option (default 0.90) — controls cosine similarity threshold above which a new memory entry is considered a duplicate and suppressed
- Influence tracking in memory prominence ranking — entries with higher influence counts are ranked more prominently in search results
- Atomic transaction support (`EntityDatabase.transaction()` context manager) — multi-step DB writes now commit or roll back as a unit, preventing partial state on failure
- Application-level retry with exponential backoff on 9 write-path MCP functions — transient SQLite lock errors are retried automatically instead of surfacing as failures
- PID file monitoring for MCP server instances (`~/.claude/pd/run/`) — server lifecycle is now trackable per process
- Memory enrichment in workflow phases — relevant past learnings are now injected into each subagent dispatch (specify, design, create-plan, create-tasks, implement) so context from previous projects informs current work
- `memory_relevance_threshold` config option (default 0.3) — low-scoring memory entries are filtered before injection, reducing noise
- Memory injection skips automatically when no relevant work context is detected, avoiding unhelpful entries on unrelated tasks
- Category-scoped memory retrieval per agent role — reviewers receive anti-patterns, code-simplifier receives patterns, etc.

### Changed
- SQLite `busy_timeout` increased from 5 s to 15 s — reduces lock contention errors under concurrent access
- Default `memory_injection_limit` reduced from 20 to 15 (repo override reduced from 50 to 20) — keeps session context focused

### Fixed
- Split-commit bug in phase transitions — partial writes can no longer leave the workflow state DB in an inconsistent state

### Removed
- OpenAI, Ollama, and Voyage embedding providers — only Gemini is supported for semantic memory; use `none` to disable embeddings

## [4.13.26] - 2026-03-23

### Fixed
- YOLO scaffold gate in finish-feature now runs README/CHANGELOG writer instead of skipping all documentation when tier directories are missing

## [4.13.25] - 2026-03-23

### Added
- `metadata.py` module — centralized metadata parsing (`parse_metadata`) and schema-based validation (`validate_metadata`) replacing 6+ hand-rolled patterns
- `METADATA_SCHEMAS` — per-entity-type metadata key/type schemas for all 8 entity types with unknown-key warnings
- Metadata validation wiring — `register_entity` and `update_entity` emit stderr warnings on type mismatches (warn-only, never rejects)
- DB dependency methods — `add_dependency`, `remove_dependency`, `remove_dependencies_by_blocker`, `query_dependencies`, `check_dependency_cycle` on `EntityDatabase`
- DB utility methods — `scan_entity_ids`, `is_healthy` on `EntityDatabase`
- `register_entities_batch` — bulk entity registration in a single transaction (~7x faster than individual calls) with intra-batch parent resolution
- `compute_objective_score` — weighted KR scoring for objectives (respects optional `weight` metadata, defaults to equal weighting)
- `create_key_result` MCP tool — convenience tool for creating key results with weight parameter
- Fuzzy signal matching (`_fuzzy_signal_match`) — three-tier matching (substring, Jaccard with synonyms, difflib typo detection) for secretary intelligence
- New scope signals — `cross-service`, `compliance`, `performance-critical`, `backward compat` (full); `more complex than thought`, `extra requirements`, `new dependency` (standard expansion); `cross-service`, `compliance-sensitive` (full expansion)
- `drain_filtered` — event-type-filtered notification drain preserving non-matching events in queue
- `format_human` — markdown-formatted notification output grouped by event type
- `auto_drain_hook` — session-start-ready function for automatic notification drain
- OKR score reconciliation — `_recover_pending_cascades` now detects stale objective scores and recomputes via `compute_objective_score`

### Changed
- `server_helpers.parse_metadata` now returns `{}` for None input (was `None`) — re-exports from `entity_registry.metadata`
- Replaced hand-rolled `json.loads(metadata)` patterns in `frontmatter_sync.py`, `reconciliation.py`, `server_helpers.py` with centralized `parse_metadata`
- Refactored `dependencies.py` — all `db._conn` access replaced with `EntityDatabase` public methods
- Refactored `id_generator.py`, `task_promotion.py`, `engine.py` — zero direct `_conn` access remaining

### Fixed
- `update_entity` crash on corrupted metadata JSON — now uses try/except fallback instead of raw `json.loads`

## [4.13.24] - 2026-03-23

### Added
- Anomaly propagation — systemic findings on terminal phase completion propagate to parent metadata (AC-35)
- Catchball — `get_parent_context()` displays parent entity context during work creation (AC-35a)
- Cross-level progress view — `get_ancestor_progress()` walks parent chain reading stored progress + traffic light (AC-37)
- OKR alignment CRUD — `add_okr_alignment`, `get_okr_alignments` for lateral cross-linkage (AC-37)
- `get_progress_view` MCP tool for ancestor chain progress visualization

## [4.13.23] - 2026-03-23

### Added
- FiveDBackend for EntityWorkflowEngine — 5D phase transitions for projects/initiatives/objectives/key_results (AC-26/28)
- Traffic light progress derivation (RED/YELLOW/GREEN) stored in parent metadata (AC-27)
- Deliver gate blocked_by enforcement with blocker type_id listing (AC-28/29)
- Orphan guard on abandonment with cascade support (AC-30)
- Initiative and Objective entity lifecycle via FiveDBackend (AC-31)
- Key Result scoring — milestone, binary, baseline_target metric types with `compute_okr_score` (AC-32)
- OKR objective score — equal-weight average of child KR scores with traffic light (AC-34)
- OKR anti-pattern detection — activity word warnings, KR count >5 limit (AC-33)
- `create_key_result` and `update_kr_score` MCP tools with input validation

### Fixed
- 5D phase-mismatch guard aligned with frozen engine — allows backward re-runs (rework cycles)
- 5D backward transitions warn instead of blocking (matches feature behavior)
- Notification project_root properly passed from MCP server
- `get_state` now derives `completed_phases` from template for non-feature entities
- `cascade_unblock` exception catching narrowed from broad `Exception` to `(ValueError, KeyError)`
- Added 'complete' to OKR activity word detection per AC-33

## [4.13.22] - 2026-03-23

### Added
- `EntityWorkflowEngine` — strategy-pattern engine wrapping frozen `WorkflowStateEngine` with two-phase commit cascade (AC-25)
- `promote_task` — core module + MCP tool for promoting tasks.md headings to tracked task entities (AC-23)
- `rollup_parent` + `compute_progress` — progress rollup with 7-phase and 5D phase weights (AC-25)
- `query_ready_tasks` — core function + MCP tool returning unblocked tasks with parent in implement phase (AC-24)
- Reconciliation cascade recovery — detects and fixes missed cascades from two-phase commit crashes (AC-25)
- `get_children_by_uuid` on EntityDatabase

### Changed
- MCP `complete_phase` and `transition_phase` now route through `EntityWorkflowEngine` for cascade support
- `cascade_unblock` now updates entity status from blocked to planned (AC-29)

### Fixed
- `TestMetadataDictCoercion` cross-test event loop pollution — replaced deprecated `asyncio.get_event_loop()` with `asyncio.run()`
- Scope expansion signal vocabulary gap — added "add more", "additional features", "scope change"

## [4.13.21] - 2026-03-22

### Added
- Secretary mode detection (Step 0) — CREATE/CONTINUE/QUERY classification before routing (AC-17/19)
- Secretary entity registry queries — parent candidate search, duplicate detection, weight recommendation in TRIAGE (AC-17/18)
- Universal work creation flow (Steps C1-C4) — identify, link, register, activate with backlog promotion (AC-20/22)
- Secretary weight escalation — scope expansion detection with upgrade recommendation (AC-22a)

## [4.13.20] - 2026-03-22

### Added
- `derive_kanban()` — unified kanban column derivation replacing scattered STATUS_TO_KANBAN and FEATURE_PHASE_TO_KANBAN constants (AC-4)
- Schema migration 6 — entity type expansion (initiative, objective, key_result, task), 5D workflow phases, junction tables (entity_tags, entity_dependencies, entity_okr_alignment) (AC-9/10/11/12)
- `resolve_ref()` and `ref` parameter on all MCP tools — supports UUID, full type_id, and prefix resolution (AC-7)
- Central ID generator `generate_entity_id()` with per-type sequential counters (AC-8)
- `WEIGHT_TEMPLATES` registry mapping (entity_type, weight) to phase sequences (AC-14)
- `DependencyManager` with recursive CTE cycle detection and `cascade_unblock()` (AC-13)
- Entity tagging CRUD with `add_entity_tag` / `get_entity_tags` MCP tools (AC-35b/36)
- Gate parameterisation — `check_hard_prerequisites()` accepts optional `active_phases` for light-weight filtering (AC-15)
- Secretary intelligence module — `detect_mode()`, `find_parent_candidates()`, `recommend_weight()`, `detect_scope_expansion()` (AC-17/18/22a)
- Notification queue with file-backed JSONL and `fcntl.flock()` concurrency safety (AC-21)
- Maintenance mode bypass for meta-json-guard (`PD_MAINTENANCE=1`) (AC-3)
- Artifact completeness warning on finish phase for standard/full/light modes (AC-5)
- Reconciliation reporting with kanban-fix counting at session start (AC-6)
- Migration CLI `migrate` subcommand with `--dry-run` flag (AC-16)

### Fixed
- Field validation in `init_feature_state` — rejects empty/null/whitespace for feature_id, slug, branch (AC-1)
- Frontmatter drift excluded from `reconcile_status` healthy check (AC-2)
- `artifact_missing_count` excluded from healthy check (false positive fix)
- `cascade_unblock` now updates entity status from blocked to planned (AC-29)
- Backfill prefers `parent_uuid` over `parent_type_id` for parent resolution (NFR-6)

## [4.13.19] - 2026-03-21

### Fixed
- Memory server MCP fails to load when `.env` has only some of the expected keys — `set -euo pipefail` + `grep` no-match killed the bootstrap script silently. Added `|| true` to grep pipelines.
- `create_provider()` in embedding.py silently swallowed all exceptions — now logs specific error to stderr before returning None.

## [4.13.18] - 2026-03-20

### Changed
- `/pd:abandon-feature` now offers local branch cleanup after abandoning a feature — prompts in normal mode, auto-deletes in YOLO mode. Uses `git branch -D` since abandoned branches are unmerged.

## [4.13.17] - 2026-03-20

### Fixed
- Depth guard on `set_parent()` CTE to prevent unbounded recursion (matches `_lineage_up`/`_lineage_down` pattern)
- Kanban column derivation now accounts for terminal statuses (`completed`/`abandoned`) in reconciliation drift detection
- Artifact path verification in reconciliation drift checks (flags missing artifact directories)

### Added
- Depth and parent context fields on `WorkflowDriftReport` for hierarchy-aware diagnostics

## [4.13.16] - 2026-03-19

### Added
- Entity delete API (`delete_entity` MCP tool) for removing entities from the registry

### Changed
- Completed plugin rename from `iflow` to `pd` — all remaining stale references resolved

## [4.13.15] - 2026-03-19

### Fixed
- Embedding SDK auto-install not triggering — shell wrapper now reads `memory_embedding_provider` from `.claude/pd.local.md` and defaults to `gemini`

## [4.13.14] - 2026-03-19

### Fixed
- Memory search (`search_memory` MCP tool) returning no results for all queries — FTS5 query sanitization now uses OR semantics, quotes hyphenated terms, and strips metacharacters
- FTS5 `OperationalError` silently swallowed — now logged to stderr with query context
- Vector embedding path unable to load API keys when running from plugin cache — added cwd `.env` fallback and shell-level key export
- Fresh installs missing embedding SDK — `run-memory-server.sh` now auto-installs configured provider's SDK package

## [4.13.13] - 2026-03-19

### Changed
- Renamed plugin package `iflow-dev-hooks` → `pd-dev-hooks` in pyproject.toml
- Updated UI template titles and navbar branding from `iflow` to `pd`
- Fixed CI workflow path, README install URLs, dev guide header, knowledge-bank, and retrospective references
- Fixed `.meta.json` brainstorm_source absolute paths from `my-ai-setup` to `pedantic-drip`

### Added
- `scripts/migrate-from-iflow.sh` — idempotent migration script for machines with old iflow layout

## [4.13.12] - 2026-03-19

### Added
- `delete_entity` method on EntityDatabase — deletes entity, FTS index, and workflow_phases in a single atomic transaction
- `delete_entry` method on MemoryDatabase — deletes memory entry (FTS auto-cleaned by trigger)
- `--action delete --entry-id` CLI option for semantic memory writer
- `delete_entity` MCP tool on entity-registry server
- `delete_memory` MCP tool on memory server

### Changed
- `show-status` MCP probe now uses trimmed fields (`type_id,entity_id,status,metadata`) to reduce token usage

## [4.13.11] - 2026-03-19

### Changed
- `show-status` dashboard now displays Open Backlogs section with backlog items from entity registry or filesystem fallback

## [4.13.10] - 2026-03-19

### Fixed
- `show-status` Open Features section now excludes abandoned features (previously only excluded completed features)

## [4.13.9] - 2026-03-19

### Added
- Auto-run `apply_workflow_reconciliation()` at session start — syncs `.meta.json` workflow state to DB, fixing stale state after mid-session DB degradation

## [4.13.8] - 2026-03-18

### Fixed
- `_project_meta_json` now adds `completed` timestamp when `lastCompletedPhase == "finish"` as a defensive fallback, preventing CI failures from missing `completed` field when entity status is `None`

## [4.13.7] - 2026-03-18

### Added
- Session-start reconciliation orchestrator — syncs entity registry status with `.meta.json`, registers brainstorm entities, and imports markdown KB entries to semantic DB
- `/iflow:abandon-feature` command — transitions features to abandoned status with entity registry update
- `show-status` entity registry migration — queries MCP tools instead of scanning filesystem, with promoted brainstorm filtering and filesystem fallback

### Changed
- `cleanup-brainstorms` now updates entity registry (marks deleted brainstorms as "archived")
- `show-status` output includes `Source: entity-registry` or `Source: filesystem` footer

## [4.13.6] - 2026-03-18

### Added
- Intelligent Python discovery in MCP bootstrap — searches `uv python find`, versioned interpreters in `/opt/homebrew/bin` and `/usr/local/bin`, before falling back to bare `python3`
- Structured JSONL error logging for bootstrap failures at `~/.claude/iflow/mcp-bootstrap-errors.log`
- Session-start MCP health check — surfaces actionable warnings when bootstrap errors are detected
- Enhanced sentinel files — store interpreter path and version for stale detection without spawning Python

### Changed
- `doctor.sh` Python version requirement raised from 3.10 to 3.12 to match MCP server bootstrap requirement
- First-run setup detection moved earlier in session-start and given stronger, actionable wording
- `meta-json-guard` sentinel validation now checks interpreter existence and version (not just file presence)

## [4.13.5] - 2026-03-18

### Fixed
- `meta-json-guard` hook deadlock on fresh installs — hook now permits `.meta.json` writes when MCP workflow tools are unavailable (no bootstrap sentinel), preventing infinite retry loops
- `meta-json-guard` deny message now includes `feature_type_id` format guidance and fallback instruction

## [4.13.4] - 2026-03-18

### Fixed
- `complete_phase` MCP tool now projects top-level `completed` timestamp in `.meta.json` for terminal statuses (`completed`, `abandoned`), fixing `validate.sh` CI failures

## [4.13.3] - 2026-03-17

### Fixed
- MCP server bootstrap race condition — concurrent server starts no longer cause duplicate venv creation or partial dependency installs
- Shared `bootstrap-venv.sh` library replaces duplicated bootstrap logic across all 4 MCP server wrappers (`run-memory-server.sh`, `run-entity-server.sh`, `run-workflow-server.sh`, `run-ui-server.sh`)
- Atomic mkdir-based locking with spin-wait for safe concurrent venv initialization
- Canonical dependency list in single location prevents per-consumer dependency subset drift

## [4.13.2] - 2026-03-17

### Added
- Dependency-aware feature selection in YOLO mode — `yolo-stop.sh` checks `depends_on_features` in `.meta.json` and skips features with unmet dependencies
- `yolo_deps.py` library module for dependency checking with path traversal protection
- Skip diagnostics emitted to stderr when features are skipped in YOLO mode

## [4.13.1] - 2026-03-16

### Fixed
- Move `mcp` from optional to core dependency — all 3 MCP servers require it at runtime
- Add `pydantic` and `pydantic-settings` as explicit dependencies (previously only transitive)
- Bump `requires-python` from `>=3.10` to `>=3.12` to match actual runtime

## [4.13.0] - 2026-03-16

### Added
- `scripts/migrate.sh` and `scripts/migrate_db.py` — robust migration tool to export and import all iflow knowledge, memories, and entity data between machines
- Migration export creates versioned bundles with SHA-256 checksums and manifest validation
- Migration import merges data safely using `ATTACH DATABASE` and `INSERT OR IGNORE` for deduplication
- Distinct exit codes (0=success, 1=error, 2=active session, 3=checksum failure) for scripted usage

## [4.12.4] - 2026-03-09

### Added
- UI server auto-starts on session start — the Kanban board launches in background when Claude Code opens, no manual startup needed
- `ui_server_enabled` config field (default: `true`) to opt out of auto-start
- `ui_server_port` config field (default: `8718`) to change the UI server port

## [4.12.3] - 2026-03-09

### Added
- Entity names displayed on kanban board cards — shows human-readable name with raw ID as fallback

### Changed
- Backlog items now store title (≤80 chars) and full description as separate metadata fields
- Brainstorm entities extract title from PRD `#` headings instead of using raw filename slugs
- Feature and project entities get human-readable names derived from slug humanization

### Fixed
- NULL `workflow_phase` values for existing entities auto-corrected during backfill via LEFT JOIN enrichment

## [4.12.2] - 2026-03-09

### Fixed
- Feature kanban column now updates during lifecycle transitions (was stuck on "backlog")
- Added `FEATURE_PHASE_TO_KANBAN` mapping for phase-to-kanban column derivation
- Kanban column drift detection and auto-correction in reconciliation
- Init-time kanban override sets correct column based on feature status
- Data remediation script (`scripts/fix_kanban_columns.py`) for existing features

## [4.12.1] - 2026-03-09

### Added
- Brainstorm lifecycle state tracking: `draft → reviewing → promoted | abandoned`
- Backlog lifecycle state tracking: `open → triaged → promoted | dropped`
- 2 new MCP tools: `init_entity_workflow` and `transition_entity_phase` for brainstorm/backlog state management
- Entity-type-aware kanban board cards: mode badge for features, type badge for brainstorm/backlog/project
- Backfill support for brainstorm/backlog entities with 3-case logic (INSERT/UPDATE/skip)

### Changed
- Brainstorming skill now registers entity workflow state at PRD creation and transitions phases at review/promotion
- Add-to-backlog command now registers entity and initializes workflow state

## [4.12.0] - 2026-03-08

### Added
- Enforced state machine: PreToolUse hook blocks all direct `.meta.json` writes — LLM agents must use MCP tools instead
- 3 new MCP tools: `init_feature_state`, `init_project_state`, `activate_feature` for state management
- Extended `transition_phase` and `complete_phase` MCP tools with entity metadata storage and `.meta.json` projection
- JSONL instrumentation logging for blocked `.meta.json` write attempts

### Changed
- 9 skill/command write sites updated to use MCP tool calls instead of direct `.meta.json` writes

## [4.11.11] - 2026-03-08

### Added
- UI server: HTMX polling for real-time updates — board auto-refreshes every 3s, entities list every 5s; no manual page refresh needed

## [4.11.10] - 2026-03-08

### Fixed
- Entity registry: `complete_phase("finish")` now syncs `entities.status` to `completed`, ensuring finished features appear correctly on the board
- Entity registry: Backfill now derives parent kanban column from child feature status for brainstorm and backlog entities, eliminating kanban drift for parent nodes
- Entity server: `backfill_workflow_phases()` wired into server startup so new installs and restarts auto-correct stale phase/kanban state

## [4.11.9] - 2026-03-08

### Added
- UI server: Mermaid DAG visualization for entity lineage on detail pages with interactive click-through navigation
- UI server: `_sanitize_id` and `_sanitize_label` helpers for safe Mermaid node rendering
- UI server: Click handler URL-encoding for XSS prevention in Mermaid click targets (CVE-2025-54880, CVE-2025-54881, CVE-2026-23733 mitigations)

## [4.11.8] - 2026-03-08

### Added
- UI server: Entity list view with type/status filtering, full-text search, and HTMX partial refresh
- UI server: Entity detail view with lineage (ancestors/children), workflow phase, and formatted metadata
- UI server: Shared error helpers module (`helpers.py`) with `missing_db_response()` and `DB_ERROR_USER_MESSAGE`
- UI server: 404 page template for missing entities

## [4.11.7] - 2026-03-08

### Added
- UI server: FastAPI-based web server with Kanban board view for entity workflow visualization
- UI server: HTMX-powered card interactions with drag-and-drop phase transitions
- UI server: CLI launcher (`python -m iflow.ui`) with `--host`, `--port`, `--artifacts-root` options
- UI server: Bootstrap script (`run-ui-server.sh`) for MCP integration

## [4.11.6] - 2026-03-08

### Removed
- Command cleanup: removed pseudocode functions (`validateTransition`, `validateArtifact`), Workflow Map, Phase Progression Table, and redundant phase-sequence encodings from 7 skill/command files; replaced with descriptive text referencing Python transition gate and MCP `get_phase` calls. Net reduction: 188 lines (~1,880-2,820 tokens saved per session injection)

## [4.11.5] - 2026-03-07

### Changed
- Skill migration: `workflow-transitions/SKILL.md` added `transition_phase` and `complete_phase` MCP dual-write blocks in `validateAndSetup` Step 4 and `commitAndComplete` Step 2

## [4.11.4] - 2026-03-07

### Changed
- Command migration: `show-status.md` and `list-features.md` upgraded from artifact-based phase detection to MCP-primary (`get_phase`) with tri-state `mcp_available` circuit breaker and artifact-based fallback
- Command migration: `finish-feature.md` Step 6a added `complete_phase` MCP dual-write block with `####` sub-header
- SYNC markers in `show-status.md` and `list-features.md` now include cross-reference comments for editor awareness

## [4.11.3] - 2026-03-07

### Changed
- Hook migration: `yolo-stop.sh` migrated from hardcoded phase map to workflow engine MCP with graceful degradation fallback to `.meta.json`

## [4.11.2] - 2026-03-07

### Added
- Entity context export: `export_entities` MCP tool for exporting entity data as structured JSON with column selection, type/status filtering, and lineage depth control
- `export_entities_json()` database helper with EXPORT_SCHEMA_VERSION tracking
- `build_export_response()` server helper with parameter validation and error routing
- 29 TDD tests + 19 deepened tests covering export functionality across database, server helpers, and MCP layers

## [4.11.1] - 2026-03-07

### Added
- Full-text entity search: `search_entities` MCP tool with FTS5-backed search across name, type, status, and parent fields
- Application-level FTS5 sync (register, update, delete) with external content table architecture
- FTS5 availability detection and graceful degradation when FTS5 module unavailable
- Keyword operators (AND/OR/NOT) and prefix matching in search queries
- 88 new entity registry search tests + 5 MCP integration test classes

## [4.11.0] - 2026-03-07

### Added
- Reconciliation MCP tools: `reconcile_check` (drift detection), `reconcile_apply` (sync DB to filesystem), `reconcile_frontmatter` (frontmatter drift), `reconcile_status` (aggregate health)
- `reconciliation.py` module (630 lines) with dual-dimension drift detection (workflow state + frontmatter)
- 249 tests (103 reconciliation unit + 146 MCP integration) covering all drift scenarios, error routing, and edge cases

## [4.10.0] - 2026-03-06

### Added
- Graceful degradation: all 6 engine operations (get_state, transition_phase, complete_phase, validate_prerequisites, list_by_phase, list_by_status) fall back to .meta.json when database is unavailable
- TransitionResponse dataclass carrying degradation state through the transition pipeline
- DB health check (`_check_db_health`) with 5-second PRAGMA timeout for bounded failure detection
- Filesystem scanning fallback for list operations (`_scan_features_filesystem`, `_scan_features_by_status`)
- 99 new tests (engine + MCP server) covering all degradation paths, bringing totals to 184 engine tests and 85 server tests

### Changed
- MCP server error responses migrated from ad-hoc strings to structured `_make_error()` with error_type, message, and recovery_hint fields

## [4.9.1] - 2026-03-06

### Added
- Workflow state MCP server: 6 tools (get_phase, transition_phase, complete_phase, validate_prerequisites, list_features_by_phase, list_features_by_status) exposing WorkflowStateEngine operations via stdio transport
- 50 tests (30 TDD + 20 deepened) covering all processing functions, serialization, performance, and edge cases

## [4.9.0] - 2026-03-04

### Added
- WorkflowStateEngine: stateless orchestrator for workflow phase transitions with DB + .meta.json hydration fallback
- Ordered gate evaluation pipeline composing transition_gate functions (backward, hard prerequisites, soft prerequisites, validate_transition)
- YOLO override integration via `check_yolo_override` at each gate
- Lazy hydration from .meta.json with automatic DB backfill and race condition handling
- 85 tests covering all transition paths, gate combinations, hydration scenarios, and edge cases (4.7:1 test-to-code ratio)

## [4.8.0] - 2026-03-04

### Added
- Python transition control gate library with 25 gate functions covering all 43 guard IDs across 7 workflow phases
- Pure stdlib implementation (zero external dependencies) with `GateResult` dataclass return type
- YOLO mode bypass via `yolo_active` parameter for autonomous workflow execution
- 257 tests (180 core + 77 deepened) covering guard enforcement, phase sequencing, and edge cases

## [4.7.1] - 2026-03-03

### Added
- Transition guard audit with 60 guard rules in `guard-rules.yaml` covering all 7 workflow phases
- Five-section audit report analyzing guard coverage, gap identification, and risk assessment

## [4.7.0] - 2026-03-03

### Added
- `workflow_phases` database table with dual-dimension status model (workflow_phase + kanban_column) per ADR-004
- CRUD methods `create_workflow_phase` and `update_workflow_phase` with `_UNSET` sentinel pattern for partial updates
- Backfill function with 3-tier status resolution (entity status, .meta.json status, defaults) and dual-dimension derivation
- 196 new tests for workflow phases (migration, CRUD, backfill) bringing entity registry total to 545+

## [4.6.0] - 2026-03-02

### Added
- YAML frontmatter header schema for markdown entity files with read, write, validate, and build operations
- CLI frontmatter injection script for automated header embedding during workflow commit
- 96 tests covering frontmatter parsing, serialization, validation, UUID immutability, and atomic writes

## [4.5.0] - 2026-03-02

### Changed
- Entity registry database migrated from text-based `type_id` primary key to UUID v4, with dual-identity resolution (UUID and type_id) across all CRUD operations
- Entity server MCP handlers return both UUID and type_id in response messages for dual-identity compatibility

## [4.4.2] - 2026-03-01

### Added
- ADR-004: Status taxonomy design with dual-dimension model (workflow_phase + kanban_column) for entity workflow tracking

## [4.4.1] - 2026-03-01

### Added
- Promptimize support for general prompt files (any .md not matching plugin patterns)
- Promptimize inline text mode: paste prompt text directly as arguments for scoring and improvement
- General Prompt Behavioral Anchors in scoring rubric with adapted criteria for structure, token economy, description quality, and context engineering
- Near-miss warning for paths containing plugin-like segments that don't match component patterns
- General Prompts sub-section in prompt engineering guidelines

### Changed
- Promptimize no longer hard-gates on plugin component paths; non-plugin files classified as `general`
- Conditional token budget check: skipped for general prompts, enforced for plugin components
- Inline mode displays improved prompt in chat instead of writing to file

## [4.4.0] - 2026-03-01

### Changed
- Comprehensive prompt refactoring across 70+ component files: removed subjective adjectives, normalized stage/step/phase terminology, enforced active voice and imperative mood
- Restructured agent and command prompts for better prompt cache hit rates (static-before-dynamic block ordering)
- Converted ds-code and ds-analysis review commands to 3-chain dispatch architecture with JSON schemas
- Added 10-dimension promptimize scoring rubric with behavioral anchors and auto-pass rules per component type
- Added batch-promptimize.sh script for full-coverage prompt quality scoring

### Added
- Promptimize pilot gate report with baseline scores for 5 pilot files (mean 92/100)
- Test input artifacts for behavioral verification of refactored components
- Hookify rule for promptimize reminders on plugin component edits

## [4.3.1] - 2026-02-28

### Changed
- Redesigned promptimize skill: decomposed God Prompt into two-pass flow (Grade + Rewrite) for reliability
- Replaced HTML comment change markers with XML tags in promptimize output
- Moved score calculation from LLM to command-side deterministic computation
- Replaced brittle string-replacement merge with XML-tag-based change extraction
- Added inline comments and missing fields to config template and local config

## [4.3.0] - 2026-02-28

### Changed
- Reordered reviewer dispatch prompts in specify, design, create-plan, create-tasks, and implement commands for better prompt cache hit rates
- Added reviewer resume logic (R1) to all review loops — reviewers resume from previous iteration instead of fresh dispatch
- Reduced `memory_injection_limit` from 100 to 50 for token efficiency

### Added
- Entity and memory system review analysis doc
- Token efficiency analysis doc

### Removed
- Stale `.review-history.md` artifact from feature 031

## [4.2.0] - 2026-02-27

### Fixed
- Reliable knowledge bank persistence in retrospecting skill — DB writes via store_memory MCP now happen before markdown updates, with recovery check for interrupted retros

## [4.1.1] - 2026-02-27

### Added
- Enriched documentation phase with three-tier doc schema (`doc-schema.md` reference file), mode-aware dispatch (scaffold vs incremental), and drift detection
- `doc_tiers` config variable injected at session start for per-project tier opt-out
- `/iflow:generate-docs` command as standalone entry point for documentation generation
- 79 content regression tests for enriched documentation dispatch logic

### Changed
- Documentation researcher agent extended with tier discovery, drift detection, and mode-aware output
- Documentation writer agent extended with section markers, YAML frontmatter, ADR extraction, and tier guidance
- `updating-docs` skill extended with mode parameter, dispatch budgets, doc-schema injection, and SYNC markers
- `finish-feature` and `wrap-up` commands Phase 2b replaced with enriched documentation dispatch inline (per TD7)

## [4.1.0] - 2026-02-26

### Added
- Multi-provider LLM support via local proxy (e.g. LiteLLM/Ollama). Agent frontmatters now accept any valid proxy model string (e.g. `ollama/qwen2.5-coder`).
- Overridable `{iflow_reviewer_model}` config variable for secretary router gating.

### Changed
- `validate.sh` model whitelist removed, replaced with alphanumeric/path regex.
- All 14 reviewer agents updated with tool-failure degradation prompts for local models.
- `component-authoring.md` and `README_FOR_DEV.md` updated to reflect multi-provider capability.
## [4.0.0] - 2026-02-25

### Changed
- Review phase (Step 7 in `/implement`) now selectively re-runs only failed reviewers instead of all 3 every iteration, reducing redundant agent dispatches
- Added mandatory final validation round (all 3 reviewers) after individual passes to catch regressions from fixes
- Review history entries now show skipped reviewers with the iteration they passed in, and tag final validation rounds

## [3.0.27] - 2026-02-25

### Added
- `scripts/doctor.sh` — standalone diagnostics script with OS-aware fix instructions for troubleshooting plugin health
- `scripts/setup.sh` — interactive installer for first-time plugin configuration (venv, embedding provider, API keys, project init)
- ERR trap safety net (`install_err_trap`) in all hook scripts — ensures valid JSON `{}` output on uncaught errors
- Numeric validation guards in `yolo-stop.sh` and `inject-secretary-context.sh` for corrupt state resilience
- python3 presence check in `session-start.sh` — graceful degradation with warning instead of crash
- mkdir instructions in entry-point skills/commands (brainstorming, create-feature, add-to-backlog, root-cause-analysis, retrospecting)
- Missing-directory guards in read-only commands (show-status, list-features, cleanup-brainstorms)
- Validation checks in `validate.sh` for ERR traps, mkdir guards, and setup script existence
- Robustness tests in `test-hooks.sh` for corrupt state, missing directories, and tool failures

### Fixed
- `session-start.sh` crash when no active feature found (`find_active_feature` exit code 1 under `set -e`)
- `sync-cache.sh` crash when rsync unavailable
- `pre-commit-guard.sh` slow scans in large projects (excluded node_modules, .git, vendor, .venv, venv from find)
- `embedding.py` crash when numpy not installed (conditional import with `create_provider()` early return)

## [3.0.26] - 2026-02-25

### Added
- Project-aware config fields: `artifacts_root`, `base_branch`, `release_script`, `backfill_scan_dirs` in `.claude/iflow-dev.local.md`
- Auto-detection of base branch from `git symbolic-ref refs/remotes/origin/HEAD` with `main` fallback
- Session context injection: `iflow_artifacts_root`, `iflow_base_branch`, `iflow_release_script` available to all skills and commands
- Strategy-based documentation drift detection: plugin, API, CLI, and general project types each get appropriate checks
- Config auto-provisioning guard: config file only created when `.claude/` directory already exists

### Changed
- All skills, commands, and agents now use `{iflow_artifacts_root}` instead of hardcoded `docs/` paths
- All merge/branch operations now use `{iflow_base_branch}` instead of hardcoded `develop`
- Release script invocation now conditional on `{iflow_release_script}` config
- `detect_project_root()` simplified to use only `.git/` as project marker (removed `docs/features/` check)
- `sync-cache.sh` exits gracefully when plugin not found (no more stale fallback path)
- Backfill scan directories now configurable via `backfill_scan_dirs` config field

### Fixed
- Plugin could create unwanted `docs/features/` directories in non-iflow projects
- Config file auto-provisioned even in projects without `.claude/` directory

## [3.0.25] - 2026-02-25

### Added
- Workflow-aware specialist teams — specialists receive active feature context via `{WORKFLOW_CONTEXT}` placeholder and Step 5 synthesis recommends the appropriate workflow phase instead of generic follow-ups
- `### Workflow Implications` output section in all 5 specialist templates

### Changed
- Plan review hook (`post-enter-plan.sh`) rewritten with "CRITICAL OVERRIDE — Phase 4.5" framing and heredoc for cleaner escaping, improving proactive plan-reviewer dispatch before ExitPlanMode

## [3.0.24] - 2026-02-24

### Added
- `max_concurrent_agents` config option — controls max parallel Task dispatches across skills and commands (default: 5). Session-start hook injects the value; brainstorming and specialist-team commands batch dispatches accordingly.

### Changed
- Per-agent model selection: all Task dispatches now explicitly assign model tiers by role — opus for implementers and reviewers, sonnet for explorers, researchers, and writers, haiku for lightweight routing. Affects cost, latency, and output quality across all workflow phases.

## [3.0.23] - 2026-02-24

### Added
- `promptimize` skill — reviews plugin prompts against best practices guidelines and returns scored assessment with improved version
- `/promptimize` command — interactive component selection and delegation to promptimize skill
- `/refresh-prompt-guidelines` command — scouts latest prompt engineering best practices and updates the guidelines document

## [3.0.22] - 2026-02-24

### Changed
- Secretary routing logic moved from agent to command — fixes AskUserQuestion being invisible in Task subagent context
- Deleted `agents/secretary.md` (agent); routing now runs inline in `commands/secretary.md`
- Deleted `.claude/hookify.secretary-guard.local.md` (enforced old agent dispatch pattern)
- `inject-secretary-context.sh` aware mode now outputs command invocation syntax instead of Task dispatch

## [3.0.21] - 2026-02-23

### Added
- Usage-aware YOLO mode: tracks token consumption from transcripts and pauses when configurable budget is reached (`yolo_usage_limit`, `yolo_usage_wait`, `yolo_usage_cooldown` config fields)
- Auto-resume after cooldown period (default 5h matching rolling window), or manual resume with `/yolo on`
- `/yolo` status now displays usage limit, cooldown, and paused state

## [3.0.20] - 2026-02-23

### Changed
- Plan mode post-approval workflow now auto-commits after each task and pushes only after all tasks complete (post-exit-plan hook)
- YOLO mode bypasses the plan review gate (pre-exit-plan-review hook) — ExitPlanMode is allowed immediately without plan-reviewer dispatch
- RCA command's "Capture Learnings" section is now required with mandatory language and Glob-based report discovery

## [3.0.19] - 2026-02-23

### Changed
- `.gitignore`: added `.pytest_cache/`, `.claude/.yolo-hook-state`, `.claude/.plan-review-state`; removed `.yolo-hook-state` from tracking to eliminate noise commits

## [3.0.18] - 2026-02-23

### Fixed
- Plugin portability: replaced 44 hardcoded `plugins/iflow-dev/` paths across 20 files with two-location Glob discovery (`~/.claude/plugins/cache/` primary, `plugins/*/` dev fallback), enabling all agents, skills, and commands to work in consumer projects
- Secretary agent discovery now searches plugin cache directory before falling back to dev workspace, fixing "0 agents found" in consumer installs
- `@plugins/iflow-dev/` include directives in commands replaced with inline Read via two-location Glob (@ syntax only resolves from project root)
- Dynamic PYTHONPATH resolution for semantic memory CLI fallback — detects installed plugin venv before falling back to dev workspace paths

### Added
- Path portability regression tests in `validate.sh` and `test-hooks.sh` (6 new test cases)
- `iflow_plugin_root` context variable injected by session-start hook

## [3.0.17] - 2026-02-22

### Added
- `pre-exit-plan-review` PreToolUse hook that gates ExitPlanMode behind plan-reviewer dispatch; denies the first ExitPlanMode call with instructions to run plan-reviewer, then allows the second call through. Respects `plan_mode_review` config key.

## [3.0.16] - 2026-02-22

### Changed
- MCP memory server configuration now portable across projects via `plugin.json` `mcpServers` with `${CLAUDE_PLUGIN_ROOT}` variable substitution (replaces project-level `.mcp.json`)

### Added
- `run-memory-server.sh` bootstrap wrapper for MCP memory server with venv Python → system Python fallback and automatic dependency bootstrapping
- `validate.sh` checks for stale `.mcp.json` files and validates `mcpServers` script paths

## [3.0.15] - 2026-02-22

### Added
- `test-deepener` agent — spec-driven adversarial testing across 6 dimensions; Phase A generates a test outline, Phase B writes executable tests; dispatched by `/implement` as the new Test Deepening Phase
- Test Deepening Phase (Step 6) in `/implement` workflow — runs after code simplification, before review; reports spec divergences with fix/accept/manual-review control flow
- Secretary fast-path: 'deepen tests', 'add edge case tests', and 'test deepening' patterns route directly to `test-deepener` at 95% confidence

## [3.0.14] - 2026-02-22

### Added
- Working Standards section in CLAUDE.md: stop-and-replan rule, verification for all work, autonomous bug fixing posture, learning capture on correction, simplicity check

## [3.0.13] - 2026-02-21

### Fixed
- Plan mode hooks (plan review, post-approval workflow) no longer incorrectly skipped when an iflow feature is active

## [3.0.12] - 2026-02-21

### Added
- Secretary fast-path routing: known specialist patterns skip discovery, semantic matching, and reviewer gate
- Secretary Workflow Guardian: feature requests auto-route to correct workflow phase based on active feature state
- Secretary plan-mode routing: unmatched simple tasks route to Claude Code plan mode instead of dead-ending
- Secretary web/library research tools (WebSearch, WebFetch, Context7) for scoping unfamiliar domains

### Changed
- Secretary conditional reviewer gate: reviewer skipped for high-confidence matches (>85%)
- Secretary-reviewer model changed from opus to haiku
- Data science components renamed with `ds-` prefix (`analysis-reviewer`, `review-analysis`, `choosing-modeling-approach`, `spotting-analysis-pitfalls`)

## [3.0.11] - 2026-02-21

### Added
- `/wrap-up` command for finishing work done outside iflow feature workflow (plan mode, ad-hoc tasks)
- PostToolUse hooks for plan mode integration: plan review before approval (EnterPlanMode), task breakdown and implementation workflow after approval (ExitPlanMode)
- `plan_mode_review` configuration option to enable/disable plan mode review hooks

### Changed
- Renamed `/finish` to `/finish-feature` to distinguish from the new `/wrap-up` command

## [3.0.10] - 2026-02-21

### Added
- Automatic learning capture in all 5 core phase commands (specify, design, create-plan, create-tasks, implement) — recurring review issues persisted to long-term memory
- Learning capture in `/root-cause-analysis` command — root causes and recommendations persisted to memory

### Fixed
- Retro fallback path now persists learnings to knowledge bank and semantic memory (Steps 4, 4a, 4c) instead of silently dropping them

## [3.0.9] - 2026-02-21

### Fixed
- CHANGELOG backfill for missing version entries

## [3.0.8] - 2026-02-21

### Added
- `/remember` command for manually capturing learnings to long-term memory
- `capturing-learnings` skill for model-initiated learning capture with configurable modes (ask-first, silent, off)
- `memory_model_capture_mode` and `memory_silent_capture_budget` configuration keys
- Optional `confidence` parameter (high/medium/low, defaults to medium) for `store_memory` MCP tool
- Memory capture hints in session-start context for model-initiated learning capture

## [3.0.7] - 2026-02-21

### Changed
- Secretary delegation hardened with workflow prerequisite validation

## [3.0.6] - 2026-02-21

### Added
- Source-hash deduplication for knowledge bank backfill

## [3.0.5] - 2026-02-20

### Fixed
- Venv Python used consistently in session-start hook

## [3.0.4] - 2026-02-20

### Fixed
- Memory injection failure from module naming conflict (`types.py` renamed to `retrieval_types.py`)

## [3.0.3] - 2026-02-20

### Changed
- Plugin configuration consolidated into single file

## [3.0.2] - 2026-02-20

### Added
- `search_memory` MCP tool for on-demand memory retrieval
- Enhanced retrieval context signals (active feature, current phase, git branch)

### Fixed
- Secretary routing hardened to prevent dispatch bypass

## [3.0.1] - 2026-02-20

### Added
- `setup-memory` script for initial memory database population
- Knowledge bank backfill from existing pattern/anti-pattern/heuristic files

### Fixed
- README documentation drift synced with ground truth detection

## [3.0.0] - 2026-02-20

### Added
- Semantic memory system with embedding-based retrieval using cosine similarity and hybrid ranking
- `store_memory` and `search_memory` MCP tools for mid-session memory capture and on-demand search
- Enhanced retrieval context signals: active feature, current phase, git branch, recently changed files
- Memory toggle configuration: `memory_semantic_enabled`, `memory_embedding_provider`, `memory_embedding_model`
- SQLite-backed memory database (`memory.db`) with legacy fallback support
- Setup-memory script and knowledge bank backfill with source-hash deduplication

### Fixed
- Secretary routing hardened to prevent dispatch bypass
- Plugin config consolidated into single file
- Venv Python used consistently in session-start hook

## [2.11.0] - 2026-02-17

### Added
- Cross-project persistent memory system with global memory store (`~/.claude/iflow/memory/`)
- Memory injection in session-start hook for cross-project context

## [2.10.2] - 2026-02-17

### Added
- Working-backwards advisor with deliverable clarity gate for high-uncertainty brainstorms

## [2.10.1] - 2026-02-17

### Added
- Secretary-driven advisory teams for generalized brainstorming

## [2.10.0] - 2026-02-14

### Added
- Data science domain skills for brainstorming enrichment
- Secretary-driven advisory teams for generalized brainstorming
- Working-backwards advisor with deliverable clarity gate for high-uncertainty brainstorms

### Changed
- Release script blanket iflow-dev to iflow conversion improved

## [2.9.0] - 2026-02-13

### Changed
- Implementing skill rewritten with per-task dispatch loop
- Knowledge bank validation step added to retrospecting skill
- Implementation-log reading added to retrospecting skill

## [2.8.6] - 2026-02-13

### Fixed
- YOLO-guard hook hardened with wildcard matcher and fast-path optimization

## [2.8.5] - 2026-02-11

### Added
- AORTA retrospective framework with retro-facilitator agent

## [2.8.4] - 2026-02-11

### Added
- YOLO mode for fully autonomous workflow

## [2.8.3] - 2026-02-11

### Changed
- All agents set to model: opus for maximum capability

## [2.8.2] - 2026-02-10

### Changed
- `/finish` improved with CLAUDE.md updates and better defaults

## [2.8.1] - 2026-02-10

### Changed
- Reviewer cycles strengthened across all workflow phases

## [2.8.0] - 2026-02-10

### Added
- `/iflow:create-project` command for AI-driven PRD decomposition into ordered features
- Scale detection in brainstorming Stage 7 with "Promote to Project" option
- `decomposing` skill orchestrating project decomposition pipeline
- `project-decomposer` and `project-decomposition-reviewer` agents
- Feature `.meta.json` extended with `project_id`, `module`, `depends_on_features`
- "planned" feature status for decomposition-created features
- `show-status` displays Project Features section with milestone progress
- YOLO mode for fully autonomous workflow
- AORTA retrospective framework with retro-facilitator agent

### Changed
- `/finish` improved with CLAUDE.md updates and better defaults
- Reviewer cycles strengthened across all workflow phases
- All agents set to model: opus for maximum capability

## [2.7.2] - 2026-02-10

### Changed
- No-time-estimates policy enforced across plan and task components

## [2.7.1] - 2026-02-10

### Fixed
- Plugin best practices audit fixes

## [2.7.0] - 2026-02-09

### Added
- Crypto-analysis domain skill with 7 reference files (protocol-comparison, defi-taxonomy, tokenomics-models, trading-strategies, mev-classification, market-structure, risk-assessment)
- Crypto/Web3 option in brainstorming Step 9 domain selection
- Crypto-analysis criteria table in brainstorm-reviewer for domain-specific quality checks

## [2.6.0] - 2026-02-07

### Added
- Game-design domain skill with 7 reference files (design-frameworks, engagement-retention, aesthetic-direction, monetization-models, market-analysis, tech-evaluation-criteria, review-criteria)
- Domain selection (Steps 9-10) in brainstorming Stage 1 for opt-in domain enrichment

### Changed
- Brainstorming refactored to generic domain-dispatch pattern
- PRD output format gains conditional domain analysis section

## [2.5.0] - 2026-02-07

### Added
- Structured problem-solving skill with SCQA framing and 5 problem type frameworks (product/feature, technical/architecture, financial/business, research/scientific, creative/design)
- Problem type classification step in brainstorming Stage 1 (Steps 6-8) with Skip option
- Type-specific review criteria in brainstorm-reviewer for domain-adaptive quality checks
- Mermaid mind map visualization in PRD Structured Analysis section
- 4 reference files: problem-types.md, scqa-framing.md, decomposition-methods.md, review-criteria-by-type.md

### Changed
- Brainstorming Stage 1 CLARIFY expanded with Steps 6-8 (problem type classification, optional framework loading, metadata storage)
- PRD format gains Problem Type metadata and Structured Analysis section (SCQA framing, decomposition tree, mind map)
- Brainstorm-reviewer applies universal criteria plus type-specific criteria when problem type is provided

## [2.4.0] - 2026-02-05

### Added
- Feasibility Assessment section in spec.md with 5-level confidence scale (None to Proven) and evidence requirements
- Prior Art Research stage (Stage 0) in design phase preceding architecture design
- Evidence-grounded Technical Decisions documenting alternatives, trade-offs, and principles in design
- Reasoning fields in plan.md items (Why this item, Why this order) replacing LOC estimates
- Task traceability with Why field in tasks.md linking back to plan items
- Auto-commit and auto-push after phase approval (specify, design, create-plan, create-tasks)
- Independent verification in spec-reviewer and design-reviewer agents using Context7 and WebSearch tools

### Changed
- Design phase workflow expanded to 5 stages: Prior Art Research, Architecture, Interface, Design Review, Handoff
- Plan phase removes line-of-code estimates, focuses on reasoning and traceability
- Phase approval now triggers automatic VCS commits and pushes for better workflow continuity

### Fixed
- Component formats standardized; 103 validate.sh warnings eliminated
- Spec-skeptic agent renamed to spec-reviewer
- Show-status rewritten as workspace dashboard

## [2.4.5] - 2026-02-07

### Fixed
- Release script uses `--ci` flag in agent workflows

## [2.4.4] - 2026-02-07

### Fixed
- Component formats standardized across all plugin files
- 103 validate.sh warnings eliminated

## [2.4.3] - 2026-02-07

### Changed
- Documentation and MCP config relocated

## [2.4.2] - 2026-02-07

### Added
- Pre-merge validation step in `/finish` Phase 5
- Discovery-based scanning in documentation agents

### Changed
- `show-status` rewritten as workspace dashboard
- READMEs updated with complete commands, skills, and agents inventory

### Fixed
- validate.sh `set -e` crash fixed with Anthropic best-practice checks

## [2.4.1] - 2026-02-05

### Changed
- Spec-skeptic agent renamed to spec-reviewer

## [2.3.1] - 2026-02-05

### Added
- Workflow overview diagram in plugin README

## [2.3.0] - 2026-02-05

### Changed
- Review system redesigned with two-tier pattern
- Workflow state transitions hardened
- Description patterns standardized to 'Use when' format

## [2.2.0] - 2026-02-05

### Added
- Root cause analysis command `/iflow:root-cause-analysis` for systematic bug investigation
- `rca-investigator` agent with 6-phase methodology (symptom, reproduce, hypothesize, trace, validate, document)
- `root-cause-analysis` skill with reference materials for investigation techniques

## [2.1.0] - 2026-02-04

### Added
- `write-control` PreToolUse hook for Write/Edit path restrictions on agent subprocesses (replaced by centralized guidelines in v2.1.1)
- `agent_sandbox/` directory for agent scratch work and investigation output
- `write-policies.json` configuration for protected/warned/safe path policies

## [2.1.1] - 2026-02-04

### Changed
- Write-control hook removed, guidelines centralized into agent instructions

## [2.0.0] - 2026-02-04

### Added
- Secretary agent for intelligent task routing with 5 modules (Discovery, Interpreter, Matcher, Recommender, Delegator)
- `/iflow:secretary` command for manual invocation
- `inject-secretary-context.sh` hook for aware mode activation
- Activation modes: manual (explicit command) and aware (automatic via `.claude/iflow-dev.local.md`)

## [1.7.0] - 2026-02-04

### Added
- GitHub Actions workflow for manual releases

### Changed
- `/finish` streamlined with 6-phase automatic process
- `/implement` restructured with multi-phase review and automated review iterations
- `/create-tasks` gains two-stage review with task-breakdown-reviewer agent
- Plugin quality patterns applied across skills and agents

## [1.7.1] - 2026-02-04

### Changed
- `/implement` gains automated review agent iterations
- Plugin quality patterns applied across skills and agents

## [1.6.1] - 2026-02-03

### Added
- `/create-plan` gains two-stage review with plan-reviewer agent
- Code change percentage-based version bumping in release script

### Fixed
- Dev version simplified to mirror release version
- Subshell variable passing fixed for change stats

## [1.6.0] - 2026-02-03

### Added
- `/create-plan` gains two-stage review with plan-reviewer agent
- Code change percentage-based version bumping in release script

### Fixed
- `get_last_tag` uses git tag sorting instead of `git describe`
- Dev version simplified to mirror release version
- Subshell variable passing fixed for change stats

## [1.5.0] - 2026-02-03

### Added
- 4-stage design workflow with design-reviewer agent

## [1.4.0] - 2026-02-03

### Changed
- PRD file naming standardized to `YYYYMMDD-HHMMSS-{slug}.prd.md` format

## [1.3.0] - 2026-02-03

### Added
- Enhanced brainstorm-to-PRD workflow with 6-stage process (clarify, research, draft, review, correct, decide)
- 4 new research/review agents: `internet-researcher`, `codebase-explorer`, `skill-searcher`, `prd-reviewer`
- PRD output format with evidence citations and quality criteria checklist
- Parallel subagent invocation for research stage
- Auto-correction of PRD issues from critical review

### Changed
- `/iflow:brainstorm` now produces `.prd.md` files instead of `.md` files
- Brainstorming skill rewritten for structured PRD generation with research support

## [1.2.0] - 2026-02-02

### Added
- Two-plugin coexistence model: `iflow` (production) and `iflow-dev` (development)
- Pre-commit hook protection for `plugins/iflow/` directory
- `IFLOW_RELEASE=1` environment variable bypass for release script
- Version format validation in `validate.sh` (iflow: X.Y.Z, iflow-dev: X.Y.Z-dev)
- Sync-cache hook now syncs both plugins to Claude cache

### Changed
- Release script rewritten for copy-based workflow (copies iflow-dev to iflow on release)
- Plugin directory structure: development work in `plugins/iflow-dev/`, releases in `plugins/iflow/`
- README.md updated with dual installation instructions
- README_FOR_DEV.md updated with two-plugin model documentation

### Removed
- Branch-based marketplace name switching
- Marketplace format conversion during release

## [1.1.0] - 2026-02-01

### Added
- Plugin distribution and versioning infrastructure
- Release script with conventional commit version calculation
- Marketplace configuration for local plugin development

### Changed
- Reorganized plugin structure for distribution

## [1.0.0] - 2026-01-31

### Added
- Initial iflow workflow plugin
- Core commands: brainstorm, specify, design, create-plan, create-tasks, implement, finish, verify
- Skills for each workflow phase
- Agents for code review and implementation
- Session-start and pre-commit-guard hooks
- Knowledge bank for capturing learnings
