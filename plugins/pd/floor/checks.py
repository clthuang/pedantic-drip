"""The judgements (contract: shape.md, checks.py)."""
import subprocess
from collections import namedtuple
from pathlib import Path

import facts
import record
import tokens
import tree

NO_TASK = "no task"
CAP_PART = "cap: three failed rounds, no independent assessment since"
CAP_ROUNDS = 3
MERGE_KINDS = ("review", "qa", "security")
PD_FLOOR = Path(__file__).resolve().parent / "pd-floor"

_Verdict = namedtuple("Verdict", "ok task check part")


class Verdict(_Verdict):
    @property
    def message(self):
        where = f"{self.check}: " if self.check else ""
        return f"floor: {self.task or NO_TASK}: {where}{self.part}"


def _ok(task):
    return Verdict(True, task, None, None)


def _refuse(task, part, check=None):
    return Verdict(False, task, check, part)


def _read_record(path):
    try:
        return record.parse(Path(path).read_text())
    except (OSError, UnicodeDecodeError, record.Unreadable) as e:
        raise record.Unreadable(f"record: {e}")


# ---- Judgement over the facts ----------------------------------------------------------------

def _task_facts(task):
    """(index, fact) of every fact naming the task, in writing order."""
    return [(i, f) for i, f in enumerate(facts.read()) if f.get("task") == task]


def _executors(task_facts):
    return {f["agent"] for _, f in task_facts if f["kind"] == "edit" and f["agent"] != "unattributed"}


def _independent(writer, task_facts):
    return writer == "owner" or writer not in _executors(task_facts)


def _counting_results(task_facts, check):
    return [(i, f) for i, f in task_facts
            if f["kind"] == "write" and f.get("what") == "result" and f.get("check") == check and f.get("counts")]


def _rounds(task_facts, check, has_command):
    """The outcomes (True = failed) of a check's rounds since the latest independent assessment."""
    assessments = [i for i, f in task_facts if f["kind"] == "write" and f.get("what") == "entry"
                   and f.get("entry_kind") == "assessment" and f.get("counts", True)
                   and _independent(f["writer"], task_facts)]
    since = assessments[-1] if assessments else -1
    if has_command:
        return [f["exit"] != 0 for i, f in task_facts if f["kind"] == "run" and f["check"] == check and i > since]
    return [f["verdict"] == "fail" for i, f in _counting_results(task_facts, check) if i > since]


def _capped(task_facts, check, has_command):
    last = _rounds(task_facts, check, has_command)[-CAP_ROUNDS:]
    return len(last) == CAP_ROUNDS and all(last)


def _last_done(task_facts):
    done_at = [i for i, f in task_facts if f["kind"] == "status" and f["to"] == "done"]
    return done_at[-1] if done_at else None


def _is_done(rec, task_facts):
    statuses = [f for _, f in task_facts if f["kind"] == "status"]
    return rec.status == "done" and bool(statuses) and statuses[-1]["to"] == "done" and statuses[-1]["by"] == "done-check"


def _last_reopen(task_facts):
    seen_done, reopen = False, -1
    for i, f in task_facts:
        if f["kind"] != "status":
            continue
        if f["to"] == "done":
            seen_done = True
        elif seen_done:
            reopen = i
    return reopen


# ---- the judgements --------------------------------------------------------------------------

def _start(task_ref):
    """(verdict, record): the record only when the start check passes."""
    if task_ref is None:
        return _refuse(NO_TASK, "no active task: git switch -c workitem/<id>, then write task.md"), None
    try:
        if task_ref.managed:
            snapshot = tree.bound_tree(task_ref)
            rec = record.parse(snapshot["nodes"][task_ref.id]["record"])
        else:
            rec = _read_record(task_ref.record_path)
    except (facts.Unreadable, record.Unreadable) as e:
        return _refuse(task_ref.id, f"record unreadable ({e})"), None
    problems = record.start_problems(rec)
    if problems:
        return _refuse(task_ref.id, "the record needs: " + ", ".join(problems)), None
    return _ok(task_ref.id), rec


def start(task_ref):
    return _start(task_ref)[0]


def _run_command(command, root):
    return subprocess.run(["bash", "-c", command], cwd=root).returncode


def _head(root):
    """HEAD's full commit ID; a failed read is Unreadable, never an equal revision."""
    code, out = facts._git(root, "rev-parse", "HEAD")
    if code != 0 or not out.strip():
        raise facts.Unreadable(f"git rev-parse HEAD failed in {root}")
    return out.strip()


def _check_result(task_id, check, task_facts):
    last_edit = max((i for i, f in task_facts if f["kind"] == "edit"), default=-1)
    after = max(last_edit, _last_reopen(task_facts))
    counting = [(i, f) for i, f in _counting_results(task_facts, check.name) if i > after]
    if not counting:
        return _refuse(task_id, "no result since the last edit", check.name)
    result = counting[-1][1]
    if result["verdict"] != "pass":
        return _refuse(task_id, "fail", check.name)
    if not _independent(result["writer"], task_facts):
        return _refuse(task_id, "independence", check.name)
    return None


def done(task_ref):
    try:
        return _done(task_ref)
    except (facts.Unreadable, record.Unreadable, OSError) as e:
        return _refuse(task_ref.id if task_ref else NO_TASK, f"unreadable: {e}")


def _done(task_ref):
    if task_ref and task_ref.managed:
        return _refuse(task_ref.id, "managed completion requires managed proof")
    verdict, rec = _start(task_ref)
    if not verdict.ok:
        return verdict
    task_id = task_ref.id
    if not rec.status:  # set_status only replaces an existing line
        return _refuse(task_id, "status: the record has no status line")
    problems = record.log_problems(rec) + record.check_problems(rec)
    if problems:
        return _refuse(task_id, ", ".join(problems))
    if not rec.checks:
        return _refuse(task_id, "checks: none listed")
    for check in rec.checks:
        task_facts = _task_facts(task_id)
        if _capped(task_facts, check.name, check.command is not None):
            return _refuse(task_id, CAP_PART, check.name)
        if check.command is not None:
            before, head_before = facts.tree_paths(task_ref.root), _head(task_ref.root)
            code = _run_command(check.command, task_ref.root)
            after, head_after = facts.tree_paths(task_ref.root), _head(task_ref.root)
            # what the command wrote, each path's entry before and after: its own, not an edit, while untouched since
            wrote = {p: [before.get(p), after.get(p)] for p in set(before) | set(after) if before.get(p) != after.get(p)}
            facts.append({"kind": "run", "task": task_id, "check": check.name, "exit": code,
                          "heads": [head_before, head_after], "wrote": wrote})
            if code != 0:
                return _refuse(task_id, f"exit {code}", check.name)
        else:
            refusal = _check_result(task_id, check, task_facts)
            if refusal:
                return refusal
    path = Path(task_ref.record_path)
    facts.write_text_atomically(path, record.set_status(path.read_text(), "done"))
    facts.append({"kind": "status", "task": task_id, "to": "done", "by": "done-check"})
    try:
        tokens.write_record(task_ref)
    except tokens.RecordUnreadable:
        pass  # the record was just written; the points stand for the next readout
    return _ok(task_id)


def _tree_of(branch):
    """The path of the work tree that has `branch` checked out, else None."""
    listed = subprocess.run(["git", "worktree", "list", "--porcelain"], capture_output=True, text=True)
    if listed.returncode != 0:  # a failed inventory is no proof the branch has no work tree
        raise facts.Unreadable("worktree inventory failed")
    tree = None
    for line in listed.stdout.splitlines():
        if line.startswith("worktree "):
            tree = line[len("worktree "):]
        elif line == f"branch refs/heads/{branch}":
            return tree
    return None


def merge(branch, directory=None):
    task_id = facts.branch_task_id(branch)
    if not task_id:
        return _refuse(NO_TASK, f"{branch} names no task")
    try:
        if directory is not None:
            effective = Path(facts.git_common_dir(directory)).resolve(strict=True)
            caller = Path(facts.git_common_dir(Path.cwd())).resolve(strict=True)
            if effective != caller:
                return _refuse(task_id, "merge: another repository")
        enrolled, roots = tree.read_roots(Path.cwd())
        if enrolled or task_id in roots:
            return _refuse(task_id, "managed merge requires managed completion")
        checkout = _tree_of(branch)
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
        relative = f"{facts.active(top).artifacts_root}/workitems/{task_id}/task.md"
        if checkout:
            rec = _read_record(Path(checkout) / relative)
        else:  # refs/heads/ because a same-named tag wins the short form
            shown = subprocess.run(["git", "show", f"refs/heads/{branch}:{relative}"], capture_output=True, text=True)
            if shown.returncode != 0:
                raise record.Unreadable(f"record: {branch} has no task.md")
            rec = record.parse(shown.stdout)
        task_facts = _task_facts(task_id)
    except (facts.Unreadable, record.Unreadable, OSError) as e:
        return _refuse(task_id, f"unreadable: {e}")
    if not _is_done(rec, task_facts):
        return _refuse(task_id, "the task is not done: run pd-floor done")
    done_at = _last_done(task_facts)
    if any(i > done_at for i, f in task_facts if f["kind"] == "edit"):
        return _refuse(task_id, "edit since done")
    missing = [k for k in MERGE_KINDS if not any(c.kind == k for c in rec.checks)]
    if missing:
        return _refuse(task_id, ", ".join(missing))
    return _ok(task_id)


def record_write(task_ref, before, after, writer):
    """A Write or Edit of a task record; `writer` is part of the contract's signature, no rule reads it."""
    task_id = task_ref.id
    if task_ref.managed:
        return _refuse(task_id, "managed record changes require the managed writer")
    try:
        new = record.parse(after)
        old = _parse_or_empty(before)
        problems = record.log_problems(new)
        if problems:
            return _refuse(task_id, ", ".join(problems))
        if new.status == "done" and old.status != "done":
            return _refuse(task_id, f"status: only {PD_FLOOR} done sets done")
        task_facts = _task_facts(task_id)
        commands = {c.name: c.command is not None for c in new.checks}
        for result in record.new_results(old, new):
            if _capped(task_facts, result.check, commands.get(result.check, False)):
                return _refuse(task_id, CAP_PART, result.check)
            last = max((i for i, _ in task_facts), default=-1)  # the edit's next result counts after this one
            task_facts = task_facts + [(last + 1, {"kind": "write", "what": "result", "check": result.check,
                                                   "verdict": result.verdict, "counts": True})]
    except (facts.Unreadable, record.Unreadable, OSError) as e:
        return _refuse(task_id, f"unreadable: {e}")
    return _ok(task_id)


def _parse_or_empty(text):
    try:
        return record.parse(text or "")
    except record.Unreadable:
        return record.Record()
