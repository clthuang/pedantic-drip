"""The judgements (contract: shape.md, checks.py)."""
import os
import subprocess
from collections import namedtuple
from pathlib import Path

import facts
import record
import shell
import tokens
import tree

NO_TASK = "no task"
CAP_PART = "cap: three failed rounds, no independent assessment since"
CAP_ROUNDS = tree.CAP_ROUNDS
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


def _independent(writer, task_facts):
    return tree.independent_writer(writer, (fact for _, fact in task_facts))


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
            node = snapshot["nodes"][task_ref.id]
            if cap := tree.pending_cap(node):
                return _refuse(task_ref.id, tree.MANAGED_CAP_PART, cap["check"]), None
            rec = record.parse(node["record"])
        else:
            rec = _read_record(task_ref.record_path)
    except (facts.Unreadable, record.Unreadable) as e:
        return _refuse(task_ref.id, f"record unreadable ({e})"), None
    verdict = _start_verdict(task_ref.id, rec)
    return verdict, rec if verdict.ok else None


def _start_verdict(task_id, rec):
    problems = record.start_problems(rec)
    if problems:
        return _refuse(task_id, "the record needs: " + ", ".join(problems))
    return _ok(task_id)


def start(task_ref):
    return _start(task_ref)[0]


def _run_command(command, root, *, no_replace_objects=False):
    env = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"} if no_replace_objects else None
    return subprocess.run(["bash", "-c", command], cwd=root, env=env).returncode


def _result_refusal(task_id, check, task_facts, result, *, executors=()):
    if result is None:
        return _refuse(task_id, "no result since the last edit", check.name)
    if result["verdict"] != "pass":
        return _refuse(task_id, "fail", check.name)
    writer = result.get("writer")
    if not writer or not _independent(writer, task_facts) or (writer != "owner" and writer in executors):
        return _refuse(task_id, "independence", check.name)
    return None


def _check_result(task_id, check, task_facts):
    last_edit = max((i for i, f in task_facts if f["kind"] == "edit"), default=-1)
    after = max(last_edit, _last_reopen(task_facts))
    counting = [f for i, f in _counting_results(task_facts, check.name) if i > after]
    result = counting[-1] if counting else None
    return _result_refusal(task_id, check, task_facts, result)


def _done_requirements(task_id, rec):
    if not rec.status:
        return _refuse(task_id, "status: the record has no status line")
    problems = record.log_problems(rec) + record.check_problems(rec)
    if problems:
        return _refuse(task_id, ", ".join(problems))
    if not rec.checks:
        return _refuse(task_id, "checks: none listed")
    return None


def _dirty_checkout(task_id, state, check=None):
    return _refuse(task_id, "dirty checkout: " + ", ".join(state.dirty_paths), check)


def _managed_done(task_ref, common):
    task_id = task_ref.id
    prepared = tree.completion_input(task_ref, common)
    if cap := tree.pending_cap(prepared.node):
        return _refuse(task_id, tree.MANAGED_CAP_PART, cap["check"])
    rec = record.parse(prepared.node["record"])
    started = _start_verdict(task_id, rec)
    if not started.ok:
        return started
    refusal = _done_requirements(task_id, rec)
    if refusal:
        return refusal

    task_facts = list(enumerate(prepared.node["evidence"]))
    work_version = prepared.node["work_version"]
    clean = not prepared.dirty_paths
    for check in rec.checks:
        proof = prepared.integrations.get(check.name)
        if check.command is None:
            counted = [fact for _, fact in _counting_results(task_facts, check.name)]
            if proof is None:
                counted = [fact for fact in counted if fact.get("work_version") == work_version]
            result = counted[-1] if counted else None
            if proof is not None and (result is None or result.get("integration") != proof):
                return _refuse(task_id, f"no current integration result for {tree.describe_integration(proof)}", check.name)
            executors = prepared.executors if proof is not None else ()
            refusal = _result_refusal(task_id, check, task_facts, result, executors=executors)
            if refusal:
                if proof is not None:
                    return _refuse(task_id, f"{refusal.part}. {tree.describe_integration(proof)}", check.name)
                return refusal
            if clean and result.get("commit") != prepared.head:
                return _refuse(task_id, "no independent result for the current clean commit", check.name)
        elif clean:
            code = _run_command(check.command, task_ref.root, no_replace_objects=proof is not None)
            try:
                after, recorded = tree.record_command_round(task_ref, prepared, check, code)
            except (facts.Unreadable, record.Unreadable) as e:
                if proof is None:
                    raise
                return _refuse(task_id, f"could not publish the integration check outcome. {e}. {tree.describe_integration(proof)}",
                               check.name)
            if after.dirty_paths:
                return _dirty_checkout(task_id, after, check.name)
            if not recorded:
                if proof is not None:
                    return _refuse(task_id, f"integration basis changed during the check. {tree.describe_integration(proof)}",
                                   check.name)
                return _refuse(task_id, "clean completion basis changed during the check", check.name)
            prepared = after
            if code != 0:
                if proof is not None:
                    return _refuse(task_id, f"exit {code}. {tree.describe_integration(proof)}", check.name)
                return _refuse(task_id, f"exit {code}", check.name)
    if not clean:
        return _dirty_checkout(task_id, prepared)
    try:
        tree.complete(task_ref, prepared)
    except (facts.Unreadable, record.Unreadable) as e:
        if not prepared.integrations:
            raise
        details = ". ".join(map(tree.describe_integration, prepared.integrations.values()))
        return _refuse(task_id, f"could not publish integration completion. {e}. {details}")
    return _ok(task_id)


def done(task_ref):
    try:
        return _done(task_ref)
    except (facts.Unreadable, record.Unreadable, OSError) as e:
        return _refuse(task_ref.id if task_ref else NO_TASK, f"unreadable: {e}")


def _done(task_ref):
    if task_ref and task_ref.managed:
        with tree.done_lock(task_ref) as common:
            return _managed_done(task_ref, common)
    verdict, rec = _start(task_ref)
    if not verdict.ok:
        return verdict
    task_id = task_ref.id
    refusal = _done_requirements(task_id, rec)
    if refusal:
        return refusal
    for check in rec.checks:
        task_facts = _task_facts(task_id)
        if _capped(task_facts, check.name, check.command is not None):
            return _refuse(task_id, CAP_PART, check.name)
        if check.command is not None:
            before, head_before = facts.tree_paths(task_ref.root), tree.checkout_head(task_ref.root)
            code = _run_command(check.command, task_ref.root)
            after, head_after = facts.tree_paths(task_ref.root), tree.checkout_head(task_ref.root)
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


def _merge_kinds(task_id, rec):
    missing = [kind for kind in MERGE_KINDS if not any(check.kind == kind for check in rec.checks)]
    return _refuse(task_id, ", ".join(missing)) if missing else _ok(task_id)


def _local_merge_candidate(candidate, repository, enrolled, roots):
    operands = candidate.operands
    operand_tasks = [facts.usage_task_id(ref.removeprefix("refs/heads/")) for ref in operands]
    managed = enrolled or (bool(roots) and (
        not operands or any(tree._full_oid(ref) for ref in operands)
        or any(task.partition("/")[0] in roots for task in operand_tasks if task)))
    task = operand_tasks[0] if operand_tasks else None
    if managed and not set(candidate.global_options) <= shell.MERGE_LOCATION_GIT_GLOBALS:
        return _refuse(task, "merge: cannot identify the worktree with these Git globals")
    destination, branch = facts.checkout(candidate.directory)
    base = facts.active(destination).base
    if not managed:
        verdict = None
        for head in shell.singleton_merge_heads(candidate, base, checked_out=branch):
            verdict = merge(head)
            if not verdict.ok:
                break
        return verdict

    if branch != base:
        return None
    if len(operands) != 1 or not tree._full_oid(operands[0]):
        return _refuse(task, "merge: managed local base merge requires one full commit OID")
    if "--no-replace-objects" not in candidate.global_options:
        return _refuse(task, "merge: managed local base merge requires --no-replace-objects before merge")
    task, rec = tree.merge_record(repository, operands[0])
    return _merge_kinds(task, rec)


def merge_candidate(candidate, repository):
    """Judge a recognized merge, or return None for ordinary local assembly."""
    try:
        enrolled, roots = tree.read_roots(repository)
        if isinstance(candidate, shell.LocalMerge):
            return _local_merge_candidate(candidate, repository, enrolled, roots)
        task = facts.branch_task_id(candidate.branch)
        if not enrolled and task not in roots:
            return merge(candidate.branch)
        if not candidate.explicitly_named:
            return _refuse(task, "merge: explicitly name one registered workitem branch")
        if len(candidate.expected_heads) != 1:
            return _refuse(task, "merge: supply one --match-head-commit value")
        task, rec = tree.merge_record(repository, candidate.expected_heads[0], branch=candidate.branch)
        return _merge_kinds(task, rec)
    except facts.BindingUnreadable as e:
        return _refuse(e.task, f"merge: {e}")
    except (facts.Unreadable, OSError) as e:
        return _refuse(None, f"merge: unreadable ({e})")


def merge(branch):
    task_id = facts.branch_task_id(branch)
    if not task_id:
        return _refuse(NO_TASK, f"{branch} names no task")
    try:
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
    return _merge_kinds(task_id, rec)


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
