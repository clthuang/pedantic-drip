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
import tree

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
    """The repository's work tree top (a git dir's own work tree), or None for a directory in no repository or a
    bare one; a failed lookup inside one raises."""
    out = _git(directory, "rev-parse", "--show-toplevel")
    if out:
        return out.strip()
    if (_git(directory, "rev-parse", "--is-inside-git-dir") or "").strip() == "true":
        return _work_tree_of_git_dir(directory)
    here = Path(directory).absolute()
    if any((d / ".git").exists() for d in (here, *here.parents)):
        raise RuntimeError(f"repository lookup failed in {directory}")
    return None


def _work_tree_of_git_dir(directory):
    """The work tree a git dir belongs to, so a call inside it is judged as that tree's; None for a bare one."""
    if _git_required(directory, "rev-parse", "--is-bare-repository").strip() == "true":
        return None
    git_dir = Path(_git_required(directory, "rev-parse", "--absolute-git-dir").strip())
    configured = (_git(directory, "config", "core.worktree") or "").strip()
    if configured:
        tree = git_dir / configured
    elif (git_dir / "gitdir").is_file():  # a linked worktree's admin dir names the worktree's .git file
        tree = Path((git_dir / "gitdir").read_text().strip()).parent
    else:
        tree = git_dir.parent
    top = _git(tree, "rev-parse", "--show-toplevel") if tree.is_dir() else None
    own = _git(tree, "rev-parse", "--absolute-git-dir") if top else None
    if not own or Path(own.strip()).resolve() != git_dir.resolve():  # the tree found must be this git dir's
        raise RuntimeError(f"repository lookup failed in {directory}")
    return top.strip()


def _in_git_dir(path, root):
    """True when a file tool's target sits in a git dir, which holds no record and nothing observed (D5): the
    work tree's own .git, or a git dir outside the tree (a linked worktree's or a separate one). Any other target
    outside the tree raises, so the failure to observe it is reported."""
    target, top = facts._resolve(path)[1], Path(root).resolve()
    try:
        return target.relative_to(top).parts[:1] == (".git",)
    except ValueError:
        pass
    for git_dir in (_git_required(root, "rev-parse", "--absolute-git-dir"),
                    _git_required(root, "rev-parse", "--path-format=absolute", "--git-common-dir")):
        try:  # this repository's own git dirs; the common one holds a linked worktree's admin dirs
            target.relative_to(Path(git_dir.strip()).resolve())
            return True
        except ValueError:
            pass
    raise ValueError(f"{target} is outside the work tree {top} and in no git dir")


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


def _managed_pending(data, root):
    identity = json.dumps([data["session_id"], data["tool_use_id"]])
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    return facts._store_dir(root) / "pending" / f"managed-{key}.json"


def _queue_managed(data, task_ref, common, kind, *, has_results=False, **observation):
    observation.update(kind=kind, task=task_ref.id, root=task_ref.root, binding_branch=task_ref.branch,
                       record_path=str(task_ref.record_path), repository=common,
                       writer=_writer(data), tool=data["tool_name"], tool_input=data["tool_input"])
    with facts.locked(task_ref.root):
        if (facts.git_common_dir(task_ref.root) != common
                or facts.checkout(task_ref.root) != (task_ref.root, task_ref.branch)):
            raise facts.BindingUnreadable(task_ref.id, "task binding changed before observation")
        path = _managed_pending(data, task_ref.root)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raise facts.BindingUnreadable(task_ref.id, "tool observation is already pending")
        if has_results:
            observation["clean_commit"] = tree.clean_checkout_head(task_ref)
        facts.write_text_atomically(path, json.dumps(observation))


def _retire_managed(root, receipt):
    with facts.locked(root) as store:
        if receipt.is_current(store):
            receipt.path.unlink(missing_ok=True)


def _decode_managed_receipt(receipt):
    header = {"task": str, "root": str, "binding_branch": str, "record_path": str, "repository": str,
              "writer": str, "tool": str, "tool_input": dict}
    payloads = {
        "bash": (("Bash",), {"head": str, "branch": str, "paths": dict}),
        "record": (("Write", "Edit"), {"target": str, "versions": list, "after": str}),
        "edit": (FILE_TOOLS, {"target": str, "before": (str, type(None))}),
    }
    try:
        pending = json.loads(receipt.content, object_pairs_hook=tree._unique_keys)
        if not isinstance(pending, dict):
            raise ValueError("expected an observation object")
        kind = pending.get("kind")
        if not isinstance(kind, str) or kind not in payloads:
            raise ValueError("missing or unknown kind")
        tools, fields = payloads[kind]
        for field, expected in (header | fields).items():
            if field not in pending:
                raise ValueError(f"missing {field} field")
            value = pending[field]
            if not isinstance(value, expected) or (isinstance(value, str) and not value):
                raise ValueError(f"invalid {field} field")
        if pending["tool"] not in tools:
            raise ValueError("tool does not match kind")
        if kind == "bash" and not isinstance(pending["tool_input"].get("command"), str):
            raise ValueError("missing or invalid tool_input.command")
        if kind == "record":
            versions = pending["versions"]
            if len(versions) != 2 or not all(tree._nonnegative_int(version) for version in versions) or not versions[0]:
                raise ValueError("invalid versions field")
            commit = pending.get("clean_commit")
            if commit is not None and (not isinstance(commit, str) or not commit):
                raise ValueError("invalid clean_commit field")
        return pending
    except (ValueError, RecursionError) as e:
        raise facts.Unreadable(f"pending observation unreadable ({e})") from e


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


def _unrecorded(verdict):
    print(f"{verdict.message}. Tool outcome remains unrecorded.", file=sys.stderr)
    return 2


# ---- the events -------------------------------------------------------------------------------

def _target_checkout(data):
    """Resolve through the tool's target path before applying local Floor activation."""
    if data["tool_name"] == "Bash":
        directory = Path(data["cwd"])
    else:
        directory = facts._resolve(_target(data))[0]
    try:
        root = _toplevel(directory)
    except RuntimeError as e:
        # the nearest directory at or above holding .git decides, as floor-guard.sh finds it
        nearest = next((d for d in (Path(directory).absolute(), *Path(directory).absolute().parents)
                        if (d / ".git").exists()), None)
        if nearest is None:
            return None
        try:
            if not facts.active(nearest).on:
                return None
        except facts.Unreadable as unreadable:
            return _refusal(None, f"config: unreadable ({unreadable})")
        return _refusal(None, f"repository unreadable ({e})")
    if root is None:
        return None
    return directory, root


def _location(checkout):
    if checkout is None or isinstance(checkout, checks.Verdict):
        return checkout
    directory, root = checkout
    try:
        config = facts.active(root)
    except facts.Unreadable as e:
        return _refusal(None, f"config: unreadable ({e})")
    if not config.on:
        return None
    os.chdir(root)  # the facts store is this repository's
    return directory, root, config


def _bound_context(location):
    directory, root, config = location
    try:
        store = facts.read()
        task_ref = facts.active_task(root, config.artifacts_root)  # root, not directory: it may be a git dir
    except facts.BindingUnreadable as e:
        return checks.Verdict(False, e.task, None, str(e))
    except (facts.Unreadable, OSError) as e:
        return _refusal(None, f"facts store unreadable ({e})")
    return directory, root, config, task_ref, store


def _cd_landing(words, directory):
    """The directory a `cd` or `pushd` with one literal argument lands in, if it exists now; else None."""
    if words[0] not in ("cd", "pushd") or len(words) != 2:
        return None
    target = words[1]
    if target.startswith("-") or any(c in target for c in "$*?[`"):
        return None
    path = Path(directory) / os.path.expanduser(target)
    return path.resolve() if path.is_dir() else None


def _stays_out_of_other_tasks(landing, root):
    """D6: a landing in the call's own worktree, or in no git tree at all, changes no task."""
    top = _toplevel(landing)
    return top is None or Path(top).resolve() == Path(root).resolve()


def _mixes_task_change(command, cwd, root):
    """D6: bash reads $"..." as "..." (without a message catalog), the parser as $ then a quoted word: judge both."""
    return _judged_task_change(command, cwd, root) or ('$"' in command and _judged_task_change(command.replace('$"', '"'), cwd, root))


def _judged_task_change(command, cwd, root):
    parsed = shell._parse(command)
    if parsed is None:  # unreadable: a call that may change the task can't be told apart, so it is refused
        return shell.shows_task_change(shell.joined(command))
    wrappers = lambda w: (os.path.basename(w[0]) in shell.SHELLS and "-c" in w[1:]) or w[0] == "eval"
    # a task change spelled by a path or another case, or with a global other than -C and the read-safe ones, stays a
    # companion: neither a spelling nor a global earns an exemption
    others = [(w, t) for w, t in parsed if not wrappers(w) and not (shell._words_change_task(w) and w[0] == shell._named(w[0])
                                                                    and shell._safe_git_globals(w))]
    # `git worktree add` may create the directory a cd lands in as another worktree: it keeps every cd a task change
    adds_worktree = any((shell._git(w) or ("", []))[0] == "worktree" and (shell._git(w)[1][:1] == ["add"]) for w, _ in parsed)
    changing = False

    def walk(command, directory, reading):
        """D6: a static interpretation, not an execution: each cd resolves physically from the earlier ones in text order (eval carries its directory, a `bash -c` does not); returns where the text leaves the shell."""
        nonlocal changing
        for words, _ in shell._parse(command, nested=False, reading=reading):
            script = shell._script_of(words)
            if script is not None:
                landed = walk(script[0], directory, reading)
                directory = landed if script[1] else directory  # a `bash -c` cd stays in its own process
            elif shell._words_change_task(words):
                landing = None if adds_worktree else _cd_landing(words, directory)
                if landing is not None and _stays_out_of_other_tasks(landing, root):
                    directory = landing
                else:
                    changing = True
        return directory

    # the walk carries a directory from command to command, so each reading of a digit word walks alone (joined, an
    # eval's cd applies twice); the shells' reading counts too: zsh reads `cd sub 2 >f` as cd's two-argument form
    for reading in (False, True):
        walk(command, Path(cwd), reading)
    # a wrapper's or task change's own redirections are writes too: only /dev/null targets are harmless
    return changing and (not shell.plain_exemption_text(command)
                         or any(x != "/dev/null" for _, t in parsed for x in t)
                         or not all(shell._words_read_only(w) for w, _ in others))


def _pre_bash(data, root, task_ref, store):
    command = data["tool_input"]["command"]
    found = shell.merge_candidates(command, data["cwd"], repository=root)
    if isinstance(found, shell.Refused):
        return _refusal(task_ref, found.part)
    approved_merge = bool(found)
    for candidate in found:
        verdict = checks.merge_candidate(candidate, root)
        if verdict is None:
            approved_merge = False
        elif not verdict.ok:
            return verdict
    started = checks.start(task_ref)
    approved_merge = approved_merge and shell.merges_only(command)  # an approved merge needs no task on base
    if not started.ok and not approved_merge and not shell.read_only(command):
        return started
    if _mixes_task_change(command, data["cwd"], root):
        return _refusal(task_ref, "one task per call")
    if task_ref and task_ref.managed:
        if started.ok:
            common = facts.git_common_dir(root)
            _queue_managed(data, task_ref, common, "bash", **_snapshot(root, None))
        return None
    snapshot = _snapshot(root, task_ref.record_path if task_ref else None)
    snapshot.update(root=str(root), task=task_ref.id if task_ref else None, facts_before=len(store),
                    record_path=str(task_ref.record_path) if task_ref else None)
    _save(_pending_dir() / f"{data['tool_use_id']}.json", snapshot)
    return None


def _pre_file(data, directory, root, config, task_ref):
    if task_ref and task_ref.managed:
        return _pre_managed_file(data, task_ref)
    path = _target(data)
    if data["tool_name"] != "NotebookEdit" and not _in_git_dir(path, root) and facts.is_record(path, config.artifacts_root):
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


def _file_bytes(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _digest(path):
    content = _file_bytes(path)
    return hashlib.sha256(content).hexdigest() if content is not None else None


def _managed_target(data):
    path = facts._resolve(_target(data))[1]
    if path.is_symlink():
        raise tree.ObservationInvalid("managed file target is a symlink")
    return path


def _pre_managed_file(data, task_ref):
    try:
        common = facts.git_common_dir(task_ref.root)
        path = _managed_target(data)
        if not _in_git_dir(path, task_ref.root) and path == task_ref.record_path.resolve():
            tool = data["tool_name"]
            before = _file_bytes(path)
            old_text = before.decode("utf-8") if before is not None and tool == "Edit" else ""
            after = record.apply_edit(old_text, tool, data["tool_input"])
            versions, has_results = tree.prepare_record(task_ref, before, after, full_write=tool == "Write",
                                                        writer=_writer(data))
            _queue_managed(data, task_ref, common, "record", target=str(path), versions=versions, after=after,
                           has_results=has_results)
            return None
        verdict = checks.start(task_ref)
        if not verdict.ok:
            return verdict
        if facts.is_observed(path, task_ref.root, record_path=task_ref.record_path):
            _queue_managed(data, task_ref, common, "edit", target=str(path), before=_digest(path))
        return None
    except (facts.Unreadable, record.Unreadable, OSError, UnicodeError) as e:
        return _refusal(task_ref, str(e))


def _note_session_task(data, task_ref, store):
    """The first time a session calls into a task's tree: a session_task fact (the Readout's unknown-start gaps)."""
    if task_ref and not any(f["kind"] == "session_task" and f["session"] == data["session_id"] and f["task"] == task_ref.id
                            for f in store):
        facts.append({"kind": "session_task", "session": data["session_id"], "task": task_ref.id})


def pre(data):
    location = _location(_target_checkout(data))
    if location is None:
        return 0
    if isinstance(location, checks.Verdict):
        return _refuse(data, location)
    context = _bound_context(location)
    if isinstance(context, checks.Verdict):
        return _refuse(data, context)
    directory, root, config, task_ref, store = context
    try:
        facts.check_appendable()
        _note_session_task(data, task_ref, store)
    except (facts.Unreadable, OSError) as e:
        return _refuse(data, _refusal(task_ref, f"facts store unwritable ({e})"))
    if data["tool_name"] == "Bash":
        verdict = _pre_bash(data, root, task_ref, store)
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


def post_file(data, context):
    directory, root, config, task_ref, _ = context
    if task_ref is None or task_ref.managed:
        return 0
    path, writer = _target(data), _writer(data)
    if _in_git_dir(path, root):
        return 0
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


def _bash_changes(root, pending, after):
    changed, committed = _differing(pending["paths"], after["paths"]), []
    if after["head"] != pending["head"] and after["branch"] == pending["branch"]:
        diff = _git_required(root, "diff", "--name-only", "-z", pending["head"], after["head"])
        committed = [path for path in diff.split("\0") if path]
    return changed, committed


def post_bash(data, context):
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
    if task and not pending.get("managed") and not (current and current.id == task and current.managed):
        changed, committed = _bash_changes(root, pending, after)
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
        after = _snapshot(root, current.record_path if current and not current.managed else None)
    after.update(task=current.id if current else None)
    _save(_tree_file(root), after)
    if problems:
        print(f"floor: {task}: " + ", ".join(problems), file=sys.stderr)
        return 2
    return 0


def _post_managed(data, root, receipt, failed):
    pending = _decode_managed_receipt(receipt)
    task_ref = facts.TaskRef(pending["task"], Path(pending["record_path"]), pending["root"], True,
                             pending["binding_branch"])
    try:
        common = pending["repository"]
        if root != task_ref.root or facts.git_common_dir(root) != common:
            raise tree.ObservationInvalid("repository binding changed during observation")
        if (data["tool_name"] != pending["tool"] or data["tool_input"] != pending["tool_input"]
                or _writer(data) != pending["writer"]):
            raise tree.ObservationInvalid("tool observation does not match the admitted call")
        writer, session = pending["writer"], data["session_id"]
        kind = pending["kind"]
        if kind == "bash":
            after = _snapshot(root, None)
            if after["branch"] != pending["branch"] and shell.changes_task(data["tool_input"]["command"]):
                return 0, True
            changed, committed = _bash_changes(root, pending, after)
            paths = {path for path in changed + committed
                     if facts.is_observed(Path(root) / path, root, record_path=task_ref.record_path)}
            tree.observe_edits(task_ref, common, paths, writer, session, receipt)
        else:
            response = data.get("tool_response")
            successful = (not failed and response is not None
                          and not (isinstance(response, dict) and response.get("success") is False))
            if kind == "record" and not successful:
                return 0, True
            path = _managed_target(data)
            if str(path) != pending["target"]:
                raise tree.ObservationInvalid("file binding changed during observation")
            if kind == "record":
                tree.observe_record(task_ref, common, path, versions=pending["versions"], expected=pending["after"],
                                    writer=writer, session=session, receipt=receipt,
                                    admitted_commit=pending.get("clean_commit"))
            elif (kind == "edit" and _digest(path) != pending["before"]
                  and facts.is_observed(path, root, record_path=task_ref.record_path)):
                relative = str(path.relative_to(Path(root).resolve()))
                editor = writer if successful else "unattributed"
                tree.observe_edits(task_ref, common, {relative}, editor, session, receipt)
    except tree.ObservationInvalid as e:
        return _refuse(data, _refusal(task_ref, str(e))), True
    except (facts.Unreadable, record.Unreadable, OSError, UnicodeError) as e:
        return _refuse(data, _refusal(task_ref, str(e))), False
    return 0, True


def post(data, *, failed):
    file_tool = data["tool_name"] in FILE_TOOLS
    checkout = _target_checkout(data)
    if checkout is None:
        return 0
    if isinstance(checkout, checks.Verdict):
        return 0 if failed and file_tool else _unrecorded(checkout)
    _, root = checkout
    receipt = facts.PendingObservation.read(_managed_pending(data, root))
    if receipt is not None:
        os.chdir(root)
        code, terminal = _post_managed(data, root, receipt, failed)
        if terminal:
            _retire_managed(root, receipt)
        return code
    if failed and file_tool:
        return 0
    location = _location(checkout)
    if location is None:
        return 0
    if isinstance(location, checks.Verdict):
        return _unrecorded(location)
    context = _bound_context(location)
    if isinstance(context, checks.Verdict):
        return _unrecorded(context)
    return post_file(data, context) if file_tool else post_bash(data, context)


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
        if event in ("PostToolUse", "PostToolUseFailure"):
            return post(data, failed=event == "PostToolUseFailure")
    except Exception as e:  # fail closed before a call; after it, say what went unrecorded
        print(f"floor: no task: guard failed ({type(e).__name__}: {e})", file=sys.stderr)
        if event in ("PreToolUse", "PostToolUse", "PostToolUseFailure"):
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
