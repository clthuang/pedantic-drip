"""Non-creating project, checkout and Floor observations for Secretary."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

import pd_common as pd
import method_handoff as history
from method_handoff import facts, record, tree
import checks


class Hold(Exception):
    def __init__(self, message, owner="conductor"):
        super().__init__(message)
        self.owner = owner


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    proc = subprocess.run(["git", "--literal-pathspecs", *args], capture_output=True)
    if proc.returncode:
        raise Hold("Cannot establish Git " + args[0] + " in this checkout")
    return proc.stdout


def identity(path):
    path = Path(path).resolve(strict=True)
    stat = path.stat()
    return [str(path), stat.st_dev, stat.st_ino]


def checkout():
    os.environ.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    root, branch = facts.checkout(Path.cwd())
    os.chdir(root)
    head = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    return dict(repo=identity(facts.git_common_dir(root)), root=identity(root),
                gitdir=identity(git("rev-parse", "--absolute-git-dir").decode().rstrip("\n")),
                branch=branch, head=head)


def safe_path(name):
    p = Path(name)
    if (p.is_absolute() or ".." in p.parts or not p.parts or ".git" in p.parts
            or p.resolve() != p.absolute()):
        raise Hold("Expected an ordinary path in this checkout")
    return p


def fingerprint(paths):
    scope = sorted({str(safe_path(p)) for p in paths})
    if not scope:
        return {}
    staged = git("ls-files", "-s", "-z", "--", *scope)
    listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *scope)
    files = {os.fsdecode(p) for p in listed.split(b"\0") if p}
    files.update(p for p in scope if not Path(p).is_dir())
    working = {}
    for name in sorted(files):
        p = safe_path(name)
        if p.is_file():
            working[name] = [p.stat().st_mode, digest(p.read_bytes())]
        elif not p.exists():
            working[name] = None
        else:
            raise Hold("Cannot fingerprint non-file " + name)
    return dict(staged=digest(staged), working=working)


def tracked(head, paths):
    def table(data):
        found = {}
        for row in data.split(b"\0"):
            if row:
                meta, name = row.split(b"\t", 1)
                mode, middle, last = meta.decode().split()
                found[os.fsdecode(name)] = (mode, last if middle == "blob" else middle)
        return found
    index = table(git("ls-files", "-s", "-z", "--", *paths))
    committed = table(git("ls-tree", head, "-z", "--", *paths))
    for p in paths:
        p = safe_path(p)
        key = str(p)
        if key not in committed and key not in index and not p.exists():
            continue
        if (key not in committed or index.get(key) != committed[key] or not p.is_file()
                or git("hash-object", "--no-filters", "--", key).decode().strip() != committed[key][1]
                or bool(p.stat().st_mode & 0o111) != (committed[key][0] == "100755")):
            raise Hold("Reconcile uncommitted control " + key)


def inventory():
    config = safe_path(".claude/pd.local.md")
    if config.exists() and pd.split_frontmatter(config.read_text())[0] is None:
        raise Hold("Malformed project configuration")
    art = safe_path(pd.artifacts_dir(".", pd.load_config(".")))
    candidates = []
    for kind, name, path in pd.find_items(art):
        safe_path(path)
        if not path.exists():
            if (path.parent / "task.md").exists():
                continue
            meta = {}
        else:
            meta = pd.split_frontmatter(path.read_text())[0] or {}
        if kind != "workitem" and not meta:
            continue
        branch = meta.get("branch") or ("workitem/" + name if kind == "workitem" else "")
        candidates.append(dict(id=name, kind=kind, path=str(path), branch=branch,
                               status=meta.get("status"), mode=meta.get("mode"), origin=meta.get("origin"),
                               goal=meta.get("title") or name,
                               step=meta.get("phase") or kind))
    return candidates


def project_state(subject, basis):
    path = safe_path(subject["path"])
    work = subject["kind"] == "workitem"
    controls = [path, Path(".claude/pd.local.md")]
    if work:
        controls.append(path.parent / "log.md")
    tracked(basis["head"], controls)
    if not path.is_file() or (work and not controls[-1].is_file()):
        raise Hold("Missing project control or log for " + subject["id"])
    meta, body, _ = pd.split_frontmatter(path.read_text())
    if (not meta or meta.get("id") != subject["id"] or meta.get("type") != subject["kind"]
            or work and (not meta.get("branch") or meta.get("phase") not in pd.PHASES)):
        raise Hold("Malformed project control " + str(path))
    now = pd.sections(body).get("Now", "")
    if work and (not now.strip() or pd.blank_fences(body).splitlines().count("## Now") != 1):
        raise Hold("Missing or ambiguous ## Now in " + str(path))
    entries = pd.parse_log(*pd.log_text(subject["kind"], path))
    basis["controls"] = {str(p): digest(p.read_bytes()) for p in controls if p.is_file()}
    if meta.get("status") not in ("active", "draft"):
        raise Hold(f"{path} is {meta.get('status') or 'invalid'}")
    if re.search(r"\b(on hold|held|blocked|do not (?:resume|start|run|proceed)|awaiting approval)\b", now, re.I):
        raise Hold(f"{path}#Now has a hold")
    return now, entries


def direct(ref):
    path = safe_path(Path(ref.record_path).relative_to(Path.cwd()))
    raw = path.read_bytes()
    parsed = record.parse(history.task_text(raw))
    journal = facts._store_dir(ref.root) / facts.FACTS_NAME
    lock = journal.with_name(journal.name + ".lock")
    if journal.is_symlink() or lock.is_symlink():
        raise Hold("Restore the original Floor store", "parent")
    original = journal.read_bytes() if journal.exists() else None
    events = facts.read_file(journal)
    if (journal.read_bytes() if journal.exists() else None) != original:
        raise Hold("Floor history changed", "parent")
    selected = [(n, event) for n, event in enumerate(events) if event.get("task") == ref.id]
    if any(checks._capped(selected, c.name, c.command is not None) for c in parsed.checks):
        raise Hold("Freeze the capped check for independent assessment", "parent")
    return parsed, raw, dict(path=str(path), journal=digest(original) if original is not None else None,
                             lock=lock.exists())


def managed(ref):
    tree._require_canonical_branch(ref)
    snapshot = tree.read_roots(ref.root)[1][ref.id.split("/")[0]]
    nodes = snapshot["nodes"]
    node = nodes[ref.id]
    if any(tree.pending_cap(n) for n in nodes.values()):
        raise Hold("Freeze the capped task for independent assessment", "parent")
    children = {}
    for child in tree._live_children(nodes, ref.id):
        try:
            proof = tree._current_completion(ref.root, nodes, child)
        except facts.Unreadable:
            raise Hold("Refresh child proof " + child, "parent")
        children[child] = [proof["commit"], proof["version"], proof["work_version"]]
    if children:
        try:
            tree._checked_subtree(ref.root, nodes, ref.id, tree.checkout_head(ref.root))
        except facts.Unreadable as error:
            raise Hold("Reconcile the current assembly: " + str(error), "parent")
    raw = tree.record_projection(node).encode()
    return record.parse(node["record"], managed=True), raw, dict(
        revision=snapshot["revision"], children=children,
        registry=digest(json.dumps(snapshot, sort_keys=True).encode()))


def assignment(basis):
    try:
        cfg = facts.active(Path.cwd())
        if not cfg.on:
            raise Hold("Requires floor_checks: on and the assigned writer", "parent")
        ref = facts.active_task(Path.cwd(), cfg.artifacts_root)
        if not ref:
            raise Hold("No assigned task on this branch", "parent")
        parsed, raw, observation = managed(ref) if ref.managed else direct(ref)
        problems = record.start_problems(parsed) + record.log_problems(parsed) + record.check_problems(parsed)
        if problems:
            raise Hold("Correct assignment " + ", ".join(problems), "parent")
        stage = (pd.split_frontmatter(history.task_text(raw))[0] or {}).get("stage")
        example = any(before in parsed.why and after in parsed.why
                      for before, after in (history.pair(row.removeprefix("- ")) for row in parsed.dod))
        return dict(task=ref.id, example=example, writer="managed" if ref.managed else "direct",
                    record=digest(raw), branch=ref.branch, head=basis["head"],
                    stage=stage, status=parsed.status, **observation)
    except (facts.Unreadable, record.Unreadable, OSError, LookupError, ValueError, TypeError, AttributeError) as exc:
        raise Hold("Restore and recheck the same Floor writer: " + str(exc), "parent") from exc


def linked_obligations(subject, basis):
    task = basis["assignment"]["task"]
    reader = history.Reader(dict(item=subject["id"], task=task, at=basis["head"], live=False, draft=None))
    _, report = reader.run("read")
    if report["issues"]:
        issue = report["issues"][0]
        raise Hold(issue["where"] + " " + issue["action"], issue["owner"])
    if reader.events and list(reader.events.values())[-1]["basis"]["task"] != task:
        raise Hold("Project log transferred the assignment away from " + task, "parent")
    event = report["published"]["event"]
    if event and event["basis"]["record"] != basis["assignment"]["record"]:
        raise Hold("Refresh changed assignment and Method checkpoint", "parent")
    if report["proofDue"]:
        raise Hold("Project log proof due: " + str(report["proofDue"][0]), "parent")
