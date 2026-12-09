"""The shared registry of managed Floor task trees."""

import contextlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import facts
import record


ENROLLMENT_KEY = "pd.floorTaskTree"
REGISTRY_NAME = "task-trees.json"
REGISTRY_FORMAT = 1
RECORD_VERSION_FIELD = "floor_record_version"
WRITER_SECTIONS = {"Results", "Decision log", "Token use"}
REQUEST_FIELDS = {"revision", "operation", "source", "target", "reason"}
OPERATION_FIELDS = {
    "revise": {"record"},
    "narrow": {"record", "deferred"},
    "split-down": {"children"},
    "split-sideways": {"children"},
    "redesign": {"record"},
    "supersede": {"replacement"},
}


class OfflineRegistry(facts.Unreadable):
    """An unreadable store with no shared enrollment key."""


class ObservationInvalid(facts.Unreadable):
    """The observation can no longer apply to the admitted state."""


@dataclass(frozen=True)
class LeafCompletionInput:
    repository: str
    head: str
    dirty_paths: tuple[str, ...]
    node: dict


def _enrolled(directory):
    code, value = facts._git(directory, "config", "--local", "--null", "--get-all", ENROLLMENT_KEY)
    if code == 1 and not value:
        return False
    if code != 0:
        raise facts.Unreadable(f"cannot read shared Git key {ENROLLMENT_KEY}")
    if value != "on\0":
        raise facts.Unreadable(f"shared Git key {ENROLLMENT_KEY} must be unset or on")
    return True


def _unique_keys(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate field {key}")
        fields[key] = value
    return fields


def _nonnegative_int(value):
    return type(value) is int and value >= 0


def _chain(nodes, task_id, link="parent"):
    chain = []
    seen = set()
    while task_id is not None:
        if task_id in seen:
            raise ValueError(f"{link} cycle through {task_id}")
        chain.append(task_id)
        seen.add(task_id)
        task_id = nodes[task_id][link]
    return chain


def _validate_root(root_id, snapshot):
    if not (re.fullmatch(facts.ID, root_id) and isinstance(snapshot, dict)
            and _nonnegative_int(snapshot.get("revision")) and _nonnegative_int(snapshot.get("max_depth"))
            and isinstance(snapshot.get("nodes"), dict) and root_id in snapshot["nodes"]):
        raise ValueError(f"invalid root {root_id}")
    nodes = snapshot["nodes"]
    for task_id, node in nodes.items():
        if not (isinstance(node, dict) and {"parent", "replaced_by", "completion"} <= node.keys()
                and isinstance(node.get("record"), str)
                and _nonnegative_int(node.get("record_version")) and _nonnegative_int(node.get("work_version"))
                and isinstance(node.get("prior_records"), list) and isinstance(node.get("evidence"), list)
                and isinstance(node.get("prior_completions", []), list)
                and isinstance(node.get("check_rounds"), dict)
                and (node["completion"] is None or isinstance(node["completion"], dict))):
            raise ValueError(f"invalid node {task_id}")
        parent, replacement = node["parent"], node["replaced_by"]
        if task_id == root_id:
            if parent is not None or replacement is not None:
                raise ValueError(f"invalid canonical root node {root_id}")
        elif not (re.fullmatch(rf"{re.escape(root_id)}/{facts.SLUG}", task_id)
                  and isinstance(parent, str) and parent in nodes
                  and (replacement is None or isinstance(replacement, str) and replacement in nodes)):
            raise ValueError(f"invalid links for node {task_id}")
    for task_id, node in nodes.items():
        if len(_chain(nodes, task_id)) - 1 > snapshot["max_depth"]:
            raise ValueError(f"{task_id} exceeds the maximum depth")
        _chain(nodes, task_id, "replaced_by")
        if node["replaced_by"] is None and node["parent"] is not None:
            if nodes[node["parent"]]["replaced_by"] is not None:
                raise ValueError(f"live node {task_id} has a retired parent")


def _load(path, enrolled):
    try:
        if path.is_symlink():
            raise ValueError("the registry is a symlink")
        snapshot = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
        if not (isinstance(snapshot, dict) and type(snapshot.get("format")) is int
                and snapshot["format"] == REGISTRY_FORMAT and isinstance(snapshot.get("roots"), dict)):
            raise ValueError("invalid format or roots")
        for root_id, root in snapshot["roots"].items():
            _validate_root(root_id, root)
        return snapshot
    except FileNotFoundError as e:
        if enrolled:
            raise facts.Unreadable("task tree registry missing in enrolled repository") from e
        return None
    except PermissionError as e:
        error = facts.Unreadable if enrolled else OfflineRegistry
        raise error(f"task tree registry unreadable ({e})") from e
    except (OSError, ValueError, RecursionError) as e:
        raise facts.Unreadable(f"task tree registry unreadable ({e})") from e


@contextlib.contextmanager
def _locked_registry(directory):
    with facts.locked(directory) as store:
        path = store.with_name(REGISTRY_NAME)
        enrolled = _enrolled(directory)
        yield path, enrolled, _load(path, enrolled)


def read_roots(directory):
    path = facts._store_dir(directory) / REGISTRY_NAME
    enrolled = _enrolled(directory)
    snapshot = _load(path, enrolled)
    return enrolled, snapshot["roots"] if snapshot is not None else {}


def _publish(path, snapshot):
    facts.write_text_atomically(path, json.dumps(snapshot, indent=2) + "\n")


def enable(directory):
    with _locked_registry(directory) as (path, enrolled, snapshot):
        if enrolled:
            return
        if snapshot is None:
            _publish(path, {"format": REGISTRY_FORMAT, "roots": {}})
        code, _ = facts._git(directory, "config", "--local", ENROLLMENT_KEY, "on")
        if code != 0:
            raise facts.Unreadable(f"cannot set shared Git key {ENROLLMENT_KEY}")


def _new_node(text, parent=None):
    return {
        "parent": parent,
        "replaced_by": None,
        "record": text,
        "record_version": 1,
        "work_version": 0,
        "completion": None,
        "prior_records": [],
        "evidence": [],
        "check_rounds": {},
    }


def initialize(directory, max_depth, record_path):
    root, branch = facts.checkout(directory)
    task_id = facts.branch_task_id(branch)
    if not task_id or branch != f"workitem/{task_id}":
        raise facts.BindingUnreadable(branch, "tree init requires a canonical root branch (workitem/<id>)")
    if not _nonnegative_int(max_depth):
        raise facts.BindingUnreadable(task_id, "--max-depth must be a nonnegative integer")
    try:
        common = facts.git_common_dir(root)
        try:
            text = (Path(directory) / record_path).read_text(encoding="utf-8")
            parsed = record.parse(text)
        except (OSError, UnicodeError, record.Unreadable) as e:
            raise facts.Unreadable(f"initial record unreadable ({e})") from e
        if parsed.status != "open" or RECORD_VERSION_FIELD in facts._frontmatter(text):
            raise facts.Unreadable("initial record must be open without the reserved record version")
        with _locked_registry(root) as (path, enrolled, snapshot):
            if not enrolled:
                raise facts.Unreadable("run pd-floor tree enable before tree init")
            if task_id in snapshot["roots"]:
                raise facts.Unreadable("task tree already initialized")
            if facts.checkout(directory) != (root, branch) or facts.git_common_dir(root) != common:
                raise facts.Unreadable("canonical root binding changed before initialization")
            snapshot["roots"][task_id] = {
                "revision": 1,
                "max_depth": max_depth,
                "nodes": {task_id: _new_node(text)},
            }
            _publish(path, snapshot)
    except facts.Unreadable as e:
        raise facts.BindingUnreadable(task_id, str(e)) from e


def _read_request(path):
    try:
        request = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys)
    except (OSError, ValueError, RecursionError) as e:
        raise facts.Unreadable(f"tree request unreadable ({e})") from e
    if not isinstance(request, dict):
        raise facts.Unreadable("tree request must be an object")
    operation = request.get("operation")
    if not isinstance(operation, str) or operation not in OPERATION_FIELDS:
        raise facts.Unreadable(f"unknown tree operation {operation!r}")
    expected = REQUEST_FIELDS | OPERATION_FIELDS[operation]
    if extra := request.keys() - expected:
        raise facts.Unreadable(f"unexpected {operation} fields: {', '.join(sorted(extra))}")
    if missing := expected - request.keys():
        raise facts.Unreadable(f"missing {operation} fields: {', '.join(sorted(missing))}")
    if not _nonnegative_int(request["revision"]):
        raise facts.Unreadable("tree revision must be a nonnegative integer")
    text_fields = ("source", "target", "reason")
    if operation == "narrow":
        text_fields += ("deferred",)
    for field in text_fields:
        if not isinstance(request[field], str) or not request[field].strip():
            raise facts.Unreadable(f"{operation} requires nonempty {field} text")
    return request


def _sections(text):
    return re.split(r"(?m)(?=^## )", text)


def _heading(section):
    return section.partition("\n")[0][3:].strip() if section.startswith("## ") else ""


def _contract(text, previous=""):
    """Copy the proposed contract and retain history only from the accepted record."""
    if not isinstance(text, str):
        raise facts.Unreadable("new record must be Markdown text")
    parsed = record.parse(text)
    if parsed.status != "open" or RECORD_VERSION_FIELD in facts._frontmatter(text):
        raise facts.Unreadable("new record must be open without the reserved record version")
    proposed = _sections(text)
    history = [section for section in _sections(previous) if _heading(section) in WRITER_SECTIONS]
    names = {_heading(section) for section in history}
    for section in proposed:
        name = _heading(section)
        if name in WRITER_SECTIONS and name not in names:
            history.append(section.partition("\n")[0] + "\n\n")
            names.add(name)
    contract = [section for section in proposed if _heading(section) not in WRITER_SECTIONS]
    return "".join(section if section.endswith("\n") else section + "\n" for section in contract + history)


def _append_entry(text, kind, message):
    now = datetime.now().astimezone()
    offset = now.strftime("%z")
    message = "\n  ".join(message.splitlines())
    entry = f"- {now:%Y-%m-%d %H:%M}{offset[:3]}:{offset[3:]} {kind}: {message}"
    sections = _sections(text)
    for index in reversed(range(len(sections))):
        old = sections[index]
        if _heading(old) == "Decision log":
            body = old.rstrip("\n")
            trailing = "\n" * max(1, len(old) - len(body))
            sections[index] = body + "\n" + entry + trailing
            return "".join(sections)
    return text.rstrip("\n") + "\n\n## Decision log\n" + entry + "\n"


def _allocated_nodes(root_id, nodes, proposed, parent):
    allocated = {}
    for candidate in proposed:
        if not isinstance(candidate, dict) or candidate.keys() != {"id", "record"}:
            raise facts.Unreadable("each new task needs exactly id and record")
        task_id = candidate["id"]
        if not isinstance(task_id, str):
            raise facts.Unreadable("new task ID must be text")
        if task_id in nodes or task_id in allocated:
            raise facts.Unreadable(f"task {task_id} is already allocated")
        if not re.fullmatch(rf"{re.escape(root_id)}/{facts.SLUG}", task_id):
            raise facts.Unreadable(f"new task {task_id!r} must belong to {root_id}")
        allocated[task_id] = _new_node(_contract(candidate["record"]), parent)
    return allocated


def _reopen(nodes, target):
    reopened = []
    for task_id in _chain(nodes, target):
        node = nodes[task_id]
        was_done = record.parse(node["record"]).status == "done"
        if node["completion"] is not None or was_done:
            reopened.append(task_id)
        if node["completion"] is not None:
            node.setdefault("prior_completions", []).append(node["completion"])
            node["completion"] = None
        if was_done:
            node["record"] = record.set_status(node["record"], "open")
        node["work_version"] += 1
    return reopened


def _version_record(node, old_text):
    if old_text != node["record"]:
        if old_text not in node["prior_records"]:
            node["prior_records"].append(old_text)
        node["record_version"] += 1


def _apply_operation(root_id, snapshot, request):
    nodes = snapshot["nodes"]
    source, target = request["source"], request["target"]
    for task_id in (source, target):
        if task_id not in nodes or nodes[task_id]["replaced_by"] is not None:
            raise facts.Unreadable(f"unknown or retired task {task_id}")
    previous = {task_id: node["record"] for task_id, node in nodes.items()}
    operation = request["operation"]
    entries = [f"{operation} {source} -> {target}", request["reason"]]
    log_kind, log_target = "decision", target
    refusal = None

    if operation in ("split-down", "split-sideways"):
        parent = source if operation == "split-down" else nodes[source]["parent"]
        if parent is None:
            raise facts.Unreadable("a root cannot split sideways")
        if target != parent:
            raise facts.Unreadable(f"{operation} requires target parent {parent}")
        children = request["children"]
        if not isinstance(children, list) or len(children) < 2:
            raise facts.Unreadable(f"{operation} requires at least two children")
        allocated = _allocated_nodes(root_id, nodes, children, parent)
        if len(_chain(nodes, parent)) > snapshot["max_depth"]:
            refusal = f"split would exceed the maximum depth {snapshot['max_depth']}"
            entries.append(refusal)
            log_kind, log_target = "escalation", source
        else:
            nodes.update(allocated)
            entries.append("Children " + ", ".join(allocated))
            log_kind = "split"
    elif operation == "supersede":
        old_node = nodes[source]
        parent = old_node["parent"]
        if parent is None or target != source:
            raise facts.Unreadable("supersede requires its non-root source as target")
        allocated = _allocated_nodes(root_id, nodes, [request["replacement"]], parent)
        replacement = next(iter(allocated))
        old_node["replaced_by"] = replacement
        moved = []
        for child_id, child in nodes.items():
            if child["parent"] == source and child["replaced_by"] is None:
                child["parent"] = replacement
                moved.append(child_id)
        nodes.update(allocated)
        entries.append(f"Replacement {replacement}")
        if moved:
            entries.append("Moved children " + ", ".join(moved))
    else:
        if operation == "redesign":
            if target not in _chain(nodes, source):
                raise facts.Unreadable("redesign requires its source or an ancestor as target")
        elif target != source:
            raise facts.Unreadable(f"{operation} requires its source as target")
        node = nodes[target]
        replacement = _contract(request["record"], node["record"])
        node["record"] = replacement
        if operation == "narrow":
            entries.append("Deferred scope " + request["deferred"])

    if refusal is None:
        reopened = _reopen(nodes, target)
        if reopened:
            entries.append("Reopened " + ", ".join(reopened))
    # The record parser reads the first line. Multiline user text continues the same entry.
    summary, continuation = [], []
    for part in entries:
        if part.splitlines() == [part]:
            summary.append(part)
        else:
            continuation.append(part)
    message = "\n".join((". ".join(summary), *continuation))
    node = nodes[log_target]
    node["record"] = _append_entry(node["record"], log_kind, message)
    for task_id, old_text in previous.items():
        _version_record(nodes[task_id], old_text)
    return refusal


def apply(directory, request_path):
    root, branch = facts.checkout(directory)
    child = facts.CHILD_BRANCH.fullmatch(branch)
    selected = "/".join(child.groups()) if child else facts.branch_task_id(branch)
    task_ref = facts.active_task(root, facts.active(root).artifacts_root)
    if task_ref is None or not task_ref.managed:
        raise facts.BindingUnreadable(task_ref.id if task_ref else branch, "tree apply requires a managed task")
    task_id = task_ref.id
    if task_id != selected or task_ref.root != root:
        raise facts.BindingUnreadable(task_id, "task binding changed before the tree operation could start")
    root_id = task_id.partition("/")[0]
    try:
        common = facts.git_common_dir(root)
        request = _read_request(Path(directory) / request_path)
        if request["source"] != task_id:
            raise facts.Unreadable(f"request source {request['source']} differs from the active task {task_id}")
        with _locked_registry(root) as (path, _, document):
            if document is None or root_id not in document["roots"]:
                raise facts.Unreadable(f"run pd-floor tree init on workitem/{root_id}")
            snapshot = document["roots"][root_id]
            revision = snapshot["revision"]
            if request["revision"] != revision:
                raise facts.Unreadable(f"stale tree revision {request['revision']}, current revision is {revision}")
            refusal = _apply_operation(root_id, snapshot, request)
            snapshot["revision"] += 1
            _validate_root(root_id, snapshot)
            if facts.checkout(directory) != (root, branch) or facts.git_common_dir(root) != common:
                raise facts.Unreadable("task binding changed before the tree operation could publish")
            _publish(path, document)
            if refusal is not None:
                raise facts.Unreadable(f"{refusal}. Recorded an escalation")
    except (facts.Unreadable, record.Unreadable, ValueError) as e:
        raise facts.BindingUnreadable(task_id, str(e)) from e


def _tree_for_task(roots, task_id):
    root_id = task_id.partition("/")[0]
    snapshot = roots.get(root_id)
    if snapshot is None:
        raise facts.Unreadable(f"run pd-floor tree init on workitem/{root_id}")
    node = snapshot["nodes"].get(task_id)
    if node is None or node["replaced_by"] is not None:
        raise facts.Unreadable("unknown or retired managed task")
    return snapshot


def bound_tree(task_ref):
    _, roots = read_roots(task_ref.root)
    return _tree_for_task(roots, task_ref.id)


def record_projection(node):
    lines = node["record"].split("\n")
    lines.insert(lines.index("---", 1), f"{RECORD_VERSION_FIELD}: {node['record_version']}")
    return "\n".join(lines)


def _canonical_record(projection, version):
    lines = projection.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        raise facts.Unreadable("record projection has no frontmatter")
    end = lines.index("---", 1)
    markers = [index for index in range(1, end)
               if lines[index].partition(":")[0].strip() == RECORD_VERSION_FIELD]
    if len(markers) != 1 or lines[markers[0]] != f"{RECORD_VERSION_FIELD}: {version}":
        raise facts.Unreadable("record projection has the wrong version")
    del lines[markers[0]]
    return "\n".join(lines)


def _section_lines(text, heading):
    return [line for block in _sections(text) if _heading(block) == heading
            for line in block.partition("\n")[2].strip("\n").splitlines()]


def _record_changes(before, after):
    old, new = record.parse(before), record.parse(after)
    if new.status not in ("open", "done") or (new.status == "done" and old.status != "done"):
        raise facts.Unreadable("the managed done check owns completion")
    for heading in ("Results", "Decision log"):
        history = _section_lines(before, heading)
        proposed = _section_lines(after, heading)
        if proposed[:len(history)] != history:
            raise facts.Unreadable(f"{heading} is append-only")
        if heading == "Decision log":
            first_added = next((line for line in proposed[len(history):] if line.strip()), None)
            if first_added is not None and record.ENTRY_LINE.fullmatch(first_added) is None:
                raise facts.Unreadable("Decision log additions must begin a new entry")
    if _section_lines(before, "Token use") != _section_lines(after, "Token use"):
        raise facts.Unreadable("the managed writer owns Token use")
    if any(section in ("results", "log") for section, _ in new.malformed):
        raise facts.Unreadable("malformed result or decision log entry")
    entries = new.log[len(old.log):]
    if any(entry.kind != "decision" for entry in entries):
        raise facts.Unreadable("the managed writer owns structural and cap entries")
    reopened = ((old.status == "done" and new.status == "open")
                or (old.why, old.dod, old.checks) != (new.why, new.dod, new.checks))
    return new.results[len(old.results):], entries, reopened


def prepare_record(task_ref, before, after, *, full_write):
    node = bound_tree(task_ref)["nodes"][task_ref.id]
    current = record_projection(node)
    versions = node["record_version"], node["work_version"]
    if full_write and after == current:
        return versions, False
    if before != current.encode("utf-8"):
        raise facts.Unreadable("stale record projection. Write the current projection first")
    canonical = _canonical_record(after, node["record_version"])
    results, _, _ = _record_changes(node["record"], canonical)
    return versions, bool(results)


def _check_binding(task_ref, common, *, same_branch):
    if facts.git_common_dir(task_ref.root) != common:
        raise ObservationInvalid("repository binding changed during observation")
    if same_branch:
        if facts.checkout(task_ref.root) != (task_ref.root, task_ref.branch):
            raise ObservationInvalid("task binding changed during record write")
        config = facts.active(task_ref.root)
        if facts.active_task(task_ref.root, config.artifacts_root) != task_ref:
            raise ObservationInvalid("task binding changed during record write")


@contextlib.contextmanager
def _locked_task(task_ref, common, *, same_branch):
    with _locked_registry(task_ref.root) as (path, _, document):
        roots = document["roots"] if document is not None else {}
        try:
            snapshot = _tree_for_task(roots, task_ref.id)
        except facts.Unreadable as e:
            raise ObservationInvalid(str(e)) from e
        _check_binding(task_ref, common, same_branch=same_branch)
        yield path, document, snapshot


def checkout_head(root):
    """Read the full commit ID, with a failed read treated as unreadable."""
    code, out = facts._git(root, "rev-parse", "HEAD")
    if code != 0 or not out.strip():
        raise facts.Unreadable(f"git rev-parse HEAD failed in {root}")
    return out.strip()


def _checkout_state(task_ref):
    head = checkout_head(task_ref.root)
    paths = facts.tree_paths(task_ref.root)
    if checkout_head(task_ref.root) != head:
        raise facts.Unreadable("HEAD changed while reading the checkout")
    projection = task_ref.record_path
    relative = str(projection.relative_to(task_ref.root)) if projection.is_relative_to(task_ref.root) else None
    dirty_paths = tuple(sorted(path for path, (_, _, status) in paths.items()
                               if path != relative or status not in (" M", "??")))
    return head, dirty_paths


def clean_checkout_head(task_ref):
    head, dirty_paths = _checkout_state(task_ref)
    return head if not dirty_paths else None


def _leaf_completion_input(task_ref, common, snapshot):
    task_id = task_ref.id
    canonical = f"floor/{task_id}" if "/" in task_id else f"workitem/{task_id}"
    if task_ref.branch != canonical:
        raise facts.Unreadable(f"completion requires canonical branch {canonical}")
    nodes = snapshot["nodes"]
    if any(node["parent"] == task_id and node["replaced_by"] is None for node in nodes.values()):
        raise facts.Unreadable("live children require integration proof")
    head, dirty_paths = _checkout_state(task_ref)
    _check_binding(task_ref, common, same_branch=True)
    return LeafCompletionInput(common, head, dirty_paths, nodes[task_id])


def leaf_completion_input(task_ref):
    common = facts.git_common_dir(task_ref.root)
    with _locked_task(task_ref, common, same_branch=True) as (_, _, snapshot):
        return _leaf_completion_input(task_ref, common, snapshot)


def complete_leaf(task_ref, expected):
    common = expected.repository
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        current = _leaf_completion_input(task_ref, common, snapshot)
        if current != expected or current.dirty_paths:
            raise facts.Unreadable("clean completion basis changed before publication")
        node = current.node
        completion = node["completion"]
        work_version = node["work_version"]
        if completion is not None and (completion["commit"], completion["work_version"]) == (current.head, work_version):
            return
        history = node.get("prior_completions", [])
        if completion is not None:
            history.append(completion)
            node["prior_completions"] = history
        version = history[-1]["version"] + 1 if history else 1
        node["completion"] = {"commit": current.head, "work_version": work_version, "version": version}
        previous = node["record"]
        node["record"] = record.set_status(previous, "done")
        _version_record(node, previous)
        snapshot["revision"] += 1
        _publish(path, document)


def _already_observed(node, observation):
    return any(fact.get("observation") == observation for fact in node["evidence"])


def _required_result_failed(canonical, results):
    latest = {result.check: result.verdict for result in results}
    return any(check.command is None and latest.get(check.name) == "fail" for check in record.parse(canonical).checks)


def _record_update(snapshot, task_id, canonical, writer, session, *, observation=None, admitted_work_version=None):
    nodes = snapshot["nodes"]
    node = nodes[task_id]
    before = node["record"]
    if before == canonical:
        return False
    results, entries, reopened = _record_changes(before, canonical)
    if results and admitted_work_version is not None and node["work_version"] != admitted_work_version:
        raise ObservationInvalid("stale work version at result observation")
    if not reopened and node["completion"] is not None and results:
        reopened = _required_result_failed(canonical, results)
    affected = _chain(nodes, task_id) if reopened else [task_id]
    previous = {key: nodes[key]["record"] for key in affected}
    node["record"] = canonical
    if reopened:
        _reopen(nodes, task_id)
    for key, old in previous.items():
        _version_record(nodes[key], old)
    observed = {"kind": "write", "task": task_id, "writer": writer, "session": session, "counts": True,
                "work_version": node["work_version"], "record_version": node["record_version"]}
    if observation is not None:
        observed["observation"] = observation
    node["evidence"].extend({**observed, "what": "result", "check": result.check, "verdict": result.verdict,
                             "note": result.note, "entry_kind": None} for result in results)
    node["evidence"].extend({**observed, "what": "entry", "check": None, "verdict": None,
                             "entry_kind": entry.kind, "text": entry.text} for entry in entries)
    if observation is not None and not (results or entries):
        node["evidence"].append({**observed, "kind": "record"})
    snapshot["revision"] += 1
    return True


def _check_record_bytes(task_ref, target, expected):
    if task_ref.record_path.resolve() != target or target.resolve() != target:
        raise ObservationInvalid("record file binding changed during observation")
    try:
        actual = target.read_bytes()
    except FileNotFoundError as e:
        raise ObservationInvalid("record content missing after the observed tool write") from e
    if actual != expected.encode("utf-8"):
        raise ObservationInvalid("record content differs from the observed tool write")


def _require_pending_observation(path, receipt):
    if not receipt.is_current(path):
        raise ObservationInvalid("pending observation was retired or replaced")


def _bind_record_results(task_ref, evidence, *, admitted_commit=None):
    results = [event for event in evidence if event.get("what") == "result"]
    if results:
        head = clean_checkout_head(task_ref)
        if head is not None and (admitted_commit is None or admitted_commit == head):
            for result in results:
                result["commit"] = head


def observe_record(task_ref, common, target, *, versions, expected, writer, session, receipt, admitted_commit):
    record_version, work_version = versions
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        node = snapshot["nodes"][task_ref.id]
        observation = receipt.path.stem
        if _already_observed(node, observation):
            return
        _require_pending_observation(path, receipt)
        if node["record_version"] != record_version:
            raise ObservationInvalid("stale record version at observation")
        _check_record_bytes(task_ref, target, expected)
        evidence_start = len(node["evidence"])
        try:
            canonical = _canonical_record(expected, record_version)
            changed = _record_update(snapshot, task_ref.id, canonical, writer, session,
                                     observation=observation, admitted_work_version=work_version)
        except (facts.Unreadable, record.Unreadable) as e:
            raise ObservationInvalid(str(e)) from e
        if changed:
            if admitted_commit is not None:
                _bind_record_results(task_ref, node["evidence"][evidence_start:], admitted_commit=admitted_commit)
            _check_binding(task_ref, common, same_branch=True)
            _check_record_bytes(task_ref, target, expected)
            _publish(path, document)


def owner_record_write(task_ref, update):
    common = facts.git_common_dir(task_ref.root)
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        node = snapshot["nodes"][task_ref.id]
        canonical = update(node["record"])
        evidence_start = len(node["evidence"])
        if _record_update(snapshot, task_ref.id, canonical, "owner", None):
            _bind_record_results(task_ref, node["evidence"][evidence_start:])
            _check_binding(task_ref, common, same_branch=True)
            _publish(path, document)


def observe_edits(task_ref, common, paths, writer, session, receipt):
    if not paths:
        return
    with _locked_task(task_ref, common, same_branch=False) as (path, document, snapshot):
        nodes = snapshot["nodes"]
        node = nodes[task_ref.id]
        observation = receipt.path.stem
        if _already_observed(node, observation):
            return
        _require_pending_observation(path, receipt)
        previous = {key: nodes[key]["record"] for key in _chain(nodes, task_ref.id)}
        _reopen(nodes, task_ref.id)
        for key, old in previous.items():
            _version_record(nodes[key], old)
        node["evidence"].extend({"kind": "edit", "task": task_ref.id, "path": changed,
                                 "agent": writer, "session": session, "work_version": node["work_version"],
                                 "observation": observation}
                                for changed in sorted(paths))
        snapshot["revision"] += 1
        _check_binding(task_ref, common, same_branch=False)
        _publish(path, document)
