"""Configuration, the active task and the facts store (contract: shape.md, facts.py)."""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections import namedtuple
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ID = rf"\d{{4}}-\d{{2}}-\d{{2}}-{SLUG}"
BRANCH_ID = re.compile(rf"(?:workitem/({ID})|pd/({ID})/task-\d+)")
CHILD_BRANCH = re.compile(rf"floor/({ID})/({SLUG})")
FACTS_NAME = "facts.jsonl"
Active = namedtuple("Active", "on artifacts_root base")
TaskRef = namedtuple("TaskRef", "id record_path root managed branch", defaults=(False, None))


class Unreadable(Exception):
    pass


class BindingUnreadable(Unreadable):
    def __init__(self, task, reason, offline_record=None):
        self.task = task
        self.offline_record = offline_record
        super().__init__(reason)


@dataclass(frozen=True)
class PendingObservation:
    path: Path
    identity: tuple[int, int, int]
    content: bytes

    @classmethod
    def read(cls, path):
        try:
            with path.open("rb") as receipt:
                status = os.fstat(receipt.fileno())
                identity = (status.st_dev, status.st_ino, status.st_ctime_ns)
                return cls(path, identity, receipt.read())
        except FileNotFoundError:
            return None
        except OSError as e:
            raise Unreadable(f"pending observation unreadable ({e})") from e

    def is_current(self, store_file):
        """Compare the receipt under the lock for its repository store."""
        return self.path.parent == store_file.parent / "pending" and self == self.read(self.path)


def _git(cwd, *args):
    """Returns (exit code, stdout); a missing git or directory is Unreadable."""
    try:
        p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    except OSError as e:
        raise Unreadable(str(e))
    return p.returncode, p.stdout


def _frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return {}
    out = {}
    for line in lines[1:lines.index("---", 1)]:
        key, sep, value = line.partition(":")
        if sep:
            out[key.strip()] = value.strip()
    return out


def active(root):
    try:
        text = (Path(root) / ".claude" / "pd.local.md").read_text()
    except FileNotFoundError:
        text = ""
    except (OSError, UnicodeDecodeError) as e:
        raise Unreadable(str(e))
    fm = _frontmatter(text)
    if fm.get("floor_checks", "off") not in ("on", "off"):
        raise Unreadable(f"floor_checks: {fm['floor_checks']}")
    base = fm.get("base_branch", "auto")
    if base == "auto":
        code, out = _git(root, "symbolic-ref", "-q", "refs/remotes/origin/HEAD")
        base = out.strip().removeprefix("refs/remotes/origin/") if code == 0 and out.strip() else "main"
    return Active(fm.get("floor_checks") == "on", fm.get("artifacts_root", "docs/dev_artifacts"), base)


def branch_task_id(branch):
    m = BRANCH_ID.fullmatch(branch)
    return m and (m.group(1) or m.group(2))


def usage_task_id(branch):
    child = CHILD_BRANCH.fullmatch(branch)
    return "/".join(child.groups()) if child else branch_task_id(branch)


def checkout(directory):
    code, top = _git(directory, "rev-parse", "--show-toplevel")
    if code != 0:
        raise Unreadable(f"not a git work tree: {directory}")
    root = top.rstrip("\n")
    code, ref = _git(root, "symbolic-ref", "-q", "HEAD")
    if code == 1:  # detached HEAD
        return root, ""
    if code != 0 or not ref.startswith("refs/heads/"):
        raise Unreadable(f"active branch unreadable in {root}")
    return root, ref.rstrip("\n").removeprefix("refs/heads/")


def active_task(directory, artifacts_root):
    from tree import OfflineRegistry, read_roots  # the tree store uses this module's repository lock

    root, branch = checkout(directory)
    child = CHILD_BRANCH.fullmatch(branch)
    if branch.startswith("floor/") and child is None:
        raise BindingUnreadable(branch, "malformed managed task binding")
    task_id = "/".join(child.groups()) if child else branch_task_id(branch)
    path = Path(root) / artifacts_root / "workitems" / task_id / "task.md" if task_id else None
    try:
        enrolled, roots = read_roots(root)
    except OfflineRegistry as e:
        raise BindingUnreadable(task_id or branch, str(e), offline_record=path if not child else None) from e
    except Unreadable as e:
        raise BindingUnreadable(task_id or branch, str(e)) from e
    if not task_id:
        if enrolled and branch.startswith(("workitem/", "pd/")):
            raise BindingUnreadable(branch, "malformed managed task binding")
        return None
    if child:
        registered_root = roots.get(child[1])
        node = registered_root["nodes"].get(task_id) if registered_root is not None else None
        if node is None or node["replaced_by"] is not None:
            raise BindingUnreadable(task_id, "unknown or retired managed task")
    elif enrolled and task_id not in roots and branch != f"workitem/{task_id}":
        raise BindingUnreadable(task_id, "run pd-floor tree init on the canonical root branch")
    return TaskRef(task_id, path, root, bool(child) or enrolled or task_id in roots, branch)


def _resolve(path):
    """Returns (nearest existing ancestor directory, path resolved through it)."""
    path = Path(path).absolute()
    anc = path.parent
    while not anc.exists():
        anc = anc.parent
    return anc, anc.resolve() / path.relative_to(anc)


def is_record(path, artifacts_root):
    anc, resolved = _resolve(path)
    ref = active_task(anc, artifacts_root)
    return ref is not None and resolved == Path(ref.root).resolve() / ref.record_path.relative_to(ref.root)


def is_observed(path, root, *, record_path=None):
    root = Path(root).resolve()
    anc, resolved = _resolve(path)
    try:
        rel = resolved.relative_to(root)
    except ValueError:
        return False
    if rel.parts[:1] == (".git",):
        return False
    code, _ = _git(root, "check-ignore", "-q", "--", str(rel))
    if record_path is not None:
        # Managed observations use the PreToolUse projection and only credit their own checkout.
        found, top = _git(anc, "rev-parse", "--show-toplevel")
        return (code == 1 and resolved != Path(record_path).resolve() and found == 0
                and Path(top.rstrip("\n")).resolve() == root)
    return code == 1 and not is_record(path, active(root).artifacts_root)


def _stamp(root, path):
    try:
        st = os.stat(Path(root) / path)
        return [st.st_mtime_ns, st.st_size]
    except OSError:
        return [None, None]


def tree_paths(root, *, no_replace_objects=False):
    """{path: [mtime, size, status]} for every path `git status` lists in the tree; Unreadable when git can't say."""
    options = ("--no-replace-objects",) if no_replace_objects else ()
    code, out = _git(root, *options, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    if code != 0:
        raise Unreadable(f"git status failed in {root}")
    tokens_z, paths, i = out.split("\0"), {}, 0
    while i < len(tokens_z):
        entry = tokens_z[i]
        i += 1
        if not entry:
            continue
        xy, path = entry[:2], entry[3:]
        if xy[0] in "RC" and i < len(tokens_z):
            paths[tokens_z[i]] = [None, None, "removed"]
            i += 1
        paths[path] = _stamp(root, path) + [xy]
    return paths


def git_common_dir(directory):
    code, common = _git(directory, "rev-parse", "--path-format=absolute", "--git-common-dir")
    path = common.rstrip("\n")
    if code != 0 or not Path(path).is_absolute():
        raise Unreadable("not in a git repository")
    return path


def _store_dir(directory=None):
    common = git_common_dir(directory or Path.cwd())
    key = hashlib.sha256(common.encode("utf-8")).hexdigest()[:16]
    return Path.home() / ".claude" / "pd" / "floor" / key


@contextlib.contextmanager
def locked(directory=None):
    """Yields the store's facts.jsonl path with the store's flock held."""
    try:
        d = _store_dir(directory)
        d.mkdir(parents=True, exist_ok=True, mode=0o700)
        with open(d / f"{FACTS_NAME}.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield d / FACTS_NAME
    except OSError as e:
        raise Unreadable(str(e))


def read_file(path):
    try:
        lines = path.read_text().splitlines()
    except FileNotFoundError:
        return []
    except UnicodeDecodeError as e:
        raise Unreadable(f"{path}: {e}")
    try:
        return [json.loads(line) for line in lines]
    except ValueError as e:
        raise Unreadable(f"{path}: {e}")


def read():
    with locked() as path:
        return read_file(path)


def check_appendable():
    """Raises Unreadable unless the store file can be appended to."""
    with locked() as path:
        if path.exists():
            open(path, "a").close()
        elif not os.access(path.parent, os.W_OK | os.X_OK):  # the first append creates the file
            raise Unreadable(f"{path.parent}: directory not writable")


def _branch_ids():
    code, out = _git(Path.cwd(), "for-each-ref", "--format=%(refname)",
                     "refs/heads/workitem", "refs/heads/pd", "refs/heads/floor")
    if code != 0:  # installed is written once: a lossy inventory could never be repaired
        raise Unreadable("branch listing failed")
    ids = (usage_task_id(r.removeprefix("refs/heads/")) for r in out.split())
    return sorted({i for i in ids if i})


def append_to(path, fact):
    """Appends one fact to the store file at `path`, inside locked(); returns the facts written."""
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    empty = not path.exists() or path.stat().st_size == 0
    new = [{"ts": stamp, "kind": "installed", "tasks": _branch_ids()}] if empty else []
    new.append({"ts": stamp, **fact})
    with open(path, "a") as f:
        f.write("".join(json.dumps(x) + "\n" for x in new))
    return new


def append(fact):
    with locked() as path:
        append_to(path, fact)


def write_text_atomically(path, text):
    """Writes `text` to a temporary file beside `path`, then replaces it: a failed write leaves `path` as it was."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(text)
        if path.exists():
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
