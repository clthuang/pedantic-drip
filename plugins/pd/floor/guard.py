"""The hook's decisions (contract: shape.md, guard.py)."""
import hashlib
import json
import os
import sys
from pathlib import Path

import checks
import facts
import record
import shell
import tokens

FILE_TOOLS = ("Write", "Edit", "NotebookEdit")


def _git(directory, *args):
    code, out = facts._git(directory, *args)
    return out if code == 0 else None


def _git_required(directory, *args):
    """Git's output; a failed read raises, so a call is never judged on a tree that couldn't be read."""
    out = _git(directory, *args)
    if out is None:
        raise RuntimeError(f"git {' '.join(args)} failed in {directory}")
    return out


def _toplevel(directory):
    out = _git(directory, "rev-parse", "--show-toplevel")
    return out.strip() if out else None


def _writer(data):
    return data.get("agent_id") or f"main:{data['session_id']}"


def _target(data):
    tool_input = data["tool_input"]
    path = Path(tool_input.get("file_path") or tool_input.get("notebook_path") or "")
    return path if path.is_absolute() else Path(data["cwd"]) / path


def _parse(text, lenient):
    """A Record, or None when the text is unreadable and not lenient; absent text is an empty record."""
    try:
        return record.parse(text or "")
    except record.Unreadable:
        return record.Record() if lenient else None


def _read(path):
    try:
        return Path(path).read_text()
    except (OSError, UnicodeDecodeError):
        return None


# ---- snapshots of a tree (D5) ---------------------------------------------------------------

def _snapshot(root, record_path):
    head = _git_required(root, "rev-parse", "HEAD").strip()
    branch = (_git(root, "symbolic-ref", "-q", "HEAD") or "").strip()
    return {"head": head, "branch": branch, "paths": facts.tree_paths(root),
            "record": _read(record_path) if record_path else None}


def _differing(old, new):
    return sorted(p for p in set(old) | set(new) if old.get(p) != new.get(p))


def _pending_dir():
    return facts._store_dir() / "pending"


def _tree_file(root):
    return facts._store_dir() / "trees" / (hashlib.sha256(str(root).encode()).hexdigest() + ".json")


def _save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj))


def _load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


# ---- facts ------------------------------------------------------------------------------------

def _record_facts(data, writer, task, old_text, new_text, counts):
    """Write and status facts for what changed in a record; returns the new record's log problems."""
    old, new = _parse(old_text, True), _parse(new_text, False)
    if new is None:
        return []
    base = {"session": data["session_id"], "writer": writer, "task": task, "counts": counts}
    for result in record.new_results(old, new):
        facts.append({"kind": "write", **base, "what": "result", "check": result.check,
                      "verdict": result.verdict, "entry_kind": None})
    for entry in new.log[len(old.log):]:
        facts.append({"kind": "write", **base, "what": "entry", "check": None, "verdict": None,
                      "entry_kind": entry.kind})
    if old.status == "done" and (new.status != "done" or new.checks != old.checks):
        facts.append({"kind": "status", "task": task, "to": new.status if new.status != "done" else "open",
                      "by": writer})
    return record.log_problems(new)


def _edit_facts(data, root, agent, task, paths):
    for path in sorted(set(paths)):
        if facts.is_observed(Path(root) / path, root):
            facts.append({"kind": "edit", "session": data["session_id"], "agent": agent, "task": task,
                          "path": path})


def _refuse(data, verdict):
    try:
        facts.append({"kind": "refusal", "session": data["session_id"], "agent": _writer(data),
                      "task": verdict.task, "check": verdict.check, "part": verdict.part})
    except (facts.Unreadable, OSError):
        pass
    print(verdict.message, file=sys.stderr)
    return 2


def _refusal(task_ref, part, check=None):
    return checks.Verdict(False, task_ref.id if task_ref else None, check, part)


# ---- the events -------------------------------------------------------------------------------

def _context(data):
    """(directory, root, config, task_ref, store) of the tree the call acts on, `store` being the facts read
    now; None when the floor is off there; a Verdict when the call must be refused."""
    if data["tool_name"] == "Bash":
        directory = Path(data["cwd"])
    else:
        directory = facts._resolve(_target(data))[0]
    root = _toplevel(directory)
    if root is None:
        return None
    try:
        config = facts.active(root)
    except facts.Unreadable as e:
        return _refusal(None, f"config: unreadable ({e})")
    if not config.on:
        return None
    os.chdir(root)  # the facts store is this repository's
    try:
        store = facts.read()
        task_ref = facts.active_task(directory, config.artifacts_root)
    except (facts.Unreadable, OSError) as e:
        return _refusal(None, f"facts store unreadable ({e})")
    return directory, root, config, task_ref, store


def _cd_landing(words, directory, cdpath_set):
    """The directory a `cd` or `pushd` with one literal argument lands in, if it exists now; else None. As bash
    does: `..` drops the logical path's last part (a symlink's own name), the physical path only when that isn't
    a directory; a bare relative name isn't judged where CDPATH may be set, as bash searches CDPATH first."""
    if words[0] not in ("cd", "pushd") or len(words) != 2:
        return None
    target = words[1]
    if target.startswith("-") or any(c in target for c in "$*?[`"):
        return None
    if cdpath_set and not target.startswith(("/", "~")) and target.split("/")[0] not in (".", ".."):
        return None
    path = Path(directory) / os.path.expanduser(target)
    logical = Path(os.path.normpath(path))
    return logical if logical.is_dir() else path.resolve() if path.is_dir() else None


def _stays_out_of_other_tasks(landing, root):
    """D6: a landing in the call's own worktree, or in no git tree at all, changes no task."""
    top = _toplevel(landing)
    return top is None or Path(top).resolve() == Path(root).resolve()


def _mixes_task_change(command, cwd, root):
    parsed = shell._parse(command)
    if parsed is None:  # unreadable: a call that may change the task can't be told apart, so it is refused
        return bool(shell.TASK_CHANGE_TEXT.search(shell.joined(command)))
    wrappers = lambda w: (os.path.basename(w[0]) in shell.SHELLS and "-c" in w[1:]) or w[0] == "eval"
    others = [(w, t) for w, t in parsed if not wrappers(w) and not shell._words_change_task(w)]
    # `git worktree add` may create the directory a cd lands in as another worktree: it keeps every cd a task change
    adds_worktree = any((shell._git(w) or ("", []))[0] == "worktree" and (shell._git(w)[1][:1] == ["add"]) for w, _ in parsed)
    changing = False

    cdpath_set = "CDPATH" in command or bool(os.environ.get("CDPATH"))
    certain_ends = (";",)  # a list ended by `&` runs in the background, in a subshell
    joins = ("&&", "||", "|", "|&")  # and-or lists and pipelines; every other separator ends a list

    def walk(command, directories):
        """D6: each cd resolves from every directory the earlier ones may leave the shell in, in running order; a
        cd that may not run in the calling shell (after && or ||, in a pipeline, in a list ended by &) adds its
        landing to the possible directories instead of replacing them. Returns where the command may leave the shell."""
        nonlocal changing
        parsed = shell._parse(command, separators=True)
        before = ";"
        for i, (words, _, after) in enumerate(parsed):
            end = next(sep for _, _, sep in parsed[i:] if sep not in joins)
            certain = before not in joins and after not in ("|", "|&") and end in certain_ends
            script = shell._script_of(words)
            if script is not None:
                inner = walk(script[0], directories)
                landed = inner if script[1] else directories  # a `bash -c` cd stays in its own process
            elif shell._words_change_task(words):
                landed = set()
                for directory in directories:
                    landing = None if adds_worktree else _cd_landing(words, directory, cdpath_set)
                    if landing is not None and _stays_out_of_other_tasks(landing, root):
                        landed.add(landing)
                    else:
                        changing = True
                landed = landed or directories
            else:
                landed = directories
            directories = landed if certain else directories | landed
            before = after
        return directories

    walk(command, {Path(cwd)})
    return changing and not all(
        shell._words_read_only(w) and all(x == "/dev/null" for x in t) for w, t in others)


def _pre_bash(data, root, config, task_ref, store):
    command = data["tool_input"]["command"]
    found = shell.merges(command, data["cwd"], config.base)
    if isinstance(found, shell.Refused):
        return _refusal(task_ref, found.part)
    for head in found:
        verdict = checks.merge(head)
        if not verdict.ok:
            return verdict
    started = checks.start(task_ref)
    approved_merge = bool(found) and shell.merges_only(command)  # an approved merge needs no task on base
    if not started.ok and not approved_merge and not shell.read_only(command):
        return started
    if _mixes_task_change(command, data["cwd"], root):
        return _refusal(task_ref, "one task per call")
    snapshot = _snapshot(root, task_ref.record_path if task_ref else None)
    snapshot.update(root=str(root), task=task_ref.id if task_ref else None, facts_before=len(store),
                    record_path=str(task_ref.record_path) if task_ref else None)
    _save(_pending_dir() / f"{data['tool_use_id']}.json", snapshot)
    return None


def _pre_file(data, directory, root, config, task_ref):
    path = _target(data)
    if data["tool_name"] != "NotebookEdit" and facts.is_record(path, config.artifacts_root):
        before = _read(path) or ""
        try:
            after = record.apply_edit(before, data["tool_name"], data["tool_input"])
        except record.Unreadable as e:
            return _refusal(task_ref, f"unreadable: {e}")
        verdict = checks.record_write(task_ref, before, after, _writer(data))
        if verdict.ok:
            _save(_pending_dir() / f"{data['tool_use_id']}.json", {"before": before})
        return None if verdict.ok else verdict
    verdict = checks.start(task_ref)
    return None if verdict.ok else verdict


def pre(data):
    context = _context(data)
    if context is None:
        return 0
    if isinstance(context, checks.Verdict):
        return _refuse(data, context)
    directory, root, config, task_ref, store = context
    if data["tool_name"] == "Bash":
        verdict = _pre_bash(data, root, config, task_ref, store)
    else:
        verdict = _pre_file(data, directory, root, config, task_ref)
    return _refuse(data, verdict) if verdict else 0


def _refresh_tree(root, record_path, target):
    """After a Write or Edit: the tree's snapshot takes the new state of that path, so it isn't drift."""
    saved = _load(_tree_file(root))
    if saved is None:
        return
    new = _snapshot(root, record_path)
    rel = str(Path(facts._resolve(target)[1]).relative_to(Path(root).resolve()))
    if rel in new["paths"]:
        saved["paths"][rel] = new["paths"][rel]
    else:
        saved["paths"].pop(rel, None)
    if str(record_path) == str(target):
        saved["record"] = new["record"]
    _save(_tree_file(root), saved)


def post_file(data):
    context = _context(data)
    if not isinstance(context, tuple):
        return 0
    directory, root, config, task_ref, _ = context
    if task_ref is None:
        return 0
    path, writer = _target(data), _writer(data)
    pending = _load(_pending_dir() / f"{data['tool_use_id']}.json")
    if data["tool_name"] != "NotebookEdit" and facts.is_record(path, config.artifacts_root):
        if pending is not None:
            _record_facts(data, writer, task_ref.id, pending["before"], _read(path), True)
    else:
        rel = str(facts._resolve(path)[1].relative_to(Path(root).resolve()))
        _edit_facts(data, root, writer, task_ref.id, [rel])
    _refresh_tree(root, task_ref.record_path, path)
    return 0


def _stamp(entry):
    """[mtime_ns, size] of a tree_paths entry, ignoring git status; None (clean) for a path status doesn't list."""
    return entry and entry[:2]


def _unchanged_since(path, root, runs, before, after, partly_committed):
    """True when only this call's done checks touched `path`: its stamp chains from PreToolUse, through each
    check that wrote it, to PostToolUse, so nothing else did in between (D5). A path a commit took in part,
    still listed by status, is not: the commit delivered content done never checked."""
    if partly_committed:
        return False
    chain = [_stamp(before.get(path))]
    for wrote in runs:
        chain += [_stamp(entry) for entry in wrote.get(path, [])]
    chain.append(_stamp(after[path]) if path in after else facts._stamp(root, path))
    return all(chain[i] == chain[i + 1] for i in range(0, len(chain), 2))


def post_bash(data):
    context = _context(data)
    if not isinstance(context, tuple):
        return 0
    _, root, _, current, store = context
    pending_file = _pending_dir() / f"{data['tool_use_id']}.json"
    pending = _load(pending_file)
    if pending is None:
        return 0
    pending_file.unlink(missing_ok=True)
    writer, task = _writer(data), pending["task"]
    after = _snapshot(root, pending["record_path"])
    saved = _load(_tree_file(root))
    problems = []
    if task:
        changed, committed = _differing(pending["paths"], after["paths"]), []
        if after["head"] != pending["head"] and after["branch"] == pending["branch"]:
            diff = _git_required(root, "diff", "--name-only", "-z", pending["head"], after["head"])
            committed = [p for p in diff.split("\0") if p]
        run_facts = [f for f in store[pending["facts_before"]:] if f["kind"] == "run" and f["task"] == task]
        # the exception holds only when every done-command run started and ended at the call's own HEAD
        one_revision = all(f.get("heads") == [pending["head"]] * 2 for f in run_facts)
        wrote = [f.get("wrote", {}) for f in run_facts]
        _edit_facts(data, root, writer, task,
                    [p for p in set(changed + committed)
                     if not one_revision or not _unchanged_since(
                         p, root, wrote, pending["paths"], after["paths"], p in committed and p in after["paths"])])
        if saved and saved["branch"] == pending["branch"] and saved.get("task") == task:
            _edit_facts(data, root, "unattributed", task, _differing(saved["paths"], pending["paths"]))
            _record_facts(data, "unattributed", task, saved["record"], pending["record"], False)
        problems = _record_facts(data, writer, task, pending["record"], after["record"], False)
    if (current.id if current else None) != task:
        after = _snapshot(root, current.record_path if current else None)
    after.update(task=current.id if current else None)
    _save(_tree_file(root), after)
    if problems:
        print(f"floor: {task}: " + ", ".join(problems), file=sys.stderr)
        return 2
    return 0


def session_start(data):
    root = _toplevel(data["cwd"])
    if root is None:
        return 0
    try:
        if not facts.active(root).on:
            return 0
    except facts.Unreadable:
        pass  # still registers: the session's tokens count whatever the config says
    os.chdir(root)
    tokens.register(data)
    return 0


def main():
    data = json.load(sys.stdin)
    event = data.get("hook_event_name")
    try:
        if event == "SessionStart":
            return session_start(data)
        if event == "PreToolUse":
            return pre(data)
        if event == "PostToolUse":
            return post_file(data) if data["tool_name"] in FILE_TOOLS else post_bash(data)
        if event == "PostToolUseFailure":  # a failed command still ran; a failed file tool wrote nothing (JR3)
            return 0 if data["tool_name"] in FILE_TOOLS else post_bash(data)
    except Exception as e:  # fail closed before a call; after it, say what went unrecorded
        print(f"floor: no task: guard failed ({type(e).__name__}: {e})", file=sys.stderr)
        if event in ("PreToolUse", "PostToolUse", "PostToolUseFailure"):
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
