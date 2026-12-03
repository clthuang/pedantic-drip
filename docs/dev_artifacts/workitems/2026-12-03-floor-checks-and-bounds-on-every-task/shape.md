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

B3: in an active project, any edit to a file that isn't a task record, while the active task's record fails the start check or no task is active -> the edit is refused. The message names the task, or "no task", and the failing part. (roadmap: no start without a why and a done)

B4: setting a task's status to `done`, unless the record lists at least one check and every listed check passes, after the task's last observed edit and its last reopen -> refused, naming the first check that fails, or independence in B5's case (roadmap: no done without an independent check result; essay, lines 398-400; today's stale-QA rule):
- **A check with a command:** the done check runs it itself, and it exits 0.
- **A check without one:** its latest result passes, and was written independently.

Results for checks the record doesn't list, and results whose writer the checks didn't observe, don't count. A malformed decision-log entry refuses too, naming the line (B12).

B5: setting a task's status to `done` when a listed check without a command has passing results only from the task's executors -> refused, naming independence for that check rather than a missing result. (roadmap: an independent check)

B6: merging a root task unless its status is `done`, it has no observed edit since it was set `done`, and its record lists a `review`, a `qa` and a `security` check -> refused, naming `done`, the edit, or each check missing. With all three, it's allowed; B4 has already judged each check at done. (roadmap: no merge without review, QA and security)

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

Grounding: a codebase-explorer report (claims checked at the file:line cited below), the Claude Code hooks reference (https://code.claude.com/docs/en/hooks), and probes of this session's 48 transcripts and of git 2.54.0 (Apple Git-157), quoted where used.

### Architecture

Everything this item ships lives in one directory, `plugins/pd/floor/`, and imports nothing outside it (D1).

```mermaid
flowchart LR
    CC[Claude Code hook events] -->|contract: HookInput| G[floor-guard.sh + guard.py]
    G -->|contract: GuardDecision| CC
    REG[pd hooks.json, or a project's settings.json] -->|contract: Registration| G
    G -->|contract: CommandReading| S[shell.py]
    G -->|contract: TaskRecord| R[record.py]
    G -->|contract: FactsStore| F[facts.py]
    G -->|contract: Measurement| T[tokens.py]
    G -->|contract: Judgement| K[checks.py]
    CLI[pd-floor] -->|contract: Judgement| K
    CLI -->|contract: Registration| REG
    K -->|contract: TaskRecord| R
    K -->|contract: FactsStore| F
    K -->|contract: Measurement| T
    T -->|contract: Transcript| TR[(Claude Code transcripts)]
    T -->|contract: FactsStore| F
    T -->|contract: TaskRecord| R
```

### Decisions

- **D1. One self-contained directory, registered two ways.** `plugins/pd/floor/` holds the hook, the CLI and their libraries, stdlib only, importing nothing from pd. pd registers its hook in `plugins/pd/hooks/hooks.json`. The trial's control arm registers the same hook in a project's `.claude/settings.json`, using the block `pd-floor settings` prints.
  - **Rejected:**
    - **Files in `hooks/` and `scripts/`, importing `pd_common.py` and `hooks/lib/commit_target.py`:** pd's hooks already import `../scripts` (`pd-stop-gate.sh:13-19`), so this breaks the must-not "doesn't depend on … any other pd part", and B8 couldn't be tested by copying one directory.
    - **A second plugin that pd lists under `dependencies`:** documented (https://code.claude.com/docs/en/plugins/manifest-reference), but it adds a second published plugin and a second install, for nothing the settings block doesn't give.
    - **A nested plugin manifest inside `plugins/pd/`:** the loader's behavior for a plugin inside a plugin isn't documented.
  - **Principle:** KISS. B8 outranks DRY: the floor carries its own frontmatter split, git call and repo key, each a few lines.
  - **Evidence:** project-level hook precedent at `.claude/settings.json:6-15`.
- **D2. The task record is `task.md`, found from the checked-out branch.** The path is `<artifacts_root>/workitems/<id>/task.md`, where `<id>` comes from the branch `workitem/<id>` or `pd/<id>/task-<n>`, and `artifacts_root` from `.claude/pd.local.md` (default `docs/dev_artifacts`).
  - **Rejected:**
    - **The work item's `README.md` as the record:** `pd-new` and pd-lint own its fields (`pd-new:166`, `:246`, `:261`), so new sections would put today's tests at risk (B9) and tie the floor to pd's README.
    - **A per-session pointer set by a CLI:** worktree subagents would each need one, and the branch already names the task, the way pd-stop-gate finds its work item (`pd-stop-gate.sh:95-96`).
  - **Principle:** DRY with pd's branch convention; YAGNI.
- **D3. The decision log is a section of `task.md`,** one line per entry, read by the floor's own pattern.
  - **Rejected:** `pd_common.parse_log` with `ENTRY_KINDS` extended. A work item's `log.md` isn't its decision log (B9), `ENTRY_KINDS` lacks `split`, `escalation`, `combine` and `assessment` (`pd_common.py:26-27`), and extending it would change what pd-lint accepts.
- **D4. Only `pd-floor done` sets `done`.** The guard refuses a Write or Edit that sets `status: done`. A task counts as done only when its record says `done` and its latest status fact is the done check's.
  - **Rejected:** running the done check inside the PreToolUse hook on the status edit. A check command can run for minutes, a refused hook can't stream its output, and a status written through Bash would bypass it.
  - **Principle:** single responsibility (one path to done).
- **D5. Edits are observed, not predicted.**
  - **Write, Edit and NotebookEdit:** the target path, at PostToolUse.
  - **Bash:** the difference in `git status --porcelain=v1 -z --untracked-files=all`, with each listed path's mtime and size, between the call's PreToolUse and PostToolUse.
  - **A change between two calls in one tree** (a background command, an editor) is recorded as an unattributed edit.
  - **Rejected:**
    - **Classifying Bash command text as writing:** no existing code does it, `commit_target.py` drops redirections before returning words (`:170-179`), and `python3 x.py` can write anything.
    - **Counting every non-read Bash call as an edit:** a Codex reviewer works through Bash, so it would become an executor and its result would never be independent (B5).
  - **Evidence:** most edits in this session went through Bash heredocs and `sed`. The probe shows `-z` keeps spaces in paths and gives a rename two fields: `R  t2|t|?? d d/f 1|?? x|`.
- **D6. With no valid task, Bash runs only read-only and branch commands** (`shell.read_only`); everything else is refused (fail closed).
  - **Rejected:** refusing at PostToolUse. The edit has already happened by then.
  - **Principle:** fail closed, the Terms' rule.
- **D7. The merge check reads two top-level forms,** `gh pr merge` and `git merge` into the base branch. A merge-looking command in any other form is refused, and the forms left out are listed in `shell.py`'s contract.
  - **Rejected:** catching every way to move commits onto the base branch. pd merges through PRs (CLAUDE.md "Branches merge to main through PRs"), and the forms left out each have an owner or a guard.
- **D8. Who wrote what.**
  - **A subagent:** `agent_id`.
  - **The main session:** `main:<session_id>`.
  - **The owner:** a write by `pd-floor result` or `pd-floor log` run outside Claude Code (`CLAUDECODE` unset).
  - **Rejected:** `agent_type`. It names a kind of agent, so two reviewers of one type would merge into one writer.
  - **Evidence:**
    - `agent_id` arrives on subagent tool calls (`pd-read-budget.sh:49`, `test_pd_read_budget.py:93`; the hooks reference);
    - the probe `echo "${CLAUDECODE:-unset}"` inside the Bash tool prints `1`.
- **D9. Tokens are measured at each hook point, from a cursor, with repeats removed.**
  - **Rejected:** reusing `pd-stop-gate.sh`'s `usage()`, which breaks B10 twice:
    - **It counts repeats:** Claude Code repeats one response's usage on each of its content-block lines. Over this session's 48 transcripts, the gate's formula gives 26,598,128 tokens counting every line and 8,681,401 counting each (`message.id`, `requestId`) once. Every repeat carried identical usage, repeats were always consecutive among usage lines, and no key appeared in two files.
    - **It skips unreadable lines silently** (`:58-67`).
  - **Rejected:** attribution at Stop only. `pd-stop-gate.sh:95-97` charges a whole turn to the branch checked out at stop time, so a task switch mid-turn is misattributed.
  - **The formula:** input + output + cache creation, today's gate formula, so the floor's figures and the cap share units once repeats are removed. Cache reads are kept separately.
- **D10. Observed facts are one append-only JSONL per repository,** `~/.claude/pd/floor/<repo_key>/facts.jsonl`, written under `flock`. `repo_key` is computed as `pd-stop-gate.sh:85-86` computes it, so a repository's worktrees share it.
  - **Rejected:**
    - **A file in the repository:** branch switches would fork it, and merges would conflict.
    - **One file per task:** an unattributed fact has no task.
- **D11. A project is active when `.claude/pd.local.md` has `floor_checks: on`,** written by hand by the owner or the trial's conductor. A bash fast path exits before starting python when the line is absent.
  - **Rejected:**
    - **A separate config file:** `pd.local.md` is already the project's config (`pd_common.py:152-158`).
    - **`/pd:init` proposing the key:** YAGNI until the owner decides where to activate.
  - **Not activated in this repository by this item** (see Risks).
- **D12. Today's gate is untouched.** Its over-count from repeated usage lines (D9) goes to the backlog. Scope Out excludes changing today's checks, and the must-not keeps today's cap running. The 50M cap (decision@2026-12-03 13:01+08:00 in the roadmap) is in the gate's inflated units, so fixing the gate and re-setting the cap are one change.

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
  Frontmatter is "key: value" lines between two "---" lines; a line of any other shape makes the file Unreadable.
parse(text) -> Record{status, size, why, dod[str], checks[Check{name, kind, cases[int], command|None}],
                      results[Result{check, verdict, note, line}], log[Entry{time, kind, text, line}],
                      malformed[(section, line)]}
start_problems(record) -> [str]          B1, B2: "why" (absent, empty or whitespace); "DoD" (no line);
                                         "DoD line <n>" (no "->", or only whitespace before or after it)
log_problems(record) -> [str]            B12: "decision log line <n>" for each line under ## Decision log that
                                         is neither an entry nor a continuation: no time, no kind, an unknown kind, no text
apply_edit(current, tool_name, tool_input) -> str    the file as it would be after a Write (content) or an
                                         Edit (old_string -> new_string, replace_all honored); old_string absent -> Unreadable
set_status(text, status) -> str
Errors: Unreadable (missing, not UTF-8, frontmatter malformed); every caller fails closed, tokens.py records a gap.
Invariants: pure functions; no read of phase, mode or stage (B7); malformed Checks and Results lines are listed
in `malformed` and never count as a listed check or a result (B4).
```

```text
modules: plugins/pd/floor/facts.py
active(root) -> Active{on, artifacts_root}: <root>/.claude/pd.local.md frontmatter: floor_checks (on | off), artifacts_root
  (default docs/dev_artifacts). No file, or no floor_checks key -> on = False.
  File present but unreadable, or floor_checks neither on nor off -> Unreadable.
active_task(cwd, artifacts_root) -> TaskRef{id, record_path, root} | None
  root = `git -C <cwd> rev-parse --show-toplevel`; branch = `git -C <root> symbolic-ref -q HEAD` minus "refs/heads/".
  id from workitem/<id> or pd/<id>/task-<n>, id matching ^\d{4}-\d{2}-\d{2}-[a-z0-9]+(-[a-z0-9]+)*$; else None.
  Probed (git 2.54.0): a tag named like the branch, and a "/" in the name, still print refs/heads/workitem/<id>;
  a branch that is a symbolic ref to it prints the target's full ref; a detached HEAD prints nothing, exit 1 -> None.
is_record(path, artifacts_root) -> bool  path matches <root>/<artifacts_root>/workitems/<id>/task.md
FactsStore: ~/.claude/pd/floor/<repo_key>/facts.jsonl; repo_key = first 16 hex of sha256(`git remote get-url origin`,
  else the resolved toplevel). append(fact) and read() hold fcntl.flock on facts.jsonl.lock.
  Each fact is one JSON object with "ts" (ISO-8601 UTC) and "kind":
    installed {}                                                    written first, by the first append to an empty store
    point     {session, agent, event, task_now|null, file, from_byte, to_byte, last_key,
               counted: {<task id or "unattributed">: {input, output, cache_creation, cache_read}}}
    gap       {session|null, agent|null, file|null, from_byte|null, task|null, from, to|null, reason}
    edit      {session, agent|"unattributed", task, path}
    write     {session, writer, task, what: result|entry, check|null, verdict|null, entry_kind|null}
    run       {task, check, exit}
    status    {task, to, by}                                         by: "done-check", or the writer
    refusal   {session, agent, task|null, check, part}
  Snapshots for Bash calls: pending/<tool_use_id>.json and trees/<sha256 of root>.json, each {path: [mtime_ns, size]}.
Errors: Unreadable (store or config can't be read, a line isn't JSON). Writes are append-only; nothing rewrites a fact.
```

```text
modules: plugins/pd/floor/tokens.py
Transcript (read only): Claude Code JSONL. A usage line has message.usage{input_tokens, output_tokens,
  cache_creation_input_tokens, cache_read_input_tokens}, message.id, requestId, timestamp.
  The main agent's file is HookInput.transcript_path; a subagent's is agent-<agent_id>.jsonl at any depth under
  <transcript_path without .jsonl>/subagents/, or SubagentStop's agent_transcript_path.
Measurement: measure(hook_input, task_now, facts) appends one point (B10):
  1. Cursor: from_byte = this agent file's last point's to_byte, else 0; only complete lines are read.
  2. Repeats: a usage line whose (message.id, requestId) equals the previous usage line's in that file is skipped;
     last_key carries across points.
  3. Attribution: prev = this agent's previous point's task_now, else task_now. A line timestamped before `installed`
     counts as unattributed. Otherwise prev == task_now -> that task; prev != task_now -> unattributed, plus a gap
     on each non-null of prev and task_now from the previous point's ts to now. task_now null -> unattributed.
  4. A file that can't be read -> a gap (that file, from_byte, the bracketing task or null, reason "unreadable");
     the cursor stays, so the next readable point fills it. A complete line that isn't JSON -> a gap for that line
     (reason "unparsable line"); the cursor passes it, and the gap stays open.
  5. The first point naming a task whose directory has a commit older than `installed` adds the gap
     (task, from = the oldest such commit's `git log --format=%aI -- <dir>` time, else "unknown", to = installed,
     reason "before installation"); nothing fills it. Probed: an untracked directory prints nothing.
  6. Store or config unreadable -> no point; the hook prints {"systemMessage": "floor: token measurement gap since
     <ts>: <reason>"} and exits 0 for this step. With the config unreadable, the gap is unattributed and ends at the
     next readable point.
Readout: token_use(task | "unattributed", facts, now) -> {total, cache_read, gaps[{from, to, reason}]}
  total = sum of input + output + cache_creation over the points' counted[task]; incomplete while any gap is open.
  A gap is open unless a later point of the same file has the gap's from_byte. A session's transcript whose size
  is past its last to_byte, or a file under its subagents/ with no point, is an open gap (reason "unmeasured").
write_record(task_ref, facts) rewrites only the record's ## Token use section:
  - total: <n> tokens (input + output + cache creation); cache reads: <n>
  - complete              or one line per open gap:  - gap: <from> to <to|now>: <reason>
Invariants: never refuses a tool call; never raises into the hook; counts each usage line at most once.
```

```text
modules: plugins/pd/floor/shell.py
CommandReading:
simple_commands(command) -> [[word]] | None   stdlib shlex (posix, punctuation_chars); splits on ; && || | & and
  newline. None when shlex fails, or the text holds $( ` <( >( outside single quotes.
read_only(command) -> bool                    D6, B3: every simple command's first word is in READ_ONLY and passes
  its argument rule, and every redirection's target is /dev/null. None -> False.
  READ_ONLY: cd ls cat head tail wc grep rg sort uniq diff cut tr pwd echo printf test [ true false which stat date jq
    find (no -delete -exec -execdir -ok -okdir -fprint -fprint0 -fprintf)   sed (no -i, --in-place)   pd-floor
    git status | log | diff | show | rev-parse | ls-files | remote | fetch | symbolic-ref | worktree list | worktree add
        | config --get | config --list | switch | checkout -b | checkout -B
        | branch (without -d -D -m -M -c -C --delete --move --copy)
merges(command, cwd, base) -> [head branch] | Unreadable   D7, B6:
  gh [-R repo] pr merge [args]: the head is the positional argument when it names a branch; for a number or URL,
    `gh pr view <arg> --json headRefName --jq .headRefName`; with none, the branch checked out in cwd.
  git [-C dir] merge [opts] <ref>...: only when the branch checked out in that directory is base; each ref other
    than base and <remote>/<base> is a head.
  The text matches \bgh\s+pr\s+merge\b or \bgit\s+(-C\s+\S+\s+)?merge\b but no top-level command of either form
    is found -> Unreadable.
  Left out: git push <remote> <x>:<base> (pd merges through PRs); merges inside a script the command runs;
    GitHub web merges (the owner's own action, no hook runs); git pull (merges the branch's own upstream).
```

```text
modules: plugins/pd/floor/checks.py
Judgement. Derived from facts; fixtures supply the facts directly, naming their agents:
  executors(task)  = the agents of edit facts for the task, task records and "unattributed" excluded
  last_edit(task)  = the latest edit fact for the task, task records excluded, "unattributed" included
  last_reopen(task) = the latest status fact for the task whose `to` isn't done, after a done one
  is_done(task)    = the record says done and the latest status fact is {to: done, by: done-check}
  independent(writer, task) = writer is "owner", or an agent seen in the facts that isn't in executors(task)
  rounds(task, check) = its run facts, or for a check without a command its result write facts, in order,
                     counted from the latest independent assessment entry's write fact (B11)
  capped(task, check) = its last three rounds all failed
start(task_ref | None) -> Verdict      B3: None -> "no task"; record Unreadable -> refused; start_problems -> refused
done(task_ref) -> Verdict              B4, B5, B11, B12, in this order:
  1. start(task_ref) fails -> refused with its problems
  2. log_problems -> refused, naming the line
  3. no listed check -> refused, "checks: none listed"
  4. each listed check in order:
     capped -> refused, "<check>: cap: three failed rounds, no independent assessment since"
     with a command: `bash -c <command>` in the task's root; a run fact; exit != 0 -> refused, "<check>: exit <n>"
     without: the latest result for it written after max(last_edit, last_reopen) by an observed writer:
       none -> "<check>: no result since the last edit"; fail -> "<check>: fail"; not independent -> "<check>: independence"
  5. all pass -> record status set to done, a status fact {to: done, by: done-check}, tokens.write_record
merge(head branch) -> Verdict          B6: the branch's task (none -> refused, "no task"); not is_done -> "done";
  an edit fact after the done status fact -> "edit since done"; each of review, qa, security not listed -> named
on_record_write(task_ref, before, after, writer) -> Verdict     a Write or Edit of a task record, at PreToolUse:
  log_problems(after) -> refused (B12); status set to done -> refused, "status: only pd-floor done sets done" (D4);
  a new result line for a capped check -> refused, the cap (B11)
Verdict{ok, task, check, part}; a refusal's message is "floor: <task id | no task>: <check>: <part>".
Invariants: the done check never takes an executor's result for a check with a command; it runs it (B4).
```

```text
modules: plugins/pd/floor/floor-guard.sh, plugins/pd/floor/guard.py
Registration: PreToolUse and PostToolUse, matcher Write|Edit|NotebookEdit|Bash; Stop; SubagentStop.
  pd: plugins/pd/hooks/hooks.json runs ${CLAUDE_PLUGIN_ROOT}/floor/floor-guard.sh for each.
  Standalone: the same four entries in the project's .claude/settings.json, from `pd-floor settings`.
HookInput (read): hook_event_name, session_id, transcript_path, cwd, agent_id (subagents only), tool_name,
  tool_input, tool_use_id; SubagentStop: agent_transcript_path.
floor-guard.sh: set -uo pipefail; trap '' PIPE; exits 0 unless <toplevel of cwd>/.claude/pd.local.md has a line
  matching ^floor_checks: (python never starts); else runs guard.py.
GuardDecision: PreToolUse exit 0 allows; exit 2 with the Verdict message on stderr refuses, and appends a refusal
  fact. PostToolUse, Stop and SubagentStop always exit 0.
guard.py, per event; each step in its own try. A failing check step refuses (fail closed); a failing measurement
  step never refuses (B10):
  facts.active: inactive -> exit 0; Unreadable -> a measurement gap, then refuse (PreToolUse) or exit 0
  writer = agent_id, else "main:<session_id>"
  PreToolUse:  tokens.measure; then
    Bash: shell.merges -> checks.merge for each head (Unreadable -> refused, "merge: unreadable form");
          no valid task (checks.start fails) and not shell.read_only -> refused with start's part;
          snapshot the tree to pending/<tool_use_id>
    Write | Edit | NotebookEdit: a task record -> checks.on_record_write(before, record.apply_edit(...));
          any other path -> checks.start must pass
  PostToolUse: tokens.measure; then
    Write | Edit | NotebookEdit: a task record -> write facts for new result lines and log entries (writer),
          a status fact when status leaves done; any other path -> an edit fact
    Bash: paths whose status entry or stamp differ from pending/<tool_use_id> -> edit facts (writer);
          differences between the tree's previous snapshot and pending/<tool_use_id> -> "unattributed" edit facts;
          then the after-state becomes trees/<sha256 of root>.json
  Stop: tokens.measure; tokens.write_record for the active task.   SubagentStop: tokens.measure.
```

```text
modules: plugins/pd/floor/pd-floor
pd-floor done [<id>]                       checks.done for <id>, else the active task; exit 0 done, 1 refused
pd-floor result <id> <check> pass|fail [<note>]   the owner's result: exit 1 when CLAUDECODE is set; else appends
                                           the Results line and a write fact with writer "owner"
pd-floor log <id> <kind> <text>            the owner's decision-log entry, same rule
pd-floor settings <floor dir>              prints the .claude/settings.json "hooks" object of Registration (B8)
```

### Risks

Written as if the item had already failed.

| Risk | Blast radius | Evidence | Mitigation |
|---|---|---|---|
| **Usage counted two to three times** (D9 broke) | B10's totals, and any budget later set from them | probe: 26,598,128 raw vs 8,681,401 deduplicated over this session's 48 transcripts | a fixture with a response's usage repeated on consecutive lines, including a repeat split across two points, asserts one count |
| **pd's own flow refused once a pd project is activated** (D6) | creating a work item on `main`, and the release | `pd-new` writes the work item's files on the current branch (`pd-new:166`); `scripts/release-pr.sh:13` refuses anything but `main`, where no task is active | not activated here (D11); the refusal names the remedy: write `task.md`, then `git switch -c workitem/<id>`; a fixture asserts that message |
| **A self-review passes as independent:** an agent edits through Bash in a gitignored path or outside the repository, so it isn't an executor (D5) | B5 | `git status` omits ignored files by default (https://git-scm.com/docs/git-status, `--ignored`); `agent_sandbox/` is gitignored (`.gitignore:42`) | ignored paths aren't the task's work; edits under the tree are seen whatever wrote them; a fixture where a Bash write makes its agent an executor |
| **Bash edits attributed to the wrong agent** when two agents write in one tree during one call (D5) | B4's last edit, B5's executors | implement-tasks gives each task its own worktree (CLAUDE.md, "Worktree directory") | one snapshot per tree; a fixture with two trees keeps their edits apart |
| **Done can't finish** because a check command runs past the Bash tool's limit | B4 for long batteries | the Bash tool's foreground maximum is 600000 ms (its tool description) | `pd-floor done` runs as an ordinary process, so `run_in_background` and the owner's terminal both work; Test strategy times nothing |
| **A merge passes unchecked** through a form `shell.merges` doesn't read (D7) | B6 | the forms left out are listed in `shell.py`'s contract | merge-looking text in an unread form is refused; fixtures for each form read, and for `bash -c "gh pr merge 1"` refused |
| **The owner reads the floor's totals against the 50M cap** and they disagree about threefold (D12) | the owner's cap calibration | probe above; `pd-stop-gate.sh:58-67` | the record names its formula; the gate's over-count is a backlog item that also re-sets the cap |

Notes without evidence yet, so no mechanism:
- If the assistant line that issues a Bash call isn't in the transcript yet at its PreToolUse, every task switch leaves an unattributed gap. A live probe at Verify will show which.
- A hook runs on every Write, Edit and Bash call in an active project, with two `git status` runs per Bash call. Inactive projects pay only the bash fast path.
- `facts.jsonl` grows without bound and is read in full at each point.

**Cross-file invariants:**
- **The floor imports nothing outside `plugins/pd/floor/`.** Proof: Test strategy's copy test.
- **pd's hooks.json registers exactly what `pd-floor settings` prints.** Proof: a test compares the four entries.
- **Today's code is untouched.** Proof: `git diff main -- plugins/pd/scripts/pd_common.py plugins/pd/hooks/pd-stop-gate.sh plugins/pd/scripts/phase-gate.sh` prints nothing, and `bash scripts/test-all.sh` passes (B9).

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
  - fixture facts stand in for live observation;
  - a `gh` shim on PATH stands in for GitHub in `shell.merges`;
  - hook payloads are JSON on stdin, as `plugins/pd/hooks/conftest.py:19-26` sends them.
- **Real resources tests may touch:** temporary git repositories through the git binary, and a temporary HOME. No network and no real transcripts.
- **Only-on-this-path assertions:**
  - **Every refusal** asserts the part its message names, not only a non-zero exit.
  - **B10's negative cases** assert the gap line in the record's `## Token use`.
  - **B7:** every B-fixture runs on a record with and without `phase:` and `mode:`.
  - **B8:** the whole suite runs again against a copy of `plugins/pd/floor/` alone in a temporary directory, with `CLAUDE_PLUGIN_ROOT` unset and the hook registered from `pd-floor settings`. Any import outside the directory fails it.
  - **B9:**
    - `bash scripts/test-all.sh` passes unchanged;
    - pd's hooks.json carries the floor's four entries;
    - in a project without `floor_checks`, the hook exits 0 and no `~/.claude/pd/floor/` directory appears, a fact true only on the fast path.
