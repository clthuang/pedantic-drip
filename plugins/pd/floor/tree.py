"""The shared registry of managed Floor task trees."""

import contextlib
import json
import re
from pathlib import Path

import facts
import record


ENROLLMENT_KEY = "pd.floorTaskTree"
REGISTRY_NAME = "task-trees.json"
REGISTRY_FORMAT = 1
RECORD_VERSION_FIELD = "floor_record_version"


class OfflineRegistry(facts.Unreadable):
    """An unreadable store with no shared enrollment key."""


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


def _new_node(text):
    return {
        "parent": None,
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


def bound_tree(task_ref):
    _, roots = read_roots(task_ref.root)
    root_id = task_ref.id.partition("/")[0]
    snapshot = roots.get(root_id)
    if snapshot is None:
        raise facts.Unreadable(f"run pd-floor tree init on workitem/{root_id}")
    node = snapshot["nodes"].get(task_ref.id)
    if node is None or node["replaced_by"] is not None:
        raise facts.Unreadable("unknown or retired managed task")
    return snapshot


def record_projection(node):
    lines = node["record"].split("\n")
    lines.insert(lines.index("---", 1), f"{RECORD_VERSION_FIELD}: {node['record_version']}")
    return "\n".join(lines)
