"""The shared registry of managed Floor task trees."""

import contextlib
import fcntl
import json
import re
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import facts
import record
import tokens


ENROLLMENT_KEY = "pd.floorTaskTree"
REGISTRY_NAME = "task-trees.json"
REGISTRY_FORMAT = 1
RECORD_VERSION_FIELD = "floor_record_version"
CAP_ROUNDS = 3
MANAGED_CAP_PART = "cap pending: a current freeze receipt is required"
FREEZE_TRAILER = "Floor-Tree-Freeze"
FULL_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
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
class CompletionInput:
    repository: str
    head: str
    dirty_paths: tuple[str, ...]
    node: dict
    integrations: dict
    executors: frozenset[str]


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


def _full_oid(value):
    return isinstance(value, str) and FULL_OID.fullmatch(value) is not None


def _validate_check_rounds(task, rounds):
    pending = False
    for check, state in rounds.items():
        if not (isinstance(state, dict) and _nonnegative_int(state.get("round"))
                and _nonnegative_int(state.get("consecutive_failures"))
                and state["consecutive_failures"] <= min(state["round"], CAP_ROUNDS)
                and "pending_cap" in state and isinstance(state.get("freeze_receipts"), list)):
            raise ValueError(f"invalid check rounds for {task} {check}")
        for receipt in state["freeze_receipts"]:
            if not (isinstance(receipt, dict) and receipt.get("task") == task and receipt.get("check") == check
                    and _full_oid(receipt.get("commit")) and _nonnegative_int(receipt.get("round"))
                    and receipt["round"] <= state["round"] and _nonnegative_int(receipt.get("revision"))
                    and receipt.get("issued_revision") == receipt["revision"] + 1
                    and "consumed_revision" in receipt
                    and (receipt["consumed_revision"] is None or _nonnegative_int(receipt["consumed_revision"]))):
                raise ValueError(f"invalid freeze receipt for {task} {check}")
        cap = state["pending_cap"]
        if cap is None and state["consecutive_failures"] < CAP_ROUNDS:
            continue
        if not (not pending and isinstance(cap, dict) and cap.get("task") == task and cap.get("check") == check
                and cap.get("round") == state["round"] and state["consecutive_failures"] == CAP_ROUNDS
                and "freeze_commit" in cap and (cap["freeze_commit"] is None or any(
                    item["commit"] == cap["freeze_commit"] and item["round"] == state["round"]
                    and item["consumed_revision"] is None for item in state["freeze_receipts"]))):
            raise ValueError(f"invalid pending cap for {task} {check}")
        pending = True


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
        _validate_check_rounds(task_id, node["check_rounds"])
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
            parsed = record.parse(text, managed=True)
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
    if extra := request.keys() - expected - {"freeze_commit"}:
        raise facts.Unreadable(f"unexpected {operation} fields: {', '.join(sorted(extra))}")
    if missing := expected - request.keys():
        raise facts.Unreadable(f"missing {operation} fields: {', '.join(sorted(missing))}")
    if not _nonnegative_int(request["revision"]):
        raise facts.Unreadable("tree revision must be a nonnegative integer")
    if "freeze_commit" in request and not _full_oid(request["freeze_commit"]):
        raise facts.Unreadable("freeze_commit must be a full Git commit OID")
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
    parsed = record.parse(text, managed=True)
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
        was_done = record.parse(node["record"], managed=True).status == "done"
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


def _issued_receipt(node, commit):
    return next((receipt for state in node["check_rounds"].values() for receipt in state["freeze_receipts"]
                 if receipt["commit"] == commit), None)


def _operation_freeze(task_ref, snapshot, request):
    nodes = snapshot["nodes"]
    source, target = request["source"], request["target"]
    affected = {source, target}
    if request["operation"] == "supersede" and nodes[source]["parent"] is not None:
        affected.add(nodes[source]["parent"])
        affected.update(task for task, node in nodes.items()
                        if node["parent"] == source and node["replaced_by"] is None)
    commit = request.get("freeze_commit")
    receipt = _issued_receipt(nodes[source], commit) if commit else None
    if receipt is not None and receipt["consumed_revision"] is not None:
        raise facts.Unreadable("freeze receipt already consumed")
    caps = [cap for task in sorted(affected) if (cap := pending_cap(nodes[task])) is not None]
    if not caps:
        if commit is not None:
            raise facts.Unreadable("no pending cap for the supplied freeze receipt")
        return None
    if len(caps) != 1:
        raise facts.Unreadable("operation affects competing pending caps")
    cap = caps[0]
    if cap["task"] != source:
        raise facts.Unreadable(f"capped task must be the source ({cap['task']})")
    if receipt is None or cap["freeze_commit"] != commit:
        raise facts.Unreadable(f"{cap['check']}: {MANAGED_CAP_PART}")
    if receipt["issued_revision"] != snapshot["revision"]:
        raise facts.Unreadable("stale freeze revision")
    _require_canonical_branch(task_ref)
    if checkout_head(task_ref.root) != commit:
        raise facts.Unreadable("stale freeze head")
    return receipt


def _apply_operation(root_id, snapshot, request, task_ref):
    nodes = snapshot["nodes"]
    source, target = request["source"], request["target"]
    for task_id in (source, target):
        if task_id not in nodes or nodes[task_id]["replaced_by"] is not None:
            raise facts.Unreadable(f"unknown or retired task {task_id}")
    freeze = _operation_freeze(task_ref, snapshot, request)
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
        if freeze is not None:
            state = nodes[source]["check_rounds"][freeze["check"]]
            state["pending_cap"] = None
            state["consecutive_failures"] = 0
            freeze["consumed_revision"] = snapshot["revision"] + 1
            entries.append(f"Freeze {freeze['commit']} for {source} check {freeze['check']} "
                           f"round {freeze['round']} revision {freeze['revision']}")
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
    return refusal, freeze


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
            refusal, freeze = _apply_operation(root_id, snapshot, request, task_ref)
            snapshot["revision"] += 1
            _validate_root(root_id, snapshot)
            if facts.checkout(directory) != (root, branch) or facts.git_common_dir(root) != common:
                raise facts.Unreadable("task binding changed before the tree operation could publish")
            if freeze is not None and checkout_head(root) != freeze["commit"]:
                raise facts.Unreadable("stale freeze head before publication")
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


def _token_use_sections(text):
    return [block.rstrip("\n") for block in _sections(text) if _heading(block) == "Token use"]


def _record_changes(before, after):
    repaired_status = False
    try:
        old = record.parse(before, managed=True)
    except record.InvalidManagedStatus:
        old = record.parse(before)
        repaired_status = True
    new = record.parse(after, managed=True)
    if new.status == "done" and (repaired_status or old.status != "done"):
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
    if _token_use_sections(before) != _token_use_sections(after):
        raise facts.Unreadable("the managed writer owns Token use")
    if any(section in ("results", "log") for section, _ in new.malformed):
        raise facts.Unreadable("malformed result or decision log entry")
    entries = new.log[len(old.log):]
    if any(entry.kind != "decision" for entry in entries):
        raise facts.Unreadable("the managed writer owns structural and cap entries")
    checks_changed = old.checks != new.checks
    if not checks_changed and any(section == "checks" for section, _ in old.malformed + new.malformed):
        checks_changed = _section_lines(before, "Checks") != _section_lines(after, "Checks")
    reopened = (repaired_status or (old.status == "done" and new.status == "open")
                or (old.why, old.dod) != (new.why, new.dod) or checks_changed)
    return new, new.results[len(old.results):], entries, reopened


def prepare_record(task_ref, before, after, *, full_write, writer):
    snapshot = bound_tree(task_ref)
    node = snapshot["nodes"][task_ref.id]
    current = record_projection(node)
    versions = node["record_version"], node["work_version"]
    if full_write and after == current:
        return versions, False
    _require_uncapped(node)
    if before != current.encode("utf-8"):
        raise facts.Unreadable("stale record projection. Write the current projection first")
    canonical = _canonical_record(after, node["record_version"])
    rec, results, _, reopened = _record_changes(node["record"], canonical)
    if results:
        _recorded_integration_proofs(task_ref, snapshot, rec, results, writer, reopened)
        preview = {**node, "check_rounds": deepcopy(node["check_rounds"])}
        _record_result_rounds(preview, task_ref.id, rec, results, writer)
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


def _usage_lineage(nodes, task):
    children, predecessors = {}, {}
    for member, node in nodes.items():
        children.setdefault(node["parent"], []).append(member)
        if node["replaced_by"] is not None:
            predecessors.setdefault(node["replaced_by"], []).append(member)

    live = {task}
    pending = [task]
    while pending:
        live_children = [child for child in children.get(pending.pop(), ()) if nodes[child]["replaced_by"] is None]
        live.update(live_children)
        pending.extend(live_children)

    spent = set()
    pending = [task]
    while pending:
        member = pending.pop()
        if member in spent:
            continue
        spent.add(member)
        pending.extend(children.get(member, ()))
        pending.extend(predecessors.get(member, ()))
    return live, spent


def write_token_use(task_ref):
    """Measure and publish the canonical usage section within one repository transaction."""
    common = facts.git_common_dir(task_ref.root)
    task = task_ref.id
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        nodes = snapshot["nodes"]
        live, spent = _usage_lineage(nodes, task)
        lines = tokens.managed_section(path.with_name(facts.FACTS_NAME), task, live, spent)
        section = "\n".join(lines)
        node = nodes[task]
        previous = node["record"]
        measured = tokens._replace_section(previous, lines, managed=True)
        if measured == previous:
            return section, False
        if any(pending_cap(member) for member in nodes.values()):
            return section, True
        _check_binding(task_ref, common, same_branch=True)
        node["record"] = measured
        _version_record(node, previous)
        snapshot["revision"] += 1
        _publish(path, document)
        return section, False


def checkout_head(root):
    """Read the full commit ID, with a failed read treated as unreadable."""
    code, out = facts._git(root, "rev-parse", "HEAD")
    if code != 0 or not out.strip():
        raise facts.Unreadable(f"git rev-parse HEAD failed in {root}")
    return out.strip()


def _checkout_state(task_ref):
    head = checkout_head(task_ref.root)
    paths = facts.tree_paths(task_ref.root, no_replace_objects=True)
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


def _canonical_branch(task):
    return f"floor/{task}" if "/" in task else f"workitem/{task}"


def _require_canonical_branch(task_ref):
    canonical = _canonical_branch(task_ref.id)
    if task_ref.branch != canonical:
        raise facts.Unreadable(f"requires canonical branch {canonical}")


def _live_children(nodes, task):
    return sorted(child for child, node in nodes.items() if node["parent"] == task and node["replaced_by"] is None)


def _require_unique_check_names(rec):
    seen = set()
    for check in rec.checks:
        if check.name in seen:
            raise facts.Unreadable(f"ambiguous managed check name {check.name}")
        seen.add(check.name)


def _integration_checks(rec):
    integrations = [check for check in rec.checks if check.kind == "integration"]
    if not integrations:
        raise facts.Unreadable("live children require an integration check")
    return integrations


def _integration_proof(task, head, work_version, children, check):
    basis = {"task": task, "commit": head, "work_version": work_version, "children": children,
             "check": {"name": check.name, "kind": check.kind, "cases": check.cases, "command": check.command}}
    data = json.dumps(basis, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {"basis": basis, "digest": sha256(data).hexdigest()}


def describe_integration(proof):
    basis = proof["basis"]
    children = ", ".join(f"{child['task']} at {child['commit']} version {child['version']}" for child in basis["children"])
    return (f"{basis['check']['name']} basis={proof['digest']} at {basis['commit']} "
            f"work version {basis['work_version']} with {children}")


def _assembled_children(root, nodes, task, head):
    children = []
    for child in _live_children(nodes, task):
        completion = _current_completion(root, nodes, child)
        commit = completion["commit"]
        code, _ = facts._git(root, "--no-replace-objects", "merge-base", "--is-ancestor", commit, head)
        if code == 1:
            raise facts.Unreadable(f"assembled commit {head} does not contain {child} at {commit}")
        if code != 0:
            raise facts.Unreadable(f"cannot read assembled ancestry for {child} at {commit}")
        children.append({"task": child, "commit": commit, "version": completion["version"]})
    return children


def _current_completion(root, nodes, task):
    node = nodes[task]
    completion = node["completion"]
    try:
        rec = record.parse(node["record"], managed=True)
        _require_unique_check_names(rec)
    except (facts.Unreadable, record.Unreadable) as e:
        raise facts.Unreadable(f"{task} has no current completion: {e}") from e
    if problems := record.check_problems(rec):
        raise facts.Unreadable(f"{task} has no current completion: {', '.join(problems)}")
    if (completion is None or rec.status != "done" or not rec.checks or pending_cap(node)
            or not _nonnegative_int(completion.get("work_version"))
            or completion["work_version"] != node["work_version"]
            or not _full_oid(completion.get("commit")) or not _nonnegative_int(completion.get("version"))):
        raise facts.Unreadable(f"{task} has no current completion")
    commit = completion["commit"]
    ref = f"refs/heads/{_canonical_branch(task)}"
    code, head = facts._git(root, "--no-replace-objects", "show-ref", "--verify", "--hash", ref)
    if code != 0 or head.strip() != commit:
        raise facts.Unreadable(f"{task} completion does not match its current canonical head")
    has_children = bool(_live_children(nodes, task))
    for check in rec.checks:
        if check.command is not None or (has_children and check.kind == "integration"):
            continue
        problem = managed_result_problem(node["evidence"], check.name, node["work_version"], commit)
        if problem:
            raise facts.Unreadable(f"{task} has no current completion: {check.name}: {problem}")
    return completion


def _observed_executors(nodes, checked):
    return frozenset(fact["agent"] for task in checked for fact in nodes[task]["evidence"]
                     if fact["kind"] == "edit" and fact["agent"] != "unattributed")


def _require_stored_integration(task, nodes, commit, children):
    node = nodes[task]
    checks = _integration_checks(record.parse(node["record"], managed=True)) if children else []
    proofs = [_integration_proof(task, commit, node["work_version"], children, check) for check in checks]
    if node["completion"].get("integration", []) != proofs:
        raise facts.Unreadable(f"{task} completion has a stale integration basis")
    reviewed = [(check, proof) for check, proof in zip(checks, proofs) if check.command is None]
    if reviewed:
        checked = (member for member, candidate in nodes.items()
                   if candidate["replaced_by"] is None and task in _chain(nodes, member))
        executors = _observed_executors(nodes, checked)
        for check, proof in reviewed:
            problem = managed_result_problem(node["evidence"], check.name, node["work_version"], commit,
                                             proof=proof, executors=executors)
            if problem:
                raise facts.Unreadable(f"{task} has no current completion: {check.name}: {problem}")


def _checked_subtree(root, nodes, task, head):
    children = _assembled_children(root, nodes, task, head)
    checked = {task}
    pending = list(children)
    while pending:
        child = pending.pop()
        child_task, commit = child["task"], child["commit"]
        checked.add(child_task)
        descendants = _assembled_children(root, nodes, child_task, commit)
        if descendants:
            _require_stored_integration(child_task, nodes, commit, descendants)
        pending.extend(descendants)
    return children, checked


def _registered_root_at_commit(directory, roots, commit):
    prefix = "refs/heads/workitem/"
    code, refs = facts._git(directory, "--no-replace-objects", "for-each-ref",
                           "--format=%(objectname) %(refname)", prefix.rstrip("/"))
    if code != 0:
        raise facts.Unreadable("cannot read the registered roots' canonical heads")
    matches = []
    for line in refs.splitlines():
        oid, _, ref = line.partition(" ")
        task = ref.removeprefix(prefix)
        if ref.startswith(prefix) and task in roots and oid == commit:
            matches.append(task)
    if not matches:
        raise facts.Unreadable(f"no registered root has {commit} at its current canonical head")
    if len(matches) > 1:
        raise facts.Unreadable(f"ambiguous root commit {commit}: {', '.join(matches)}")
    return matches[0]


def merge_record(directory, commit, *, branch=None):
    """Read a current root completion from the repository and its locked registry."""
    task = facts.branch_task_id(branch) if branch is not None else None
    try:
        if not _full_oid(commit):
            raise facts.Unreadable("merge requires a full commit OID")
        with _locked_registry(directory) as (_, _, document):
            roots = document["roots"] if document is not None else {}
            if branch is None:
                task = _registered_root_at_commit(directory, roots, commit)
            elif task not in roots or branch != _canonical_branch(task):
                raise facts.Unreadable("merge requires an explicitly named registered workitem branch")
            nodes = roots[task]["nodes"]
            completion = _current_completion(directory, nodes, task)
            if completion["commit"] != commit:
                raise facts.Unreadable(f"expected head {commit} differs from the proved commit {completion['commit']}")
            children, _ = _checked_subtree(directory, nodes, task, commit)
            _require_stored_integration(task, nodes, commit, children)
            return task, record.parse(nodes[task]["record"], managed=True)
    except (facts.Unreadable, record.Unreadable, OSError) as e:
        raise facts.BindingUnreadable(task, str(e)) from e


def _integration_inputs(task_ref, snapshot, rec, head, dirty_paths):
    task = task_ref.id
    nodes = snapshot["nodes"]
    _require_unique_check_names(rec)
    if not _live_children(nodes, task):
        return {}, frozenset()
    checks = _integration_checks(rec)
    problems = record.check_problems(rec)
    if problems:
        raise facts.Unreadable(", ".join(problems))
    if dirty_paths:
        raise facts.Unreadable(f"{checks[0].name}: dirty checkout: {', '.join(dirty_paths)}")
    try:
        children, checked = _checked_subtree(task_ref.root, nodes, task, head)
    except facts.Unreadable as e:
        raise facts.Unreadable(f"{checks[0].name}: {e}") from e
    work_version = nodes[task]["work_version"]
    proofs = {check.name: _integration_proof(task, head, work_version, children, check) for check in checks}
    executors = _observed_executors(nodes, checked)
    return proofs, executors


def _completion_input(task_ref, common, snapshot):
    task_id = task_ref.id
    _require_canonical_branch(task_ref)
    head, dirty_paths = _checkout_state(task_ref)
    node = snapshot["nodes"][task_id]
    proofs, executors = ({}, frozenset()) if pending_cap(node) else _integration_inputs(
        task_ref, snapshot, record.parse(node["record"], managed=True), head, dirty_paths)
    _check_binding(task_ref, common, same_branch=True)
    return CompletionInput(common, head, dirty_paths, node, proofs, executors)


@contextlib.contextmanager
def done_lock(task_ref):
    """Serialize done for one repository task while leaving the registry writer free."""
    common = facts.git_common_dir(task_ref.root)
    path = facts._store_dir(common) / "done-locks" / f"{task_ref.id}.lock"
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield common


def completion_input(task_ref, common):
    with _locked_task(task_ref, common, same_branch=True) as (_, _, snapshot):
        return _completion_input(task_ref, common, snapshot)


def integration_basis(task_ref, check):
    common = facts.git_common_dir(task_ref.root)
    with _locked_task(task_ref, common, same_branch=True) as (_, _, snapshot):
        _require_canonical_branch(task_ref)
        node = snapshot["nodes"][task_ref.id]
        head, dirty_paths = _checkout_state(task_ref)
        proofs, _ = _integration_inputs(task_ref, snapshot, record.parse(node["record"], managed=True), head, dirty_paths)
        _check_binding(task_ref, common, same_branch=True)
        if check not in proofs:
            raise facts.Unreadable(f"{check}: no such integration check for live children")
        return proofs[check]


def complete(task_ref, expected):
    common = expected.repository
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        current = _completion_input(task_ref, common, snapshot)
        if current != expected or current.dirty_paths:
            raise facts.Unreadable("clean completion basis changed before publication")
        node = current.node
        _require_uncapped(node)
        completion = node["completion"]
        work_version = node["work_version"]
        proofs = list(current.integrations.values())
        if (completion is not None and (completion["commit"], completion["work_version"]) == (current.head, work_version)
                and completion.get("integration", []) == proofs):
            return
        history = node.get("prior_completions", [])
        if completion is not None:
            history.append(completion)
            node["prior_completions"] = history
        version = history[-1]["version"] + 1 if history else 1
        node["completion"] = {"commit": current.head, "work_version": work_version, "version": version}
        previous = node["record"]
        node["record"] = record.set_status(previous, "done")
        if proofs:
            node["completion"]["integration"] = proofs
            node["record"] = _append_entry(node["record"], "combine", ". ".join(map(describe_integration, proofs)))
        _version_record(node, previous)
        snapshot["revision"] += 1
        _publish(path, document)


def independent_writer(writer, evidence):
    return writer == "owner" or all(fact["agent"] != writer for fact in evidence
                                     if fact["kind"] == "edit" and fact["agent"] != "unattributed")


def recorded_result_problem(result, evidence, *, executors=()):
    if result is None:
        return "no result since the last edit"
    if result["verdict"] != "pass":
        return "fail"
    writer = result.get("writer")
    if not writer or not independent_writer(writer, evidence) or (writer != "owner" and writer in executors):
        return "independence"
    return None


def managed_result_problem(evidence, check, work_version, commit, *, proof=None, executors=()):
    result = next((fact for fact in reversed(evidence)
                   if fact["kind"] == "write" and fact.get("what") == "result"
                   and fact.get("check") == check and fact.get("counts")
                   and fact.get("work_version") == work_version), None)
    if proof is not None and (result is None or result.get("integration") != proof):
        return f"no current integration result for {describe_integration(proof)}"
    if problem := recorded_result_problem(result, evidence, executors=executors):
        return f"{problem}. {describe_integration(proof)}" if proof is not None else problem
    if commit is not None and result.get("commit") != commit:
        return "no independent result for the current clean commit"
    return None


def pending_cap(node):
    return next((state["pending_cap"] for state in node["check_rounds"].values()
                 if state["pending_cap"] is not None), None)


def _require_uncapped(node):
    if cap := pending_cap(node):
        raise facts.Unreadable(f"{cap['check']}: {MANAGED_CAP_PART}")


def _commit_tree(root, commit):
    code, output = facts._git(root, "--no-replace-objects", "rev-parse", "--verify", f"{commit}^{{tree}}")
    oid = output.strip()
    if code != 0 or not _full_oid(oid):
        raise facts.Unreadable(f"cannot read the tree of commit {commit}")
    return oid


def _validate_freeze_commit(root, commit, expected):
    trailer_format = f"%(trailers:key={FREEZE_TRAILER},separator=%x00)"
    code, output = facts._git(root, "--no-replace-objects", "show", "-s",
                              f"--format=%P%x00%T%x00{trailer_format}", commit, "--")
    fields = output.rstrip("\n").split("\0")
    if code != 0 or len(fields) != 3:
        raise facts.Unreadable(f"freeze commit requires one {FREEZE_TRAILER} trailer")
    parents, tree_oid, trailer = fields
    key, _, text = trailer.partition(":")
    try:
        payload = json.loads(text, object_pairs_hook=_unique_keys) if key == FREEZE_TRAILER else None
    except (ValueError, RecursionError) as e:
        raise facts.Unreadable(f"invalid {FREEZE_TRAILER} trailer ({e})") from e
    if (payload != expected or not _nonnegative_int(payload["round"])
            or not _nonnegative_int(payload["revision"])):
        raise facts.Unreadable(f"{FREEZE_TRAILER} trailer must match the pending task, check, round and revision")
    parent = parents.split()
    if len(parent) != 1 or _commit_tree(root, parent[0]) != tree_oid:
        raise facts.Unreadable(f"{FREEZE_TRAILER} commit must have one parent and an unchanged tree")
    return parent[0]


def _create_freeze_commit(task_ref, common, head, expected):
    tree_oid = _commit_tree(task_ref.root, head)
    message = f"{FREEZE_TRAILER}: {json.dumps(expected, separators=(',', ':'))}"
    code, output = facts._git(task_ref.root, "--git-dir", common, "--no-replace-objects", "commit-tree",
                              tree_oid, "-p", head, "-m", "Freeze Floor task for assessment", "-m", message)
    commit = output.strip()
    if code != 0 or not _full_oid(commit):
        raise facts.Unreadable("could not create the empty freeze commit")
    if _validate_freeze_commit(task_ref.root, commit, expected) != head:
        raise facts.Unreadable("freeze commit has an unexpected parent")
    _check_binding(task_ref, common, same_branch=True)
    code, _ = facts._git(task_ref.root, "--git-dir", common, "update-ref", "--no-deref",
                         f"refs/heads/{task_ref.branch}", commit, head)
    if code != 0:
        raise facts.Unreadable("could not advance the bound freeze head from its expected OID")
    return commit


def freeze(task_ref, check, *, commit=None, expected_task=None, expected_head=None, expected_revision=None):
    common = facts.git_common_dir(task_ref.root)
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        if commit is None and task_ref.id != expected_task:
            raise facts.Unreadable(f"expected freeze task {expected_task}, bound task is {task_ref.id}")
        _require_canonical_branch(task_ref)
        node = snapshot["nodes"][task_ref.id]
        cap = pending_cap(node)
        if cap is None or cap["check"] != check:
            raise facts.Unreadable(f"{check}: no pending cap for this check")
        head = checkout_head(task_ref.root)
        revision = snapshot["revision"]
        details = {"task": cap["task"], "check": check, "round": cap["round"], "revision": revision}
        issued = _issued_receipt(node, head) if cap["freeze_commit"] == head else None
        if commit is None:
            if expected_revision != revision:
                raise facts.Unreadable(f"stale freeze revision, current revision is {revision}")
            if not _full_oid(expected_head) or expected_head != head:
                raise facts.Unreadable("stale freeze head, expected the full current OID")
            if issued is not None and issued["issued_revision"] == revision:
                raise facts.Unreadable("a current freeze receipt is already issued")
            commit = _create_freeze_commit(task_ref, common, head, details)
        else:
            if not _full_oid(commit) or commit != head:
                raise facts.Unreadable("freeze commit must be the full current bound head OID")
            if issued is not None and issued["issued_revision"] == revision:
                return issued
            _validate_freeze_commit(task_ref.root, commit, details)
        receipt = {**details, "commit": commit, "issued_revision": revision + 1, "consumed_revision": None}
        node["check_rounds"][check]["freeze_receipts"].append(receipt)
        cap["freeze_commit"] = commit
        snapshot["revision"] += 1
        _check_binding(task_ref, common, same_branch=True)
        if checkout_head(task_ref.root) != commit:
            raise facts.Unreadable("stale freeze head before registration")
        _publish(path, document)
        return receipt


def _record_round(node, task, check, *, failed):
    state = node["check_rounds"].setdefault(check, {
        "round": 0, "consecutive_failures": 0, "pending_cap": None, "freeze_receipts": [],
    })
    state["round"] += 1
    state["consecutive_failures"] = state["consecutive_failures"] + 1 if failed else 0
    if state["consecutive_failures"] == CAP_ROUNDS:
        state["pending_cap"] = {"task": task, "check": check, "round": state["round"], "freeze_commit": None}
    return state["round"]


def record_command_round(task_ref, expected, check, exit_code):
    common = expected.repository
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        current = _completion_input(task_ref, common, snapshot)
        if current != expected or current.dirty_paths:
            return current, False
        node = current.node
        _require_uncapped(node)
        number = _record_round(node, task_ref.id, check.name, failed=exit_code != 0)
        audit = {"kind": "run", "task": task_ref.id, "check": check.name,
                 "command": check.command, "exit": exit_code, "commit": current.head,
                 "work_version": node["work_version"], "round": number}
        if proof := current.integrations.get(check.name):
            audit["integration"] = proof
        node["evidence"].append(audit)
        if exit_code != 0 and node["completion"] is not None:
            nodes = snapshot["nodes"]
            previous = {task: nodes[task]["record"] for task in _chain(nodes, task_ref.id)}
            _reopen(nodes, task_ref.id)
            for task, old_record in previous.items():
                _version_record(nodes[task], old_record)
        snapshot["revision"] += 1
        _publish(path, document)
        return current, True


def _already_observed(node, observation):
    return any(fact.get("observation") == observation for fact in node["evidence"])


def _invalidates_completion(node, rec, outcomes):
    completion = node["completion"]
    if completion is None or not outcomes:
        return False
    latest = {outcome["check"]: outcome for outcome in outcomes}
    evidence = node["evidence"] + outcomes
    for check in rec.checks:
        if check.command is not None or check.name not in latest:
            continue
        commit = completion.get("commit")
        if not _full_oid(commit) or completion.get("work_version") != node["work_version"]:
            return True
        proof = latest[check.name].get("integration")
        stored_integrations = completion.get("integration", [])
        if proof is not None and (not isinstance(stored_integrations, list) or proof not in stored_integrations):
            return True
        if managed_result_problem(evidence, check.name, node["work_version"], commit, proof=proof):
            return True
    return False


def _recorded_integration_proofs(task_ref, snapshot, rec, results, writer, reopened):
    if not results or not _live_children(snapshot["nodes"], task_ref.id):
        return {}
    integration_names = {check.name for check in rec.checks if check.kind == "integration"}
    reviewed = [(index, result) for index, result in enumerate(results) if result.check in integration_names]
    if not reviewed:
        return {}
    if reopened:
        raise facts.Unreadable(f"{reviewed[0][1].check}: obtain a current integration basis after changing the contract")
    _require_canonical_branch(task_ref)
    head, dirty_paths = _checkout_state(task_ref)
    proofs, executors = _integration_inputs(task_ref, snapshot, rec, head, dirty_paths)
    accepted = {}
    for index, result in reviewed:
        proof = proofs[result.check]
        digests = [word.removeprefix("basis=") for word in result.note.split() if word.startswith("basis=")]
        details = describe_integration(proof)
        if digests != [proof["digest"]]:
            raise facts.Unreadable(f"{result.check}: missing or stale integration basis. Expected {details}")
        if writer != "owner" and writer in executors:
            raise facts.Unreadable(f"{result.check}: independence required for {details}")
        accepted[index] = proof
    return accepted


def _record_result_rounds(node, task_id, rec, results, writer):
    rounds = {}
    if not results:
        return rounds
    _require_unique_check_names(rec)
    if not independent_writer(writer, node["evidence"]):
        return rounds
    required = {check.name for check in rec.checks if check.command is None}
    for index, result in enumerate(results):
        _require_uncapped(node)
        if result.check in required:
            rounds[index] = _record_round(node, task_id, result.check, failed=result.verdict == "fail")
    return rounds


def _record_update(snapshot, task_ref, canonical, writer, session, *, observation=None,
                   admitted_work_version=None, admitted_commit=None):
    task_id = task_ref.id
    nodes = snapshot["nodes"]
    node = nodes[task_id]
    before = node["record"]
    if before == canonical:
        return False
    try:
        _require_uncapped(node)
        rec, results, entries, reopened = _record_changes(before, canonical)
        if results and admitted_work_version is not None and node["work_version"] != admitted_work_version:
            raise ObservationInvalid("stale work version at result observation")
        integrations = _recorded_integration_proofs(task_ref, snapshot, rec, results, writer, reopened)
        if observation is not None:
            for proof in integrations.values():
                if proof["basis"]["commit"] != admitted_commit:
                    raise ObservationInvalid(f"integration basis differs from the admitted clean commit. {describe_integration(proof)}")
        rounds = _record_result_rounds(node, task_id, rec, results, writer)
    except (facts.Unreadable, record.Unreadable) as e:
        if observation is not None:
            raise ObservationInvalid(str(e)) from e
        raise

    observed = {"kind": "write", "task": task_id, "writer": writer, "session": session, "counts": True,
                "work_version": node["work_version"]}
    if observation is not None:
        observed["observation"] = observation
    outcomes = [{**observed, "what": "result", "check": result.check, "verdict": result.verdict,
                 "note": result.note, "entry_kind": None} for result in results]
    for index, number in rounds.items():
        outcomes[index]["round"] = number
    for index, proof in integrations.items():
        basis = proof["basis"]
        outcomes[index].update(integration=proof, commit=basis["commit"], work_version=basis["work_version"])
    # An unreadable commit observation is retryable. Attribute it before judging a stored pass.
    if observation is None or admitted_commit is not None:
        _bind_record_results(task_ref, outcomes, admitted_commit=admitted_commit)
    reopened = reopened or _invalidates_completion(node, rec, outcomes)
    affected = _chain(nodes, task_id) if reopened else [task_id]
    previous = {key: nodes[key]["record"] for key in affected}
    node["record"] = canonical
    if reopened:
        _reopen(nodes, task_id)
    for key, old in previous.items():
        _version_record(nodes[key], old)
    observed.update(work_version=node["work_version"], record_version=node["record_version"])
    for outcome in outcomes:
        outcome["record_version"] = node["record_version"]
        if "integration" not in outcome:
            outcome["work_version"] = node["work_version"]
    node["evidence"].extend(outcomes)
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
    results = [event for event in evidence if event.get("what") == "result" and "integration" not in event]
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
        try:
            canonical = _canonical_record(expected, record_version)
        except facts.Unreadable as e:
            raise ObservationInvalid(str(e)) from e
        if _record_update(snapshot, task_ref, canonical, writer, session, observation=observation,
                          admitted_work_version=work_version, admitted_commit=admitted_commit):
            _check_binding(task_ref, common, same_branch=True)
            _check_record_bytes(task_ref, target, expected)
            _publish(path, document)


def owner_record_write(task_ref, update):
    common = facts.git_common_dir(task_ref.root)
    with _locked_task(task_ref, common, same_branch=True) as (path, document, snapshot):
        node = snapshot["nodes"][task_ref.id]
        canonical = update(node["record"])
        if _record_update(snapshot, task_ref, canonical, "owner", None):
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
