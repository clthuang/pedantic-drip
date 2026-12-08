# Shape: Floor checks and bounds on every task

<!-- Requirements (specify), then Design (design). Format: plugins/pd/references/doc-format.md. -->

## Requirements

**Sources.** Each expectation ends with the source it traces to:
- **roadmap:** `docs/dev_artifacts/plans/2026-12-02-principle-driven-problem-solving-every.md`:
  - Order item 1a-i;
  - the owner's rulings ("Rigor floor", "The floor stays mechanical", "Decision log", "Re-cut around principles");
  - the Definition of done's clean room;
- **capped loop:** decision@2026-12-03 00:55+08:00 in `workitems/2026-12-02-principles-method-for-every-task/log.md`;
- **essay:** `docs/workflow-principles.md`, lines 394-400: bound autonomy mechanically; "a run that can end itself by saying the tests passed has a finish line it can talk itself past";
- **today:** `plugins/pd/scripts/phase-gate.sh`, whose QA check refuses a result older than the last change (its `verify()`).

**This item's place in 1a.** The owner split 1a, then broke this item down at its calvin cap (decision@2026-12-03 10:37+08:00):
- **1a-i, this item:** one task's floor: the task record, the start, done and merge checks, the decision log's minimum, the loop stop, and faithful measurement of the task's token use.
- **1a-tree, `floor-checks-across-the-task-tree`:** after this item. Child records and their parent, `split` and `combine` entries, the parent's `integration` check, reopening up the tree, the depth cap, a parent's token use summed from its children's, and the work topology (its store, operations, invariants and the freeze at a cap).
- **1a-ii, the method:** uses this record's labels, stage names and entry kinds verbatim.
- **1a-iii, the probes:** read this record's fields.

Each expectation is a fixture in and a check's result out; the mechanisms are Design's (note@2026-12-03 10:35+08:00).

**Trust.** Agents are honest but fallible (decision-2@2026-12-03 10:37+08:00). The checks catch omissions, they run each check's command themselves at done, and they judge independence by who wrote a result. Resisting forged records is out of 1a.

**The author's exposure.** The author of these criteria:
- watched the YOLO baseline item run;
- has worked in this repository across many sessions;
- saw a screenshot of the trial picker's closing report (1a-ii's log, note@2026-12-03 04:09+08:00).

The owner judges at the sign-off whether any expectation draws on it.

### Goals

- **One floor at every size.** Three mechanical checks hold every task to the rigor floor, whatever its size, and whether or not the method is loaded. The trial's two arms run on the same floor.
- **A done check that doesn't take the task's word for it.** It runs each runnable check itself, and it counts only independent results.
- **A stop a task can't argue with,** after a check's third failed round.
- **Token use measured faithfully** for each task. No budget in what this item ships stops a task until the measurements give data to set one (decision-3@2026-12-03 12:07+08:00 in the roadmap).
- **One record per task** that the checks, the method and the trial all read.

### Non-goals

- **1a-tree's part:** everything about a task's children (see above), including a parent's token use summed from its children's.
- **A token budget:** stopping a task at a token limit, until measurement gives the data to set one.
- **1a-ii's part:** the method, and what an agent does at a cap beyond being stopped.
- **1b's part:** full decision records, the owner's question format, one-way doors, and the constitution.
- **Forgery resistance:** checks that hold against a task's agents editing records or configuration to pass (decision-2@2026-12-03 10:37+08:00).
- **Retirement:** removing any phase, mode or gate. These checks run beside today's phase-exit checks. The retirement item decides which of today's gates enforce the floor, and removes the ones these replace (roadmap's "Left to each item's Criteria").

### User stories

- As the owner, I hand over a problem of any size, and the floor holds without my policing it.
- As the trial's conductor, I run the control arm with only this item's checks installed.

### Expectations

**Terms.**
- **Task record:** one per task. Design fixes the format and where records live. It carries:
  - the why and the DoD lines;
  - a status: `open`, `done` or `reopened`;
  - its token use, as the checks measure it;
  - the size judgment (`small`, `medium` or `large`), and the stages chosen (from `design`, `contracts`, `plan`, `implementation` and `review`), each with its objective and the check, among the record's checks, that proves it;
  - the checks, each with its kind (`test`, `review`, `qa`, `security` or `integration`), the DoD lines it proves (its cases), and, for a runnable check, its command;
  - check results, each with its check and a verdict, `pass` or `fail`;
  - a decision log, whose entries each carry one kind: `decision`, `split`, `escalation`, `combine` or `assessment`.

  No check reads the size judgment or the stages chosen; the method and the trial do.
- **Root task:** a task with no parent. A work item is one, including a work item started before the release. Until 1a-tree, every task is a root task.
- **Observed facts:** facts the checks record themselves:
  - which agent edited which file while which task was active;
  - which agent, or the owner, wrote each check result;
  - each run of a check's command by the done check, with its exit;
  - each task's token use;
  - each status change the checks allowed, and each refusal they gave.

  Fixtures supply observed facts directly and name their agents. Design fixes how the live checks record them and tell agents apart.
- **A task's executors:** every agent observed editing a file that isn't a task record while the task was active.
- **Independent:** written by the owner, or by an agent the checks observed that isn't one of the task's executors. The done check's own passing run of a check's command is independent too.
- **Last observed edit:** the task's last observed edit to a file that isn't a task record.
- **Reopen:** setting a `done` task's status to anything other than `done`.
- **Result:** a check result written into the record, or the done check's own run of a check's command, which passes on exit 0.
- **Round:** one run of a check's command by the done check, or one result written for a check without a command. A run outside the done check isn't a round.
- **What this item ships:** the three floor checks (start, done and merge), the loop stop, the log check and token measurement.
- **Active project:** a project with the configuration of what this item ships; Design fixes who writes it. Every task in an active project is held to the floor. In any other project, none of it runs.
- **Active task:** the task a session works on. Design fixes how the checks find it.
- **Done:** setting the record's status to `done`.
- **Merge:** merging a root task's work into the base branch; Design fixes where a root task's work lives.
- **Fixtures:** each expectation runs on fixture records, fixture observations and a fixture configuration. Each has a case that must be refused, except B10, whose negative case is a gap that must be recorded.
- **Refusal:** a non-zero exit, with a message naming the task, the check, and the missing or failing part.
- **Fail closed:** any part of what this item ships, except token measurement (which records a gap instead, B10), that crashes, doesn't finish, or can't read what it needs (a record, the observed facts, or an active project's configuration), refuses what it would otherwise check.

**The floor checks.**

B1: a task record with no why, or a why that is empty or only whitespace -> the start check refuses it, naming `why`. The same record with a why and DoD lines passes (exit 0). (roadmap: no start without a why and a done)

B2: a task record with no DoD line -> the start check refuses it, naming `DoD`. A DoD line with no `->`, or with nothing but whitespace before or after its `->` -> refused, naming the line. (roadmap: the start check checks form)

B3: in an active project, a Write, Edit or NotebookEdit to a file that isn't a task record, while the target tree's active task record fails the start check or no task is active -> the call is refused. Before a Bash call runs, its identified merges must pass B6 and its cwd's task is checked. If the start check fails, the call is refused unless CommandReading grants its read-only exemption, or identifies at least one merge, every identified merge passes B6, and CommandReading grants its merge-only exemption. Both exemptions require plain_exemption_text on the entire original command. The call must also pass D6's task-change rule, including when it contains only a task change and the source task is valid. CommandReading and D6, as accepted with this requirement, define the command-reading boundary; their stated limitations are accepted, so unrecognised task changes or excluded execution semantics can permit writes this floor does not refuse. A refusal names the task, or "no task", and the failing part. (roadmap: no start without a why and a done)

B4: setting a task's status to `done`, unless the record lists at least one check and every listed check passes, after the task's last observed edit and its last reopen -> refused, naming the first check that fails, or independence in B5's case (roadmap: no done without an independent check result; essay, lines 398-400; today's stale-QA rule):
- **A check with a command:** the done check runs it itself, and it exits 0.
- **A check without one:** its latest result passes, and was written independently.

Results for checks the record doesn't list, and results whose writer the checks didn't observe, don't count. A malformed decision-log entry refuses too, naming the line (B12).

B5: setting a task's status to `done` when a listed check without a command has passing results only from the task's executors -> refused, naming independence for that check rather than a missing result. (roadmap: an independent check)

B6: for a root-task merge identified by CommandReading, unless its status is `done`, it has no observed edit since it was set `done`, and its record lists a `review`, a `qa` and a `security` check -> the merge check refuses, naming `done`, the edit, or each check missing. With all three, the merge check passes; B4 has already judged each check at done. Whether the containing Bash call may run is B3's. CommandReading's limits, accepted with this requirement, bound merge recognition. (roadmap: no merge without review, QA and security)

B7: B1 to B6 and B10 to B12, run on a task record with today's work-item frontmatter (`phase:` and `mode:`) and on one without it -> each gives the same result on both. (roadmap: attached to a task at any size, not to a phase exit)

B8: B1 to B6 and B10 to B12, run with only what this item ships installed (no other pd hook, skill or agent, and no user-level CLAUDE.md) -> each gives the same result as in B7. (roadmap: the clean room; the control arm)

B9: B1 to B6 and B10 to B12, run in an active project with the pd release that ships this item installed -> each holds. Today's hook and phase-gate tests still pass unchanged. A work item started before the release is a root task: its next edit is refused unless its task record passes the start check. The checks' observations start at the release. A work item's `log.md` isn't its decision log. (roadmap: shipped in installed pd; "Re-cut around principles": nothing is removed before the trial)

**Token use.**

B10: fixture usage reports and active-task facts, by session and period -> token measurement exposes each task's known usage sum and completeness; its readable task record shows that result. Count usage once across all sessions, only for periods attributed to that task. Record usage with no known active task as unattributed, with its period. Missing or unreadable reports or required data, and periods missed by crashed or unfinished measurement, leave observable gaps even when task records or observed facts cannot be read. Each gap names its period and task, or is unattributed if the task is unknown. A task's sum remains incomplete while it has a gap; gaps never count as zero. A later report fills only the portion for which usage and active-task attribution are established; with no gap left, the mark clears. A task already underway at installation starts with a gap from task start to installation. Historical reports may establish usage and attribution; readability alone cannot clear that gap. Neither token use nor measurement failure refuses a tool call. Design fixes report formats, attribution capture, storage, recovery and fixture readout. (roadmap, decision-3@2026-12-03 12:07+08:00: "make sure we log token spent for each task faithfully")

**The capped loop's stop.**

B11: a fourth round of a check on a task whose last three rounds of that check failed, with no independent `assessment` entry since the first of them -> refused, naming the cap. After such an entry, the count starts again for every check on the task. (capped loop: the assessment replaces a fourth round)

**The decision log's minimum.**

B12: a decision-log entry of any kind, in the format Design fixes -> the log check accepts it. An entry with no time, no kind, an unknown kind, or no text -> refused, naming the line. The log check runs on every write to a decision log and inside the done check; it isn't one of the three floor checks. (roadmap: the decision log's minimum)

### Scope

- **In:**
  - the task record, its format and where it lives;
  - the facts the checks observe themselves;
  - what this item ships, in installed pd beside today's phase-exit checks.
- **Out:**
  - everything about a task's children (1a-tree);
  - forgery resistance;
  - the method (1a-ii) and the probes (1a-iii);
  - everything in 1b;
  - removing or changing any of today's phase-exit checks (the retirement item);
  - the YOLO guard's refusal after the owner says yes (1b's one-way doors).

### Edge cases and must-nots

**Edge cases.**
- **A check result whose writer the checks didn't observe:** it doesn't count (B4).
- **An edit after `done`:** allowed while the record passes the start check. B6 then refuses the merge until the task is set `done` again, which runs B4 again.
- **A usage report missing or unreadable:** a gap is recorded for its period, and nothing is refused (B10).
- **A project without the configuration:** nothing is checked or bounded there (Terms, active project).
- **An active project whose configuration can't be read:** every part of what this item ships refuses what it checks, except token measurement, which records a gap (fail closed).
- **An executor running a check's command while it works:** not a round (B11).

**Must-nots.**
- **What this item ships stops no task for token use.** A limit set without data would stop good work or let bad work through (decision-3@2026-12-03 12:07+08:00 in the roadmap). Today's token cap in `pd-stop-gate.sh` keeps running, as B9 requires, until the retirement item decides.
- **No check keyed to a phase, mode or stage field.** That would rebuild the rigid workflow the roadmap removes (B7).
- **No floor check, phase, mode or gate removed.** The trial hasn't yet shown they can go (B9).
- **What this item ships doesn't depend on the method or any other pd part.** Otherwise the control arm can't run it (B8).
- **The done check never takes a check's result from the executor's say-so.** It runs runnable checks itself, and counts only independent results (B4, B5).
- **No expectation or fixture is drawn from the trial's problems,** or from the author's exposure to them.

## Design

Grounding: a codebase-explorer report (claims checked at the file:line cited below), the Claude Code hooks reference (https://code.claude.com/docs/en/hooks), and probes of this session's 48 transcripts, of git 2.54.0 (Apple Git-157), of grep and of gh 2.106.0, quoted where used.

### Architecture

Everything this item ships lives in one directory, `plugins/pd/floor/`, and imports nothing outside it (D1).

```mermaid
flowchart LR
    CC[Claude Code hook events] -->|contract: HookInput| G[floor-guard.sh + guard.py]
    G -->|contract: GuardDecision| CC
    REG[pd hooks.json, or a project's settings.json] -->|contract: Registration| G
    USER[the owner, or an agent through Bash] -->|contract: CommandLine| CLI[pd-floor]
    G -->|contract: CommandReading| S[shell.py]
    G -->|contract: TaskRecord| R[record.py]
    G -->|contract: FactsStore| F[facts.py]
    G -->|contract: Measurement| T[tokens.py]
    G -->|contract: Judgement| K[checks.py]
    CLI -->|contract: Judgement| K
    CLI -->|contract: TaskRecord| R
    CLI -->|contract: FactsStore| F
    CLI -->|contract: Registration| REG
    CLI -->|contract: Measurement| T
    K -->|contract: TaskRecord| R
    K -->|contract: FactsStore| F
    K -->|contract: Measurement| T
    T -->|contract: Transcript| TR[(Claude Code transcripts)]
    T -->|contract: FactsStore| F
    T -->|contract: TaskRecord| R
```

### Decisions

- **D1. One self-contained directory, registered two ways.** `plugins/pd/floor/` holds the hook, the CLI and their libraries, stdlib only, importing nothing from pd. pd registers its hook in `plugins/pd/hooks/hooks.json` through a one-line wrapper, `plugins/pd/hooks/floor-guard.sh`, that runs `../floor/floor-guard.sh`. The trial's control arm registers the same hook in a project's `.claude/settings.json`, using the block `pd-floor settings` prints.
  - **Rejected:**
    - **Files in `hooks/` and `scripts/`, importing `pd_common.py` and `hooks/lib/commit_target.py`:** pd's hooks already import `../scripts` (`pd-stop-gate.sh:13-19`), so this breaks the must-not "doesn't depend on … any other pd part", and B8 couldn't be tested by copying one directory.
    - **A second plugin that pd lists under `dependencies`:** documented (https://code.claude.com/docs/en/plugins/manifest-reference), but it adds a second published plugin and a second install, for nothing the settings block doesn't give.
    - **A nested plugin manifest inside `plugins/pd/`:** the loader's behavior for a plugin inside a plugin isn't documented.
    - **Registering `floor/floor-guard.sh` directly:** `scripts/check-doc-drift.sh:54-56`, which `validate.sh` runs, requires each registered command to exist under `plugins/pd/hooks/` and to appear in `README_FOR_DEV.md`'s hooks table.
    - **A Stop entry:** `validate.sh:770` requires pd's Stop hooks to be exactly `pd-stop-gate.sh`, and B9 keeps today's checks unchanged.
  - **Principle:** KISS. B8 outranks DRY: the floor carries its own frontmatter split, git call, repo key and base-branch rule, each a few lines.
  - **Evidence:**
    - project-level hook precedent at `.claude/settings.json:6-15`;
    - probe: the wrapper, Registration's three entries and a hooks-table row passed `./validate.sh` (0 errors) and `plugins/pd/hooks/tests/test-hooks.sh` (22/22), and were reverted after.
- **D2. The task record is `task.md`, found from a branch.** The path is `<artifacts_root>/workitems/<id>/task.md`, where `<id>` comes from the branch `workitem/<id>` or `pd/<id>/task-<n>`, and `artifacts_root` from `.claude/pd.local.md` (default `docs/dev_artifacts`).
  - **Which branch:** for Write, Edit and NotebookEdit, the one checked out in the target file's tree; for Bash and SessionStart, the one checked out in `cwd`'s tree.
  - **Rejected:**
    - **The work item's `README.md` as the record:** `pd-new` and pd-lint own its fields (`pd-new:166`, `:246`, `:261`), so new sections would put today's tests at risk (B9) and tie the floor to pd's README.
    - **A per-session pointer set by a CLI:** worktree subagents would each need one, and the branch already names the task, the way pd-stop-gate finds its work item (`pd-stop-gate.sh:95-96`).
  - **Principle:** DRY with pd's branch convention; YAGNI.
- **D3. The decision log is a section of `task.md`,** one line per entry, read by the floor's own pattern.
  - **Rejected:** `pd_common.parse_log` with `ENTRY_KINDS` extended. A work item's `log.md` isn't its decision log (B9), `ENTRY_KINDS` lacks `split`, `escalation`, `combine` and `assessment` (`pd_common.py:26-27`), and extending it would change what pd-lint accepts.
  - **Principle:** single responsibility: pd's `log.md` and its lint stay pd's.
- **D4. Only `pd-floor done` sets `done`.** The guard refuses a Write or Edit that sets `status: done`. A task counts as done only when its record says `done` and its latest status fact is the done check's.
  - **Rejected:** running the done check inside the PreToolUse hook on the status edit. A check command can run for minutes, a refused hook can't stream its output, and a status written through Bash would bypass it.
  - **Principle:** single responsibility (one path to done).
- **D5. Edits are observed, not predicted, and only in git's view of the tree.**
  - **Observed edit:** a change to a path inside a task's repository tree that git doesn't ignore (`git check-ignore -q` exits 1), outside `.git/`, and not a task record.
    - **This is the recording rule the Terms leave to Design** (shape.md, "Observed facts"). An ignored path holds caches and scratch: a test run writes `__pycache__` and `.pytest_cache`, so observing ignored paths would make every reviewer that runs the tests an executor (B5).
    - **The same rule holds for every tool.**
  - **Write, Edit and NotebookEdit:** the target path, at PostToolUse.
  - **Bash:** at PreToolUse, snapshot HEAD and `git status --porcelain=v1 -z --untracked-files=all`, with each listed path's mtime and size. At PostToolUse, candidate edits are every path whose entry or stamp differs and every path in `git diff --name-only -z <HEAD before> <HEAD after>` when HEAD moved.
    - **One revision through the checks:** the exception below is available only when both HEADs of every done-command run observed in the call equal the PreToolUse HEAD. Inspect every run, including one whose `wrote` is empty or does not name the candidate path. A different, missing or malformed HEAD disables the exception for the entire call: all candidate edits remain edits. A failed HEAD read is an unreadable observation, never an equal revision. Do not compare path blobs or tree entries to recover an exception across different revisions.
    - **Within that revision:** a candidate path is exempt only when its stamp chain is unbroken: PreToolUse, then the before and after of each done-command run that wrote it, then PostToolUse. Compare [mtime_ns, size], ignoring git status. A path absent from a status snapshot is `clean`; between PreToolUse and the check observations, `clean` matches only `clean`, and a stamp matches only an equal stamp. At PostToolUse, read the path's stamp from disk if status no longer lists it. With no check write for that path, compare its PreToolUse stamp directly with its PostToolUse stamp; no run is required for this status-only exception.
    - **Committing afterwards:** the PostToolUse HEAD may differ. An unchanged path already present in the PreToolUse snapshot, or output produced by the checks under the single-revision rule, may therefore be staged and committed in the same call or a later call without another edit fact. A path in the HEAD diff that status still lists after the call remains an edit even if its stamps chain: a partial commit must not deliver content done never checked.
    - **Conservative boundary:** a commit before or during the checks disables the exception even if it changes only another path, only a file mode, or no tree entry at all. Commit before a separate done call, or after all checks in the call. This deliberately avoids reconstructing which kinds of revision changes are harmless (the independent assessment at the cap, capped@2026-12-04 10:46+08:00).
  - **Observed by stamp:** an overwrite of a path git status already lists that keeps its mtime_ns and size (`cp -p` of an equal-length file with the same timestamp) is invisible: its entry doesn't change, and when the call commits it, its stamps still chain. A clean path overwritten so is seen, since git status then lists it. No content hash is taken of the tree.
  - **Why** (decision@2026-12-04 09:06+08:00, qa@2026-12-04 02:30+08:00#Q10 and #Q1): without the exception, committing after `pd-floor done`, in the same call or later, charged every committed path as an edit and no task could merge.
  - **A change between two calls in one tree** (a background command, an editor, a Bash call made from another tree) is an unattributed edit, found when the tree is next snapshotted.
  - **A task's record is the copy on its own branch:** in the tree where that branch is checked out. Copies on other branches are other files.
  - **Task records produce no edit facts.**
    - **Through Write, Edit or the owner's CLI:** a change to a record becomes write and status facts.
    - **Through Bash:** this covers any task's record that a snapshot diff or a tree's drift finds changed:
      - status leaving `done` is a reopen;
      - new Results lines and log entries count as unobserved writes and never count;
      - a malformed log line is reported at PostToolUse.
    - **Why Bash writes don't count:** the guard can check a Bash write only after it lands, so it couldn't refuse a capped fourth result or a malformed entry first (B11, B12).
  - **Rejected:**
    - **Classifying Bash command text as writing:** no existing code does it, `commit_target.py` drops redirections before returning words (`:170-179`), and `python3 x.py` can write anything.
    - **Counting every non-read Bash call as an edit:** a Codex reviewer works through Bash, so it would become an executor and its result would never be independent (B5).
    - **Observing ignored paths:** see above.
  - **Principle:** KISS (git already knows what changed).
  - **Evidence:**
    - most edits in this session went through Bash heredocs and `sed`;
    - probe: `-z` keeps spaces in paths and gives a rename two fields: `R  t2|t|?? d d/f 1|?? x|`;
    - `git diff --name-only -z <a> <b>` prints `s p|` for a committed file with a space;
    - `git check-ignore -q` exits 0 for an ignored path, 1 for a tracked one, and 128 for a path outside the repository (not an edit).
- **D6. Plain-text exemptions and task changes** (the plain-text choice at decision@2026-12-05 10:45+08:00; the lone-change rule is settled by the owner's resolution of capped@2026-12-05 11:31+08:00).
  - **No valid task:** after every identified merge passes its check, either `shell.read_only` or the approved-merge exemption must hold; otherwise refuse with the start check's failure. Both exemptions require `shell.plain_exemption_text` on the entire original command before parsing.
  - **Task-change rule:** identify task changes using CommandReading, qualified by the static physical walk below. If any task change remains, require `shell.plain_exemption_text` on the entire original command, every companion command to be read-only, and every redirection to be harmless under CommandReading's Redirection boundary. Otherwise refuse with `one task per call`. This rule applies with or without companions and with or without a valid source task; GuardDecision fixes refusal precedence. Companions are the parsed commands other than task-changing commands written with their program's own name (`git`, `cd`, `pushd`, `popd`) and the shell/eval wrappers whose contents are read recursively: a task change naming git by a path or another case stays a companion, so a call holding one is refused whenever it changes the task, the lone one included, since a spelling never earns an exemption (decision@2026-12-06 20:23+08:00; review R3 of the design+plan review after 8840784e). A task change carrying a git global other than -C and the read-safe ones stays a companion too, as such a global earns no exemption in READ_ONLY or merges_only either: `git -c core.hooksPath=<dir> switch <x>` runs that directory's post-checkout hook, which can write, beside a cd into another tree or alone (review@2026-12-07 13:03+08:00#S11; decision@2026-12-07 13:32+08:00). Commands inside those wrappers are considered, and the wrappers' own redirections are retained. Splitting a non-plain task change into a lone call does not make it eligible. The original command is judged first. If it is not refused and its text holds the two characters $" side by side, it is judged again as command.replace('$"', '"'), and refused if either judgment refuses. The replacement ignores quoting and escaping, so it can refuse text bash reads with a literal dollar (`git "sw$"itch G`, where bash passes sw$itch); it runs on the original text, before continuation removal, and is not bash's reading. The original judgment is never replaced: each replacement of the parser's $" reading released refusals that rested on the old one (unreadable released `cd -; echo $"x" > f.txt`, bash's reading released `cd $"."; echo x > f.txt`; R2 of the design+plan review after 8840784e and of both scoped re-reviews), and `git sw$"itch" G; echo x > f.txt`, which runs at 731798c1, is refused (probed 2026-12-06: bash 3.2.57 passes `<switch><G>` for `git sw$"itch" G` to a function named git). Recognition, recursive reading and the static physical walk are unchanged.
    - **Not a task change at the guard** (decision@2026-12-04 09:06+08:00): a `cd` or `pushd` with one literal argument whose existing directory, under the static physical walk below, has the call's git toplevel or no git toplevel. Keep this exception for the call's own worktree and for directories outside every git tree. A target the walk cannot resolve (no argument, `-`, a `$`, a glob, or a directory absent at PreToolUse) and `popd` stay task changes. Every `cd` and `pushd` in a call containing a read `git worktree add` stays a task change.
    - **One static physical walk:** start at the call's cwd. Visit the simple commands in textual order; expand `~` and resolve each literal directory physically against the current walked directory, using only the filesystem at PreToolUse. Advance that directory only for a landing admitted by the preceding bullet. Walk a read `eval` in the same directory context and carry its final directory back; walk a read `bash -c`, `sh -c` or `zsh -c` in a copy and discard its final directory. Separators do not select paths through this walk. Do not simulate command success, conditional execution, pipelines, background jobs, logical PWD, shell options or CDPATH, and do not maintain sets of possible directories.
    - **The boundary is a stated limitation:** the walk is a physical interpretation, not a prediction of every Bash execution. CommandReading's Limits exclude directory effects that require execution semantics or shell state. Those calls may be allowed despite writing in another task's tree, or refused despite remaining in the original tree; they are not proved safe by this floor. Preserve their counterexamples in the backlog. This narrows the implementation promise, not the owner's same-tree/no-tree exception within that promise. Evidence for keeping the exception: its initial absence refused 46.7% of 12,139 real commands; Task 13's replay reported 8.4% of 12,359 refused (log.md, note@2026-12-04 14:03+08:00), not a guarantee for future replays.
    - **An unreadable call** (`shell.simple_commands` gives None) is refused when `shell.shows_task_change` holds on its joined text: a `git switch`, `git checkout`, `git symbolic-ref` or `git branch` rename that the text reading can't rule out (review@2026-12-04 02:30+08:00#R2; qa@2026-12-06 16:02+08:00#Q1; qa@2026-12-06 19:23+08:00#Q1, #Q2; decision@2026-12-06 20:06+08:00); a `cd` in it isn't judged, a stated limit.
  - **Rejected:**
    - **Refusing at PostToolUse:** the edit has already happened by then.
    - **Re-deriving the task between a command's parts:** the hook sees the call once, before it runs.
    - **Refusing every `bash -c`:** it would refuse ordinary calls to catch a rare one, when reading the script recursively catches it.
  - **Principle:** fail closed, the Terms' rule; KISS.
- **D7. The merge check reads two top-level forms,** `gh pr merge` and `git merge` into the base branch, and needs no network.
  - **`gh pr merge` names its head:**
    - **It must name the branch:** `gh pr merge <branch>`, or no argument for the current branch. gh accepts either (probe: `gh pr merge --help` prints `gh pr merge [<number> | <url> | <branch>] [flags]`, gh 2.106.0).
    - **A number or URL is refused,** with the remedy.
    - **`-R` or `--repo` is refused:** another repository's PR has no task here.
  - **Any other merge-looking form is refused,** and the forms left out are listed in `shell.py`'s contract.
  - **A merge through `gh api` is refused as an unreadable form** (the owner's ruling at decision@2026-12-07 02:11+08:00, answering qa@2026-12-07 02:08+08:00#Q1): the floor reads no head from it, so no task can merge that way; `gh pr merge <branch>` is the read form. A `gh api` call shows a merge when the word `api` follows gh anywhere and the text after gh holds a REST merge path or `merge_method`, or the whole word `mutation` with merge or enqueue (GH_API_MERGE_TEXT in `shell.py`'s contract). Order is free: gh reads its flags before its subcommand words, so `gh -X PUT api repos/o/r/pulls/5/merge` and `gh -f merge_method=squash api -X PUT "$U"` merge (probe: `gh -X PUT api` and `gh --method=PUT api` print "accepts 1 arg(s), received 0", api's own error, gh 2.106.0; review@2026-12-07 03:10+08:00#R1).
    - **The same class in `gh pr merge`:** `gh pr --squash=true merge <branch>` reaches merge (probe: `gh pr --squash=true merge --help` prints merge's help, gh 2.106.0), and `merges` read no merge from it (`[]` at eed0d7c0). GH_MERGE_TEXT therefore allows option words, each with at most one value, between `pr` and `merge`; merges still reads only `pr merge` as gh's first two words, so the occurrence is unread and refuses as an unreadable form.
    - **Rejected: reading the head from the endpoint,** which takes a network call per merge, as resolving a number would.
    - **Rejected: refusing every `gh api` call,** or every one naming merge. Over the fixed corpus (`agent_sandbox/2026-12-06/floor-qa-pass8/v_head.json`, 15,092 commands, 139 holding `gh api`), any `merge` substring newly refuses 35 calls against HEAD and standalone merge words 21, nearly all reads (`--jq .mergeable`, `merged`, `merge_commit_sha`); the merge paths and mutations refuse 2, both `gh api -X PUT .../pulls/<n>/merge`, with or without flags before `api` and option words before `merge` (`agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p13/corpus-proto18.txt`; proto18 to proto21 share one shell.py).
    - **Rejected: listing the GraphQL merge mutations by name,** which fails open on one not listed; the whole word `mutation` with merge or enqueue anywhere after gh refuses. A read can be refused too, when its other text holds both words (`gh api graphql -f query='query { viewer { login } }' -f note='mutation merged'`), which fails toward refusal; `mutation` inside a longer word (`permutation`) is no mutation (review@2026-12-07 03:10+08:00#R5).
  - **S9 is Task 25's** (the independent assessor's split at capped@2026-12-08 01:33+08:00, note@2026-12-08 09:30+08:00; the owner's ruling at decision@2026-12-08 09:34+08:00): Task 24 implements S10 and S11, Task 25 the xargs rule below, by presence. Prototype 13's reading of xargs's command in parts is not adopted (Rejected below); the figures of the Rejected entries are historical evidence.
  - **A merge xargs completes from data is refused as an unreadable form** (the owner's ruling at decision@2026-12-07 13:32+08:00, answering review@2026-12-07 13:03+08:00#S9, narrowed to xargs by the independent assessor at capped@2026-12-07 19:32+08:00): xargs runs a command partly built from data (stdin, a replace string), so `echo pr merge <b> | xargs gh` and `echo gh | xargs -I X X pr merge <b>` merge though no command's own words show a merge (both ran at d087d058: `agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/security/test_sec4_hook_probe.py`). The xargs rule (`shell.py`'s contract; Task 25, by the owner's ruling at decision@2026-12-08 09:34+08:00) judges by presence: in the call's whole text, read quote-blind, a git, gh or shell name (a word character on either side or a period immediately before it makes a different name, since a shell may drop any other glued character: `{gh,}`, `gh#` under zsh's EXTENDED_GLOB, `${p:-gh}`; calvin's Task 25 cycle 2, row 28, and the independent assessor at capped@2026-12-08 12:45+08:00), a $' mark, or a replace option with the word merge anywhere after an xargs the text shows by name (its five letters in any case, whatever is glued to them; review@2026-12-08 10:38+08:00#R1) refuses. No subcommand is read, so no separator, redirection, substitution or later command can part an xargs from what it may run; it refuses 115 of the 15,092 corpus commands (101 at the ruling, 12 more once the rest of xargs's own word counts, 2 more once the adopted name boundary applies), false matches such as `xargs git add` included. parallel and find's -exec family get no new refusal: the ruling names xargs, and d087d058's backstops still apply to them.
    - **Rejected: reading xargs's command in parts** (prototypes 11 to 13 and candidate 14; review@2026-12-08 00:27+08:00#R1 to review@2026-12-08 01:33+08:00#R1, capped@2026-12-08 01:33+08:00): each reading of the text runs, a subcommand reading included, left a spelling past it (an & inside a redirection, a spaced or clobber redirection, backticks, process substitution, and a later command supplying a harmless subcommand: `(echo pr merge <b>) | /usr/bin/xargs<&0 gh | cat` ran gh pr merge), at 27 corpus refusals (prototype 13) or 74 (candidate 14, the whole call's text beside the runs); the presence rule refuses every one, for 101 at the ruling and 113 with glued names (note@2026-12-08 09:30+08:00, decision@2026-12-08 09:34+08:00, review@2026-12-08 10:38+08:00#R1).
    - **Rejected: a punctuation boundary around the name** (prototypes 16 to 22; the independent assessor at capped@2026-12-08 12:45+08:00): git, gh or a shell's name with one of ,/:=@%+~#.- glued after it, or - before it, read as another word. A shell drops such a character in a glob or an expansion: `xargs {gh,}` (brace expansion), `gh#`, `gh-#`, `gh.#` and `git#` under zsh 5.9's EXTENDED_GLOB and `gh@()` and `gh+()` under bash 3.2.57's extglob with a file of that name in the working directory, and `${p:-gh}` under every shell, ran gh or git (fake gh and git), while prototype 22 gave []. Probing each character proves nothing about the next expansion, so a word character on either side or a period immediately before the name prevents a match, at 2 more corpus refusals (a shell's name with - before it).
    - **Rejected: judging only the words after the word holding xargs, or braces and = read as blanks** (candidates 18 and 18b, review@2026-12-08 10:38+08:00#R1): each still gave [] for a spelling a shell runs, `{xargs,gh}` (bash 3.2.57 expands it to `xargs gh`, whose gh sits in xargs's own word), and 18b also for `{xargs,} gh`; 18 cost the same 113 as the adopted search, 18b 102. Reading operator characters as blanks (prototype 17) is cut too: with the text after xargs searched, no runnable spelling needs it (each glued substitution before a replace option, `xargs $(true)-I X env X pr merge`, is refused at d087d058 already), and its four mutants failed no case.
    - **Rejected: a runner beside git, gh or the word merge anywhere in its command, or anywhere in a call that doesn't parse** (prototype 1): it newly refuses 142 of the 15,092 corpus commands, most of them calls that don't parse (a substitution or heredoc elsewhere) where the runner runs `git add` or `parallel` is a word of prose. Prototype 6's runner rule refused 22: 15 `xargs -I… git …`, 2 `-exec git`, 4 `parallel` beside git or merge, and 1 plain `xargs` before a git whose subcommand it can't read; prototype 7's xargs rule refused 17 (those 16 xargs commands, 3 of whose replace runners start a shell -c script, and 1 plain xargs into a shell -c script; differential14-proto7.txt, newly22.py), prototypes 8 and 9's wider shell and option patterns added none (differential14-proto8.txt, differential14-proto9.txt), and refusing any shell named after xargs refuses 24, 3 past the ruling's 21, which the owner accepted at decision@2026-12-07 23:05+08:00 (prototype 10: those 17 and 7 naming a shell after xargs with no -c; differential14-proto10.txt, newly22.py); searching the quote-blind text runs too refuses 28 (prototype 11: 2 calls of `… | xargs git branch -d 2>&1 | cat`, whose `2>` that reading takes as a word, and 2 printf loops over quoted probe commands; decision@2026-12-07 23:43+08:00), reading those runs as written too refuses 29 (prototype 12: 1 more quoted list of probe commands; decision@2026-12-08 00:05+08:00; differential14-proto12.txt), and ending words at a redirection, with each $' mark kept in place, refuses 27 (prototype 13: the 2 `xargs git branch -d 2>&1` calls run again; decision@2026-12-08 00:44+08:00; differential14-proto13.txt, newly22.py) (`agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p14/differential14-proto1.txt`, `differential14-proto3.txt`, `newly22.py`).
    - **Rejected: reading the command a runner builds,** which takes its stdin or the filesystem.
    - **Rejected: reading a runner's shell script one more layer each time** (prototype 6's second reading, review@2026-12-07 19:01+08:00#R9 to review@2026-12-07 19:32+08:00#R11): each decoding added (quote removal, ANSI-C) left a spelling one layer past it (the fallback's quote removal before the ANSI-C test, an escaped marker under one to three evals), with no stopping point; refusing the shell -c template whole stops it (capped@2026-12-07 19:32+08:00).
    - **Rejected: reading the option words written after the shell** (review@2026-12-07 21:08+08:00#R1 to review@2026-12-07 22:12+08:00#R3; the owner's ruling at decision@2026-12-07 23:05+08:00): each reading left a spelling past it (zsh's -1c and +c, ksh's --c=1, then ksh's -o c), and xargs passes its data to the shell as arguments, so `echo "-c '<script>'" | xargs sh` runs with no option written after sh; an option-word rule refuses 17 (a word holding c, prototypes 7 to 9) or 18 (any option word, measured for decision@2026-12-07 23:05+08:00) but can't close that, and refusing any shell named after xargs does, for 24 (prototype 10, newly22.py; prototype 13's rule cost 27, the presence rule 113).
    - **Rejected: keeping parallel and find's -exec family in the rule:** the ruling names xargs only, and with the shell -c refusal they bring the corpus cost to 29, past the ruling's 21 (the assessor's measure at capped@2026-12-07 19:32+08:00); a whole-call or every-runner rule costs 165 to 253.
    - **Rejected: refusing a replace runner whose command holds its replace string inside a longer word** (review@2026-12-07 18:08+08:00#R6): it needs each runner's replace string (-I and -J values attached, clustered or next, -i's and --replace's default {}, parallel's {} family) and newly refuses 3 more of the 15,092 corpus commands on prototype 5, the runner's own declaration (`-I{}`) aside (agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p14/fragment_cost.py), for words no command shows, which the expansion limit already leaves out.
    - **Rejected: exempting a replace runner whose program and subcommand words are fixed** (`git ls-files | xargs -I X git add X`, `find . -type d -exec git -C {} status --short \;`; review@2026-12-07 16:26+08:00#R5): a replace string may sit inside any word (`Xh`, `sw{}`), so telling fixed words from data takes each runner's option grammar (-I, -i and -J with their attached and clustered forms, --replace=, parallel's {}, {.} and {1}). That parser would release at most 21 of prototype 6's 22 corpus refusals (0.14% of 15,092 commands), and at prototype 6 each had a form that ran (`git ls-files -z | xargs -0 git add`, a plain xargs), which the presence rule refuses too (review@2026-12-08 10:38+08:00#R3).
  - **Rejected:**
    - **Resolving a number through `gh pr view`:** a network call in every merge, and a second output format to probe.
    - **Catching every way to move commits onto the base branch:** pd merges through PRs (CLAUDE.md "Branches merge to main through PRs").
  - **Principle:** YAGNI.
- **D8. Who wrote what.**
  - **A subagent:** `agent_id`.
  - **The main session:** `main:<session_id>`.
  - **The owner:** a write by `pd-floor result` or `pd-floor log` run outside Claude Code (`CLAUDECODE` unset).
  - **Rejected:** `agent_type`. It names a kind of agent, so two reviewers of one type would merge into one writer.
  - **Principle:** KISS (the hook already carries the identity).
  - **Evidence:**
    - `agent_id` arrives on subagent tool calls (`pd-read-budget.sh:49`, `test_pd_read_budget.py:93`; the hooks reference);
    - the probe `echo "${CLAUDECODE:-unset}"` inside the Bash tool prints `1`.
- **D9. Tokens are measured at readout, from every known session's transcripts, with repeats removed; each usage line counts for the task its own `gitBranch` names.**
  - **Known sessions:** SessionStart records each session's transcript. A readout (`pd-floor tokens`, and `pd-floor done` at its step 5, once every check has passed) first catches every file of every known session up from its cursor.
  - **Discovery recovery is left out:** failure to inspect or enumerate a session's subagent directories leaves an open discovery gap. Later readability, absence, recreation, an unchanged directory identity, or readable descendant reports cannot establish the directory's complete historical membership. This implementation never closes a discovery gap; it continues counting every usable report, once, while reporting the unresolved gap. No inventory reconstruction, directory generation tracking or spawn-log inference is added. Ordinary report-byte recovery remains supported. This does not resolve the backlogged p6c case of an unseen report deleted without an observed outage.
  - **Rejected:** reusing `pd-stop-gate.sh`'s `usage()`, which breaks B10 twice:
    - **It counts repeats:** Claude Code repeats one response's usage on each of its content-block lines. Over this session's 48 transcripts, the gate's formula gives 26,598,128 tokens counting every line and 8,681,401 counting each (`message.id`, `requestId`) once. Every repeat carried identical usage, repeats were always consecutive among usage lines, and no key appeared in two files. **Corrected at Verify** (qa@2026-12-03 23:56+08:00#Q1, note@2026-12-03 23:59+08:00): over this project's 23 sessions and 415 files, 802 of 6,736 multi-line responses carry usage that grows across their lines (Claude Code 2.1.301 and 2.1.302; the last line holds the final figure), and a fork subagent's file replays its parent's responses under the same keys (25 keys). So one response is one (`message.id`, `requestId`) across every known session (B10: count usage once across all sessions), counted at each counter's largest value across its lines, in whatever file they are (Measurement step 2).
    - **It skips unreadable lines silently** (`:58-67`).
  - **Rejected:** attributing a span of lines to the task observed at hook points around it. `pd-stop-gate.sh:95-97` charges a whole turn to the branch checked out at stop time, and each design review cycle found an interleaving that bracketing misattributed: R10 (a subagent's interval) and N3 (a move between trees). The session_task facts below attribute gaps only, never usage.
  - **A transcript unreadable from its start still leaves the session's tasks incomplete** (the owner's ruling at decision@2026-12-07 02:11+08:00, answering qa@2026-12-07 02:08+08:00#Q2). The guard appends a session_task fact the first time a session calls into a task's tree (PreToolUse, refused calls included). A gap with no task that its session's own usage lines can't place also belongs to each task those facts name (Readout): its from is "unknown" (a transcript or subagent directory unreadable from its start, an unparsable first line), or no usage line of its session names a task. A gap that a usage line of its session places keeps to the usage-line rule.
    - **Rejected: the tasks named by a session's edit, write and refusal facts** (eed0d7c0's rule). A refusal fact names the refused merge's target, not the active task (review@2026-12-07 03:10+08:00#R2: a refused `gh pr merge workitem/<beta>` filed alpha's gap under beta). A record-only edit writes no edit fact (#R3). Timeless attribution spread a bounded gap to a task the session acted under later (#R4).
    - **Rejected: a session_task fact at SessionStart** (proto18). A registered session whose transcript never appears, one started and never prompted, would leave its starting task incomplete for good. A session never prompted makes no call, so it writes no session_task fact.
    - **Rejected: comparing a gap's times with the fact's.** Every one-sided time test leaves a mirrored case, and none is needed. A gap its session's lines can't place may hold usage from any of its calls, so the task each call ran under (the owner's "the task active at the time") may own it. R4's gap had a usage line before it naming its task, and keeps to the usage-line rule.
    - **Rejected: only "unreadable" gaps from an unknown start** (proto20, the narrowing calvin's row 40 prompted, review@2026-12-07 07:50+08:00-2). A transcript holding only an unparsable line, unreadable and then readable, closes its "unreadable" gap; the unparsable gap left behind went to "unattributed" only, so the task read complete with none of its usage recovered (review@2026-12-07 08:58+08:00#R9). The same happens with a known start, when a timestamped line that isn't a usage line comes first (`agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p13/class-probe-proto19.txt`, probe a), hence "no usage line of its session names a task". The price, row 40's: an unparsable first line also reaches a task the session calls into later, which then reads incomplete for good; B10 fails toward incomplete.
    - **Rejected: every task** (proto16): it leaves every later task incomplete for good (`agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p13/q2-probe-proto16-everytask.txt`).
    - **Evidence:** `agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p13/q2-probe4-base-proto18.txt` and `q2-probe4-proto19.txt`: at eed0d7c0's base, a read-only call, a refused cross-task merge and a record-only edit each leave alpha complete. On proto19 each leaves `unreadable` from `unknown`. R4's gap (an unparsable line at 09:00) stays with the task its usage lines name, and a session whose transcript never appears stays "unattributed". On proto21 (`p13/task22-23-cases-base-proto19-proto21.txt`, `plan-mutants23-proto21.txt`) R9's transcript, read later, leaves the unparsable gap on the task the session called into, and so does a session whose only lines before it are a user line or a usage line on an unattributed branch. A sweep of 1,674 transcript combinations (`p13/class-sweep-proto21.txt`) finds no session_task task left complete with uncounted content that no usage line places, and no gap spread to a task with neither fact nor usage line; what remains is D9's known limit.
  - **Rejected:** measuring at each hook point. With per-line attribution a point's timing decides nothing, and a session's last reply after its last tool call would wait for an end-of-turn hook pd can't register (D1, `validate.sh:770`).
  - **Evidence:** the probe `python3 docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/probes/transcript_gitbranch.py ~/.claude/projects/-Users-terry-projects-pedantic-drip 7532aef4-05ce-47f6-8491-9e326e1062f9`, over transcripts that Claude Code 2.1.300 to 2.1.334 wrote (each line's `version`):
    - **Subagents:** all 8,237 usage lines in the 354 subagent files it samples carry `gitBranch`.
    - **Worktree subagents:** of the 823 lines written in worktrees, 556 name the work item's branch and 198 a task branch `pd/<id>/task-<n>`, both naming the work item's id. The other 69 name Claude Code's default `worktree-<name>` branch, written before the implementer renames it (`implement-tasks.js:49`), so they count as unattributed.
    - **The main session:** in this session's main transcript, the first usage line of the response after each of its 13 switches of its own tree names the branch switched to, and the line that issued the call names the one before. A `git switch` inside a temporary repository left the session's branch unchanged.
  - **Known limit** (the owner's ruling at Verify, decision@2026-12-03 23:43+08:00): `gitBranch` names the branch checked out in the session's starting checkout, not the branch of a line's `cwd`. Verify's probe (log.md, note@2026-12-03 20:25+08:00) found it after a `cd` into another worktree and on every line of this item's worktree-isolated implementers. Usage a session or subagent spends in another task's tree therefore counts for the starting checkout's task. pd's own runs are unaffected, since `pd/<id>/task-<n>` and `workitem/<id>` name one task (`active_task`'s id rule). Attributing a line by its `cwd` is out of scope.
  - **The formula:** input + output + cache creation, today's gate formula, so the floor's figures and the cap share units once repeats are removed. Cache reads are kept separately.
  - **Principle:** DRY in units with today's gate; correctness over reuse; KISS (the transcript already records each line's branch).
- **D10. Observed facts are one append-only JSONL per repository,** `~/.claude/pd/floor/<repo_key>/facts.jsonl`, written under `flock`. `repo_key` hashes the repository's common git directory, which all its worktrees share.
  - **Rejected:**
    - **A file in the repository:** branch switches would fork it, and merges would conflict.
    - **One file per task:** an unattributed fact has no task.
    - **`pd-stop-gate.sh:85-86`'s key** (the origin URL, else the resolved toplevel): without an origin, each worktree gets its own key, so an executor's edits in a task worktree would be invisible to the done check run from another tree.
  - **Principle:** KISS (one file, one lock).
  - **Evidence:** probe (git 2.54.0): `git rev-parse --path-format=absolute --git-common-dir` prints the same `<repo>/.git` from the main tree and from a linked worktree, whose `--show-toplevel` differs.
- **D11. A project is active when `.claude/pd.local.md` has `floor_checks: on`,** written by hand by the owner or the trial's conductor.
  - **The fast path:** a bash fast path exits before starting python only when the line is surely absent from the config of the tree the call acts on.
    - **For Bash and SessionStart,** that tree is cwd's.
    - **Write, Edit and NotebookEdit always start python,** which reads the config of the target file's tree. Reading the target path in bash would need a JSON parser.
  - **Rejected:**
    - **A separate config file:** `pd.local.md` is already the project's config (`pd_common.py:152-158`).
    - **`/pd:init` proposing the key:** YAGNI until the owner decides where to activate.
  - **Principle:** DRY (one project config).
  - **Not activated in this repository by this item** (see Risks).
- **D12. Today's gate is untouched.** Its over-count from repeated usage lines (D9) is backlog item `2026-12-03-pd-stop-gate-sh-s`. Scope Out excludes changing today's checks, and the must-not keeps today's cap running. The 50M cap (decision@2026-12-03 13:01+08:00 in the roadmap) is in the gate's inflated units, so fixing the gate and re-setting the cap are one change.
  - **Rejected:** fixing the gate here (Scope Out).
  - **Principle:** YAGNI (scope).

### Contracts

```text
modules: plugins/pd/floor/record.py
TaskRecord: <artifacts_root>/workitems/<id>/task.md, UTF-8 markdown.
  ---
  status: open | done | reopened
  size: small | medium | large
  ---
  ## Why            free text
  ## DoD            lines "- <input> -> <outcome>", numbered 1.. in order
  ## Stages         lines "- <stage>: <objective> (proved by: <check name>)",
                    stage in design | contracts | plan | implementation | review
  ## Checks         lines "- <name> (<kind>): cases <n>[, <n>...][; command: `<cmd>`]",
                    name [a-z0-9-]+, kind in test | review | qa | security | integration, n a DoD line number
  ## Results        lines "- <check name>: pass | fail[ - <note>]", in writing order
  ## Decision log   lines "- <YYYY-MM-DD HH:MM+HH:MM> <kind>: <text>", the offset sign + or -,
                    kind in decision | split | escalation | combine | assessment;
                    a line indented under an entry continues it
  ## Token use      written only by tokens.write_record
  Other frontmatter keys (phase:, mode:, ...) and other sections are ignored (B7).
  Blank lines are ignored in every ## section; the frontmatter is not one.
  Frontmatter is "key: value" lines between two "---" lines; a line of any other shape makes the file Unreadable.
parse(text) -> Record{status, size, why, dod[str], checks[Check{name, kind, cases[int], command|None}],
                      results[Result{check, verdict, note, line}], log[Entry{time, kind, text, line}],
                      malformed[(section, line)]}
start_problems(record) -> [str]          B1, B2: "why" (absent, empty or whitespace); "DoD" (no line);
                                         "DoD line <n>" (no "->", or only whitespace before or after it)
log_problems(record) -> [str]            B12: "decision log line <n>" for each line under ## Decision log that
                                         is neither an entry nor a continuation: no time, no kind, an unknown kind, no text
check_problems(record) -> [str]          B4: "checks line <n>" for each malformed line under ## Checks
apply_edit(current, tool_name, tool_input) -> str    the file as it would be after a Write (content) or an
                                         Edit (old_string -> new_string, replace_all honored); old_string absent, or found more than once
                                         without replace_all -> Unreadable (Claude Code's Edit fails on both)
set_status(text, status) -> str
Errors: Unreadable (missing, not UTF-8, frontmatter malformed); check callers fail closed. Token readout handles
  record errors under tokens.write_record's RecordUnreadable contract.
Invariants: pure functions; no read of phase, mode or stage (B7); a malformed Results line never counts as a result.
```

```text
modules: plugins/pd/floor/facts.py
active(root) -> Active{on, artifacts_root, base}: <root>/.claude/pd.local.md frontmatter: floor_checks (on | off),
  artifacts_root (default docs/dev_artifacts), base_branch.
  No file, or no floor_checks key -> on = False.
  File present but unreadable, or floor_checks neither on nor off -> Unreadable.
  base = base_branch unless absent or "auto"; else `git symbolic-ref -q refs/remotes/origin/HEAD` minus
  "refs/remotes/origin/"; else "main" (pd_common.py:166-172's rule; probed: no origin/HEAD prints nothing, exit 1).
active_task(dir, artifacts_root) -> TaskRef{id, record_path, root} | None
  root = `git -C <dir> rev-parse --show-toplevel`; branch = `git -C <root> symbolic-ref -q HEAD` minus "refs/heads/".
  id from workitem/<id> or pd/<id>/task-<n>, id matching ^\d{4}-\d{2}-\d{2}-[a-z0-9]+(-[a-z0-9]+)*$; else None.
  Probed (git 2.54.0): a tag named like the branch, and a "/" in the name, still print refs/heads/workitem/<id>;
  a symbolic-ref chain HEAD -> alias2 -> alias -> workitem/<id> prints refs/heads/workitem/<id>;
  a detached HEAD prints nothing, exit 1 -> None.
is_record(path, artifacts_root) -> bool  true only when path equals the record_path of active_task(path's parent,
  artifacts_root); no active task -> false; lookup failure -> Unreadable. All record exemptions use this rule.
is_observed(path, root) -> bool          D5: inside root, outside .git/, `git check-ignore -q` exits 1, not a record
FactsStore: ~/.claude/pd/floor/<repo_key>/facts.jsonl; repo_key = first 16 hex of sha256(the UTF-8 path
  `git rev-parse --path-format=absolute --git-common-dir` prints, its trailing newline dropped), the same from every worktree (D10). locked() holds fcntl.flock on facts.jsonl.lock; read() and append(fact) run inside it.
  Each fact is one JSON object with "ts" (ISO-8601 UTC, stamped by append from the clock) and "kind".
  $TMPDIR, wherever a contract names it, is read from the environment at the call. Kinds:
    installed {tasks: [id]}                                         written first, by the first append to an empty
                                                                    store; tasks = the ids of `git for-each-ref
                                                                    --format=%(refname) refs/heads/workitem refs/heads/pd`
    session   {session, transcript}                                  written at SessionStart
    point     {session, file, from_byte, to_byte, seen: {"<message.id> <requestId>": [input, output, cache_creation, cache_read]},
               tasks: [<task id or "unattributed">],                each task a usage line of this point names, repeats included
               counted: {<task id or "unattributed">: {input, output, cache_creation, cache_read, from, to}}}
                                                                    from, to: the first and last counted line's timestamp
    gap       {session|null, file|null, from_byte|null, task|null, from|"unknown", to|null, reason,
               source: report|discovery|null}                       report = a transcript-byte observation;
                                                                    discovery = failed report enumeration;
                                                                    absent/null = origin not established
    edit      {session, agent|"unattributed", task, path}           path is_observed; never a task record
    write     {session, writer, task, what: result|entry, check|null, verdict|null, entry_kind|null, counts}
    run       {task, check, exit, heads: [HEAD before, HEAD after], wrote: {path: [entry before, entry after]}}
                                                                    heads are full commit object IDs for every
                                                                    command run, including runs with empty wrote;
                                                                    entries are facts.tree_paths entries
    status    {task, to, by}                                         by: "done-check", or the writer
    refusal   {session, agent, task|null, check, part}
    session_task {session, task}                                     the first PreToolUse call of a session in a
                                                                    task's tree (the call's task, D2), refused calls
                                                                    included (D9); the guard skips a pair the store
                                                                    it read holds, so two first calls at once can
                                                                    both append, and a duplicate changes nothing:
                                                                    the Readout reads these facts as a set (review@2026-12-07 07:50+08:00#R7)
  Probed: the for-each-ref prefixes list refs/heads/pd/<id>/task-1 and refs/heads/workitem/<id>, not
  refs/heads/workitemx; with no match it prints nothing, exit 0.
  Snapshots for Bash calls: pending/<tool_use_id>.json and trees/<sha256 of root>.json include
  {head, branch, paths: {path: [mtime_ns, size, status]}, record}. head is a full commit object ID;
  paths is facts.tree_paths(root), including its removal entries. A failed HEAD read is Unreadable.
Errors: Unreadable (store or config can't be read, a line isn't JSON). Writes are append-only; nothing rewrites a fact.
```

```text
modules: plugins/pd/floor/tokens.py
Transcript (read only): Claude Code JSONL. A usage line has message.usage{input_tokens, output_tokens,
  cache_creation_input_tokens, cache_read_input_tokens}, message.id, requestId, timestamp and gitBranch.
  A session's files: its transcript, and each agent-<id>.jsonl at any depth under <transcript without .jsonl>/subagents/.
  Probed against Claude Code 2.1.300 to 2.1.334 (each line's `version`): main and subagent files, worktree
  subagents, and workflow subagents under subagents/workflows/<run>/; no usage line lacked gitBranch (D9).
register(hook_input) at SessionStart: appends session {session, transcript: transcript_path}. Store unreadable or
  unwritable -> a fallback gap {session, transcript, from: now, to: null, reason "store unreadable"} appended to
  $TMPDIR/pd-floor-gaps.jsonl. Every fallback entry names its repository (the store directory's name), and only
  this repository's entries are read back, since repositories share one $TMPDIR (review@2026-12-04 02:30+08:00#R6).
Measurement: catch_up() runs inside one FactsStore.locked(), for every file of every known session (from session
  facts and fallback gaps), so a line is counted once even when two readouts run at once (B10). Per file:
  1. Cursor: from_byte = this file's last point's to_byte, else 0; only complete lines are read; one point appended.
  2. Repeats: one response is one (message.id, requestId) across every known session. A usage line counts only what
     it raises its key's counters by, above the largest values earlier lines carried, in any file of any known
     session (earlier points' seen included), for its own task (step 3); a line raising none is a repeat, skipped, and
     doesn't move from or to, though its task still joins the point's tasks. A point's seen holds each key it raised, at
     its largest values so far.
  3. Attribution: a usage line counts for the task its own gitBranch names (active_task's id rule). A branch naming
     no task -> unattributed, no gap. No gitBranch -> unattributed, plus a gap (reason "no gitBranch").
     gitBranch is the starting checkout's branch, whatever the line's cwd (D9's known limit).
  4. Report reads and discovery failures are different observations. Every gap produced while reading a
     transcript has source report. A report that can't be read -> a gap {session, file, from_byte, source report,
     reason "unreadable"} and no point, so the cursor stays. A complete line that isn't JSON, or a usage line
     missing its timestamp, message.id, requestId or an integer counter -> a gap for that line (reason
     "unparsable line"); the cursor passes it. A last line with no newline stays unread, with a gap at its
     from_byte (reason "unfinished line").
     Failure to inspect or enumerate the subagents root, its parent session directory, or any directory below
     it -> a gap {session, file: the affected discovery path, from_byte: null, task: null, from: "unknown",
     to: null, reason: "unreadable", source: discovery}. Keep reading accessible reports and siblings.
     A directory has no report-byte cursor and produces no point. Repeated failures at the same discovery
     path need not duplicate its still-open gap. An absent subagents directory creates no new gap by itself
     and clears none. All existing facts and counted usage are retained.
  5. Each task in installed.tasks has the gap (task, from "unknown", to installation, reason "before installation").
     Lines timestamped before installation, from any known session (one resumed after installation included),
     count by their gitBranch like any other. The gap's start is recorded nowhere, so no evidence covers the
     whole gap, and it stays open (B10: a later report fills only the portion it establishes).
  6. Store unreadable or unwritable -> StoreUnreadable to the caller; nothing is refused.
  Gap periods:
    - "no gitBranch": from and to the line's timestamp;
    - "unparsable line": from and to the timestamp of the file's last readable line before it, else "unknown";
    - report-source "unreadable" and "unfinished line": from the timestamp of the file's last counted line,
      else "unknown"; a discovery gap starts at "unknown"; an older gap retains its recorded period;
    - a fallback gap: from the failed call's time;
    - an "unreadable", "unfinished line" or fallback gap keeps to null while it is open; the other reasons carry both
      endpoints from the start.
Readout: token_use(task | "unattributed") -> {total, cache_read, from, to, gaps[{from, to, reason}]}: catch_up(), then
  total = sum of input + output + cache_creation over the points' counted[task]; from and to = the earliest and
  latest timestamp of those counted figures, null when there are none; incomplete while any gap is open.
  A gap belongs to its task; a gap with no task belongs to "unattributed", to every task a usage line in its
  session names, a repeat included (its points' tasks), so a session holding only replayed responses still reports
  its gaps to their task. A gap with no task also belongs to every task a session_task fact of its session names
  when its from is "unknown" or no usage line of its session names a task ("unattributed" names none), so a
  transcript unreadable from its start still leaves those tasks incomplete (D9; decision@2026-12-07 02:11+08:00,
  answering qa@2026-12-07 02:08+08:00#Q2). Such gaps include a transcript never read, an unparsable first line,
  and an open discovery gap, which never closes (D9's discovery recovery is left out), so a task its session
  called into stays incomplete for good. A gap with a known from in a session some usage line of which names a
  task keeps to the usage-line rule, and so does a register fallback gap (its from is the failed register's
  time; with its transcript unreadable, the store's "unreadable" gap for that transcript carries the session's
  tasks). The tasks are found at each readout, never stamped on the gap.
  Left out: a session with no session_task fact reports such a gap to "unattributed" only: one that called into
  no task's tree (only Read or Grep, which the guard doesn't see; a registered session whose transcript never
  appears) or whose every call was refused before its task was known (config, repository or facts store
  unreadable). A session started in one task's checkout whose calls all ran in another task's tree files a gap
  from an unknown start under the task its calls ran in, though its usage lines name the starting checkout's,
  and a gap its usage lines place under the starting checkout's task only (D9's known limit;
  `p13/class-probe-proto19.txt`, probe b).
  Closing:
    - a report-source "unreadable" or "unfinished line" gap closes when a later point of its transcript reads
      past its integer from_byte; that point represents report bytes, never a synthetic directory cursor;
    - a discovery gap never closes in this implementation. Gaps whose source is absent or null also remain
      open: their origin was not recorded. Existing synthetic directory points cannot close either class.
      Do not rewrite or delete old facts to obtain a complete mark; recovered reports still add known usage;
    - a register fallback gap closes when a point of its transcript exists;
    - a readout fallback gap closes when the store holds a point whose ts is at or after its from, at whole seconds;
    - the other reasons stay open.
write_record(task_ref) runs token_use, then rewrites only the record's ## Token use section:
  - total: <n> tokens (input + output + cache creation); cache reads: <n>; from <from> to <to>
    (from and to print as none when no usage is counted)
  - complete              or one line per open gap:  - gap: <from> to <to|now>: <reason>
  StoreUnreadable -> the section is "- total: unknown" and "- gap: <now> to now: facts store unreadable", and a
  readout fallback gap {task, from: now, to: null, reason "store unreadable"} is appended to
  $TMPDIR/pd-floor-gaps.jsonl.
  A record that can't be read or written -> catch_up's points stand, and RecordUnreadable carries the computed
  section to the caller. The record failure adds no measurement gap and clears none: the section retains any
  gaps from token_use. pd-floor tokens prints the section under its CommandLine contract.
Invariants: never refuses a tool call; never raises into the hook; counts each usage line at most once.
```

```text
modules: plugins/pd/floor/shell.py
CommandReading:
simple_commands(command) -> [[word]] | None   stdlib shlex (posix, punctuation_chars); splits on ; && || | & and
  newline. A backslash-newline outside single quotes is removed first, as bash joins the lines. None when shlex
  fails, the text holds $( ` <( >( outside single quotes, $' outside quotes (ANSI-C quoting closes differently), or an unquoted redirection operator token holds << (a heredoc or here-string). For `git sw$"itch" x`, simple_commands keeps the dollar and returns git, sw$itch, x;
  it doesn't read bash's locale quoting. D6 applies its literal second judgment separately (its Task-change rule). The script of `bash|sh|zsh -c <script>` and the words
  after `eval` are read as commands too, recursively.
joined(command) -> str                        the text with every backslash-newline removed; the text patterns
  below (and the guard's unreadable-call rule) search it, so a split word still matches.
shows_task_change(text) -> bool, shows_merge(text) -> bool   the text backstops, for text the parser can't read:
  the guard's unreadable call (D6) and merges' unproven text, each given joined(command). Each holds when its
  landed pattern matches (TASK_CHANGE_TEXT; GH_MERGE_TEXT, GIT_MERGE_TEXT or GH_API_MERGE_TEXT, as merges reads
  them below, GH_API_MERGE_TEXT also over the text as the fail-closed rule reads it) or when the fail-closed rule does, so it refuses all the landed patterns refuse, and more (qa@2026-12-06 19:23+08:00#Q1,
  #Q2; decision@2026-12-06 20:06+08:00; note@2026-12-06 20:28+08:00). The fail-closed rule reads the text with
  quotes (a $ just before one included: $'…', $"…"), backslashes and backslash-newlines dropped: a git followed
  anywhere by switch, checkout or symbolic-ref, or by branch and later a rename option (-m or -M alone or in a
  cluster, or a prefix of --move from --mo), shows a task change; a git followed anywhere by merge(?![\w-]), or a
  gh followed anywhere by pr and later merge, shows a merge. A git or gh, in any case (`GIT`, `Gh`; see the
  program-name paragraph below), counts only as a whole word: not after a letter, digit, _, . or -, and not before a letter, digit or one of
  _ . , / : = @ % + ~ # - (x.git, my-git and code's "git", are other words to this rule; the landed patterns
  still match `x.git switch` and `my-git switch`). An occurrence clears only when the
  words after that git or gh, read as written, are plain words that reach, under _git's or _gh_pr_args' option
  rules, a subcommand outside the set (switch, checkout, symbolic-ref, or a branch rename read whole to the
  command's end; merge; pr merge), or that reach the command's end first. A plain word is letters, digits and
  _ . / : = @ % + , ~ -, ending at a space, a tab, ; & | ) or a newline. The command ends at ; | ) a newline,
  the text's end, or an & that isn't &> or &>>. A subcommand word whose plain start goes on (a quote, a $, a
  backtick, a glob) is known by that start, and clears only when no subcommand in the set begins with it:
  `run("git status")` clears; `git sw"itch"` and `gh pr me"rge"` don't. A start followed by < or > is a
  redirection (`2>/dev/null`, `0<x`), not a word, so it leaves the occurrence unread. Anything else between the
  program and its subcommand (a redirection, a quoted or substituted value, a comment, a continuation) leaves the
  occurrence unread, and an unread occurrence counts. Corpus cost against the 731798c1-era code (the fixed corpus;
  agent_sandbox/2026-12-06/2026-12-03-floor-checks-and-bounds-on-every-task/p12/corpus-proto8.txt, before the
  program-name reading): mixes refused 1,305 -> 1,429 and merges refused 390 -> 428 of 15,092, none released.
plain_exemption_text(command) -> bool         True exactly when the entire original string consists only of
  ASCII letters A-Z and a-z, ASCII digits 0-9, space U+0020, and these literal characters: _ . / : = @ % + , - | ; & < >.
  Use a full-string match. Do not strip, join, decode, remove comments or otherwise preprocess before this test.
  Quotes, $, #, backslash, backtick, brackets, braces, parentheses, tabs, newlines and non-ASCII characters fail it,
  including when they occur in text that the existing reader would discard or regard as quoted data.
  The empty string passes it. This is a necessary condition for an exemption, never sufficient authorization
  to run a command.
read_only(command) -> bool                    D6, B3: plain_exemption_text(command) must hold before parsing;
  then every simple command's first word must be in READ_ONLY and pass its argument rule, and every
  redirection must be harmless (the Redirection boundary: /dev/null, or a descriptor duplication or close).
  None -> False.
  READ_ONLY, with the options that write a file or run a command excluded:
    : cd pushd popd ls cat head tail wc grep diff cut tr pwd echo printf test [ true false which stat jq
    pd-floor (matched by basename, at any path)
    rg (no --pre)   find (no -delete -exec -execdir -ok -okdir -fprint -fprint0 -fprintf -fls)
    git status | rev-parse | ls-files | merge-base | remote | fetch | worktree list | worktree add | config --get | config --list
        | log, diff, show (no --output) | symbolic-ref (the reading form: one word without a dash, and every option
          one of -q --quiet --short --recurse --no-recurse; -d, -m and any other spelling make it a writer)
        | switch | checkout -b | checkout -B | branch (without -d -D -m -M -c -C --delete --move --copy)
        | branch -m or -M with one argument (renames the tree's own branch, as implement-tasks.js:49 does)
  (git switch, checkout -b and worktree add write committed content, which isn't an observed edit's change.)
  Program names (decision@2026-12-06 20:23+08:00): a command's first word names its program by its basename in
  lower case, so `/usr/bin/git`, `GIT` and `Git` are git. macOS's default APFS volume ignores case: probed
  2026-12-06, `GIT --version` and `Git --version` print `git version 2.54.0 (Apple Git-157)` and `GH --version`
  prints gh 2.106.0. changes_task and merges take such a name as git or gh. Shell -c recursion keeps 731798c1's
  case-sensitive basename rule: a path ending in bash, sh or zsh is read, while BASH, SH, ZSH and other cases stay
  outside recursive reading, because recognising them let an unreadable script hide a preceding cd or popd
  (`cd -; BASH -c 'echo $(true) > f.txt'`, refused at 731798c1; the independent assessor at capped@2026-12-06 23:54+08:00). The landed
  patterns (TASK_CHANGE_TEXT, GIT_MERGE_TEXT, GH_MERGE_TEXT, GH_API_MERGE_TEXT) read their git or gh word in any case, so merges'
  own-words count refuses `env GIT -C <main> merge <alpha>` as it refuses `env git …`. Subcommands keep their case:
  git and gh refuse other-case ones (probed 2026-12-06: `git Switch other` prints `fatal: cannot handle Switch as a
  builtin`, `gh PR --help` prints `unknown command "PR" for "gh"`). A task change so named stays one of D6's
  companions (D6's Task-change rule), so `GIT switch -q <gamma>` alone is refused `one task per call`. An exemption
  takes the word as written: read_only's git lines and merges_only admit only `git` and `gh`, so `/usr/bin/git
  status` gets no exemption. The guard's wrapper test also keeps its case-sensitive basename matching. eval, cd, pushd and popd are builtins, read as written:
  bash matches builtins by case, so `CD` runs /usr/bin/cd in its own process and `EVAL` finds no program (probed
  2026-12-06: /usr/bin/cd exists, /usr/bin/eval doesn't).
  Git's global options, for every git reading here (read_only, changes_task, merges, merges_only and the two text
  backstops): the subcommand
  is the first word after them, and -C, -c, --config-env, --git-dir, --work-tree, --namespace, --attr-source and
  --shallow-file each take the next word as their value; a word taken as a value is never itself an option. A
  git merge's directory is cwd joined in turn with each -C value this walk reads (git applies them in order), so
  `git --namespace -C -C <dir> merge` reads <dir> and `git -C <a> -C <b>` reads <a>/<b>. A git line in READ_ONLY, and a git merge merges_only admits, allows only -C
  and --no-pager, -P, --no-optional-locks, --no-replace-objects, --literal-pathspecs before its subcommand: any
  other global makes the command a writer, and a merge behind one runs only with a valid task, since
  `git -c core.hooksPath=<dir> merge <done head>` would run that directory's hooks (qa@2026-12-06 16:02+08:00#Q3); a hook already
  installed in the repository, or set by its persistent configuration, still runs on an approved merge (review@2026-12-06 16:25+08:00#R3,
  a stated limit). changes_task and
  merges read the subcommand behind any global, so `git -c a=b switch <b>` is a task change and `git -c a=b merge
  <head>` on base is a merge checks.merge judges. The text backstops read the same globals: the landed GIT_GLOBALS_TEXT is
  `git`, then any run of a value global followed by its value word or of another dash word, matched lazily, and
  the fail-closed rule reads plain words with _git, so an unreadable call holding `git -c a=b switch` and a nested
  `git -c a=b -C <dir> merge` are refused, and a value word read is never the subcommand (`git -c merge.ff=false
  status # x` shows no merge; qa@2026-12-06 16:02+08:00#Q1, #Q2); a quoted value isn't read, so `git -c
  'merge.ff=false' status # x` shows merge text. Probed on git 2.54.0
  (qa@2026-12-06 13:18+08:00#Q1; agent_sandbox/2026-12-06/2026-12-03-floor-checks-and-bounds-on-every-task/p10/
  probes.txt): each of the seven before --shallow-file, with its value as a separate word, still runs `switch
  other`; git takes no prefix of them (--git-d, --work-t: unknown option), and --exec-path takes a value only after
  =. --shallow-file, `git --namespace -C -C <dir>` and chained -C were probed for review@2026-12-06 14:21+08:00#R1 and #R2.
changes_task(command) -> bool                 D6: some simple command, at any depth simple_commands reads, is cd,
  pushd, popd, git switch, git checkout (not `git checkout [<tree-ish>] -- <path>...`, which restores files),
  git symbolic-ref with two or more words without a dash, or git branch with one or more words without a dash and a
  rename option: -m or -M, alone or in a short-option cluster (-mf, -fm, -qm), or a prefix of --move from --mo.
  Probed on git 2.54.0 (review@2026-12-06 00:20+08:00#R2): each renames the checked-out branch with one argument,
  and with two when the first names it (context-free, so every rename counts); --m is ambiguous to git and renames
  nothing; -c, -C and --copy leave HEAD. Words are counted, not parsed: an option's value (symbolic-ref's
  -m <reason>, branch's --sort <key> or --format <f>) counts as a word, so a misread lands on a task change or a
  writer, never on a read. Probed on git 2.54.0 (review@2026-12-06 09:27+08:00#W1 and #N1): symbolic-ref's `-m why HEAD <ref>`,
  `-qm why`, `-mwhy`, `-qmwhy`, `-mq` (reason q), `-m -x` and a trailing `-m why` each move HEAD, `-m why HEAD` and
  `-md HEAD` read, and -d, --delete, --de, --d, -qd and -dq delete any symbolic ref but HEAD (git refuses HEAD);
  `git branch --sort refname -m main <new>` renames the checked-out branch (agent_sandbox/2026-12-06/
  2026-12-03-floor-checks-and-bounds-on-every-task/p9/probes.txt). read_only's branch lines above are unchanged: there a one-argument cluster of only m
  and M (-mM) reads as -m, as before, while a cluster with another letter and every long form stay writers.
  Context-free: the guard qualifies cd and pushd using D6's static physical walk, subject to Limits.
merges(command, cwd, base) -> [head branch] | Refused(part)   D7, B6:
  gh pr merge [<branch>] [flags], `pr merge` being gh's first two words once -R or --repo and its value are set
    aside (`gh pr comment 5 --body pr merge` is no merge form): the head is <branch>, or with none the branch
    checked out in cwd.
    A number or URL -> Refused("merge: name the branch: gh pr merge <branch>"); -R or --repo -> Refused("merge:
    another repository").
  git [-C dir] merge [opts] <ref>...: only when the branch checked out in that directory is base; each ref other
    than base and <remote>/<base> is a head.
  Merge-looking text: GH_MERGE_TEXT \b(?i:gh)\s+(?:(?!\b(?i:gh)\s).)*?\bpr\s+(?:-\S*\s+(?:[^-\s]\S*\s+)?)*merge\b
    (one match per gh that starts one: the scan stops only at a gh word followed by a space or tab, so `--repo gh/r`
    or `--repo GH/r` doesn't end it, review R1 of the design+plan review after 8840784e; option words, each with at
    most one value, may stand between pr and merge, D7) and
    GIT_MERGE_TEXT, GIT_GLOBALS_TEXT then merge(?![\w-]); and GH_API_MERGE_TEXT, compiled with re.S, so it reads
    across lines and past any other gh word:
      \b(?i:gh)\s(?=.*?(?<![\w./-])api(?![\w./-]))(?:(?=.*?(?:/(?i:merge(?:s|-upstream)?)(?![\w-])
      |(?<![\w-])(?i:merge_method)(?![\w-])))|(?=.*?(?<![\w-])(?i:mutation)(?![\w-]))(?=.*?(?i:merge|enqueue)))
    (one pattern; the line break is layout): after a gh word in any case, the word api as written (gh's subcommand
    words are lower case only), and anywhere after gh, in any case, a REST merge path (/merge, /merges or
    /merge-upstream, not followed by a word character or -) or the word merge_method, or the word mutation and,
    anywhere, merge or enqueue as part of a word (mergePullRequest) (D7). It counts nothing: any match in a
    command's own words refuses, and shows_merge includes it. When plain_exemption_text fails on the original
    command, before any parsing, shows_merge(joined(command)) -> Refused("merge: unreadable form"), and
    no read form offsets it: outside plain text the parser can drop or move text (a comment, quotes, a
    continuation), so it proves nothing (note@2026-12-06 16:54+08:00, answering capped@2026-12-06 16:41+08:00). In a plain
    command that doesn't parse, shows_merge refuses. Otherwise each top-level simple command's own words (joined by
    spaces, its redirections set aside) are counted on their own: a read git merge accounts for at most one
    GIT_MERGE_TEXT occurrence there (also when _git_merge returns []), a read gh merge for at most one GH_MERGE_TEXT
    occurrence, and any other occurrence refuses; credits never cross commands or patterns, so a nested merge
    (bash -c, eval, xargs) can't hide beside a read one (review@2026-12-04 02:30+08:00#R3; review@2026-12-06
    16:25+08:00#R1: `git > /dev/null merge HEAD; bash -c "git -C <dir> merge <head>"` hid its nested merge at
    4eb4c828). The one relaxation against 4eb4c828: in an entirely plain command, merge-looking text that is no
    command-word occurrence, spanning two simple commands or with redirection syntax as a word (`echo gh x; echo
    pr merge y`, `git -C repo; merge y`, `gh >pr merge y`), reads no merge. git merge-base, merge-tree, merge-file and merge-index are other
    subcommands, not merges (qa@2026-12-03 23:56+08:00#Q2).
    xargs completes the command after it from data (D7; Task 25, the owner's ruling at decision@2026-12-08 09:34+08:00).
    In merges, after both shows_merge refusals (plain_exemption_text failing, and a plain command that doesn't parse) and before the per-command count, for every call whether or not it parses,
    the call's text with continuations removed (shell.py's joined) is read with quotes, backslashes and continuations
    dropped (shell.py's _unquoted, unchanged), except that every occurrence of the two characters $' in that text,
    wherever it stands (inside single or double quotes, backslashed, or closing a quoted word: `\$'x'`, `'x$'`), is
    swapped for a mark (a NUL character with a space on each side) before _unquoted reads it, and read back as $' where it
    stood, its spaces kept; a NUL already in the text reads back as a $' mark too. _unquoted drops every ', " and \, so the
    reading holds the two characters $' only where a mark stands (`$\'` and `"$"'x'` hold none). All the text after the first xargs the text shows by name
    (its five letters together in the reading, so a $' quote inside them parts them, `xa$'r'gs` being an xargs only decoding
    shows, and one just before them doesn't, `$'x'args` counting, while dropped quotes and backslashes part nothing, `x''args` and `'xargs'`; in any case as Python's re.IGNORECASE matches them, so `XARGS` and `xargſ` count;
    matched on the reading itself, since a lowercased copy can change length: `İ`, review@2026-12-08 11:14+08:00#R1) is
    searched as one string, later commands and any
    later xargs included (_xargs_merges): xargs at any position, another program's argument too, so
    `echo xargs gh` counts, and the rest of xargs's own word counts, so no character glued to the name parts it from what
    follows (zsh's `{xargs gh; }` and `=xargs gh`, bash's `{xargs,gh}`; review@2026-12-08 10:38+08:00#R1); the text is never split into words or commands, so no separator,
    redirection or substitution parts xargs from what follows (below, a letter or digit is re's \w, Unicode included, and
    "in any case" is re.IGNORECASE, as for xargs); the call -> Refused("merge: unreadable form") when that text holds
    git, gh or the name of a shell in macOS's /bin (bash, csh, dash, ksh, sh, tcsh or zsh; _NAME_AFTER_XARGS: the name
    in any case, with no letter, digit, _ or . just before it and no letter, digit or _ just after it, since a shell may
    drop any other glued character: brace expansion runs `{gh,}` as gh, zsh's EXTENDED_GLOB `gh#`, `gh-#`, `gh.#` and
    `git#` and bash's extglob `gh@()` and `gh+()` select a file named gh or git, and every shell expands `${p:-gh}` to gh;
    so `{xargs,gh}`'s gh, `xargs GH`, `/usr/local/bin/ZSH`, `my-git` and `zsh-5.9` hold it and `x.git`, `ghx` and `zshrc`
    don't; a conservative signature, not a claim that a spelling it misses can't run; calvin's Task 25 cycle 2, row 28,
    and the independent assessor at capped@2026-12-08 12:45+08:00; shell.py's _PROGRAM, which its other text check reads, is unchanged), or a $' mark
    (any occurrence, as above: ANSI-C quoting and its false matches), or when it holds a replace option (_REPLACE: a dash, then any number of xargs's flag letters 0, o, p,
    r, t and x in any order, repeats included (none in `-I`; `-tI`, `-0ttI`), then I, i or J; or --replace; each matched
    in the case written here, with nothing after it judged (`-I{}`, `-iX`, `--replace=X`) and no letter, digit, _, . or -
    just before the dash) and the word merge, before or after the option
    (_MERGE_WORD: merge in lowercase, as git and gh read their subcommands, with no letter, digit or _ just before it and
    no letter, digit, _ or - just after it). No
    subcommand is read: a textual signature, not a proof of what xargs runs, so a false match refuses (`xargs git add`,
    `xargs gh pr view`, `xargs grep -l gh pattern`, a git or gh in a later command: `echo x | xargs echo; gh pr list`,
    a shell's name as another program's argument, `xargs sh -c 'echo x'`, and an xargs form quoted as another
    command's data: `git commit -m 'use xargs git add'`, `printf '%s\n' 'xargs -J % git commit'`, and a longer word holding xargs, such as a file name, before a git, gh or
    shell word, and a name with - or punctuation glued to it: `xargs git-lfs`, `zsh-5.9`), 115 of the 15,092 corpus commands (101 at the ruling, 12 more once the rest of xargs's own word
    counts, review@2026-12-08 10:38+08:00#R1, 2 more once the adopted name boundary applies, the independent assessor at capped@2026-12-08 12:45+08:00); `xargs wc -l`, `xargs grep -l merge`, `xargs printf -c` and `xargs ssh -c aes128-ctr host true`
    run. It refuses the spellings that reading xargs's command in parts left (review@2026-12-08 01:33+08:00#R1 and the
    assessor's probes: an & inside a redirection, a spaced or clobber redirection, backticks, process substitution, a
    later `| cat`). Merge text given to xargs as data is refused by the per-command count, as any command's words
    showing one are (`echo gh pr merge b | xargs -I X sh -c X`). parallel and find's -exec family get no new refusal:
    `parallel git ::: merge b` and `find merge -exec git {} +` run as at d087d058, whose per-command count and text
    backstops still apply to them.
    Left out, as a word an expansion produces is: data the call's text doesn't show whole (a file, another command's
    transformed output: `tr -d @ < f | xargs env`); a word xargs assembles from its replace string inside a written
    word, when nothing after the first xargs refuses (no git, gh or shell name, $' mark, or replace option with the word
    merge) (`echo g | xargs -I X Xh pr merXe b`, review@2026-12-07 18:08+08:00#R6),
    as `X=g; ${X}h pr mer${X}e b` gives [] at d087d058; an xargs or a shell that only decoding, expansion or replacement
    shows (`echo pr merge b | $'\x78args' gh` runs, as at d087d058); interpreters other than those seven shells
    (`python3 -c`, `perl -e`), a shell under another name (a link, a copy), and script files. These readings are not shell execution.
merges_only(command) -> bool                  B6: plain_exemption_text(command) must hold before parsing;
  then every simple command must be, by its words alone, a merge form merges reads with only -C and the
  read-safe globals before its subcommand (as READ_ONLY's git lines), or read-only, and every
  redirection must be harmless (the Redirection boundary). Only then may a merge whose heads all passed checks.merge run without a valid task.
  Left out: git push <remote> <x>:<base> (pd merges through PRs); merges inside a script the command runs;
    GitHub web merges (the owner's own action, no hook runs); git pull (merges the branch's own upstream); a gh api
    merge whose text doesn't show it (an endpoint or query from a file, `-F query=@f` or --input, or from a
    variable or other expansion, or a percent-encoded path such as `/pulls/5/%6Derge`), a gh alias, another
    client (curl); a gh api write to git/refs (a base move, as
    git push).
  Left out of every reading: commands that an interpreter or script runs (python3 x.py), other than the -c
  scripts above; a Bash call's writes outside cwd's tree reach the facts as that tree's drift.
Limits (decision@2026-12-04 09:06+08:00; narrowed at capped@2026-12-04 17:32+08:00 and at
  the owner's ruling at decision@2026-12-05 10:45+08:00, answering capped@2026-12-05 06:55+08:00). These limits qualify task and merge recognition. Read describes parsing
  coverage; it does not promise an exemption. Exemptions additionally require plain_exemption_text on the
  entire original command: no Read label grants an exemption to text that fails it.
  Violating read_only, merges_only or D6's task-change rule blocks Verify. Their definitions govern;
  the Read, Refused and Left-out descriptions do not create additional exemptions. Retained task and merge
  recognition promises remain required within their stated limits. A refusal because text fails plain_exemption_text is deliberate, even
  for a previously readable quoted command. Requests to widen plain_exemption_text (backlog 2026-12-05-floor-richer-bash-exemptions) and execution
  semantics already Left out belong in the backlog; they do not extend this item's supported syntax during Verify.
  Read: unprefixed top-level simple commands and the scripts of bash|sh|zsh with a separate -c argument and
    eval, as posix shlex splits them after joined(). Directory classification is exactly D6's static physical
    walk. Ordinary successful cd chains whose physical and shell landings agree remain covered, including
    three or more cds joined by &&. Whole quoted punctuation arguments must not crash the guard.
  Redirection boundary (capped@2026-12-05 03:07+08:00, applied at decision@2026-12-05 03:19+08:00): after the
    original command passes plain_exemption_text, the /dev/null exemption uses this bounded lexical reading.
    Unquoted operator-only tokens from shlex are split left to right, longest operator first, using this vocabulary:
      separators: ; && || | & ;; |&
      redirections: < > >> >| &> &>> >>| &>| >&| >& <& <>
      other operators: ( ) << <<< <<-
    A token containing < or > is eligible for the harmless-target exemption only when its split consists
    of zero or more listed separators followed by exactly one listed redirection. This includes ;> and |>.
    The redirection consumes its following target word. A digit word just before the redirection is read two
    ways. d087d058's reading sets aside every all-digit word there. The shells' reading sets aside only one ASCII
    digit outside quotes that begins its word (at its simple command's start, or after an unescaped blank or any token of the three lists above) and touches the redirection (`2>f`); a
    redirection's target is never one (in `2>&1>f` and `2>& 1>f` the 1 is the duplication's, review@2026-12-07 16:26+08:00#R4,
    review@2026-12-07 18:08+08:00#R8); any other word stays a word: spaced,
    quoted or escaped (`a\ 2>f` passes `a 2`, review@2026-12-07 16:26+08:00#R3), longer (`12>f`), or before &> (`1&>f`). Probed
    2026-12-07 with a function printing its arguments: bash 3.2.57 and zsh 5.9 pass the digit of `f a 12 >x`,
    `f a "2">x` and `f a \2>x` and set aside the one of `f a 2>x`; bash sets aside the 12 of `f a 12>x` and zsh
    passes it; bash passes the 1 of `f a 1&>x` and zsh sets it aside. Where the two readings differ, _parse returns
    every simple command of d087d058's reading, then every one of the shells' (a command both read alike appears in each),
    then, for each of those that runs a parsed -c script or eval, in that order, its script's commands read the same way
    (review@2026-12-08 00:27+08:00#R4), so every refusal either reading makes stands and an exemption
    needs both: `gh pr merge 12 >/dev/null` reads PR 12 and is refused by number (review@2026-12-07 13:03+08:00#S10),
    and `git branch -m 1 >/dev/null` and `cd 2 >/dev/null; echo x > f.txt` stay refused as at d087d058
    (review@2026-12-07 16:26+08:00#R2). Replacing d087d058's reading with the shells' released both (prototype 3: agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p14/probe_r1_r5.py).
    A reader that carries a directory from command to command (D6's walk) reads each reading on its own, as
    `_parse(command, reading=False)` and `reading=True`, either one's task change refusing: joined, an eval's cd applies
    twice, so `eval 'cd ..; echo 2 >/dev/null'; cd n; echo x > f.txt` lands in-tree and runs; the shells' reading alone
    is needed too, as zsh reads `cd sub 2 >/dev/null` as cd's two-argument form, a landing the walk can't tell ($ zsh -c
    'cd sub 2 >/dev/null' → zsh:cd:1: string not in pwd: sub, zsh 5.9; bash 3.2.57 lands in sub) (review@2026-12-07 18:08+08:00#R7; prototype 4 released 27 such walk forms,
    prototype 5 none: agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/p14/differential14-proto4.txt, differential14-proto5.txt).
    A literal /dev/null is harmless; descriptor-duplication
    or close forms, >& and <& followed by ASCII digits 0-9 or -, also count as harmless.
    Every other operator-only token containing < or > is potentially writing: a following /dev/null does
    not make read_only or merges_only true. This includes >>&, >>&| and &>>|. Their actual shell targets
    need not be reconstructed. An unquoted redirection operator token holding << (a heredoc or here-string, <<- and <<< included) makes the call unreadable, as a parse
    failure does: it gets no exemption, and with a valid task it runs unless the guard's unreadable-call rule
    refuses it. Parentheses fail plain_exemption_text, so the ( ) entries matter only for task and merge reading.
    The existing parser continues treating quoted punctuation as argument data for task and merge reading;
    quoted text does not qualify for either exemption. Potentially writing is a classification, not an
    unconditional refusal: the start check, merge check and D6 rule still decide whether the call may run.
    A parsed task change cannot discard its own or a wrapper's redirections.
    Both plain_exemption_text and this operator vocabulary are closed for this item. A conservative
    refusal outside either is not a missing Read case. Record requests for more exemptions in backlog
    2026-12-05-floor-richer-bash-exemptions. An exemption granted to text failing plain_exemption_text, or a violation of the retained command,
    argument or redirection rules inside it, blocks Verify regardless of corpus frequency. General execution
    semantics and task/merge recognition retain the separately stated Limits.
  Refused (fail closed): merge text no read form accounts for, an argument's or a heredoc's included (backlog
    2026-12-04-floor-merges-merge-text-inside); an unreadable call whose joined text
    shows_task_change (the guard); a merge by number, URL or another repository; a call refused by D6's task-change rule. The existing
    start and merge checks still apply independently.
  Left out (not judged): Bash execution semantics beyond that walk, including a skipped or failed command,
    pipeline or background execution, logical resolution through symlinks, PWD and directory-mode changes,
    CDPATH from any source, and filesystem changes during the call. This includes their effects on later cds
    and on nested scripts. These can cause missed task changes or conservative refusals; neither outcome is
    promised. The reader does not detect these conditions to refuse every such call.
    Also left out: command prefixes, assignments, wrappers and shell keywords; combined shell flags such as
    -lc and -ec; git aliases (`git -c alias.s=switch s`) and other git global-option forms beyond the documented
    readings; a program or subcommand word that an expansion produces (a variable, a glob, brace expansion, a
    substitution's output: `$g switch`, `git sw*`, `git me{r,}ge`), which neither the parser nor the text
    backstops see; bash's locale quoting beyond D6's literal $" replacement, including a message catalog's
    translation (TEXTDOMAIN, TEXTDOMAINDIR) and a $ separated from its quote by a backslash-newline (which already
    escapes the task-change check at 731798c1; this narrowing releases no refusal 731798c1 makes); a shell named in
    another case (`BASH -c 'git switch G'`), whose script isn't read, as at 731798c1;
    a merge into base through --git-dir or --work-tree from another checkout (checks.merge reads the directory from
    cwd and -C only); a call whose text isn't plain (quotes, a comment, a continuation, a tab or newline) and
    whose joined text shows_merge is refused whole, even when that text is a real merge (`git merge
    -m "x" <b>`; use `-m x-y` or --no-edit) or a merge word beside a git whose words the fail-closed rule can't
    read (`git -C "$d" log | grep merge`); one showing none is read as a plain one is (review@2026-12-06 17:05+08:00#R1);
    richer forms stay in backlog 2026-12-05-floor-richer-bash-exemptions; base moved without a
    merge (git branch -f, git fetch . x:base, git update-ref, git push); a cd inside an unreadable call; what an
    interpreter runs; writes outside cwd's tree (drift). Counterexamples stay in backlog
    2026-12-04-floor-command-reader-left-out and 2026-12-04-floor-verify-pass-3-left.
```

```text
modules: plugins/pd/floor/checks.py
Judgement. Derived from facts; fixtures supply the facts directly, naming their agents. "Latest" and "after"
  follow the store's writing order (FactsStore.read()), not ts:
  executors(task)  = the agents of edit facts for the task, "unattributed" excluded
  last_edit(task)  = the latest edit fact for the task, "unattributed" included
  last_reopen(task) = the latest status fact for the task whose `to` isn't done, after a done one
  is_done(task)    = the record says done and the latest status fact is {to: done, by: done-check}
  independent(writer, task) = writer is "owner", or an agent seen in the facts that isn't in executors(task)
  rounds(task, check) = its run facts, or for a check without a command its counting result write facts, in order,
                     counted from the latest counting, independent assessment entry's write fact (B11)
  capped(task, check) = its last three rounds all failed
start(task_ref | None) -> Verdict      B3: None -> "no task"; record Unreadable -> refused; start_problems -> refused
done(task_ref) -> Verdict              B4, B5, B11, B12, in this order:
  1. start(task_ref) fails -> refused with its problems; the record has no status line -> refused, "status: the
     record has no status line" (step 5 can only replace one: review@2026-12-04 02:30+08:00#R9)
  2. log_problems -> refused, naming the line; check_problems -> refused, naming the line
  3. no listed check -> refused, "checks: none listed"
  4. each listed check in order:
     capped -> refused, "<check>: cap: three failed rounds, no independent assessment since"
     with a command: capture HEAD and facts.tree_paths immediately before and after `bash -c <command>` in
       the task's root. Append FactsStore's run fact on both success and failure; wrote includes each path whose
       entry changed, and heads is recorded even when wrote is empty. An unsuccessful HEAD read is Unreadable,
       not an empty HEAD or a missing field treated as equality. Exit != 0 -> refused, "<check>: exit <n>".
     without: the latest counting result for it written after max(last_edit, last_reopen):
       none -> "<check>: no result since the last edit"; fail -> "<check>: fail"; not independent -> "<check>: independence"
  5. all pass -> record status set to done, a status fact {to: done, by: done-check}, tokens.write_record
merge(head branch) -> Verdict          B6: the branch's task (none -> refused, "no task"); its record is the copy in
  the tree holding the branch, else the branch's committed copy, `git show refs/heads/<branch>:<artifacts_root>/
  workitems/<id>/task.md` (refs/heads/ because a same-named tag wins the short form: probed on git 2.54.0, exit 128
  for a missing path or branch); none -> refused, "unreadable: record: <branch> has no task.md"; not is_done -> "done";
  an edit fact after the done status fact -> "edit since done"; each of review, qa, security not listed -> named
record_write(task_ref, before, after, writer) -> Verdict    a Write or Edit of a task record (PreToolUse), and the
  owner's pd-floor result and log: log_problems(after) -> refused (B12); status set to done -> refused, "status:
  only <pd-floor's absolute path> done sets done" (D4); a new result line for a capped check -> refused, the cap (B11)
Verdict{ok, task, check, part}; a refusal's message is "floor: <task id | no task>: <check>: <part>".
Invariants: the done check never takes an executor's result for a check with a command; it runs it (B4).
```

```text
modules: plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py
Registration: SessionStart, matcher startup|resume|clear|compact; PreToolUse, PostToolUse and PostToolUseFailure,
  matcher Write|Edit|NotebookEdit|Bash. The PreToolUse hook carries "onFailure": "block", so a hook that times out
  or can't start refuses the call (shape.md, "Fail closed"). Probed on Claude Code 2.1.335 (qa@2026-12-04
  02:39+08:00): a hook past its timeout, and a missing executable, let the call run without the field and refuse it
  with it; `echo one > a.txt; false` fires PostToolUseFailure and no PostToolUse.
  pd: plugins/pd/hooks/hooks.json runs ${CLAUDE_PLUGIN_ROOT}/hooks/floor-guard.sh for each, a wrapper whose one
  command is exec "$(dirname "$0")/../floor/floor-guard.sh"; README_FOR_DEV.md's hooks table lists it (D1).
  Standalone: the same four events, matchers and onFailure in the project's .claude/settings.json, running
  <floor dir>/floor-guard.sh, from `pd-floor settings`.
  Known limit: a call that ends with no Post event at all (interrupted) leaves its pending snapshot; its edits
  reach the facts as unattributed drift at the tree's next snapshot (backlog 2026-12-04-floor-interrupted-call-edits-bash).
HookInput (read): hook_event_name, session_id, transcript_path, cwd, agent_id (subagents only), tool_name,
  tool_input, tool_use_id.
floor-guard.sh: set -uo pipefail; trap '' PIPE. For Write, Edit and NotebookEdit it always runs guard.py (D11).
  For the other events it exits 0 without starting python only when <toplevel of cwd>/.claude/pd.local.md
  doesn't exist, or `grep -q '^floor_checks:'` reads it and exits 1; grep's exit 2 (an unreadable file) runs
  guard.py, which fails closed. Probed: no match -> 1; unreadable -> 2. A guard.py exit other than 0 or 2 is
  non-blocking in Claude Code, so before a call (PreToolUse) it becomes exit 2, "floor: no task: guard failed
  (exit <n>)"; at any other event, exit 0.
GuardDecision: PreToolUse exit 0 allows; exit 2 with the Verdict message on stderr refuses, and appends a refusal
  fact. PostToolUse exits 2 to report a malformed decision-log line a Bash call wrote, or a guard failure naming
  what went unrecorded (the call has run).
  PostToolUseFailure: for Bash it is PostToolUse (the command ran, so its edits are recorded the same way); for
  Write, Edit and NotebookEdit it records nothing, since their failures come before the write (Codex JR3). A
  partial write a failure leaves reaches the facts as drift at the tree's next snapshot, a stated limit.
  SessionStart always exits 0.
guard.py, per event; each step in its own try. A failing check step refuses (fail closed); a failing register
  step never refuses (B10):
  facts.active, for the target file's tree (Write, Edit, NotebookEdit) or cwd's: a target outside any git repository, or inactive -> exit 0;
    Unreadable -> SessionStart still registers the session, and every PreToolUse call is refused
    a failed git lookup (git can't read the repository under a .git, or a git dir's work tree can't be found): the nearest
    directory at or above the target's holding .git decides, as floor-guard.sh finds it; facts.active there on -> refused
    as repository unreadable; Unreadable -> refused as config unreadable; off, absent, or no such directory -> exit 0
    (review@2026-12-06 00:20+08:00#R1: an empty .git, a broken .git file, a corrupt HEAD, a dubious-ownership checkout)
  store unreadable or unwritable -> refuse every PreToolUse call: the checks can't read or record facts
  writer = agent_id, else "main:<session_id>"
  SessionStart: tokens.register.
  PreToolUse:
    every tool the matcher names: after the store check, the call's task (cwd's for Bash, the target's for
          Write, Edit and NotebookEdit; D2), when there is one, gets a session_task fact unless the store the
          guard read holds one for that session and task (two calls at once may both append; the kinds above);
          a failed append refuses as the store unwritable; then
    Bash: shell.merges -> checks.merge for each head, or the Refused part;
          checks.start fails for cwd's task, not shell.read_only, and not an approved merge (merges found heads,
          checks.merge passed each, and shell.merges_only) -> refused with start's part;
          D6's task-change rule refuses the call -> refused, "one task per call";
          an unreadable command whose joined text shell.shows_task_change holds (D6) ->
          refused, "one task per call";
          these steps run in this order, so a call that fails the start check without an exemption gets the
          start check's part even when it also changes task;
          snapshot the tree to pending/<tool_use_id>
    Write | Edit | NotebookEdit: the target's task (D2); a task record -> checks.record_write(before,
          record.apply_edit(...)); any other path -> checks.start must pass
  PostToolUse:
    Write | Edit | NotebookEdit: a task record -> counting write facts for new result lines and log entries,
          a status fact when status leaves done, or to open when ## Checks changes while done; an observed
          path -> an edit fact
    Bash: compute D5's candidate paths; first test its whole-call revision boundary using every done-command
          run, then apply its stamp and partial-commit rules only if that boundary holds -> remaining paths are edit facts
          (writer); differences between the tree's previous snapshot and pending/<tool_use_id> -> "unattributed"
          edit facts (none at a tree's first snapshot); each task record among the changed paths or the drift -> new result lines and entries as
          non-counting write facts, a status fact as for Write and Edit, and log_problems reported (exit 2); then
          the after-state becomes trees/<sha256 of root>.json
```

```text
modules: plugins/pd/floor/pd-floor
CommandLine:
pd-floor done [<id>]                       checks.done for <id>, else the active task; exit 0 done, 1 refused
pd-floor result <id> <check> pass|fail [<note>]   the owner's result: exit 1, naming CLAUDECODE, when CLAUDECODE is set; a
                                           verdict other than pass or fail -> exit 1, naming pass|fail, nothing written; else
                                           checks.record_write, then the Results line and a counting write fact,
                                           writer "owner"
pd-floor log <id> <kind> <text>            the owner's decision-log entry, same rule
pd-floor tokens [<id>]                     tokens.write_record for <id>, else the active task, then prints the
                                           section; exit 0 after a successful record update; on StoreUnreadable or
                                           RecordUnreadable, print the section and exit 1 with the reason on stderr
pd-floor settings [<floor dir>]            prints {"hooks": {...}}, Registration as a .claude/settings.json fragment (B8);
                                           the floor dir defaults to pd-floor's own directory
An <id> must be the task of cwd's tree (facts.active_task); another id -> exit 1, naming "not this tree's task"
  (a task's record is the copy on its own branch; another tree's copy is another file).
```

### Risks

Written as if the item had already failed.

| Risk | Blast radius | Evidence | Mitigation |
|---|---|---|---|
| **Usage counted two to three times** (D9 broke) | B10's totals, and any budget later set from them | probe: 26,598,128 raw vs 8,681,401 deduplicated over this session's 48 transcripts | a fixture with a response's usage repeated on consecutive lines, including a repeat split across two catch-ups, asserts one count; a fixture with two readouts at once asserts one count |
| **pd's own flow refused once a pd project is activated** (D6) | creating a work item on `main`, and the release | `pd-new` writes the work item's files on the current branch (`pd-new:166`); `scripts/release-pr.sh:13` refuses anything but `main`, where no task is active | not activated here (D11); the refusal names the remedy: `git switch -c workitem/<id>`, then write `task.md`; a fixture asserts that sequence. A task worktree starts on Claude Code's `worktree-<name>` branch and renames it to `pd/<id>/task-<n>` first (`implement-tasks.js:49`), which the allowlist admits; a fixture asserts the rename, then an edit |
| **A self-review passes as independent:** an agent's edit isn't observed, so it isn't an executor (D5) | B5 | `git status` omits ignored files by default (https://git-scm.com/docs/git-status, `--ignored`); an edit committed in one call leaves the status unchanged | D5's HEAD diff; fixtures: a Bash write, and a Bash write plus commit in one call, each make the agent an executor |
| **Bash edits attributed to the wrong agent** when two agents write in one tree during one call (D5) | B4's last edit, B5's executors | implement-tasks gives each task its own worktree (CLAUDE.md, "Worktree directory") | one snapshot per tree; a fixture with two trees keeps their edits apart |
| **Done can't finish** because a check command runs past the Bash tool's limit | B4 for long batteries | the Bash tool's foreground maximum is 600000 ms (its tool description) | `pd-floor done` runs as an ordinary process, so `run_in_background` and the owner's terminal both work |
| **A merge passes unchecked** through a form `shell.merges` doesn't read (D7) | B6 | the forms left out are listed in `shell.py`'s contract | merge-looking text in an unread form is refused; fixtures for each form read, and for `bash -c "gh pr merge x"`, `gh pr merge 42`, `gh -R o/r pr merge b`, `gh api -X PUT repos/o/r/pulls/5/merge`, `gh -X PUT api repos/o/r/pulls/5/merge` and `gh pr --squash=true merge b` refused |
| **A merge xargs completes from data passes unchecked** (D7; S9, Task 25) | B6 | security review 4: `echo pr merge <b> \| xargs gh` ran at d087d058 (review@2026-12-07 13:03+08:00#S9; `agent_sandbox/2026-12-07/2026-12-03-floor-checks-and-bounds-on-every-task/security/test_sec4_hook_probe.py`); prototype 13 still released `(echo pr merge b) \| /usr/bin/xargs<&0 gh` and backtick and process-substitution forms (review@2026-12-08 01:33+08:00#R1) | the xargs rule by presence (Task 25, decision@2026-12-08 09:34+08:00): a git, gh or shell word, a $' mark, or a replace option with merge anywhere after an xargs the call's whole text shows refuses, no subcommand read; fixtures for each runner form and each residue spelling (Task 25's C16, C17) |
| **A merge passes unchecked** because a dropped digit word supplies what no reading sees (the Redirection boundary; S10, Task 24) | B6 | security review 4: `gh pr merge 12 >/dev/null` ran at d087d058 (review@2026-12-07 13:03+08:00#S10; the same probe file) | both readings of a digit word before a redirection, so no refusal of d087d058's is lost; fixtures for both shells' descriptor forms, the refusals d087d058 kept (review@2026-12-07 16:26+08:00#R2) and the forms left to run |
| **A task change runs a configured hook beside another tree's cd** (D6's companions) | B3 | `cd <gamma>; git -c core.hooksPath=<h> switch side` wrote at d087d058 (review@2026-12-07 13:03+08:00#S11) | a global other than -C and the read-safe ones keeps the task change a companion; a fixture asserts the refusal and that the hook didn't run |
| **A task reads complete though its session's transcript was unreadable** (D9's session_task rule broke) | B10's incomplete flag | eed0d7c0's rule left alpha complete after a refused `gh pr merge workitem/<beta>` and after a record-only edit (review@2026-12-07 03:10+08:00#R2, #R3; `p13/q2-probe4-base-proto18.txt`); proto20 left a task complete once R9's transcript, unreadable and then readable, was read (review@2026-12-07 08:58+08:00#R9) | Task 23's cases: a read-only call, a refused cross-task merge and a record-only edit each leave the active task incomplete; a gap no usage line places, R9's included, reaches the session's tasks (C5, C6); a gap a usage line places stays on its usage tasks; a session that never calls stays "unattributed" |
| **A task stays incomplete for good** after a session that called into it loses its subagent directory (D9's discovery recovery is left out) | B10's incomplete flag on that task | Task 15's ruling: a discovery gap never closes (D9); proto21 files it under the task the session called into (`p13/task22-23-cases-base-proto19-proto21.txt`, Task 23 C9) | the session_task rule adds only the tasks the session called into, never every task (rejected in D9); the usage-line rule still gives it to the tasks the session's usage lines name (review@2026-12-07 08:58+08:00#R10); Task 23 C9 pins both |
| **The owner reads the floor's totals against the 50M cap** and they disagree about threefold (D12) | the owner's cap calibration | probe above; `pd-stop-gate.sh:58-67` | the record names its formula; backlog `2026-12-03-pd-stop-gate-sh-s` fixes the gate and re-sets the cap together |

Notes without evidence yet, so no mechanism:
- A hook runs on every Write, Edit and Bash call in an active project, with two `git status` runs per Bash call. Inactive projects pay only the bash fast path.
- `facts.jsonl` grows without bound and is read in full at each readout.

**Cross-file invariants:**
- **The floor imports nothing outside `plugins/pd/floor/`.** Proof: Test strategy's copy test.
- **pd's hooks.json registers the floor on exactly the events, matchers and onFailure values `pd-floor settings` prints.** Proof: a test compares them.
- **Today's code and tests are untouched.** Proof: `git diff --quiet $(git merge-base HEAD main) -- plugins/pd scripts validate.sh ':(exclude)plugins/pd/floor' ':(exclude)plugins/pd/hooks/hooks.json' ':(exclude)plugins/pd/hooks/floor-guard.sh' ':(exclude)plugins/pd/README.md'` exits 0, `git diff $(git merge-base HEAD main) -- plugins/pd/README.md` changes only the Hooks row (`| Hooks | 9 |` to `| Hooks | 10 |`, which today's `test_registration_docs.py` test_c5 requires of a new hook), and `bash scripts/test-all.sh` passes (B9).

### Test strategy

- **Runner and JUnit option:** pytest with `--junitxml=PATH`. Each plan task's command carries it (pd-proof's convention). `scripts/test-all.sh` already collects `plugins/pd/floor/tests/` through `uv run --project plugins/pd pytest -q plugins/pd` (`scripts/test-all.sh:9-19`) and passes no JUnit option.
- **Fixtures live in** `plugins/pd/floor/tests/conftest.py`:
  - a temporary git repository with `.claude/pd.local.md` (`floor_checks: on`) and a `workitem/<id>` branch;
  - `task.md` builders;
  - a temporary HOME for the facts store;
  - fact builders that name their agents (the Terms: fixtures supply observed facts directly);
  - transcript builders that write JSONL usage lines, repeats included.
- **Fakes:**
  - fixture transcripts stand in for Claude Code's;
  - fixture facts serve check-unit tests only. The Plan maps the three reviews' behavioral counterexamples,
    including N3-N5, to integration tests that drive registered hooks to produce facts, then assert verdicts,
    exact attributed totals, gaps and recovery. Include successful cases so always refusing or reporting gaps
    cannot pass. Recovery is proved there.
  - hook payloads are JSON on stdin, as `plugins/pd/hooks/conftest.py:19-26` sends them.
- **Real resources tests may touch:** temporary git repositories through the git binary, and a temporary HOME. No network and no real transcripts.
- **Only-on-this-path assertions:**
  - **Every refusal** asserts the part its message names, not only a non-zero exit. That covers:
    - `sort -o`, `git diff --output=x`, a switch-and-write call, the same inside `bash -c`, a malformed Checks line;
    - a Write into an active project from an inactive cwd;
    - `gh pr merge 42`, `gh -R o/r pr merge b`;
    - an unreadable `pd.local.md`;
    - an unreadable store.
  - **B10's negative cases** assert the gap line in the record's `## Token use`:
    - an unreadable transcript, an unparsable line, an unfinished last line after a crash;
    - a readout with the store unreadable;
    - a task in `installed.tasks`;
    - a usage line without `gitBranch`;
    - a session run with the config unreadable;
    - a store outage (the `$TMPDIR` gap).
  - **A record that can't be read:** assert `tokens.write_record`'s RecordUnreadable contract and `pd-floor tokens`' CommandLine contract. Isolate the record failure with readable reports and store; also retain an existing measurement gap in the returned section.
  - **A Bash reopen of a task's record** from another tree is recorded at that tree's next snapshot.
  - **B7 and the must-not on stage fields:** every B-fixture runs on a record as is, and again with `phase:`, `mode:` and `stage:` in its frontmatter and a different `## Stages`.
  - **B8:** the floor's suite, except `test_floor_installed_pd.py` (which needs pd), runs again against a copy of `plugins/pd/floor/` alone in a temporary directory, with `CLAUDE_PLUGIN_ROOT` unset and the hook registered from `pd-floor settings`. Any import outside the directory fails it.
  - **B9:**
    - **`test_floor_installed_pd.py`:** runs the hook-driven suites, `test_floor_guard.py` and `test_floor_scenarios.py`, through each command pd's `hooks.json` registers for that event and matcher, pd's own hooks included, in order, with `CLAUDE_PLUGIN_ROOT=plugins/pd` in an active project. Every B<n> has a hook-driven case in those files, so each holds beside today's hooks.
    - **Today's checks and tests pass unchanged, proved once at Verify:** their suites pass, and `git diff --quiet $(git merge-base HEAD main) -- plugins/pd scripts validate.sh ':(exclude)plugins/pd/floor' ':(exclude)plugins/pd/hooks/hooks.json' ':(exclude)plugins/pd/hooks/floor-guard.sh' ':(exclude)plugins/pd/README.md'` exits 0, and the README's diff is its Hooks row only (the cross-file invariant).
    - **The fast path:** in a project without `floor_checks`, the hook exits 0 and no `~/.claude/pd/floor/` directory appears, a fact true only on the fast path.
  - **The done-then-merge sequence:** `pd-floor done` run through the Bash hooks leaves no edit fact after the done status fact, and `gh pr merge <branch>` is then allowed; so does `pd-floor done` with a check that writes a non-ignored file, followed by `git add -A && git commit` through Bash, in the same call or the next.
