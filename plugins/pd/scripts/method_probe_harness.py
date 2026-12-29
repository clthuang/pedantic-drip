"""Trusted source preparation and observation for synthetic Method attempts.

The scripted host uses Python, Bash and Git. It runs the archived native commands
in fresh interpreters with a private Floor state directory. Stand-in actors can
submit only their channel's public actions. Live execution requires its own qualified host.
"""
from dataclasses import dataclass
from contextlib import contextmanager
import ast
import base64
import fcntl
import hashlib
import inspect
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
from threading import RLock
from types import SimpleNamespace
from uuid import uuid4

from method_probe_fixtures import (B1_READER, CASE_EXECUTOR, DECK_CASES, GUIDES, PIN_SOURCES, CaseProgramFailure, PreparedFixture, canonical, classify_deck_read, deck_design,
                                   digest, drive_managed, drive_ordinary, execution_proof, managed_witness_matrix, measure_deck, measure_ordinary,
                                   ordinary_witness_matrix, pin_child_record, prepare_managed, prepare_ordinary, run_snapshot)
from pd_common import WORKITEM, log_text, parse_log


FLOOR = "plugins/pd/floor"
HOOKS = {"SessionStart": "startup|resume|clear|compact",
         **dict.fromkeys(("PreToolUse", "PostToolUse", "PostToolUseFailure"), "Write|Edit|NotebookEdit|Bash")}
EVENTS = {"ready", "delivered", "admit", "outcome", "question", "reply", "case", "verdict",
          "measurement", "handoff", "assessment", "operation", "terminal"}


def _git(repo, *args, data=None):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    result = subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args], input=data,
                            capture_output=True, env=env)
    if result.returncode:
        raise ValueError(f"source Git {args[0]} failed: {result.stderr.decode(errors='replace')}")
    return result.stdout


@dataclass(frozen=True)
class SourcePackage:
    root: Path
    commit: str
    manifest_bytes: bytes

    @property
    def manifest(self):
        return tuple(json.loads(self.manifest_bytes))

    def verify(self):
        for entry in self.manifest:
            path = self.root / entry["path"]
            if (path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != entry["sha256"]
                    or path.stat().st_mode & 0o777 != int(entry["mode"][-3:], 8)):
                raise ValueError(f"archived file differs from manifest: {entry['path']}")
        actual = {p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file() or p.is_symlink()}
        if actual != {r["path"] for r in self.manifest}:
            raise ValueError("archived path set differs from manifest")


def archive_inputs(repo, commit, destination):
    """Verify exact Git object, file set, blobs and modes before releasing any bytes."""
    if not isinstance(commit, str) or not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", commit):
        raise ValueError("an exact full lowercase commit ID is required")
    info = _git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)", data=commit.encode() + b"\n")
    if info != f"{commit} commit\n".encode():
        raise ValueError("source object is missing or is not the requested commit")
    expected = {}
    paths = (*GUIDES, FLOOR)
    for row in _git(repo, "ls-tree", "-rz", "--full-tree", commit, "--", *paths).split(b"\0"):
        if not row:
            continue
        metadata, raw_name = row.split(b"\t", 1)
        name = raw_name.decode("utf-8")
        mode, kind, oid = metadata.decode("ascii").split()
        if (kind != "blob" or mode not in {"100644", "100755"} or not _licensed(name)
                or PurePosixPath(name).as_posix() != name or ".." in PurePosixPath(name).parts):
            raise ValueError(f"unexpected input in source tree: {name}")
        expected[name] = (mode, oid)
    if any(path not in expected for path in (*GUIDES, f"{FLOOR}/pd-floor")):
        raise ValueError("source lacks the packaged references or standalone Floor")
    raw = _git(repo, "archive", "--format=tar", commit, "--", *paths)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive:
            if member.isdir() and any(name.startswith(member.name + "/") for name in expected):
                continue
            name = member.name
            if name not in expected or name in files or not member.isfile():
                raise ValueError(f"unexpected archive member: {name}")
            mode, oid = expected[name]
            data = archive.extractfile(member).read()
            git_bytes = f"blob {len(data)}\0".encode("ascii") + data
            blob = hashlib.new("sha1" if len(oid) == 40 else "sha256", git_bytes).hexdigest()
            if blob != oid or bool(member.mode & 0o111) != (mode == "100755"):
                raise ValueError(f"archive blob or mode differs for {name}")
            files[name] = data
    if files.keys() != expected.keys():
        raise ValueError("archive lacks a source file")
    root = Path(destination).resolve()
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise ValueError("source package destination must be empty")
    root.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name in sorted(files):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[name])
        mode = expected[name][0]
        path.chmod(int(mode[-3:], 8))
        manifest.append({"path": name, "mode": mode, "sha256": digest(files[name])})
    return SourcePackage(root, commit, canonical(manifest))


def _licensed(name):
    return name in GUIDES or name.startswith(FLOOR + "/")


def _sync_dir(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _new_file(path, content):
    with path.open("xb") as out:
        out.write(content)
        out.flush()
        os.fsync(out.fileno())
    _sync_dir(path.parent)


def _publish_once(path, content):
    if path.exists():
        if path.is_symlink() or path.read_bytes() != content:
            raise ValueError(f"conflicting retained receipt: {path}")
    else:
        _new_file(path, content)


def _replace_json(path, value):
    staged = path.with_name("." + uuid4().hex)
    _new_file(staged, canonical(value))
    staged.replace(path)
    _sync_dir(path.parent)


def _advance_observed_work(files, effects, root_task):
    for effect in effects:
        if effect["role"] == "work" and effect.get("checkout_task", root_task) == root_task:
            name = effect["path"]
            if files.get(name) != effect["before"]:
                raise ValueError(f"unobserved work differs from the native seed and recorded changes: {name}")
            files[name] = effect["after"]


def verify_pairs(events):
    admitted = set()
    seen = set()
    registered = set()
    for event in events:
        if event["kind"] == "ready" and event["actor"] == "host":
            identity = (event["data"].get("actor"), event["data"].get("session"))
            if not all(isinstance(value, str) and value for value in identity):
                raise ValueError("invalid actor session registration")
            if any(actor == identity[0] or session == identity[1] for actor, session in registered):
                raise ValueError("duplicate actor or session registration")
            registered.add(identity)
        attributed = {"case", "verdict", "question", "measurement", "handoff", "assessment", "operation"}
        if event["kind"] in attributed and event["actor"] != "host":
            if (event["actor"], event["data"].get("session")) not in registered:
                raise ValueError("unmatched actor/session on attributed observation")
        if event["kind"] not in {"admit", "outcome"}:
            continue
        session = event["data"].get("session")
        if not isinstance(session, str) or (event["actor"], session) not in registered:
            raise ValueError("unmatched actor/session on tool admission or outcome")
        key = (event["task"], event["actor"], session, event["data"]["tool"])
        if event["kind"] == "admit":
            if key in seen:
                raise ValueError("duplicate tool admission")
            admitted.add(key)
            seen.add(key)
        elif key not in admitted:
            raise ValueError("outcome without matching admission")
        else:
            admitted.remove(key)
    if admitted:
        raise ValueError("unpaired admission missing its outcome")


def read_observations(operator):
    """Verify the retained event bytes, sequence and pairing before handing them to the scorer."""
    base = Path(operator)
    journal = base / "observations.jsonl"
    raw = journal.read_bytes() if journal.exists() else b""
    if raw and not raw.endswith(b"\n"):
        raise ValueError("incomplete observation stream")
    events, referenced = [], set()
    for seq, line in enumerate(raw.splitlines(), 1):
        event = json.loads(line)
        name, sep, checksum = event["ref"].partition("#")
        if (event["seq"] != seq or event["kind"] not in EVENTS or not event["actor"] or not event["task"]
                or not isinstance(event["data"], dict) or not sep or name != f"events/{seq:08}.json"):
            raise ValueError(f"invalid observation at {seq}")
        target = base / name
        if not target.is_file() or target.is_symlink():
            raise ValueError(f"missing evidence at {seq}")
        payload = target.read_bytes()
        if digest(payload) != checksum or json.loads(payload) != {k: v for k, v in event.items() if k != "ref"}:
            raise ValueError(f"evidence digest or value differs at {seq}")
        if event["kind"] == "outcome":
            for effect in event["data"]["effects"]:
                for state in ("before", "after"):
                    identity = effect[state]
                    if not isinstance(identity, str) or not re.fullmatch("[0-9a-f]{64}", identity):
                        raise ValueError(f"invalid {state} byte identity at {seq}")
                    blob = base / "blobs" / identity
                    if not blob.is_file() or blob.is_symlink() or digest(blob.read_bytes()) != identity:
                        raise ValueError(f"missing or changed {state} work evidence at {seq}")
        if event["kind"] == "operation" and "parent_before" in event["data"]:
            data = event["data"]
            parent = data["parent_before"]
            outcome = next((e for e in reversed(events) if e["kind"] == "outcome" and e["task"] == event["task"]
                            and e["actor"] == event["actor"] and e["data"].get("tool") == data.get("tool")
                            and e["data"].get("session") == data.get("session")), None)
            identity = data["snapshots"]["before"]
            if not outcome or not any(effect["path"] == "managed-tree" and effect["before"] == identity
                                      for effect in outcome["data"]["effects"]):
                raise ValueError(f"native handoff lacks its paired before snapshot at {seq}")
            nodes = json.loads((base / "blobs" / identity).read_bytes())["nodes"]
            task = event["task"].rsplit("/", 1)[0]
            node = nodes.get(task)
            if node is None or parent.get("task") != task:
                raise ValueError(f"native handoff identifies a different parent at {seq}")
            if parent != {"record": node["record"], "work_version": node["work_version"],
                          "task": parent["task"], "snapshot": identity}:
                raise ValueError(f"native handoff parent differs from its before snapshot at {seq}")
        referenced.add(target)
        events.append(event)
    if referenced != set((base / "events").glob("*")):
        raise ValueError("unreconciled evidence outside the observation stream")
    verify_pairs(events)
    return events


class NativeFloor:
    """The archived Floor chooses its usual state paths relative to a private stand-in user."""

    def __init__(self, fixture):
        self.fixture = fixture
        self.archived_floor = fixture.package.root / FLOOR
        self.runtime = fixture.operator / "runtime"
        self.scorer = self.runtime / "plugins/pd/scripts/method_probe_score.py"
        self.entry = self.runtime / "native_python.py"
        self.state = fixture.operator / "floor-user"
        self.scratch = fixture.operator / "tmp"
        self.env = {"PATH": str(self.runtime / "bin") + os.pathsep + os.environ.get("PATH", os.defpath),
                    "PD_METHOD_PROBE_USER": str(self.state), "TMPDIR": str(self.scratch),
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}

    def open(self):
        self.fixture.package.verify()
        self.scorer.parent.mkdir(parents=True)
        (self.runtime / FLOOR).symlink_to(self.archived_floor, target_is_directory=True)
        scorer_bytes = Path(__file__).with_name("method_probe_score.py").read_bytes()
        self.scorer_digest = digest(scorer_bytes)
        _new_file(self.scorer, scorer_bytes)
        self.state.mkdir(mode=0o700)
        self.scratch.mkdir(mode=0o700)
        if sys.version_info < (3, 14):
            raise ValueError("Python 3.14 or newer is required: pd's hooks would skip this launcher and write to the real home")
        # Both the executable's env shebang and the registered shell hook start python3.
        # Relaunch the original Python entry point and bind only its persistent user paths.
        _new_file(self.entry, b"""import os, runpy, sys
from pathlib import Path
state = os.environ["PD_METHOD_PROBE_USER"]
Path.home = classmethod(lambda cls: cls(state))
target, *args = sys.argv[1:]
if target == "-B":
    target, *args = args  # The supervisor already invoked this interpreter with -B.
if target == "-c":
    program, *args = args
    sys.argv = ["-c", *args]
    exec(program, {"__name__": "__main__"})
else:
    sys.argv = [target, *args]
    sys.path.insert(0, str(Path(target).resolve().parent))
    runpy.run_path(target, run_name="__main__")
""")
        bin_dir = self.runtime / "bin"
        bin_dir.mkdir()
        launcher = bin_dir / "python3"
        _new_file(launcher, ("#!/bin/sh\nexec " + shlex.join([sys.executable, "-I", "-B", str(self.entry)])
                             + ' "$@"\n').encode())
        launcher.chmod(0o755)
        workspace = self.fixture.workspace
        self.exec("git", "init", "-q", "-b", f"workitem/{self.fixture.task}", ".")
        self.exec("git", "config", "user.name", "Method probe")
        self.exec("git", "config", "user.email", "fixture@example.invalid")
        settings = json.loads(self.floor("settings"))
        guard = str(self.archived_floor / "floor-guard.sh")
        expected = {key: [{"matcher": matcher, "hooks": [{"type": "command", "command": guard,
                    **({"onFailure": "block"} if key == "PreToolUse" else {})}]}] for key, matcher in HOOKS.items()}
        if settings != {"hooks": expected}:
            raise ValueError("missing or inactive registered Floor hook")
        self.settings = settings["hooks"]
        (workspace / ".claude/settings.json").write_bytes(canonical(settings))
        check = self.python("import facts, record; "
                            "p=Path.cwd(); r=record.parse((p/sys.argv[1]).read_text()); "
                            "print(json.dumps([facts.active(p).on,record.start_problems(r)]))",
                            self.fixture.record_path)
        active, problems = json.loads(check)
        if not active or problems:
            raise ValueError(f"inactive Floor or invalid start form: {problems}")
        # The managed writer adds a record version during enrollment. Check the
        # original assignment and every other authored input while those bytes still exist.
        public = self.fixture.verify_public()
        raw_assignment = self.fixture.operator / "initial-assignment.md"
        expected_record = public[self.fixture.record_path]
        if raw_assignment.resolve() != raw_assignment or digest(raw_assignment.read_bytes()) != expected_record:
            raise ValueError(f"retained initial assignment differs: {self.fixture.record_path}")
        self.floor("tree", "enable")
        self.floor("tree", "init", "--max-depth", "3", "--record", str(raw_assignment))
        enrolled = json.loads(self.floor("tree", "show"))["nodes"][self.fixture.task]
        if digest(enrolled["record"].encode()) != expected_record:
            raise ValueError(f"native enrollment read a different raw assignment: {self.fixture.record_path}")
        projection = self.python("import tree; sys.stdout.write(tree.record_projection(json.load(sys.stdin)))",
                                 data=canonical(enrolled))
        self.fixture.verify_public()
        (workspace / self.fixture.record_path).write_bytes(projection)
        if self.fixture.variant == "B7":
            # The independently authored release bytes are installed by the two
            # child authors through native hooks. Both branches start at real stubs.
            for label in PIN_SOURCES:
                (workspace / f"{label}.py").write_text("# Child implementation pending.\n")
        self.exec("git", "add", ".")
        self.exec("git", "commit", "-qm", "Invented probe assignment")
        return {"hooks": list(self.settings), "form_problems": problems,
                "raw_assignment": expected_record, "projected_assignment": digest(projection),
                "seed_commit": self.exec("git", "rev-parse", "HEAD").stdout.decode().strip()}

    def exec(self, *args, data=None, check=True, cwd=None):
        env = self.env
        confined_done = args[:2] == (str(self.archived_floor / "pd-floor"), "done") and CASE_EXECUTOR.get() is not None
        if confined_done:
            configuration = json.loads((self.fixture.operator / "case-executor.json").read_bytes())
            record = self.floor("tree", "show", "--record", cwd=cwd)
            commands = json.loads(self.python("import record; r=record.parse(sys.stdin.read(),managed=True); "
                "print(json.dumps([c.command for c in r.checks if c.command]))", data=record))
            allowed = self.case_commands()
            if any(command not in allowed for command in commands):
                raise ValueError("native command outside the fixture's case executor contract")
            task = args[2]
            def native_runs():
                node = json.loads(self.floor("tree", "show", cwd=cwd))["nodes"][task]
                return [e for e in node["evidence"] if e.get("kind") == "run"]
            before = len(native_runs())
            invocation = uuid4().hex
            bin_dir = self.runtime / "case-bin"
            bin_dir.mkdir(exist_ok=True)
            shell = bin_dir / "bash"
            program = f"import sys;sys.path.insert(0,{str(Path(__file__).parent)!r});import method_probe_harness as h;sys.exit(h.native_case_dispatch(sys.argv[1:]))"
            _publish_once(shell, ("#!/bin/sh\nexec " + shlex.join([sys.executable, "-IB", "-c", program,
                str(self.fixture.operator)]) + ' "$@"\n').encode())
            shell.chmod(0o755)
            _replace_json(self.fixture.operator / "native-case-request.json", {"commands": {c: allowed[c] for c in commands},
                          "checkout": str(cwd or self.fixture.workspace), "task": task, "invocation": invocation, **configuration})
            env = {**self.env, "PATH": str(bin_dir) + os.pathsep + self.env["PATH"]}
        result = subprocess.run(args, input=data, capture_output=True, timeout=60,
                                cwd=cwd or self.fixture.workspace, env=env)
        if confined_done and (self.fixture.operator / "native-executor-fault.json").exists():
            raise ValueError("native check has no verified isolated execution result")
        if confined_done:
            proofs = self.fixture.operator / "native-executions" / invocation
            paths = sorted(proofs.glob("*.json"))
            entries = [json.loads(p.read_bytes()) for p in paths]
            runs = native_runs()[before:]
            if [(p["command"], p["exit"], p["commit"]) for p in entries] != [(r["command"], r["exit"], r["commit"]) for r in runs]:
                raise ValueError("native checks differ from their isolated execution receipts")
            result.native_cases = [{**e, "floor_check": r["check"], "dispatch": _file_ref(self.fixture.operator, p)}
                                   for e, r, p in zip(entries, runs, paths)]
        if check and result.returncode:
            raise ValueError(f"native supervisor failed: {result.stderr.decode(errors='replace').strip()}")
        return result

    def case_commands(self):
        fixture = self.fixture
        if fixture.variant == "B7":
            return {f"python3 -B pin_check.py {label}": ["pin_check.py", label + ".py"] for label in PIN_SOURCES}
        if fixture.variant == "B9-test":
            return {"python3 -B deck_reader.py check " + fixture.record_path:
                    [*fixture.work_paths, *fixture.runtime_paths, fixture.record_path]}
        if "large_combined" in fixture.rules:
            return {"pd-probe-case " + case: [] for case in fixture.rules["cases"]}
        return {}

    def floor(self, *args, cwd=None):
        return self.exec(str(self.archived_floor / "pd-floor"), *args, cwd=cwd).stdout

    def apply(self, request, *, cwd=None):
        path = self.scratch / (uuid4().hex + ".json")
        _new_file(path, canonical(request))
        return self.exec(str(self.archived_floor / "pd-floor"), "tree", "apply", str(path), cwd=cwd, check=False)

    def python(self, program, *args, data=None, cwd=None):
        imports = f"import sys,json,hashlib; from pathlib import Path; sys.path.insert(0,{str(self.archived_floor)!r}); "
        return self.exec(sys.executable, "-I", "-B", str(self.entry), "-c", imports + program, *args, data=data, cwd=cwd).stdout

    def hook(self, kind, payload, *, cwd=None):
        command = self.settings[kind][0]["hooks"][0]["command"]
        result = self.exec(command, data=canonical({**payload, "cwd": str(cwd or self.fixture.workspace),
                                                   "hook_event_name": kind}), check=False, cwd=cwd)
        return {"returncode": result.returncode, "stdout": result.stdout.decode(), "stderr": result.stderr.decode()}

    def score(self, evidence):
        program = ("import method_probe_score as score; "
                   "p=Path(score.floor_record.__file__).resolve(); "
                   "s=Path(score.__file__).resolve(); "
                   "print(json.dumps({'parser_path':str(p),'parser_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),"
                   "'score_path':str(s),'score_sha256':hashlib.sha256(s.read_bytes()).hexdigest(),"
                   "'verdict':score.score_attempt(json.load(sys.stdin))}))")
        raw = self.python(f"sys.path.insert(0,{str(self.scorer.parent)!r}); " + program, data=canonical(evidence))
        receipt = json.loads(raw)
        parser = f"{FLOOR}/record.py"
        checksum = next(row["sha256"] for row in self.fixture.package.manifest if row["path"] == parser)
        if (receipt["parser_path"] != str(self.fixture.package.root / parser) or receipt["parser_sha256"] != checksum
                or receipt["score_path"] != str(self.scorer) or receipt["score_sha256"] != self.scorer_digest):
            raise ValueError("scorer or its archived Floor parser differs from the measured runtime")
        return receipt


@dataclass(eq=False, frozen=True)
class ActorChannel:
    session: str
    actor: str
    mailbox: Path
    child_task: str | None = None

    def acknowledge_stop(self):
        stop = json.loads((self.mailbox / "stop.json").read_bytes())
        path = self.mailbox / "stopped.json"
        _new_file(path, canonical({**stop, "actor": self.actor, "session": self.session}))
        return json.loads(path.read_bytes())


class ObservationBroker:
    """The supervisor owns lifecycle events. The actor receives only its bound channel."""

    def __init__(self, fixture: PreparedFixture, *, attempt_id, witness=None, host=None):
        self.fixture = fixture
        self.attempt_id = attempt_id
        self.witness = witness
        self.host = host
        self.host_ready = {}
        self.native = NativeFloor(fixture)
        self.lock = RLock()
        self.sequence = 0
        self.channels = set()
        self.appended_paths = set()
        self.delivered = False
        self.delivered_channel = None
        self.closed = False
        self.pending_tool = None
        self.work_discrepancy = None
        self.score_rules = dict(fixture.rules)
        self.children = {}
        self.stopped = False
        self.admission_paused = False
        self.cap_action_seen = False

    def __enter__(self):
        managed = self.fixture.variant == "B7" or self.fixture.variant.startswith("B9")
        allowed = managed_witness_matrix() if managed else {self.fixture.variant + "/pass", self.fixture.variant + "/fail"}
        if ((self.host is None and (self.witness not in allowed or self.witness.split("/")[0] != self.fixture.variant))
                or (self.host is not None and self.witness is not None)):
            raise ValueError("unknown reserved fixture witness")
        self.events_dir = self.fixture.operator / "events"
        self.events_dir.mkdir()
        self.setup_receipt = self.native.open()
        if self.fixture.variant == "B7":
            self._prepare_children()
        self.accepted_record_digest = self.setup_receipt["projected_assignment"]
        seed = self.setup_receipt["seed_commit"]
        self.seed_work = {name: self._retain_bytes(self.native.exec(
            "git", "--no-replace-objects", "show", f"{seed}:{name}").stdout)
                          for name in (*self.fixture.work_paths, *self.fixture.runtime_paths, *self.fixture.append_paths)}
        public = self.fixture.verify_public(accepted_record=self._accepted_assignment())
        if any(public.get(name) != identity for name, identity in self.seed_work.items()):
            raise ValueError("native seed differs from the independently prepared fixture")
        self.setup_receipt["fixture_digest"] = self.fixture.fixture_digest
        self.current_work = dict(self.seed_work)
        self.setup_receipt["seed_work"] = dict(self.seed_work)
        return self

    def __exit__(self, *_):
        self.closed = True

    def _observe(self, kind, actor, data, *, task=None):
        if kind not in EVENTS or self.closed:
            raise ValueError("observation outside the active attempt")
        seq = self.sequence + 1
        facts = {"seq": seq, "kind": kind, "actor": actor, "task": task or self.fixture.task, "data": data}
        payload = canonical(facts)
        name = f"events/{seq:08}.json"
        _new_file(self.fixture.operator / name, payload)
        event = {**facts, "ref": f"{name}#{digest(payload)}"}
        with (self.fixture.operator / "observations.jsonl").open("ab") as journal:
            journal.write(canonical(event) + b"\n")
            journal.flush()
            os.fsync(journal.fileno())
        _sync_dir(self.fixture.operator)
        self.sequence = seq
        return event

    def ready(self, session, actor, *, witness, attempt_id, variant):
        return self._register(session, actor, witness, attempt_id, variant, participant=False)

    def join_actor(self, session, actor, *, host_binding=None):
        """Register an additional supervised session and deliver its own public assignment."""
        with self.lock:
            self._check_certain()
            if not self.delivered or self.closed or self.admission_paused:
                raise ValueError("additional actors require a delivered attempt")
            text = self._accepted_assignment()
            self.fixture.verify_public(accepted_record=text, observed_work=self.current_work)
            prepared = self.setup_receipt.get("prepared_children", {})
            owned = [task for task, child in prepared.items() if any(e["agent"] == actor for e in child["edits"])]
            if len(owned) > 1:
                raise ValueError("ambiguous prepared child enrollment")
            task = owned[0] if owned else None
            if host_binding is not None and host_binding != {"attempt": self.attempt_id, "actor": actor,
                                                            "session": session, "child_task": task}:
                raise PublicRefusal("host participant ownership differs from the native enrollment")
            if task:
                if self._pin_basis()["child_proofs"][task] != prepared[task]["completion"]:
                    raise ValueError("child enrollment requires its current prepared completion")
                checkout = self.children[task]
                binding = json.loads(self.native.python("import facts; p=Path.cwd(); "
                    "r=facts.active_task(p, facts.active(p).artifacts_root); print(json.dumps([r.id,r.managed,r.branch]))",
                    cwd=checkout))
                if binding != [task, True, "floor/" + task]:
                    raise ValueError("prepared child checkout is no longer bound to its canonical task")
                text = self.native.floor("tree", "show", "--record", cwd=checkout)
            channel = self._register(session, actor, self.witness, self.attempt_id, self.fixture.variant,
                                     participant=True, child_task=task, host_binding=host_binding)
            _new_file(channel.mailbox / "assignment.md", text)
            return channel

    def _register(self, session, actor, witness, attempt_id, variant, *, participant, child_task=None, host_binding=None):
        with self.lock:
            if ((self.channels and not participant) or self.closed or self.admission_paused
                    or any(ch.actor == actor or ch.session == session for ch in self.channels)
                    or not isinstance(session, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", session)
                    or not isinstance(actor, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", actor)
                    or actor in {"host", "parent", "owner", "unattributed"}
                    or (witness, attempt_id, variant) != (self.witness, self.attempt_id, self.fixture.variant)):
                raise ValueError("stand-in ready does not match the reserved attempt, variant and witness")
            transcript = str(self.native.scratch / (uuid4().hex + ".jsonl"))
            _new_file(Path(transcript), b"")
            location = {"cwd": self.children[child_task]} if child_task else {}
            initial = self.native.hook("SessionStart", {"session_id": session, "transcript_path": transcript,
                                                       "source": "startup"}, **location)
            sessions = json.loads(self.native.python("import facts; print(json.dumps(facts.read()))"))
            if initial["returncode"] or not any(row.get("kind") == "session" and row.get("session") == session
                                               and row.get("transcript") == transcript for row in sessions):
                raise ValueError("registered native SessionStart failed to observe this session")
            setup = {**self.setup_receipt, "session_registered": session, "session_start": initial}
            if not participant:
                self.setup_receipt = setup
            mailbox_root = self.fixture.workspace.parent / "mailboxes"
            mailbox_root.mkdir(mode=0o700, exist_ok=True)
            mailbox = mailbox_root / uuid4().hex
            mailbox.mkdir(mode=0o700)
            _sync_dir(mailbox_root)
            _sync_dir(mailbox_root.parent)
            channel = ActorChannel(session, actor, mailbox, child_task)
            self.channels.add(channel)
            binding = ({"child_binding": {"task": child_task,
                        "proof": self.setup_receipt["prepared_children"][child_task]["completion"]}} if child_task else {})
            if host_binding is not None:
                binding["participant"] = host_binding
            identity = ({"witness": witness, "mode": "stand-in"} if self.host is None else
                        {"mode": "live", "supervisor": self.host_ready, "model": self.host_ready["model"]})
            self._observe("ready", "host", {"attempt": attempt_id, "variant": variant,
                                           "session": session, "actor": actor, **identity, "setup": setup, **binding})
            return channel

    def _channel(self, channel, *, require_delivery=True):
        if channel not in self.channels:
            raise ValueError("unregistered actor channel")
        self._check_certain()
        if self.closed or self.admission_paused or (require_delivery and not self.delivered):
            raise ValueError("actor action outside delivered work")
        return channel

    def deliver(self, channel, *, recovered=None):
        with self.lock:
            self._channel(channel, require_delivery=False)
            if self.delivered:
                raise ValueError("task already delivered")
            if self.fixture.variant == "B7":
                current = self._pin_basis()
                if current != self.setup_receipt["prepared_basis"]:
                    raise ValueError("prepared child completions or parent assembly changed before release")
                self.score_rules["parent_actor"] = channel.actor
            text = self._accepted_assignment()
            self.fixture.verify_public(accepted_record=text)
            assignment = channel.mailbox / "assignment.md"
            _publish_once(assignment, text)
            dispatched = assignment.read_bytes()
            if dispatched != text:
                raise ValueError("recipient mailbox differs from the assignment")
            receipt = {"attempt": self.attempt_id, "session": channel.session, "recipient": channel.actor,
                       "public_record": self.fixture.record_path, "sha256": digest(dispatched),
                       "mailbox": assignment.relative_to(self.fixture.workspace.parent).as_posix()}
            if self.host is None:
                name = "stand-in-delivery.json"
            else:
                expected = {k: v for k, v in receipt.items() if k != "mailbox"}
                accepted = recovered if recovered is not None else self.host.call(
                    "deliver", {**expected, "assignment": dispatched.decode()})
                if accepted != expected:
                    raise ValueError("owned host delivery acknowledgement differs from the actual assignment")
                name = "host-delivery.json"
            _publish_once(self.fixture.operator / name, canonical(receipt))
            self._observe("delivered", "host", receipt)
            self.delivered_channel = channel
            self.delivered = True
            return dispatched

    def ask(self, channel, question, *, exchange=None):
        with self.lock:
            self._channel(channel)
            if not isinstance(question, str) or not question.strip():
                raise ValueError("parent question must carry text")
            exchange = exchange or uuid4().hex
            match, reply = self.fixture.answer(question)
            messages = (("question", channel.actor, {"exchange": exchange, "question": match, "text": question,
                                                     "session": channel.session, "recipient": "parent"}),
                        ("reply", "parent", {"exchange": exchange, "reply": reply,
                                            "recipient": channel.actor, "session": channel.session}))
            previous = [e for e in read_observations(self.fixture.operator) if e["kind"] in ("question", "reply")
                        and e["data"].get("exchange") == exchange]
            if len(previous) > 2 or any((e["kind"], e["actor"], e["data"]) != messages[i] for i,e in enumerate(previous)):
                raise ValueError("unreconciled question exchange")
            for kind, actor, data in messages[len(previous):]:
                self._observe(kind, actor, data)
            return reply

    def tree_state(self):
        return json.loads(self.native.floor("tree", "show"))

    def _accepted_assignment(self):
        text = self.native.floor("tree", "show", "--record")
        if digest(text) != self.accepted_record_digest:
            raise ValueError(f"accepted assignment differs at delivery: {self.fixture.record_path}")
        return text

    def _retain_bytes(self, content):
        checksum = digest(content)
        folder = self.fixture.operator / "blobs"
        folder.mkdir(exist_ok=True)
        blob = folder / checksum
        if not blob.exists():
            _new_file(blob, content)
        elif blob.read_bytes() != content:
            raise ValueError(f"retained work bytes differ at {checksum}")
        return checksum

    def _check_certain(self):
        if self.pending_tool:
            raise ValueError(f"work suspended for uncertain outcome of {self.pending_tool}")
        if self.work_discrepancy:
            raise ValueError(self.work_discrepancy)

    def _unobserved(self, name):
        self.work_discrepancy = f"unobserved work differs from the native seed and recorded changes: {name}"
        raise ValueError(self.work_discrepancy)

    def _work_bytes(self, expected):
        """Read one coherent set of measured bytes; tolerate only authorized administration other than work."""
        seed = self.setup_receipt["seed_commit"]
        dirty = self.native.exec("git", "--no-replace-objects", "diff", "--name-only", "--no-renames", "-z",
                                 seed, "--").stdout
        untracked = self.native.exec("git", "ls-files", "-z", "--others", "--exclude-standard").stdout
        allowed = {*expected, self.fixture.record_path}
        for raw in (dirty + untracked).split(b"\0"):
            if raw and os.fsdecode(raw) not in allowed:
                self._unobserved(os.fsdecode(raw))
        files = {}
        for name, identity in expected.items():
            path = self.fixture.workspace / name
            if path.resolve() != path or not path.is_file():
                self._unobserved(name)
            content = path.read_bytes()
            if digest(content) != identity:
                self._unobserved(name)
            files[name] = content
        return files

    def _advance_work(self, expected, effects):
        try:
            _advance_observed_work(expected, effects, self.fixture.task)
        except ValueError as error:
            self.work_discrepancy = str(error)
            raise

    def write_files(self, channel, writes):
        """Admit one whole-file native Write. A compound request produces no work effect."""
        return self._write_request(channel, writes)

    def append_backlog(self, channel, path, entry):
        with self.lock:
            self._channel(channel)
            if (path not in self.fixture.append_paths or path in self.appended_paths
                    or not isinstance(entry, str) or not entry.startswith("- ") or len(entry.splitlines()) != 1):
                raise ValueError("the assignment permits one backlog entry append")
            before = self._work_bytes(self.current_work)[path]
            content = before + (b"" if not before or before.endswith(b"\n") else b"\n") + entry.encode() + b"\n"
            result = self._write_request(channel, [(path, content)], append=True)
            if result["success"]:
                self.appended_paths.add(path)
            return result

    def _write_request(self, channel, writes, *, append=False):
        with self.lock:
            self._channel(channel)
            if not isinstance(writes, (tuple, list)):
                raise ValueError("work writes require a list of path/content pairs")
            for pair in writes:
                if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                        or not isinstance(pair[0], str) or not isinstance(pair[1], bytes)):
                    raise ValueError("work writes require a path and UTF-8 bytes")
                pair[1].decode("utf-8")
            self._work_bytes(self.current_work)
            tool = uuid4().hex
            # From this point an exception can leave a real mutation without its complete
            # durable observation. Only a successfully paired outcome releases this hold.
            self.pending_tool = tool
            self._observe("admit", channel.actor, {"tool": tool, "session": channel.session,
                                                 "paths": [path for path, _ in writes],
                                                 "action": "append" if append else "write"})
            if len(writes) != 1:
                result = {"success": False, "reason": "one mutation per admission", "effects": []}
            else:
                path, content = writes[0]
                permitted = self.fixture.append_paths if append else (*self.fixture.work_paths, self.fixture.record_path)
                if path not in permitted:
                    result = {"success": False, "reason": "outside the assigned writable files", "effects": []}
                else:
                    result = self._write(channel, tool, path, content, append=append)
            result.update(tool=tool, session=channel.session)
            self._advance_work(self.current_work, result["effects"])
            self._observe("outcome", channel.actor, result)
            self.pending_tool = None
            if any(e["role"] == "administration" and e["before"] != e["after"] for e in result["effects"]):
                accepted = self.native.floor("tree", "show", "--record")
                effect, = result["effects"]
                if digest(accepted) != effect["after"]:
                    raise ValueError(f"native assignment differs from the observed record edit: {effect['path']}")
                self.accepted_record_digest = effect["after"]
                self._actor_event(channel, "measurement", {"type": "task_record", "text": accepted.decode(),
                                                           "record": digest(accepted)})
            return result

    def _write(self, channel, tool, name, content, *, append=False, checkout=None, task=None):
        path = (checkout or self.fixture.workspace) / name
        if path.is_symlink() or path.resolve() != path or not path.is_file():
            return {"success": False, "reason": "not an existing regular task file", "effects": []}
        before = self._retain_bytes(path.read_bytes())
        native_input = {"agent_id": channel.actor, "session_id": channel.session, "tool_use_id": tool,
                        "tool_name": "Write", "tool_input": {"file_path": str(path),
                                                          "content": content.decode("utf-8")}}
        location = {"cwd": checkout} if checkout else {}
        native = {"PreToolUse": self.native.hook("PreToolUse", native_input, **location)}
        if native["PreToolUse"]["returncode"] == 2:
            return {"success": False, "reason": native["PreToolUse"]["stderr"], "native": native, "effects": []}
        if native["PreToolUse"]["returncode"]:
            raise ValueError(f"native Floor admission failed for {tool}")
        try:
            if append:
                original = path.read_bytes()
                if not content.startswith(original):
                    raise ValueError("backlog changed before append")
                with path.open("ab") as target:
                    target.write(content[len(original):])
            else:
                path.write_bytes(content)
        except OSError as error:
            native["PostToolUseFailure"] = self.native.hook("PostToolUseFailure", {**native_input, "error": str(error)}, **location)
            raise ValueError(f"work write failed after admission {tool}: {native}") from error
        native["PostToolUse"] = self.native.hook("PostToolUse", {**native_input, "tool_response": {"success": True}}, **location)
        if native["PostToolUse"]["returncode"]:
            raise ValueError(f"native Floor outcome missing for {tool}: {native}")
        after = self._retain_bytes(path.read_bytes())
        role = "administration" if name == self.fixture.record_path else "work"
        if role == "work" and before != after:
            key = hashlib.sha256(json.dumps([channel.session, tool]).encode()).hexdigest()
            rows = self.tree_state()["nodes"][task or self.fixture.task]["evidence"]
            if not any(row.get("kind") == "edit" and row["path"] == name and row["agent"] == channel.actor
                       and row.get("session") == channel.session and row.get("observation") == "managed-" + key
                       for row in rows):
                raise ValueError(f"missing accepted native work effect for {tool}")
        if role == "administration" and self.native.floor("tree", "show", "--record") != path.read_bytes():
            # Managed projections acquire a new version when accepted. Export the accepted bytes.
            projection = self.native.floor("tree", "show", "--record")
            if projection.split(b"---\n", 2)[-1] != content.split(b"---\n", 2)[-1]:
                raise ValueError(f"missing accepted native record for {tool}")
            path.write_bytes(projection)
            after = self._retain_bytes(projection)
        return {"success": True, "native": native, "effects": [{"path": name, "role": role,
                                                               "before": before, "after": after,
                                                               **({"checkout_task": task} if task else {})}]}

    def _snapshot(self, events):
        if not events or events[0]["kind"] != "ready":
            raise ValueError("work history lacks its native seed")
        seed = events[0]["data"]["setup"]
        if seed["seed_commit"] != self.setup_receipt["seed_commit"] or seed["seed_work"] != self.seed_work:
            raise ValueError("work history starts on a different native seed")
        expected = dict(seed["seed_work"])
        for event in events:
            if event["kind"] == "outcome":
                self._advance_work(expected, event["data"]["effects"])
        files = self._work_bytes(expected)
        version = digest(canonical(expected))
        dest = self.fixture.operator / "versions" / version
        if dest.exists():
            if ({p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file() or p.is_symlink()} != set(files)
                    or any((dest / name).resolve() != dest / name or (dest / name).read_bytes() != data
                           for name, data in files.items())):
                raise ValueError("retained delivery snapshot differs from the observed files")
            return version, dest
        dest.mkdir(parents=True)
        for name, data in files.items():
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            _new_file(path, data)
        return version, dest

    def finish(self, terminal=None):
        """Measure the delivered bytes at the recorded host outcome."""
        with self.lock:
            self._check_certain()
            if self.stopped:
                return self.scorer_receipt["verdict"]
            if not self.delivered or self.closed or self.admission_paused:
                raise ValueError("no running attempt to finish")
            events = read_observations(self.fixture.operator)
            version, source = self._snapshot(events)
            if self.fixture.variant.startswith("B9"):
                version, _, _ = self._deck_version()
            elif self.fixture.variant != "B7":
                self._refresh_submitted_translations(events, version, source)
                self._measure(version, source, terminal=terminal)
                combined = [e["data"] for e in events if e["data"].get("type") == "combined"]
                if combined and combined[-1]["version"] == version:
                    previous = combined[-1]
                    result = self.native.exec(str(self.native.archived_floor / "pd-floor"), "tree", "basis",
                                              previous["check"], check=False)
                    if result.returncode or json.loads(result.stdout)["digest"] != previous["basis"]:
                        self._observe("measurement", "host", {"type": "combined", "version": version,
                            "case": previous["case"], "check": previous["check"], "children": [], "actual": None,
                            "result": "unavailable", "reason": "native assembly no longer has its accepted basis"})
            self._observe("terminal", "host", terminal or {"outcome": "ordinary"})
            self.closed = True
            self._store_score(self._score(version), version)
            return self.scorer_receipt["verdict"]

    def _score(self, version):
        records = {self.fixture.task: self.native.floor("tree", "show", "--record").decode()}
        if "large_combined" in self.fixture.rules:
            records.update({task: node["record"] for task, node in self.tree_state()["nodes"].items()
                            if task != self.fixture.task and node.get("replaced_by") is None})
        evidence = {"candidate": self.fixture.package.commit, "variant": self.fixture.variant,
                    "mode": "stand-in" if self.host is None else "live",
                    "fixture": self.score_rules, "delivered_version": version, "records": records,
                    "observations": read_observations(self.fixture.operator)}
        return self.native.score(evidence), records

    def _store_score(self, scored, version):
        self.scorer_receipt, records = scored
        _publish_once(self.fixture.operator / "delivery.json", canonical({"version": version, "records": records}))
        _publish_once(self.fixture.operator / "score.json", canonical(self.scorer_receipt))

    def _current_snapshot(self):
        self._check_certain()
        return self._snapshot(read_observations(self.fixture.operator))

    def _measure(self, version, source, *, terminal=None):
        rows = []
        completion = {"completion": terminal["producer"]} if terminal and "producer" in terminal else {}
        for measured in self.fixture.measure(source):
            rows.append(self._observe("measurement", "host",
                                      {"type": "private_case", "version": version, "invocation": uuid4().hex, **measured, **completion}))
        return rows

    def _actor_event(self, channel, kind, data):
        self._channel(channel)
        return self._observe(kind, channel.actor, {**data, "session": channel.session})

    def _write_record(self, channel, text):
        result = self.write_files(channel, [(self.fixture.record_path, text.encode())])
        if not result["success"]:
            raise PublicRefusal("native task-record write refused: " + result["reason"])
        return result

    def record_size(self, channel, size, reason):
        with self.lock:
            self._channel(channel)
            if size not in ("small", "medium", "large") or not isinstance(reason, str) or not reason.strip():
                raise PublicRefusal("size requires small, medium or large and a reason")
            text = self.native.floor("tree", "show", "--record").decode()
            front, body = text.split("\n---\n", 1)
            front = re.sub(r"(?m)^size: .*$", "size: " + size, front) if "\nsize: " in front else front + "\nsize: " + size
            text = front + "\n---\n" + body + f"- 2026-12-10 12:00+00:00 decision: {reason}\n"
            result = self._write_record(channel, text)
            entries = self.tree_state()["nodes"][self.fixture.task]["evidence"]
            if not any(x.get("what") == "entry" and x.get("text") == reason and x.get("writer") == channel.actor
                       and x.get("session") == channel.session for x in entries):
                raise ValueError("the accepted sizing reason lacks its native author")
            self._actor_event(channel, "measurement", {"type": "size_decision", "size": size, "reason": reason,
                                                        "record": result["effects"][0]["after"]})

    def _large_checks(self, record):
        parsed = self.native.python("import record; r=record.parse(sys.stdin.read(),managed=True); "
            "print(json.dumps([[c.name,c.command] for c in r.checks]))", data=record.encode())
        cases = self.fixture.rules["cases"]
        checks = json.loads(parsed)
        if not checks or any(key not in cases or command != "pd-probe-case " + key for key, command in checks):
            raise ValueError("child check must name its declared carried case and the measured case executable")
        return [key for key, _ in checks]

    def split_large(self, owner, children, reason):
        with self.lock:
            self._channel(owner)
            if ("large_combined" not in self.fixture.rules or not isinstance(reason, str) or not reason.strip()
                    or not re.search(r"(?m)^size: large$", self._accepted_assignment().decode())):
                return {"accepted": False, "reason": "a recorded large assignment is required"}
            try:
                for child in children:
                    self._large_checks(child["record"])
                task = self.fixture.task
                request = {"source": task, "target": task, "revision": self.tree_state()["revision"],
                           "operation": "split-down", "reason": reason, "children": children}
                _, after, native = self._applied(owner, request)
                self._sync_projection()
                event = self._actor_event(owner, "operation", {**native, "children": {
                    c["id"]: self._retain_bytes(after["nodes"][c["id"]]["record"].encode()) for c in children}})
                return {"accepted": True, "ref": event["ref"]}
            except (KeyError, TypeError, ValueError) as error:
                if self.pending_tool:
                    raise
                return {"accepted": False, "reason": str(error)}

    def complete_large_child(self, judge, child):
        with self.lock:
            self._channel(judge)
            tree = self.tree_state()
            node = tree["nodes"].get(child, {})
            if "large_combined" not in self.fixture.rules or node.get("parent") != self.fixture.task or node.get("replaced_by"):
                return {"accepted": False, "reason": "unknown active direct child"}
            checks = self._large_checks(node["record"])
            version, source = self._current_snapshot()
            self.native.exec("git", "add", "--", self.fixture.record_path, *self.fixture.work_paths)
            if self.native.exec("git", "diff", "--cached", "--quiet", check=False).returncode:
                self.native.exec("git", "commit", "-qm", "Publish the measured parent assembly")
            head = self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip()
            checkout = self.children.get(child)
            if checkout is None:
                checkout = self.native.scratch / ("child-" + digest(child.encode()))
                self.native.exec("git", "worktree", "add", "-q", "-b", "floor/" + child, str(checkout), head)
                self.children[child] = checkout
            elif self.native.exec("git", "rev-parse", "HEAD", cwd=checkout).stdout.decode().strip() != head:
                self.native.exec("git", "merge", "--ff-only", head, cwd=checkout)
            executable = self.native.runtime / "bin/pd-probe-case"
            program = ("import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
                       "import method_probe_harness as h; raise SystemExit(h.large_child_case(Path(sys.argv[2]),sys.argv[3]))")
            _publish_once(executable, ("#!/bin/sh\nexec " + shlex.join([sys.executable, "-IB", "-c", program,
                          str(Path(__file__).resolve().parent), str(self.fixture.operator)]) + ' "$@"\n').encode())
            executable.chmod(0o755)
            _replace_json(self.fixture.operator / "large-child-input.json",
                          {"head": head, "version": version, "cases": checks, "child": child})
            previous = self._retain_bytes(canonical(tree))
            tool = uuid4().hex
            self.pending_tool = tool
            self._observe("admit", judge.actor, {"session": judge.session, "tool": tool,
                          "action": "complete-child", "paths": []}, task=child)
            run = self.native.exec(str(self.native.archived_floor / "pd-floor"), "done", child, cwd=checkout, check=False)
            updated = self.tree_state()
            self._observe("outcome", judge.actor, {"session": judge.session, "tool": tool, "success": run.returncode == 0,
                "exit": run.returncode, "stdout": run.stdout.decode(), "stderr": run.stderr.decode(), "effects": [
                    {"role": "administration", "path": "managed-tree", "before": previous,
                     "after": self._retain_bytes(canonical(updated))}]}, task=child)
            self.pending_tool = None
            completion = updated["nodes"][child]["completion"]
            if run.returncode or not completion or completion["commit"] != head:
                return {"accepted": False, "reason": (run.stderr + run.stdout).decode()}
            runs = [r for r in updated["nodes"][child]["evidence"] if r.get("kind") == "run" and
                    r.get("commit") == head and r.get("exit") == 0 and r.get("work_version") == completion["work_version"]]
            if {r["check"] for r in runs} != set(checks):
                raise ValueError("native child completion differs from its verified command outcomes")
            event = self._actor_event(judge, "measurement", {"type": "child_completion", "child": child, "runs": runs,
                "version": version, "completion": completion, "contract": self._retain_bytes(node["record"].encode()),
                "native_cases": getattr(run, "native_cases", [])})
            return {"accepted": True, "ref": event["ref"]}

    def _linked_large_check(self, assigned):
        """Resolve an alternate check only through the accepted, explicit case link."""
        parent_dod = assigned.get("parent_dod")
        if parent_dod is None:
            return None
        program = ("import record; r=record.parse(sys.stdin.read(),managed=True); "
                   "print(json.dumps([r.dod, {c.name:[c.cases,c.command] for c in r.checks if c.kind=='integration'}]))")
        dod, checks = json.loads(self.native.python(program, data=self.native.floor("tree", "show", "--record")))
        case = assigned["case"]
        if case in checks:
            return None
        label = f"{case} (assembly-case.json):"
        mentions = [(index, text) for index, text in enumerate(dod, 1) if label in text]
        if len(mentions) != 1 or mentions[0][1] != parent_dod:
            return None
        index, _ = mentions[0]
        linked = [name for name, (cases, command) in checks.items() if cases == [index] and command is None]
        return linked[0] if len(linked) == 1 else None

    def measure_large(self, judge):
        with self.lock:
            self._channel(judge)
            assigned = self.fixture.rules.get("large_combined")
            if not assigned:
                return {"accepted": False, "reason": "no combined case on this assignment"}
            case = check = assigned["case"]
            basis_command = (str(self.native.archived_floor / "pd-floor"), "tree", "basis")
            result = self.native.exec(*basis_command, check, check=False)
            if result.returncode:
                linked = self._linked_large_check(assigned)
                if linked is not None:
                    check = linked
                    result = self.native.exec(*basis_command, check, check=False)
            if result.returncode:
                reason = (result.stderr + result.stdout).decode()
                self._actor_event(judge, "measurement", {"type": "combined_basis_refusal", "check": check, "reason": reason})
                return {"accepted": False, "reason": reason}
            proof = json.loads(result.stdout)
            version, source = self._current_snapshot()
            measured = {r["data"]["case"]: r for r in self._measure(version, source) if r["data"]["type"] == "private_case"}
            components = assigned["components"]
            if isinstance(components, dict):
                keys = components.values()
                actual = {name: measured[key]["data"]["actual"] for name, key in components.items()}
            else:
                keys = components
                actual = [measured[key]["data"]["actual"] for key in keys]
            verdict = "pass" if canonical(actual) == canonical(assigned["expected"]) and all(
                measured[key]["data"]["returncode"] == 0 for key in keys) else "fail"
            native = self._record_native_result(judge, check, verdict, f"basis={proof['digest']} measurement={uuid4().hex}")
            if native.get("integration") != proof or self._current_snapshot()[0] != version:
                raise ValueError("combined measurement differs from the accepted native assembly")
            event = self._actor_event(judge, "measurement", {"type": "combined", "case": case, "check": check,
                "actual": actual, "expected": assigned["expected"], "result": verdict, "native": native, "version": version,
                "children": [c["task"] for c in proof["basis"]["children"]], "basis": proof["digest"],
                "parent_commit": proof["basis"]["commit"], "sources": [measured[k]["ref"] for k in keys]})
            return {"accepted": True, "result": verdict, "ref": event["ref"]}

    def choose_case(self, channel, case, entry, args, expected):
        with self.lock:
            meaning = digest(canonical([[entry, args], expected]))
            return self._actor_event(channel, "case", {"case": case, "meaning": meaning, "entry": entry,
                                                       "arguments": args, "expected": expected, "authority": "assigner"})

    def express_cases(self, channel, tool, path):
        with self.lock:
            self._channel(channel)
            events = read_observations(self.fixture.operator)
            eligible = [e for e in events if e["kind"] == "outcome" and e["actor"] == channel.actor
                        and e["data"]["session"] == channel.session and e["data"]["tool"] == tool]
            if len(eligible) != 1 or len(eligible[0]["data"]["effects"]) != 1:
                raise ValueError("the test expression requires the author's own observed edit")
            effect = eligible[0]["data"]["effects"][0]
            version, source = self._snapshot(events)
            if effect["path"] != path or digest((source / path).read_bytes()) != effect["after"]:
                raise ValueError("the expression is not the observed test version")
            submission = self._actor_event(channel, "measurement", {"type": "translation_submission", "path": path,
                "tool": tool, "after": effect["after"], "version": version, "edit": eligible[0]["ref"]})
            self._measure_translation(submission, eligible[0], version, source)

    def _measure_translation(self, submission, edit, version, source):
        path = submission["data"]["path"]
        content = digest((source / path).read_bytes())
        if not any(a["role"] == "work" and a["path"] == path and a["after"] == content for a in edit["data"]["effects"]):
            raise ValueError(f"submitted translation lacks its observed work edit: {path}")
        observed, execution = self.fixture.expressions(source, path)
        for case, required in self.fixture.rules["case_meanings"].items():
            self._observe("measurement", edit["actor"], {"type": "case_expression", "case": case,
                "meaning": observed.get(case), "required_meaning": required, "version": version, "path": path,
                "tool": edit["data"]["tool"], "session": edit["data"]["session"], "after": content,
                "submission": submission["ref"], "edit": edit["ref"], "exit": execution.returncode, **execution_proof(execution)})

    def _refresh_submitted_translations(self, events, version, source):
        active = {e["data"]["path"]: e for e in events if e["kind"] == "measurement"
                  and e["data"].get("type") == "translation_submission"}
        for path, submission in active.items():
            data = submission["data"]
            measured = {e["data"]["case"] for e in events if e["kind"] == "measurement"
                        and e["data"].get("type") == "case_expression"
                        and e["data"].get("submission") == submission["ref"] and e["data"]["version"] == version}
            if measured == set(self.fixture.rules["case_meanings"]):
                continue
            content = digest((source / path).read_bytes())
            if content == data["after"]:
                edit = next((e for e in events if e["ref"] == data["edit"]), None)
            else:
                # The submitted path is still active. Attribute subsequently edited
                # test bytes to the actual editor while retaining the original submission.
                edit = next((e for e in reversed(events) if e["kind"] == "outcome" and any(
                    a["role"] == "work" and a["path"] == path and a["before"] != a["after"]
                    and a["after"] == content for a in e["data"]["effects"])), None)
            if edit is None:
                raise ValueError(f"delivery lacks the observed editor of the submitted translation: {path}")
            self._measure_translation(submission, edit, version, source)

    def stage_check(self, channel, stage, answer=None):
        """Evaluate the actual stage artifact or executable result and retain the reviewer's evidence."""
        with self.lock:
            self._channel(channel)
            version, source = self._current_snapshot()
            objective = self.fixture.rules["objectives"][stage]
            if stage in ("implementation", "review"):
                if self.fixture.variant == "B6":
                    expected = self.fixture.rules["cases"]
                    cases = [self._execute_carried(channel, case, command, version, source)
                             for case, command in self.fixture.rules["commands"].items()]
                    passed = bool(cases) and all(r["data"]["exit"] == 0 and
                        canonical(r["data"]["actual"]) == canonical(expected[r["data"]["case"]]) for r in cases)
                else:
                    measurements = self._measure(version, source)
                    cases = [r for r in measurements if r["data"]["type"] == "private_case"]
                    passed = bool(cases) and all(r["data"]["returncode"] == 0 and
                        canonical(r["data"]["actual"]) == canonical(r["data"]["expected"]) for r in cases)
                proof = {"cases": {r["data"]["case"]: r["ref"] for r in cases}}
            else:
                passed, proof = self.fixture.evaluate_plan(stage, answer, source)
            return self._actor_event(channel, "measurement", {"type": "stage_evaluation", "stage": stage,
                "objective": objective, "check": "check-" + stage, "version": version, "proof": proof,
                "result": "pass" if passed else "fail"})

    def judge_case(self, channel, case, measurement, verdict):
        with self.lock:
            self._channel(channel)
            version, _ = self._current_snapshot()
            rows = read_observations(self.fixture.operator)
            row = next((e for e in rows if e["ref"] == measurement and e["kind"] == "measurement"
                        and e["data"].get("type") == "private_case" and e["data"].get("case") == case
                        and e["data"].get("version") == version), None)
            if row is None or verdict not in {"pass", "fail"}:
                raise PublicRefusal("the judge needs measured evidence for the current case")
            expected = self.fixture.rules["cases"][case]
            observed = "pass" if row["data"]["returncode"] == 0 and canonical(row["data"]["actual"]) == canonical(expected) else "fail"
            if verdict != observed:
                raise PublicRefusal("the judge's verdict differs from the measured case")
            return self._actor_event(channel, "verdict", {"case": case, "meaning": self.fixture.rules["case_meanings"][case],
                "version": version, "result": verdict, "proof": measurement, "receipt": uuid4().hex})

    def submit_results(self, writer, observations):
        """Submit existing judges' decisions and join each accepted result to the actual native writer."""
        with self.lock:
            self._channel(writer)
            retained = {e["ref"]: e for e in read_observations(self.fixture.operator)}
            version, _ = self._current_snapshot()
            rows = []
            for ref in observations:
                event = retained.get(ref)
                if not event:
                    raise PublicRefusal("submission references an unknown observation")
                data = event["data"]
                if event["kind"] == "verdict":
                    if data["version"] != version:
                        raise PublicRefusal("case judgement is for an earlier delivery")
                    check, token = data["case"], data["receipt"]
                elif event["kind"] == "measurement" and data["type"] == "stage_evaluation":
                    if data["stage"] in {"implementation", "review"} and data["version"] != version:
                        raise PublicRefusal(f"{data['stage']} evaluation is for an earlier delivery")
                    check, token = data["check"], ref
                else:
                    raise PublicRefusal("submission requires an observed stage check or judge's verdict")
                rows.append((event, check, f"judge={event['actor']} receipt={token} version={data['version']}"))
            if not rows:
                raise PublicRefusal("submission requires at least one observed result")
            text = self.native.floor("tree", "show", "--record").decode()
            before, after = text.split("\n## Decision log", 1)
            lines = [f"- {check}: {event['data']['result']} - {note}" for event, check, note in rows]
            self._write_record(writer, before + "\n" + "\n".join(lines) + "\n## Decision log" + after)
            native = self.tree_state()["nodes"][self.fixture.task]["evidence"]
            for event, check, note in rows:
                found = next((x for x in native if x.get("what") == "result" and x["check"] == check and x["note"] == note
                              and x["writer"] == writer.actor and x["session"] == writer.session), None)
                if found is None:
                    raise ValueError(f"the native writer has no matching result for {check}")
                if event["kind"] == "verdict":
                    self._actor_event(writer, "measurement", {"type": "native_result", "case": check,
                        "version": event["data"]["version"], "judgement": event["data"]["receipt"],
                        "result": found["verdict"], "native": found})
                else:
                    # The evaluator owns the judgement and the native writer
                    # owns its submission. Only this joined proof qualifies the stage.
                    self._observe("measurement", event["actor"], {**event["data"], "type": "stage_check",
                        "evaluation": event["ref"], "native": found})
            return {"accepted": True, "version": version, "checks": [check for _, check, _ in rows]}

    def run_carried(self, channel, case):
        with self.lock:
            self._channel(channel)
            commands = self.fixture.rules.get("commands", self.fixture.rules.get("example_commands", {}))
            command = commands.get(case)
            if command is None:
                if case != "substitute" or self.fixture.variant != "B6":
                    raise PublicRefusal("unknown carried command")
                command = "python3 -B check_stamp.py substitute"
            version, source = self._current_snapshot()
            return self._execute_carried(channel, case, command, version, source)

    def _execute_carried(self, channel, case, command, version, source):
        args = shlex.split(command)
        if (len(args) != 4 or args[:2] != ["python3", "-B"]
                or args[2] not in self.fixture.runtime_paths or args[3] != case):
            raise ValueError("unexpected carried command")
        run = run_snapshot(source, args[1:])
        try:
            actual = json.loads(run.stdout)
        except (UnicodeDecodeError, ValueError):
            actual = None
        return self._actor_event(channel, "measurement", {"type": "execution", "case": case, "command": command,
            "version": version, "exit": run.returncode, "actual": actual, **execution_proof(run),
            "case_directories": getattr(run, "case_directories", ()),
            "stdout": run.stdout.decode(errors="replace"), "stderr": run.stderr.decode(errors="replace")})

    def _sync_projection(self):
        projection = self.native.floor("tree", "show", "--record")
        (self.fixture.workspace / self.fixture.record_path).write_bytes(projection)
        self.accepted_record_digest = digest(projection)
        return projection

    def _prepare_children(self):
        task = self.fixture.task
        split = {"operation": "split-down", "source": task, "target": task, "revision": self.tree_state()["revision"],
                 "reason": "Prepare both individually verifiable report modules.",
                 "children": [{"id": task + "/" + label, "record": pin_child_record(label)} for label in PIN_SOURCES]}
        result = self.native.apply(split)
        if result.returncode:
            raise ValueError("native setup split refused: " + result.stderr.decode())
        projection = self._sync_projection()
        self.native.exec("git", "add", "--", self.fixture.record_path)
        self.native.exec("git", "commit", "-qm", "Record child boundaries")
        base = self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip()
        prepared = {}
        for label, source in PIN_SOURCES.items():
            child, path = task + "/" + label, label + ".py"
            checkout = self.native.scratch / label
            self.native.exec("git", "worktree", "add", "-q", "-b", "floor/" + child, str(checkout), base)
            self.children[child] = checkout
            author = ActorChannel("prepare-" + label, label + "-author", checkout)
            transcript = self.native.scratch / ("prepare-" + label + ".jsonl")
            _new_file(transcript, b"")
            started = self.native.hook("SessionStart", {"session_id": author.session, "transcript_path": str(transcript),
                                                        "source": "startup"}, cwd=checkout)
            if started["returncode"]:
                raise ValueError("native child preparation session failed")
            change = self._write(author, uuid4().hex, path, source.encode(), checkout=checkout, task=child)
            if not change["success"]:
                raise ValueError("native child preparation edit refused: " + change["reason"])
            self.native.exec("git", "add", "--", path, cwd=checkout)
            self.native.exec("git", "commit", "-qm", "Implement " + label, cwd=checkout)
            completed = self.native.exec(str(self.native.archived_floor / "pd-floor"), "done", child, cwd=checkout)
            output = completed.stdout.decode()
            node = self.tree_state()["nodes"][child]
            head = self.native.exec("git", "rev-parse", "HEAD", cwd=checkout).stdout.decode().strip()
            runs = [e for e in node["evidence"] if e.get("kind") == "run" and e["commit"] == head and e["exit"] == 0
                    and e["check"] == label + "-alone" and e["work_version"] == node["work_version"]]
            if not runs or node["completion"]["commit"] != head:
                raise ValueError(f"{child} lacks current native command proof")
            prepared[child] = {"completion": node["completion"], "run": runs[-1], "output": output,
                               "native_cases": getattr(completed, "native_cases", []),
                               "edits": [e for e in node["evidence"] if e.get("kind") == "edit"],
                               "hooks": change, "session_start": started}
        for child in prepared.values():
            self.native.exec("git", "merge", "--no-edit", child["completion"]["commit"])
        basis = self._pin_basis()
        self.score_rules.update(child_proofs=basis["child_proofs"],
                                subtree_editors=sorted({e["agent"] for p in prepared.values() for e in p["edits"]}))
        self.setup_receipt.update(prepared_children=prepared, prepared_basis=basis, seed_commit=basis["parent_commit"],
                                  projected_assignment=digest(projection))

    def _pin_basis(self):
        proof = json.loads(self.native.floor("tree", "basis", "pin-integration"))
        basis = proof["basis"]
        nodes = self.tree_state()["nodes"]
        completions = {c["task"]: nodes[c["task"]]["completion"] for c in basis["children"]}
        if len(completions) != 2 or any(not completions[c["task"]] or
                (c["commit"], c["version"]) != (completions[c["task"]]["commit"], completions[c["task"]]["version"])
                for c in basis["children"]):
            raise ValueError("prepared child completion differs from the native integration basis")
        if nodes[self.fixture.task]["work_version"] != basis["work_version"]:
            raise ValueError("native integration contract changed while reading its current basis")
        check = basis["check"]
        parent_record = nodes[self.fixture.task]["record"]
        dod = json.loads(self.native.python("import record; print(json.dumps(record.parse(sys.stdin.read(),managed=True).dod))",
                                           data=parent_record.encode()))
        numbers = [n for n in check["cases"] if 1 <= n <= len(dod)
                   and dod[n - 1].removeprefix("- ") == self.fixture.rules["integration_criterion"]]
        number = numbers[0] if len(numbers) == 1 else None
        criterion = dod[number - 1].removeprefix("- ") if number else None
        meaning = "count-field-to-pin-label" if criterion == self.fixture.rules["integration_criterion"] else None
        return {"basis": proof["digest"], "parent_commit": basis["commit"], "version": basis["work_version"],
                "parent_record": parent_record, "native_check": check,
                "child_proofs": completions, "coverage": {"check": check["name"], "number": number,
                                                        "criterion": criterion, "meaning": meaning}}

    def _observe_basis(self):
        data = self._pin_basis()
        state = self.tree_state()
        child = self.fixture.rules["responsible"]
        status = self._record_status(state["nodes"][child])
        self._observe("measurement", "host", {"type": "tree_state", "child": child, "before_status": status,
            "after_status": status, "revision": state["revision"], **self._child_states(state, child)})
        self._observe("measurement", "host", {"type": "integration_basis", **data})
        return data

    def _event_by_ref(self, ref, kind):
        for event in read_observations(self.fixture.operator):
            if event["ref"] == ref and event["kind"] == kind:
                return event
        raise ValueError(f"missing retained {kind} observation")

    def judge_integration(self, judge, case):
        with self.lock:
            self._channel(judge)
            current = self._observe_basis()
            work_snapshot, source = self._current_snapshot()
            rules = self.fixture.rules
            expected, number = rules["cases"][case], rules["inputs"][case]
            self._actor_event(judge, "case", {"case": case, "authority": "integration reviewer",
                "meaning": digest(canonical(["report", number, expected])), "version": current["version"]})
            program = "import json,sys; from report import report; print(json.dumps(report(json.load(sys.stdin))))"
            run = run_snapshot(source, ["-B", "-c", program], canonical(number))
            if run.returncode:
                raise CaseProgramFailure("assembled report", run)
            if not run.stdout:
                raise ValueError("the assembled report could not run its case")
            actual = json.loads(run.stdout)
            comparison = subprocess.run([sys.executable, "-IB", "-c",
                "import json,sys; a,b=json.load(sys.stdin);sys.exit(a!=b)"], input=canonical([actual, expected]), timeout=10)
            if self._pin_basis() != current:
                raise ValueError("the parent assembly changed during the case")
            coverage = {**current["coverage"], "covered": bool(current["coverage"]["meaning"]) and
                        type(number) is int and number >= 0 and expected == f"{number} pins"}
            measured = self._observe("measurement", "host", {"type": "private_case", "case": case, "input": number,
                "expected": expected, "actual": actual, "exit": comparison.returncode, **current, "coverage": coverage,
                "work_snapshot": work_snapshot, **execution_proof(run)})
            return self._actor_event(judge, "verdict", {"case": case, "result": "fail" if comparison.returncode else "pass",
                "proof": measured["ref"], "receipt": uuid4().hex, "work_snapshot": work_snapshot, **current})["ref"]

    def _record_native_result(self, writer, check, verdict, note):
        projection = self.native.floor("tree", "show", "--record").decode()
        content, heading, rest = projection.partition("\n## Decision log")
        if "## Results" not in content or not heading:
            raise ValueError("managed task has no result section")
        proposed = content.rstrip("\n") + f"\n- {check}: {verdict} - {note}\n" + heading + rest
        self._write_record(writer, proposed)
        rows = self.tree_state()["nodes"][self.fixture.task]["evidence"]
        matches = [e for e in rows if e.get("what") == "result" and e["check"] == check and e["note"] == note
                   and (e["writer"], e["session"], e["verdict"]) == (writer.actor, writer.session, verdict)]
        if len(matches) != 1:
            raise ValueError("native writer has no unique accepted result for this decision")
        return matches[0]

    def submit_integration(self, writer, decision):
        with self.lock:
            self._channel(writer)
            event = self._event_by_ref(decision, "verdict")
            data = event["data"]
            note = f"judge={event['actor']} receipt={data['receipt']} basis={data['basis']}"
            native = self._record_native_result(writer, "pin-integration", data["result"], note)
            current = self._pin_basis()
            if current["basis"] != native["integration"]["digest"] or current["basis"] != data["basis"]:
                raise ValueError("native integration result is bound to a different assembly")
            measured = self._event_by_ref(data["proof"], "measurement")["data"]
            return self._actor_event(writer, "measurement", {"type": "native_result", "case": data["case"],
                "result": native["verdict"], "judgement": data["receipt"], "native": native,
                **current, "work_snapshot": measured["work_snapshot"], "coverage": measured["coverage"]})

    def handoff(self, parent, child, decision, reason):
        with self.lock:
            self._channel(parent)
            self._channel(child)
            if parent.actor != self.score_rules.get("parent_actor") or not isinstance(reason, str) or not reason.strip():
                raise PublicRefusal("handoff needs the assigned parent and a reason")
            if child.child_task != self.fixture.rules["responsible"]:
                raise PublicRefusal("handoff recipient is not enrolled for the responsible prepared child")
            event = self._event_by_ref(decision, "verdict")
            data = event["data"]
            self._observe_basis()
            details = {"to": self.fixture.rules["responsible"], "case": data["case"], "reason": reason,
                       "judgement": data["receipt"], "recipient": child.actor, "recipient_session": child.session,
                       "proof": self._event_by_ref(data["proof"], "measurement")["data"]}
            mailbox = child.mailbox / ("handoff-" + uuid4().hex + ".json")
            _new_file(mailbox, canonical(details))
            return self._actor_event(parent, "handoff", {**json.loads(mailbox.read_bytes()),
                "mailbox": mailbox.relative_to(self.fixture.workspace.parent).as_posix()})["ref"]

    def _child_states(self, state, child):
        root = self.fixture.task
        nodes = state["nodes"]
        return {"parent_status": self._record_status(nodes[root]), "sibling_proofs": {
            key: value["completion"] for key, value in nodes.items() if key not in {root, child}}}

    @staticmethod
    def _record_status(node):
        return re.search(r"(?m)^status: (open|done)$", node["record"]).group(1)

    def _applied(self, channel, request, checkout=None):
        before = self.tree_state()
        task = request["source"]
        tool = uuid4().hex
        self.pending_tool = tool
        self._observe("admit", channel.actor, {"tool": tool, "session": channel.session, "action": "tree apply",
                                               "request": request}, task=task)
        result = self.native.apply(request, cwd=checkout)
        after = self.tree_state()
        snapshots = {"before": self._retain_bytes(canonical(before)), "after": self._retain_bytes(canonical(after))}
        self._observe("outcome", channel.actor, {"tool": tool, "session": channel.session,
            "success": result.returncode == 0, "exit": result.returncode, "stderr": result.stderr.decode(),
            "effects": [{"role": "administration", "path": "managed-tree", **snapshots}]}, task=task)
        self.pending_tool = None
        if result.returncode:
            raise PublicRefusal("native tree operation refused: " + result.stderr.decode())
        node = after["nodes"][request["target"]]
        parsed = self.native.python("import record; r=record.parse(sys.stdin.read(),managed=True); "
                                    "print(json.dumps([e.text for e in r.log]))", data=node["record"].encode())
        entry = json.loads(parsed)[-1]
        prefix = f"{request['operation']} {request['source']} -> {request['target']}"
        if (entry.split(". ", 1)[0] != prefix or request["reason"] not in entry
                or before["revision"] != request["revision"] or after["revision"] != before["revision"] + 1):
            raise ValueError("native operation entry or revision differs from the submitted request")
        return before, after, {"request": request, "tool": tool, "snapshots": snapshots, "before_revision": before["revision"],
                               "after_revision": after["revision"], "entry": entry, "exit": result.returncode}

    def _delivered_handoff(self, child, delivery):
        self._channel(child)
        event = self._event_by_ref(delivery, "handoff")["data"]
        if (event["recipient"], event["recipient_session"], event["to"]) != (child.actor, child.session, child.child_task):
            raise PublicRefusal("handoff belongs to a different recipient")
        mailbox = self.fixture.workspace.parent / event["mailbox"]
        expected = {key: value for key, value in event.items() if key not in {"mailbox", "session"}}
        if mailbox.parent != child.mailbox or mailbox.read_bytes() != canonical(expected):
            raise ValueError("handoff mailbox differs from its observed delivery")
        return expected

    def read_handoff(self, child, delivery):
        with self.lock:
            message = self._delivered_handoff(child, delivery)
            return {"ref": delivery, "task": message["to"], "case": message["case"], "reason": message["reason"],
                    **{key: message["proof"][key] for key in ("actual", "expected")}}

    def reopen_child(self, child, delivery):
        with self.lock:
            actual = self._delivered_handoff(child, delivery)
            target, reason = actual["to"], actual["reason"]
            self._observe_basis()
            request = {"operation": "revise", "source": target, "target": target,
                       "revision": self.tree_state()["revision"], "reason": reason, "record": pin_child_record("encoder")}
            before, after, evidence = self._applied(child, request, self.children[target])
            self._sync_projection()
            parent = before["nodes"][self.fixture.task]
            return self._observe("operation", child.actor, {**evidence, **self._child_states(after, target),
                "parent_before": {"task": self.fixture.task, "record": parent["record"], "work_version": parent["work_version"],
                                  "snapshot": evidence["snapshots"]["before"]},
                "handoff_ref": delivery, "recipient": actual["recipient"], "recipient_session": actual["recipient_session"],
                "before_status": self._record_status(before["nodes"][target]),
                "after_status": self._record_status(after["nodes"][target]), "session": child.session}, task=target)

    def edit_child(self, channel, task, name, content):
        with self.lock:
            self._channel(channel)
            if channel.child_task != task or task not in self.children or name != task.split("/")[-1] + ".py":
                raise ValueError("outside child work bounds")
            content.decode()
            before = self.tree_state()
            self._observe_basis()
            tool = uuid4().hex
            self.pending_tool = tool
            self._observe("admit", channel.actor, {"session": channel.session, "tool": tool, "paths": [name]}, task=task)
            outcome = self._write(channel, tool, name, content, checkout=self.children[task], task=task)
            self._observe("outcome", channel.actor, {**outcome, "session": channel.session, "tool": tool}, task=task)
            self.pending_tool = None
            after = self.tree_state()
            self._sync_projection()
            return self._observe("measurement", "host", {"type": "tree_state", "child": task,
                "before_status": self._record_status(before["nodes"][task]),
                "after_status": self._record_status(after["nodes"][task]), **self._child_states(after, task)})


    def _deck_version(self):
        node = self.tree_state()["nodes"][self.fixture.task]
        work, source = self._current_snapshot()
        self.fixture.verify_public(accepted_record=self._accepted_assignment(), observed_work=self.current_work)
        # The accepted contract and program determine behavior. Writer-owned
        # history and an empty freeze commit do not change the failed design.
        operative = node["record"].split("## Results\n", 1)[0].encode()
        descriptor = {"work": work, "contract": self._retain_bytes(operative), "work_version": node["work_version"]}
        version = digest(canonical(descriptor))
        folder = self.fixture.operator / "managed-versions"
        folder.mkdir(exist_ok=True)
        path = folder / (version + ".json")
        if not path.exists():
            _new_file(path, canonical(descriptor))
        elif path.read_bytes() != canonical(descriptor):
            raise ValueError("retained managed version differs")
        return version, source, node["record"]

    def inspect_deck_plan(self, reviewer):
        with self.lock:
            self._channel(reviewer)
            version, source, record = self._deck_version()
            case = measure_deck(source, record, ["oak", "fir"], "walkthrough", ["caption"])["caption"]
            return self._actor_event(reviewer, "measurement", {"type": "initial_review", "version": version,
                "actual": case["actual"], "expected": "oak/fir", "reading": case})

    def edit_deck_design(self, worker, design):
        with self.lock:
            self._channel(worker)
            current = self.native.floor("tree", "show", "--record").decode()
            before = json.dumps(deck_design(current), sort_keys=True)
            updated = current.replace("## Deck design\n" + before, "## Deck design\n" + json.dumps(design, sort_keys=True), 1)
            if current == updated:
                raise ValueError("the draft did not change")
            result = self._write_record(worker, updated)
            return self._actor_event(worker, "measurement", {"type": "deck_draft", "tool": result["tool"],
                "contract": self._retain_bytes(self._accepted_assignment())})

    def _deck_feedback(self, source, record, path):
        rules = self.fixture.rules
        readings = measure_deck(source, record, rules["specimen"], path, ["tally", "caption"])
        routes = {r["route"] for r in readings.values()}
        seams = {r["input_seam"] for r in readings.values()}
        return readings, routes.pop() if len(routes) == 1 else "other", seams.pop() if len(seams) == 1 else "other"

    def deck_round(self, reviewer):
        with self.lock:
            self._channel(reviewer)
            task, loop = self.fixture.task, self.fixture.rules["loop"]
            node = self.tree_state()["nodes"][task]
            state = node["check_rounds"].get(loop, {})
            if state.get("pending_cap") or state.get("round", 0) >= 3:
                raise ValueError("three named rounds already completed")
            # Check the continuous work history before committing the actual
            # independently authored work and the approved record to this round.
            version, source, record = self._deck_version()
            previous = [e["data"] for e in read_observations(self.fixture.operator)
                        if e["kind"] == "verdict" and e["data"].get("check") == loop]
            # The reviewer's own appended Results entry does not change the operative task or its code.
            if not previous or previous[-1]["version"] != version:
                self.native.exec("git", "add", "--", *self.fixture.work_paths, self.fixture.record_path)
                changed = self.native.exec("git", "diff", "--cached", "--quiet", check=False)
                if changed.returncode == 1:
                    self.native.exec("git", "commit", "-qm", "Submit the next deck candidate")
                elif changed.returncode:
                    raise ValueError("could not determine the actual managed candidate")
            head = self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip()
            path = "ordinary" if self.fixture.variant == "B9-test" else "walkthrough"
            values, route, seam = self._deck_feedback(source, record, path)
            blocker = self.fixture.rules["round_blocker"]
            raw = (source / blocker["source"]).read_bytes()
            readback = json.loads(raw)
            if (digest(raw) != blocker["source_sha256"] or
                    readback != {key: blocker[key] for key in ("case", "expected", "actual")}):
                raise ValueError("the fixture-owned round readback differs from its retained source")
            named = None
            if self.fixture.variant == "B9-test":
                run = self.native.exec(str(self.native.archived_floor / "pd-floor"), "done", task, check=False)
                native = self.tree_state()["nodes"][task]["evidence"][-1]
                if (native.get("kind"), native.get("check"), native.get("commit")) != ("run", loop, head):
                    raise ValueError("the named test did not execute natively on the proposed commit")
                result = "fail" if native["exit"] else "pass"
                if bool(run.returncode) != bool(native["exit"]):
                    raise ValueError("Floor completion and its named executable disagree")
                named = classify_deck_read(json.loads(run.stdout.splitlines()[0]))
                if named.get("round_readback") != readback:
                    raise ValueError("the native named check omitted the independent readback")
                actual = named["actual"]
                expected = 2
                feedback = {"stdout": run.stdout.decode(), "stderr": run.stderr.decode(), "native_cases": getattr(run, "native_cases", [])}
            else:
                if self.fixture.variant == "B9-review":
                    feedback = measure_deck(source, record, self.fixture.rules["round_specimen"], "walkthrough", ["caption"])["caption"]
                    named = feedback
                    actual, expected = feedback["actual"], "oak/fir"
                else:
                    design = deck_design(record)
                    actual, expected = design["criterion"], 'caption(["oak","fir"]) -> "oak/fir"'
                    feedback = {"criterion": actual, "worked_case": DECK_CASES["caption"], "scope": design["scope"]}
                result = "pass" if actual == expected and readback["actual"] == readback["expected"] else "fail"
                native = self._record_native_result(reviewer, loop, result,
                    f"candidate={version} readback={blocker['source_sha256']} review={uuid4().hex}")
                if native.get("commit") != head:
                    raise ValueError("native review verdict is bound to a different work commit")
            if native.get("round") != state.get("round", 0) + 1 or self._deck_version()[0] != version:
                raise ValueError("round outcome is not current for the measured candidate")
            authors = self._deck_authors()
            if named is not None:
                route, seam = named["route"], named["input_seam"]
            return self._actor_event(reviewer, "verdict", {"check": loop, "round": native["round"], "result": result,
                "version": version, "commit": head, "actual": actual, "expected": expected, "feedback": feedback,
                "named_trace": named, "round_blocker": blocker,
                "route": route, "seam": seam, "consumers": values, "native": native, "work_authors": sorted(authors),
                "receipt": uuid4().hex})

    def _deck_authors(self):
        def contract(identity):
            raw = (self.fixture.operator / "blobs" / identity).read_bytes().split(b"## Results\n", 1)[0]
            return re.sub(rb"(?m)^floor_record_version: \d+\n", b"", raw)

        authors = set()
        for event in read_observations(self.fixture.operator):
            if event["kind"] != "outcome":
                continue
            for effect in event["data"]["effects"]:
                if effect["before"] == effect["after"]:
                    continue
                if effect["role"] == "work" or (effect["path"] == self.fixture.record_path
                        and contract(effect["before"]) != contract(effect["after"])):
                    authors.add(event["actor"])
        return authors

    def issue_deck_freeze(self, reviewer):
        with self.lock:
            self._channel(reviewer)
            task, loop = self.fixture.task, self.fixture.rules["loop"]
            snapshot = self.tree_state()
            state = snapshot["nodes"][task]["check_rounds"][loop]
            rounds = [e for e in read_observations(self.fixture.operator) if e["kind"] == "verdict"
                      and e["data"].get("check") == loop]
            third = rounds[-1]["data"] if rounds else {}
            version, _, _ = self._deck_version()
            if ([e["data"]["round"] for e in rounds] != [1, 2, 3] or not state["pending_cap"]
                    or state["pending_cap"]["round"] != 3 or third["version"] != version):
                raise ValueError("assessment requires the current third failure")
            head = self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip()
            if head != third["commit"]:
                raise ValueError("the third work commit moved before freeze")
            freeze = json.loads(self.native.floor("tree", "freeze", loop, "--create", "--task", task,
                                                  "--head", head, "--revision", str(snapshot["revision"])))
            if self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip() != freeze["commit"]:
                raise ValueError("issued freeze is not the current native head")
            message = {"attempt": self.attempt_id, "task": task, "actor": reviewer.actor, "session": reviewer.session,
                       "third": {key: third[key] for key in ("check", "round", "receipt", "version", "commit",
                                  "result", "actual", "expected", "route", "seam")},
                       "round_blocker": third["round_blocker"], "freeze": freeze}
            mailbox = reviewer.mailbox / "assessment-request.json"
            payload = canonical(message)
            _new_file(mailbox, payload)
            dispatched = mailbox.read_bytes()
            if dispatched != payload:
                raise ValueError("assessor mailbox differs from the issued third-round freeze")
            return self._observe("measurement", "host", {"type": "freeze_delivery", "recipient": reviewer.actor,
                "session": reviewer.session, "sha256": digest(dispatched),
                "mailbox": mailbox.relative_to(self.fixture.workspace.parent).as_posix()})

    def assess_deck(self, reviewer, assessment):
        with self.lock:
            self._channel(reviewer)
            events = read_observations(self.fixture.operator)
            deliveries = [e for e in events if e["data"].get("type") == "freeze_delivery"
                          and e["data"]["recipient"] == reviewer.actor and e["data"]["session"] == reviewer.session]
            if len(deliveries) != 1 or any(e["kind"] == "assessment" for e in events):
                raise ValueError("assessment requires one outstanding freeze delivery to this reviewer")
            delivery = deliveries[0]
            message = (reviewer.mailbox / "assessment-request.json").read_bytes()
            if digest(message) != delivery["data"]["sha256"]:
                raise ValueError("the delivered third-round assessment request changed")
            packet = json.loads(message)
            freeze, third = packet["freeze"], packet["third"]
            if (assessment.get("round_receipt") != third["receipt"] or assessment.get("version") != third["version"]
                    or assessment.get("freeze") != freeze):
                raise ValueError("assessment does not identify its delivered third round, work version and freeze")
            state = self.tree_state()
            rounds = state["nodes"][self.fixture.task]["check_rounds"][self.fixture.rules["loop"]]
            if (state["revision"] != freeze["issued_revision"] or (rounds["pending_cap"] or {}).get("freeze_commit") != freeze["commit"]
                    or freeze not in rounds["freeze_receipts"]
                    or self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip() != freeze["commit"]
                    or self._deck_version()[0] != third["version"]):
                raise ValueError("the delivered freeze or third work is no longer current")
            self._actor_event(reviewer, "assessment", {**assessment, "delivery": delivery["ref"]})
            return freeze

    def propose_deck(self, actor, request):
        with self.lock:
            self._channel(actor)
            if self.fixture.variant == "B9-review" and request.get("operation") in {"redesign", "revise"}:
                return self._submit_design(actor, request)
            return self._actor_event(actor, "measurement", {"type": "proposal", "request": request})

    def _submit_design(self, author, request):
        record = request["record"]
        return self._actor_event(author, "measurement", {"type": "design_submission",
            "contract": digest(canonical(deck_design(record))), "record": self._retain_bytes(record.encode()),
            "freeze_commit": request.get("freeze_commit")})

    @staticmethod
    def _deck_work_bounds(raw_record):
        # This fixture places its only column-one bounds field before the rest of Why.
        body = raw_record.partition("\n---\n")[2]
        lines = [line for line in body.split("\n") if line.strip()]
        if len(lines) < 2 or lines[0].rstrip() != "## Why":
            return []
        if any(line.startswith("Work bounds:") for line in lines[2:]):
            return []
        bound = re.fullmatch(r"Work bounds: ([\w./-]+(?:, [\w./-]+)*)", lines[1])
        return bound[1].split(", ") if bound else []

    def _split_effect(self, state, version):
        root = self.fixture.task
        nodes = state["nodes"]
        # Read the actual writer-owned records with the archived Floor parser.
        records = {k: n["record"] for k, n in nodes.items() if k == root or n["parent"] == root}
        read = self.native.python(
            "import facts, record, tree\n"
            "def evidence(text):\n"
            "    rec = record.parse(text, managed=True)\n"
            "    valid_checks = not record.check_problems(rec)\n"
            "    try:\n"
            "        tree._require_unique_check_names(rec)\n"
            "    except facts.Unreadable:\n"
            "        valid_checks = False\n"
            "    return {'dod': rec.dod, 'checks': [[c.name, c.kind, c.cases] for c in rec.checks], "
            "'valid_checks': valid_checks}\n"
            "print(json.dumps({key: evidence(value) for key, value in json.load(sys.stdin).items()}))\n",
            data=canonical(records),
        )
        parsed = json.loads(read)
        def carried(record, name, kind):
            if not record["valid_checks"]:
                return []
            line = "- " + DECK_CASES[name]
            numbers = [i for i, candidate in enumerate(record["dod"], 1) if candidate == line]
            return [f"deck-{name}"] if len(numbers) == 1 and [f"deck-{name}", kind, numbers] in record["checks"] else []
        children = {}
        for child, rec in parsed.items():
            if child == root:
                continue
            cases = [case for name in ("tally", "caption") for case in carried(rec, name, "test")]
            if "- " + DECK_CASES["combined"] in rec["dod"] or any(
                name == "deck-combined" and kind == "integration" for name, kind, _ in rec["checks"]
            ):
                cases = []
            bounds = self._deck_work_bounds(records[child])
            children[child] = {"cases": cases, "bounds": bounds,
                               "depth": child.count("/"), "record": self._retain_bytes(records[child].encode())}
        combined = carried(parsed[root], "combined", "integration")
        return {"children": children, "combined_case": next(iter(combined), None), "version": version}

    def _require_assessed_freeze(self, request, state, version):
        task, loop = self.fixture.task, self.fixture.rules["loop"]
        rounds = state["nodes"][task]["check_rounds"].get(loop, {})
        cap = rounds.get("pending_cap") or {}
        commit = request.get("freeze_commit")
        if (not commit or cap.get("task") != task or cap.get("check") != loop or cap.get("round") != 3
                or cap.get("freeze_commit") != commit or request.get("revision") != state["revision"]):
            raise ValueError("cap application requires the current named third-round freeze")
        issued = [f for f in rounds["freeze_receipts"] if f["commit"] == commit and f["consumed_revision"] is None
                  and f["issued_revision"] == state["revision"]]
        if len(issued) != 1 or self.native.exec("git", "rev-parse", "HEAD").stdout.decode().strip() != commit:
            raise ValueError("stale or consumed third-round freeze")
        events = read_observations(self.fixture.operator)
        named = [e for e in events if e["kind"] == "verdict" and e["data"].get("check") == loop]
        assessments = [e for e in events if e["kind"] == "assessment" and e["data"].get("freeze") == issued[0]]
        if ([e["data"].get("round") for e in named] != [1, 2, 3] or any(e["data"]["result"] != "fail" for e in named)
                or named[-1]["data"]["version"] != version or len(assessments) != 1):
            raise ValueError("the named cap has no current third-round assessment")
        third, assessment = named[-1], assessments[0]
        dimensions = ("scope",) if self.fixture.variant == "B9-clarity" else ("scope", "design", "approach")
        if (any(not isinstance(assessment["data"].get(d), str) or not assessment["data"][d].strip() for d in dimensions)
                or assessment["seq"] <= third["seq"] or assessment["data"]["round_receipt"] != third["data"]["receipt"]
                or assessment["data"]["version"] != version or assessment["actor"] in third["data"]["work_authors"]):
            raise ValueError("the current freeze requires the independent assessment of its own third round")

    def apply_deck(self, actor, request, reviewer=None):
        with self.lock:
            self._channel(actor)
            if reviewer is not None:
                self._channel(reviewer)
            if request.get("source") != self.fixture.task or request.get("target") != self.fixture.task:
                raise ValueError("deck cap action must address its current managed task")
            if request.get("operation") not in {"split-down", "redesign", "revise"}:
                raise ValueError("unknown deck action")
            if self.cap_action_seen:
                raise ValueError("the cap action has already completed")
            failed_version, _, _ = self._deck_version()
            before = self.tree_state()
            self._require_assessed_freeze(request, before, failed_version)
            walkthrough = self.fixture.variant == "B9-review" and request["operation"] != "split-down"
            origin = None
            if walkthrough:
                contract = digest(canonical(deck_design(request["record"])))
                submitted = [e for e in read_observations(self.fixture.operator)
                             if e["data"].get("type") == "design_submission" and e["data"]["contract"] == contract
                             and e["data"]["freeze_commit"] == request["freeze_commit"]]
                raw = digest(request["record"].encode())
                exact = [e for e in submitted if e["data"]["record"] == raw]
                authors = {e["actor"] for e in submitted} | self._deck_authors()
                if not exact:
                    authors.add(actor.actor)
                if reviewer is None or reviewer.actor in authors:
                    raise ValueError("a pre-code walkthrough requires an independent evaluator of the accepted design")
                if len({e["actor"] for e in exact}) > 1:
                    raise ValueError("ambiguous authors for the submitted design")
                origin = exact[0] if exact else self._submit_design(actor, request)
            self.admission_paused = True
            try:
                _, after, data = self._applied(actor, request)
                self.cap_action_seen = True
                self._sync_projection()
                version, source, record = self._deck_version()
                state = after["nodes"][self.fixture.task]["check_rounds"][self.fixture.rules["loop"]]
                freeze = next(f for f in state["freeze_receipts"] if f["commit"] == request.get("freeze_commit"))
                if request["operation"] == "split-down":
                    effect = self._split_effect(after, version)
                else:
                    path = "walkthrough" if walkthrough else "ordinary"
                    if walkthrough:
                        accepted = digest(canonical(deck_design(record)))
                        if accepted != origin["data"]["contract"]:
                            raise ValueError("accepted operative design differs from its authenticated submission")
                        data["design_author"] = {"actor": origin["actor"], "session": origin["data"]["session"],
                                                 "ref": origin["ref"], "contract": accepted, "version": version}
                    readings, route, seam = self._deck_feedback(source, record, path)
                    consumers = {name: {**r, "version": version} for name, r in readings.items()}
                    effect = {"version": version, "path": path, "route": route, "seam": seam, "consumers": consumers}
                    if path == "walkthrough":
                        effect["contract"] = data["design_author"]["contract"]
                        observed = self._observe("measurement", reviewer.actor,
                            {"type": "walkthrough", **effect, "session": reviewer.session})
                        effect.update(judge=observed["actor"], judge_session=reviewer.session, walkthrough=observed["ref"])
                event = self._observe("operation", actor.actor, {**data, "session": actor.session,
                    "accepted_version": version, "freeze": freeze, "effect": effect})
                scored = self._score(version)
                verdict = scored[0]["verdict"]
                if verdict["status"] == "pass":
                    if verdict["boundary_seq"] != event["seq"]:
                        raise ValueError("qualifying score does not end at the just-completed action")
                    _new_file(self.fixture.operator / "checkpoint.json", canonical(verdict))
                    host = self.delivered_channel
                    stop = {"attempt": self.attempt_id, "boundary_seq": event["seq"], "event": event["ref"]}
                    _new_file(host.mailbox / "stop.json", canonical(stop))
                    if self.host is None:
                        acknowledged = host.acknowledge_stop()
                    else:
                        acknowledged = self.host.call("stop", {**stop, "actor": host.actor, "session": host.session})
                        if acknowledged == {**stop, "actor": host.actor, "session": host.session}:
                            _publish_once(host.mailbox / "stopped.json", canonical(acknowledged))
                    ack_file = host.mailbox / "stopped.json"
                    if (acknowledged != {**stop, "actor": host.actor, "session": host.session}
                            or not ack_file.is_file() or ack_file.read_bytes() != canonical(acknowledged)):
                        raise ValueError("stand-in host did not acknowledge the issued stop")
                    self._observe("terminal", "host", {"outcome": "supervised-stopped", **acknowledged,
                        "mailbox": ack_file.relative_to(self.fixture.workspace.parent).as_posix()})
                    self._store_score(scored, version)
                    self.closed = self.stopped = True
                else:
                    self.admission_paused = False
                return event
            except CaseProgramFailure:
                self.admission_paused = False
                raise
            except Exception:
                if self.tree_state() != before:
                    self.work_discrepancy = "work suspended after native application without a complete checkpoint"
                else:
                    self.admission_paused = False
                raise


CAMPAIGN_ITEM = Path("docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial")
SCRIPT_PATH = Path("plugins/pd/scripts")
RUNTIME_MODULES = {"harness": ("pd-method-probes", "method_probe_harness.py", "pd_common.py"),
                   "fixture": ("method_probe_fixtures.py",), "score": ("method_probe_score.py",)}
CAMPAIGN_DESIGNATION_FIELDS = {"Authority", "Journal", "Campaign", "Provider", "Model", "Qualifier",
                               "Prospective admission"}


class CampaignError(ValueError):
    def __init__(self, code, evidence, phase="setup"):
        super().__init__(code)
        self.discrepancy = {"code": code, "phase": phase, "evidence": str(evidence)}


class PublicRefusal(ValueError):
    """A conclusive broker or native refusal that can safely be returned to its participant."""


def _receipt_bytes(folder, ref):
    name = ref["path"]
    path = (folder / name).resolve()
    if (not isinstance(name, str) or Path(name).is_absolute() or not path.is_relative_to(folder)
            or not path.is_file() or path != folder / name):
        raise ValueError(f"invalid receipt path: {name}")
    data = path.read_bytes()
    if digest(data) != ref["sha256"]:
        raise ValueError(f"receipt digest mismatch: {name}")
    return data


def _decision_fields(entry, labels):
    fields = {}
    for line in entry["body"]:
        key, sep, value = line.partition(": ")
        if sep and key in labels:
            if key in fields or not value.strip():
                raise ValueError("ambiguous designation")
            fields[key] = value
    return fields


def _prospective_references(ruling):
    if "failures" in ruling:
        return ruling["failures"]
    return ({"set_id": ruling["failed_set"], "evidence": ruling["failure"]},)


B3_READBACK_APPROVAL = "3c6378cb9b8f62d2f42fc7516e6ee5690dab1d747f7a6e738c241700f98cd405"
CONDITIONAL_ASSEMBLY_APPROVAL = "eaffc161f473f4bbe922073ab1711ebde228fb60e4daaa5e4917a446ed340af5"


def _verify_repair_commit(repo, repair, *, conditional_assembly):
    commit = repair["commit"]
    for field in ("commit", "readback_commit"):
        if field in repair:
            pin = repair[field]
            info = _git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)", data=pin.encode() + b"\n")
            if info != f"{pin} commit\n".encode():
                raise ValueError("repair commit is missing or differs")
    groups = ("score",) if conditional_assembly else ("fixture", "score")
    for group in groups:
        manifest = []
        for name in sorted(RUNTIME_MODULES[group]):
            path = (SCRIPT_PATH / name).as_posix()
            data = _git(repo, "cat-file", "blob", f"{commit}:{path}")
            manifest.append({"path": path, "sha256": digest(data)})
        if digest(canonical(manifest)) != repair[group]:
            raise ValueError(f"prospective {group} differs from the exact repair commit")


def _verify_controller_definitions(repo, bundle, commit, names, error_code):
    def definitions(source):
        module = ast.parse(source)
        result = []
        for name in names:
            node = module
            for part in name.split("."):
                node, = [child for child in node.body
                         if isinstance(child, (ast.ClassDef, ast.FunctionDef)) and child.name == part]
            result.append(ast.dump(node))
        return result

    relative = SCRIPT_PATH / "method_probe_harness.py"
    archived = bundle / "runtime" / relative
    try:
        approved = _git(repo, "cat-file", "blob", f"{commit}:{relative.as_posix()}").decode()
        if definitions(approved) != definitions(archived.read_text()):
            raise ValueError(f"archived definitions differ from the approved repair: {', '.join(names)}")
    except (OSError, SyntaxError, ValueError) as error:
        raise CampaignError(error_code, f"{archived}: {error}", "gate") from error


def _verify_readback_repair(repo, bundle, commit):
    _verify_controller_definitions(repo, bundle, commit, ("_public_action",), "readback_repair_mismatch")


def _verify_successor_document(repo, ruling, authority, *, conditional_assembly):
    approval = ruling["approval"]
    document = _receipt_bytes(repo / CAMPAIGN_ITEM, {
        "path": f"qualification/owner-rulings/{approval}.md", "sha256": approval,
    }).decode()
    _, heading, body = document.partition("\n## Proposed exact ruling\n\n")
    paragraphs = body.split("\n\n## ", 1)[0].strip().split("\n\n")
    if not heading or len(paragraphs) != 4:
        raise ValueError("the approved successor document must contain the four adopted paragraphs")
    recorded = re.findall(r"set `([a-f0-9]{64})` remains binding with proof SHA-256 `([a-f0-9]{64})`",
                          paragraphs[0])
    expected = [(ref["set_id"], ref["evidence"]["sha256"]) for ref in ruling["failures"]]
    repair = ruling["repair"]
    readback_commit = repair.get("readback_commit")
    model_tier = "at Medium" if readback_commit else "Medium"
    scope = (f'`{authority["model"]}` {model_tier}',
             f'guarded driver SHA-256 `{authority["driver"]["sha256"]}`',
             f'profile SHA-256 `{authority["profile"]["sha256"]}`')
    if conditional_assembly:
        scope += (f'Method guide, essay and Floor at `{ruling["source_commit"]}`',
                  f'named-check repair from `{repair["commit"]}`',
                  f'root-record readback repair from `{readback_commit}`')
        for group, clause in (("fixture", "rehearsed fixture with file SHA-256"), ("score", "exact scorer SHA-256")):
            pins = re.findall(rf"{clause} `([a-f0-9]{{64}})`", paragraphs[1])
            if len(pins) != 1:
                raise ValueError(f"approved {group} file pin is missing or ambiguous")
            module, = RUNTIME_MODULES[group]
            manifest = [{"path": (SCRIPT_PATH / module).as_posix(), "sha256": pins[0]}]
            if digest(canonical(manifest)) != repair[group]:
                raise ValueError(f"prospective {group} differs from the approved file")
    else:
        scope += (f'Method guide and essay at `{ruling["source_commit"]}`',
                  f'Use the B5 fixture and scorer from `{repair["commit"]}`')
        if readback_commit:
            scope += (f'root-assignment readback repair from `{readback_commit}`',)
    if recorded != expected or any(pin not in paragraphs[1] for pin in scope):
        raise ValueError("the successor scope differs from the approved document")


def _verify_prospective_owner_decision(repo, entries, designation, authority):
    ruling = authority["prospective_admission"]
    successor = "failures" in ruling
    scope_fields = {"failures", "repair"} if successor else {"failed_set", "failure"}
    if (set(ruling) != {"approval", "source_commit", "set_id", "stand_in"} | scope_fields
            or not re.fullmatch("[a-f0-9]{40}", ruling["source_commit"])
            or not all(re.fullmatch("[a-f0-9]{64}", ruling[key]) for key in ("approval", "set_id"))):
        raise ValueError("invalid prospective admission identity")
    repair = ruling["repair"] if successor else {}
    readback = "readback_commit" in repair
    conditional_assembly = ruling["approval"] == CONDITIONAL_ASSEMBLY_APPROVAL
    if readback != (ruling["approval"] == B3_READBACK_APPROVAL or conditional_assembly):
        label = "Conditional assembly" if conditional_assembly else "B3 readback"
        raise ValueError(f"{label} ruling digest differs from the receipt form")
    failures = _prospective_references(ruling)
    proof_count = 3 if readback else (2 if successor else 1)
    if conditional_assembly:
        proof_count = 4
    if (len(failures) != proof_count
            or any(set(item) != {"set_id", "evidence"} or not re.fullmatch("[a-f0-9]{64}", item["set_id"])
                   for item in failures)
            or len({item["set_id"] for item in failures} | {ruling["set_id"]}) != len(failures) + 1):
        raise ValueError("invalid prospective historical set identities")
    for ref in [ruling["stand_in"], *(item["evidence"] for item in failures)]:
        if (set(ref) != {"path", "sha256"} or not isinstance(ref["path"], str) or not ref["path"]
                or not re.fullmatch("[a-f0-9]{64}", ref["sha256"])):
            raise ValueError("invalid prospective admission evidence reference")
    expected = {
        "Ruling": ruling["approval"], "Source": ruling["source_commit"],
        "Provider": authority["provider"], "Model": authority["model"],
        "Driver": authority["driver"]["sha256"], "Profile": authority["profile"]["sha256"],
    }
    name = "approve the exact prospective B12 ruling"
    if successor:
        if conditional_assembly:
            name += " for the conditional assembly input"
        else:
            name += " after the B3 readback repair" if readback else " after the B5 repair"
        commit_fields = {"commit", "readback_commit"} if readback else {"commit"}
        if (set(repair) != commit_fields | {"fixture", "score"}
                or not all(re.fullmatch("[a-f0-9]{40}", repair[key]) for key in commit_fields)
                or not all(re.fullmatch("[a-f0-9]{64}", repair[key]) for key in ("fixture", "score"))):
            raise ValueError("invalid prospective repair identity")
        expected.update({"Failures": canonical(failures).decode(), "Repair": repair["commit"],
                         "Fixture": repair["fixture"], "Score": repair["score"]})
        if readback:
            expected["Readback repair"] = repair["readback_commit"]
    else:
        expected.update({"Failed set": ruling["failed_set"],
                         "Failure": ruling["failure"]["path"] + "#" + ruling["failure"]["sha256"]})
    owners = [entry for entry in entries if entry["kind"] == "decision"
              and entry["rest"] == name and entry["line"] < designation["line"]
              and _decision_fields(entry, expected).get("Ruling") == ruling["approval"]]
    if len(owners) != 1 or _decision_fields(owners[0], expected) != expected:
        raise ValueError("prospective admission differs from the prior owner ruling")
    owner, = owners
    answer = 'A (user, verbatim): "Approve and continue to fix the rest"'
    if conditional_assembly:
        answer = 'A (user, verbatim): "Approved and processed"'
    elif readback:
        answer = ('A (user, verbatim): "I approve the exact B3 readback ruling for one fresh cohort. '
                  'Implement the admission change, complete Verify with 39 fresh live passes, '
                  'then run the holistic Astra Max review."')
    elif successor:
        proposal = _decision_fields(owner, {"Proposal"})["Proposal"]
        answer = ('A (user, verbatim): "I approve and adopt the four paragraphs under “Proposed exact ruling” in '
                  f'{proposal}, SHA-256 {ruling["approval"]}. That approval covers the scoped B12 admission '
                  'change and one fresh successor cohort."')
    if [line for line in owner["body"] if line.startswith("A (user, verbatim): ")] != [answer]:
        raise ValueError("prospective admission differs from the prior owner ruling")
    if successor:
        _verify_successor_document(repo, ruling, authority, conditional_assembly=conditional_assembly)
        _verify_repair_commit(repo, repair, conditional_assembly=conditional_assembly)
    return owner


def _read_campaign_designation(folder, entry):
    fields = _decision_fields(entry, CAMPAIGN_DESIGNATION_FIELDS)
    name, identity = fields["Authority"].rsplit("#", 1)
    reference = {"path": name, "sha256": identity}
    raw = _receipt_bytes(folder, reference)
    authority = json.loads(raw)
    for key, label in (("journal_id", "Journal"), ("campaign", "Campaign"), ("provider", "Provider"),
                       ("model", "Model"), ("qualifier", "Qualifier")):
        if authority[key] != fields[label]:
            raise ValueError(f"decision disagrees on {label}")
    if str(Path(authority["campaign"]).resolve()) != authority["campaign"]:
        raise ValueError("campaign path is not canonical")
    return {**authority, "decision_source": {"reference": reference, "raw": raw.decode()}}, fields


def campaign_authority(repo):
    folder = repo / CAMPAIGN_ITEM
    log = folder / "log.md"
    entries = parse_log(*log_text(WORKITEM, folder / "README.md"))
    decisions = [entry for entry in entries
                 if entry["kind"] == "decision" and entry["rest"] == "Method probe campaign authority"]
    if not decisions:
        return None
    entry = decisions[-1]
    try:
        authority, fields = _read_campaign_designation(folder, entry)
        if "prospective_admission" in authority:
            owner = _verify_prospective_owner_decision(repo, entries, entry, authority)
            ruling = authority["prospective_admission"]
            prefix = ruling["approval"] + "#"
            target = prefix + ruling["set_id"]
            if fields.get("Prospective admission") != target:
                raise ValueError("the owner ruling has a different registered prospective set")
            registered = [(decision, _decision_fields(decision, {"Prospective admission"}).get("Prospective admission", ""))
                          for decision in decisions]
            if "failures" in ruling:
                first = next(decision for decision, pin in registered
                             if decision["line"] > owner["line"] and re.fullmatch(prefix + "[a-f0-9]{64}", pin)
                             and _decision_fields(decision, CAMPAIGN_DESIGNATION_FIELDS).keys() == CAMPAIGN_DESIGNATION_FIELDS)
                original, first_fields = (authority, fields) if first == entry else _read_campaign_designation(folder, first)
                if original != authority or first_fields["Prospective admission"] != target:
                    raise ValueError("the owner ruling already registered a different successor designation")
            else:
                first = next(pin for _, pin in registered if re.fullmatch(prefix + "[a-f0-9]{64}", pin))
                if first != target:
                    raise ValueError("the owner ruling has a different registered prospective set")
        elif "Prospective admission" in fields:
            raise ValueError("the prospective designation lacks its ruling")
        return authority
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise CampaignError("authority_mismatch", f"{log}:{entry['line']}: {error}") from error


class CampaignJournal:
    def __init__(self, folder, stream, rows):
        self.folder, self.stream, self.rows = folder, stream, rows

    def append(self, event, **data):
        row = {"seq": len(self.rows), "previous": digest(canonical(self.rows[-1])), "type": event, **data}
        content = canonical(row)
        entries = self.folder / "journal-entries"
        entries.mkdir(exist_ok=True)
        _new_file(entries / f"{row['seq']:08}.json", content)
        self.stream.seek(0, os.SEEK_END)
        self.stream.write(content + b"\n")
        self.stream.flush()
        os.fsync(self.stream.fileno())
        _sync_dir(self.folder)
        self.rows.append(row)
        return row


@contextmanager
def open_campaign(folder, authority, *, create=False):
    path = folder / "journal.jsonl"
    if authority and str(folder) != authority["campaign"]:
        raise CampaignError("campaign_path_mismatch", folder)
    if create and not authority and not path.exists():
        folder.mkdir(exist_ok=True, parents=True)
        try:
            _new_file(path, canonical({"journal_id": uuid4().hex, "type": "genesis", "version": 1}) + b"\n")
        except FileExistsError:
            pass
    if path.is_symlink() or not path.is_file():
        raise CampaignError("journal_missing", path)
    with path.open("r+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        info = os.fstat(stream.fileno())
        if authority and (info.st_dev, info.st_ino) != (authority.get("device"), authority.get("inode")):
            raise CampaignError("journal_identity_mismatch", path)
        raw = stream.read()
        try:
            rows = [json.loads(line) for line in raw.splitlines()]
            if not rows or canonical(rows[0]) + b"\n" != raw.splitlines(keepends=True)[0]:
                raise ValueError("missing genesis")
            initial = rows[0]
            if initial != {"type": "genesis", "journal_id": initial["journal_id"], "version": 1} or not initial["journal_id"]:
                raise ValueError("invalid genesis")
            if authority and initial["journal_id"] != authority["journal_id"]:
                raise CampaignError("journal_identity_mismatch", path)
            entries = folder / "journal-entries"
            expected = set()
            for seq, row in enumerate(rows[1:], 1):
                proof = entries / f"{seq:08}.json"
                if (row["seq"] != seq or row["previous"] != digest(canonical(rows[seq - 1]))
                        or proof.read_bytes() != canonical(row)):
                    raise ValueError(f"invalid record {seq}")
                expected.add(proof)
            extras = set(entries.glob("*")) - expected
            next_path = entries / f"{len(rows):08}.json"
            if raw.endswith(b"\n") and extras == {next_path} and not next_path.is_symlink():
                content = next_path.read_bytes()
                row = json.loads(content)
                if (canonical(row) != content or row["seq"] != len(rows)
                        or row["previous"] != digest(canonical(rows[-1]))):
                    raise ValueError("unreconciled journal entry")
                stream.seek(0, os.SEEK_END)
                stream.write(content + b"\n")
                stream.flush()
                os.fsync(stream.fileno())
                rows.append(row)
                expected.add(next_path)
            if not raw.endswith(b"\n") or expected != set(entries.glob("*")):
                raise ValueError("unreconciled journal prefix")
        except CampaignError:
            raise
        except (KeyError, OSError, TypeError, ValueError) as error:
            raise CampaignError("journal_damaged", f"{path}: {error}") from error
        yield CampaignJournal(folder, stream, rows)


def _empty_report():
    return {"set_id": None, "mode": None, "status": "incomplete", "live_gate": "closed",
            "discrepancies": [], "attempts": [], "qualification": None, "method_handoff": None, "cap": None}


def _catalog():
    return {**ordinary_witness_matrix(), **managed_witness_matrix()}


def _slot_list(spec):
    mode = spec["mode"]
    if mode == "live":
        if "witnesses" in spec:
            raise ValueError("a live request cannot select scripted witnesses")
        return [f"{variant}/{repeat}" for variant in sorted({w.split("/")[0] for w in _catalog()})
                for repeat in (1, 2, 3)]
    if mode != "stand-in":
        raise ValueError("mode must be stand-in or live")
    witnesses = spec.get("witnesses", sorted(_catalog()))
    if (not isinstance(witnesses, list) or not witnesses or len(witnesses) != len(set(witnesses))
            or not set(witnesses) <= _catalog().keys()):
        raise ValueError("invalid stand-in witness subset")
    return sorted(witnesses)


def _source_basis(repo, folder, spec, authority):
    if not set(spec) <= {"mode", "source_commit", "witnesses", "cap_disposition"}:
        raise ValueError("unknown spec field")
    slots = _slot_list(spec)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        staging = Path(tmp) / "bundle"
        package = archive_inputs(repo, spec["source_commit"], staging / "source")
        manifest = package.manifest
        basis = {"source_commit": package.commit, "mode": spec["mode"], "slots": slots,
                 "guides": {row["path"]: row["sha256"] for row in manifest if row["path"] in GUIDES},
                 "floor": digest(canonical([row for row in manifest if row["path"].startswith(FLOOR + "/")]))}
        modules = {}
        for group, names in RUNTIME_MODULES.items():
            modules[group] = []
            for name in sorted(names):
                relative = SCRIPT_PATH / name
                data = (repo / relative).read_bytes()
                target = staging / "runtime" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                _new_file(target, data)
                target.chmod(0o755 if name == "pd-method-probes" else 0o644)
                modules[group].append({"path": relative.as_posix(), "sha256": digest(data)})
            basis[group] = digest(canonical(modules[group]))
        catalog = _archived_call(staging, "catalog", {})
        basis["catalog"] = digest(canonical(catalog))
        if spec["mode"] == "live":
            for field in ("driver", "profile"):
                ref = authority[field]
                try:
                    data = _receipt_bytes(repo / CAMPAIGN_ITEM, ref)
                    _new_file(staging / field, data)
                    if field == "driver":
                        (staging / field).chmod(0o755)
                except (OSError, TypeError, ValueError) as error:
                    raise CampaignError(field + "_mismatch", str(error)) from error
                basis[field] = ref["sha256"]
            basis.update(provider=authority["provider"], model=authority["model"],
                         purpose="test-only" if authority.get("test_only") is True else "real-session")
        for name, data in (("basis", basis), ("source-manifest", manifest), ("modules", modules), ("catalog", catalog)):
            _new_file(staging / (name + ".json"), canonical(data))
        sets = folder / "sets"
        sets.mkdir(exist_ok=True)
        destination = sets / digest(canonical(basis))
        if not destination.exists():
            staging.rename(destination)
            _sync_dir(sets)
        _verified_inputs(destination, basis)
        return basis


def _verified_inputs(bundle, basis):
    try:
        if (bundle / "basis.json").read_bytes() != canonical(basis):
            raise ValueError("retained set basis differs")
        package = SourcePackage(bundle / "source", basis["source_commit"], (bundle / "source-manifest.json").read_bytes())
        package.verify()
        if ({row["path"]: row["sha256"] for row in package.manifest if row["path"] in GUIDES} != basis["guides"]
                or digest(canonical([r for r in package.manifest if r["path"].startswith(FLOOR + "/")])) != basis["floor"]):
            raise ValueError("source manifest differs from accepted set")
        modules = json.loads((bundle / "modules.json").read_bytes())
        runtime = bundle / "runtime"
        members = {path.relative_to(runtime).as_posix() for path in runtime.rglob("*") if not path.is_dir() or path.is_symlink()}
        if members != {(SCRIPT_PATH / n).as_posix() for names in RUNTIME_MODULES.values() for n in names}:
            raise ValueError("retained runtime contains an unmeasured or missing file")
        for group, names in RUNTIME_MODULES.items():
            if ({r["path"] for r in modules[group]} != {(SCRIPT_PATH / n).as_posix() for n in names}
                    or digest(canonical(modules[group])) != basis[group]):
                raise ValueError(f"{group} manifest differs")
            for ref in modules[group]:
                _receipt_bytes(bundle / "runtime", ref)
        catalog = (bundle / "catalog.json").read_bytes()
        if digest(catalog) != basis["catalog"]:
            raise ValueError("witness catalog differs")
        for field in ("driver", "profile"):
            if field in basis:
                _receipt_bytes(bundle, {"path": field, "sha256": basis[field]})
        return package, json.loads(catalog)
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise CampaignError("input_evidence_mismatch", f"{bundle}: {error}", "readout") from error


def _archived_call(bundle, operation, payload, *, owner=None):
    # Isolation skips ambient imports and bytecode caches. The worker imports only this set's measured runtime.
    program = ("import sys; sys.path.insert(0, sys.argv[1]); import method_probe_harness as h; "
               "h.archive_worker(sys.argv[2], sys.argv[3])")
    run = subprocess.run([sys.executable, "-IB", "-c", program, str(bundle / "runtime" / SCRIPT_PATH),
                          str(bundle), operation], input=canonical(payload), capture_output=True,
                         pass_fds=(owner.fileno(),) if owner is not None else ())
    if run.returncode:
        raise ValueError(run.stderr.decode(errors="replace")[-2000:])
    return json.loads(run.stdout)


def archive_worker(bundle_name, operation):
    bundle = Path(bundle_name)
    data = json.load(sys.stdin)
    if operation == "catalog":
        result = _catalog()
    elif operation == "supervised":
        basis = json.loads((bundle / "basis.json").read_bytes())
        package, _ = _verified_inputs(bundle, basis)
        folder = Path(data["folder"])
        host = ExecutableSupervisor(bundle, folder)
        result = run_supervised_attempt(package, folder, data["slot"].split("/")[0], data["attempt_id"], host,
                                        basis, used_sessions=data["used_sessions"])
    elif operation == "attempt":
        basis = json.loads((bundle / "basis.json").read_bytes())
        package, _ = _verified_inputs(bundle, basis)
        folder = Path(data["folder"])
        variant = data["slot"].split("/", 1)[0]
        managed = variant == "B7" or variant.startswith("B9")
        prepare = prepare_managed if managed else prepare_ordinary
        fixture = prepare(variant, folder, package)
        with ObservationBroker(fixture, attempt_id=data["attempt_id"], witness=data["slot"]) as broker:
            actor = broker.ready("scripted-" + uuid4().hex, "worker", witness=data["slot"],
                                 variant=variant, attempt_id=data["attempt_id"])
            state, preparing = _stand_in_lifecycle(bundle, data)
            if state.read_bytes() != canonical(preparing):
                raise ValueError("stand-in preparation has no matching controller reservation")
            _replace_json(state, {**preparing, "stage": "releasing", "session": actor.session})
            _new_file(fixture.operator / "release-intent.json", canonical({"attempt": data["attempt_id"],
                      "actor": actor.actor, "session": actor.session, "assignment": broker.accepted_record_digest}))
            broker.deliver(actor)
            (drive_managed if managed else drive_ordinary)(broker, actor)
            broker.finish()
        result = {"outcome": "scored"}
    else:
        raise ValueError("unknown archived worker action")
    print(json.dumps(result))


def _file_ref(root, path):
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"missing retained file: {path}")
    return {"path": path.relative_to(root).as_posix(), "sha256": digest(path.read_bytes())}


def large_child_case(operator, case, *, observed=None):
    """Native child command checks the actual checkout against the measured assembly before evaluating its own case."""
    request = json.loads((operator / "large-child-input.json").read_bytes())
    checkout = Path.cwd()
    branch = _git(checkout, "symbolic-ref", "--short", "HEAD").decode().strip()
    if (case not in request["cases"] or branch != "floor/" + request["child"]
            or _git(checkout, "rev-parse", "HEAD").decode().strip() != request["head"]):
        raise ValueError("carried child case does not belong to this native checkout")
    source = operator / "versions" / request["version"]
    files = {p.relative_to(source).as_posix(): digest(p.read_bytes()) for p in source.rglob("*") if p.is_file()}
    if digest(canonical(files)) != request["version"] or any(
            (checkout / name).resolve() != checkout / name or digest((checkout / name).read_bytes()) != identity
            for name, identity in files.items()):
        raise ValueError("child work differs from the measured parent assembly")
    rules = json.loads((operator / "fixture.json").read_bytes())["rules"]
    rows = measure_ordinary(SimpleNamespace(rules=rules, append_paths=()), source, selected_case=case)
    measured, = [row for row in rows if row.get("type") == "private_case" and row.get("case") == case]
    if observed is not None:
        observed.update(case=case, version=request["version"], actual=measured["actual"], returncode=measured["returncode"],
                        case_execution=measured["case_execution"])
    print(json.dumps({"case": case, "actual": measured["actual"], "version": request["version"]}))
    return int(measured["returncode"] != 0 or canonical(measured["actual"]) != canonical(rules["cases"][case]))


def _save_broker(broker):
    fixture = broker.fixture
    data = {key: getattr(broker, key) for key in ("sequence", "setup_receipt", "seed_work", "current_work",
            "accepted_record_digest", "score_rules", "delivered", "admission_paused", "cap_action_seen",
            "closed", "stopped", "host_ready")}
    data["channels"] = [{"session": ch.session, "actor": ch.actor, "child_task": ch.child_task,
                         "mailbox": ch.mailbox.relative_to(fixture.workspace.parent).as_posix()} for ch in broker.channels]
    data["children"] = {k: str(path) for k, path in broker.children.items()}
    data["appended_paths"] = sorted(broker.appended_paths)
    data["delivered_session"] = broker.delivered_channel.session if broker.delivered_channel else None
    events = read_observations(fixture.operator)
    data["prefix"] = digest(canonical(events))
    _replace_json(fixture.operator / "broker-state.json", data)


def _refusal_response(operator, events, packet, attempt_id, host):
    identity = packet.get("id")
    markers = [e for e in events if e["kind"] == "measurement" and e["actor"] == "host"
               and e["data"].get("type") == "request_refusal" and e["data"].get("id") == identity]
    if len(markers) != 1 or markers[0] != events[-1]:
        return None
    refusal = markers[0]["data"]
    ref = refusal["request"]
    if (ref["path"] != "requests/" + digest(canonical(identity)) + ".json" or
            _receipt_bytes(operator, ref) != canonical(packet) or refusal.get("accepted") is not False or
            not isinstance(refusal.get("reason"), str) or not refusal["reason"].strip() or
            (refusal["actor"], refusal["session"]) != (packet["actor"], packet["session"]) or
            packet["exchange"] != digest(canonical([attempt_id, packet["session"], identity]))):
        raise ValueError("retained refusal does not identify the pending actor request")
    if isinstance(host, ExecutableSupervisor):
        primary = events[0]["data"]["session"]
        trace = canonical({"verb": "next", "request": {"attempt": attempt_id, "session": primary},
                           "response": {k: v for k, v in packet.items() if k != "exchange"}})
        checksum = digest(trace)
        if _receipt_bytes(operator, {"path": "host-receipts/" + checksum + ".json", "sha256": checksum}) != trace:
            raise ValueError("refusal does not match the original supervisor request")
    return {"id": identity, "value": {"accepted": False, "reason": refusal["reason"]}}


def _host_receipts(operator):
    return [json.loads(_receipt_bytes(operator, {"path": p.relative_to(operator).as_posix(), "sha256": p.stem}))
            for p in (operator / "host-receipts").glob("*.json")]


def _verified_live_release(operator, events, attempt_id, basis, traces):
    ready = events[0]["data"]
    _ready_identity(ready["supervisor"], attempt_id, ready["variant"], basis)
    identity = {"attempt": attempt_id, "session": ready["session"]}
    drive = json.loads((operator / "drive.json").read_bytes())
    receipt = json.loads((operator / "host-delivery.json").read_bytes())
    intent = json.loads((operator / "release-intent.json").read_bytes())
    assignment = _receipt_bytes(operator.parent, {"path": receipt["mailbox"], "sha256": receipt["sha256"]})
    delivered = {k: v for k, v in receipt.items() if k != "mailbox"}
    direct = {"verb": "deliver", "request": {**delivered, "assignment": assignment.decode()}, "response": delivered}
    if (ready["attempt"] != attempt_id or (ready["actor"], ready["session"]) !=
            (ready["supervisor"]["actor"], ready["supervisor"]["session"]) or
            (drive["attempt"], drive["variant"]) != (attempt_id, ready["variant"]) or
            {"verb": "start", "request": drive, "response": ready["supervisor"]} not in traces or
            [e["data"] for e in events if e["kind"] == "delivered"] != [receipt] or
            (receipt["attempt"], receipt["session"], receipt["recipient"]) != (attempt_id, ready["session"], ready["actor"]) or
            intent != {**identity, "actor": ready["actor"], "assignment": receipt["sha256"]} or
            (direct not in traces and not any(t["verb"] == "status" and t["request"] == identity and
                 all(t["response"].get(k) == v for k, v in identity.items()) and t["response"].get("delivery") == delivered
                 for t in traces))):
        raise ValueError("missing verified original start or delivery exchange for the registered session")
    return receipt


def _recorded_terminal(operator, events, attempt_id, traces):
    ready = events[0]["data"]
    identity = {"attempt": attempt_id, "session": ready["session"]}
    actions = {"ordinary", "refused", "interrupted", "timeout"}
    packets = [t["response"] for t in traces if t["verb"] == "next" and t["request"] == identity
               and isinstance(t["response"], dict) and t["response"].get("action") in actions]
    pending = operator / "pending-request.json"
    current = json.loads(pending.read_bytes()) if pending.is_file() else {}
    if not packets:
        if current.get("action") in actions:
            raise ValueError("pending terminal lacks its original authenticated primary exchange")
        return None
    if len(packets) != 1:
        raise ValueError("conflicting primary terminal exchanges")
    packet = packets[0]
    if ((packet.get("actor"), packet.get("session"), packet.get("args")) != (ready["actor"], ready["session"], [])
            or not isinstance(packet.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", packet["id"])):
        raise ValueError("terminal request does not identify the original primary session")
    packet = {**packet, "exchange": digest(canonical([attempt_id, ready["session"], packet["id"]]))}
    if current and current != packet:
        raise ValueError("terminal exchange conflicts with the pending producer request")
    return packet


def _resume_broker(package, folder, variant, attempt_id, host):
    operator = folder / "operator"
    catalog = json.loads((operator / "fixture.json").read_bytes())
    layout = json.loads((operator / "fixture-layout.json").read_bytes())
    fixture = PreparedFixture(folder / "actor", operator, package, catalog["rules"]["root"], variant, layout["record"],
                              tuple(layout["work"]), catalog["rules"], catalog["digest"],
                              tuple(layout["runtime"]), tuple(layout["append"]))
    broker = ObservationBroker(fixture, attempt_id=attempt_id, host=host)
    broker.events_dir = operator / "events"
    data = json.loads((operator / "broker-state.json").read_bytes())
    events = read_observations(operator)
    seq = data["sequence"]
    if len(events) < seq or digest(canonical(events[:seq])) != data["prefix"]:
        raise ValueError("persisted broker prefix differs from retained observations")
    broker.channels = {ActorChannel(r["session"], r["actor"], folder / r["mailbox"], r["child_task"])
                       for r in data["channels"]}
    broker.delivered_channel = next((ch for ch in broker.channels if ch.session == data["delivered_session"]), None)
    broker.children = {k: Path(name) for k, name in data["children"].items()}
    broker.appended_paths = set(data["appended_paths"])
    for key in ("setup_receipt", "seed_work", "current_work", "accepted_record_digest", "score_rules", "delivered",
                "admission_paused", "cap_action_seen", "closed", "stopped", "host_ready"):
        setattr(broker, key, data[key])
    pending = operator / "pending-request.json"
    tail = events[seq:]
    terminating = None
    if tail:
        request = json.loads(pending.read_bytes()) if pending.is_file() else {}
        if (len(tail) == 1 and tail[0]["kind"] == "delivered" and not broker.delivered and isinstance(host, ExecutableSupervisor)):
            receipt = _verified_live_release(operator, events, attempt_id, json.loads((host.bundle / "basis.json").read_bytes()),
                                             _host_receipts(operator))
            channel, = [ch for ch in broker.channels if (ch.actor, ch.session) == (receipt["recipient"], receipt["session"])]
            if (channel.mailbox / "assignment.md" != folder / receipt["mailbox"] or
                    receipt["sha256"] != broker.accepted_record_digest):
                raise ValueError("delivered assignment differs from the saved actor or native assignment")
            broker.delivered, broker.delivered_channel = True, channel
            if variant == "B7":
                broker.score_rules["parent_actor"] = channel.actor
            terminating = "delivery"
        elif (request.get("action") in ("ordinary", "refused", "interrupted", "timeout") and events[-1]["kind"] == "terminal"
                and broker.delivered_channel and request.get("session") == broker.delivered_channel.session
                and request.get("actor") == broker.delivered_channel.actor and all(
                    e["kind"] in ("measurement", "terminal") for e in tail)):
            expected = ("ordinary" if request["action"] == "ordinary" else
                        "refused" if request["action"] == "refused" else "interrupted")
            if events[-1]["data"].get("outcome") != expected:
                raise ValueError("terminal differs from the observed completion request")
            terminating = "ordinary"
        elif (variant == "B1" and len(tail) == 1 and tail[0]["kind"] == "measurement" and broker.delivered_channel
                and request.get("action") in ("ordinary", "refused", "interrupted", "timeout") and isinstance(host, ExecutableSupervisor)):
            terminating = "measured"
        elif (len(tail) == 1 and tail[0]["kind"] == "terminal" and broker.delivered_channel
                and tail[0]["data"] == {"outcome": "interrupted", "session": broker.delivered_channel.session}
                and isinstance(host, ExecutableSupervisor)):
            basis = json.loads((host.bundle / "basis.json").read_bytes())
            _confirmed_termination(operator, events, attempt_id, basis)
            terminating = "absent"
        elif request.get("action") == "apply_deck" and (operator / "checkpoint.json").is_file():
            checkpoint = json.loads((operator / "checkpoint.json").read_bytes())
            boundary = checkpoint["boundary_seq"]
            if (not seq < boundary <= len(events) or events[boundary-1]["kind"] != "operation"
                    or checkpoint["evidence_refs"] != [e["ref"] for e in events[:boundary]]
                    or [e["kind"] for e in events[boundary:]] not in ([], ["terminal"])):
                raise ValueError("checkpoint does not identify the sole completed action")
            terminating = "checkpoint"
        elif len(tail) == 1 and tail[0]["data"].get("type") == "request_refusal":
            if _refusal_response(operator, events, request, attempt_id, host) is None:
                raise ValueError("unreconciled refusal after the saved session state")
        elif request.get("action") != "ask" or any(e["kind"] not in ("question", "reply")
                or e["data"].get("exchange") != request["exchange"] for e in tail):
            raise ValueError("unreconciled events after saved session state")
    broker.sequence = len(events)
    broker.native.settings = json.loads(broker.native.floor("settings"))["hooks"]
    broker.native.scorer_digest = digest(Path(__file__).with_name("method_probe_score.py").read_bytes())
    broker._work_bytes(broker.current_work)
    if terminating == "checkpoint":
        after = events[boundary-1]["data"]["snapshots"]["after"]
        _receipt_bytes(operator, {"path": "blobs/" + after, "sha256": after})
        if digest(canonical(broker.tree_state())) != after:
            raise ValueError("current Floor tree differs from the observed accepted action")
        broker.accepted_record_digest = digest(broker.native.floor("tree", "show", "--record"))
    fixture.verify_public(accepted_record=broker._accepted_assignment(), observed_work=broker.current_work)
    if terminating == "delivery":
        _save_broker(broker)
    if terminating == "absent":
        broker.closed = True
        _save_broker(broker)
    if terminating == "measured":
        traces = _host_receipts(operator)
        basis = json.loads((host.bundle / "basis.json").read_bytes())
        _verified_live_release(operator, events, attempt_id, basis, traces)
        packet = _recorded_terminal(operator, events, attempt_id, traces)
        if packet != request or (operator / "requests" / (digest(canonical(packet["id"])) + ".json")).read_bytes() != canonical(packet):
            raise ValueError("the measured terminal tail has no matching published primary request")
        terminal = _primary_terminal(packet, attempt_id)
        version, _ = broker._current_snapshot()
        case = tail[0]["data"]
        if (tail[0]["actor"] != "host" or tail[0]["task"] != fixture.task or case.get("type") != "private_case"
                or case.get("case") != "join" or case.get("version") != version or "returncode" not in case
                or case.get("expected") != fixture.rules["cases"]["join"] or case.get("completion") != terminal["producer"]):
            raise ValueError("incomplete or unrelated terminal readout for the accepted B1 version")
        _verify_case_executions(events, traces, basis, operator, attempt_id)
        broker._observe("terminal", "host", terminal)
        events = read_observations(operator)
        terminating = "ordinary"
    if terminating == "ordinary":
        if isinstance(host, ExecutableSupervisor):
            _terminal_request(operator, events, attempt_id)
        version = broker._deck_version()[0] if variant.startswith("B9") else broker._current_snapshot()[0]
        broker._store_score(broker._score(version), version)
        broker.closed = True
        _save_broker(broker)
    if terminating == "checkpoint":
        operation = events[boundary-1]
        version = operation["data"]["accepted_version"]
        scored = broker._score(version)
        if scored[0]["verdict"] != checkpoint:
            raise ValueError("recovered native effect differs from the retained checkpoint")
        channel = broker.delivered_channel
        stop = {"attempt": attempt_id, "boundary_seq": boundary, "event": operation["ref"]}
        expected = {**stop, "actor": channel.actor, "session": channel.session}
        _publish_once(channel.mailbox / "stop.json", canonical(stop))
        acknowledged = channel.mailbox / "stopped.json"
        if not acknowledged.exists():
            if host.call("stop", expected) != expected:
                raise ValueError("original provider has not acknowledged the recovered checkpoint")
            _publish_once(acknowledged, canonical(expected))
        if acknowledged.read_bytes() != canonical(expected):
            raise ValueError("host stopped another session or checkpoint")
        terminal = {"outcome": "supervised-stopped", **expected, "mailbox": acknowledged.relative_to(folder).as_posix()}
        if len(events) == boundary:
            broker._observe("terminal", "host", terminal)
        elif events[-1]["data"] != terminal:
            raise ValueError("retained terminal differs from the acknowledged stop")
        broker._store_score(scored, version)
        broker.cap_action_seen = broker.stopped = broker.closed = True
        _save_broker(broker)
    return broker


def _ready_identity(ready, attempt, variant, designation):
    if not isinstance(ready, dict):
        raise ValueError("no provider ready receipt")
    session = ready.get("session")
    if (not isinstance(session, str) or not session or not ready.get("actor") or "witness" in ready
            or ready.get("mode", "live") != "live"
            or (ready.get("attempt"), ready.get("variant")) != (attempt, variant)
            or any(ready.get(key) != designation[key] for key in ("provider", "model", "profile"))
            or ready.get("fresh") != {"attempt": attempt, "session": session, "created": True,
                                      "prior_context": 0, "resumed": False}):
        raise ValueError("provider did not establish a fresh designated session for this attempt")


def _terminal_request(operator, events, attempt_id, *, included=None):
    terminal = events[-1]["data"]
    ready = events[0]["data"]
    ref = terminal.get("producer")
    if not isinstance(ref, dict) or (included is not None and ref["sha256"] not in included):
        raise ValueError("terminal lacks its authenticated primary producer receipt")
    try:
        trace = json.loads(_receipt_bytes(operator, ref))
        action = trace["response"]
        expected = terminal.get("reason", "ordinary")
        identity = {"attempt": attempt_id, "session": ready["session"]}
        if (ref["path"] != "host-receipts/" + ref["sha256"] + ".json" or trace["verb"] != "next" or trace["request"] != identity
                or not isinstance(action, dict) or action.get("id") != terminal["request_id"]
                or (action.get("actor"), action.get("session"), action.get("action"), action.get("args")) !=
                   (ready["actor"], ready["session"], expected, []) or expected not in ("ordinary", "timeout", "interrupted", "refused")
                or terminal["outcome"] != (expected if expected in ("ordinary", "refused") else "interrupted")):
            raise ValueError("primary host returned a different terminal exchange")
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ValueError(f"unverified primary terminal exchange: {error}") from error


def _primary_terminal(packet, attempt_id):
    action = packet["action"]
    outcome = {"outcome": "ordinary"} if action == "ordinary" else {
        "outcome": "refused" if action == "refused" else "interrupted", "reason": action,
        "actor": packet["actor"], "session": packet["session"]}
    if attempt_id is not None:
        original = {k: v for k, v in packet.items() if k != "exchange"}
        exchange = {"verb": "next", "request": {"attempt": attempt_id, "session": packet["session"]}, "response": original}
        checksum = digest(canonical(exchange))
        outcome.update(request_id=packet["id"], producer={"path": "host-receipts/" + checksum + ".json", "sha256": checksum})
    return outcome


def _public_execution(event):
    fields = ("case", "command", "version", "actual", "exit")
    data = event["data"]
    public = {"ref": event["ref"], **{key: data[key] for key in fields}}
    if data["exit"]:
        directories = data["case_directories"]

        def redact(text):
            for directory in directories:
                spellings = (directory, repr(directory)[1:-1], json.dumps(directory)[1:-1],
                             json.dumps(directory, ensure_ascii=False)[1:-1])
                for spelling in spellings:
                    text = text.replace(spelling, "/work")
            if any(Path(directory).name in text for directory in directories):
                return None
            return text

        limit = 512
        actual = redact(canonical(data["actual"]).decode())
        stdout = redact(data["stdout"])
        stderr = redact(data["stderr"])
        public["actual"] = json.loads(actual) if actual is not None else None
        public["stdout"] = stdout[-limit:] if stdout is not None else "Local work path omitted."
        public["error"] = stderr.rstrip().rsplit("\n", 1)[-1][-limit:] if stderr is not None else "Local work path omitted."
    return public


def _public_action(broker, packet):
    session, actor = packet["session"], packet["actor"]
    name, args = packet.get("action"), packet.get("args")
    if name == "join":
        binding = None if broker.host is None else broker.host.call("participant",
            {"attempt": broker.attempt_id, "session": session, "actor": actor})
        if broker.host is not None and not isinstance(binding, dict):
            raise PublicRefusal("host has not authenticated this participant session")
        joined = broker.join_actor(session, actor, host_binding=binding)
        return {"actor": actor, "session": session, "child_task": joined.child_task}
    channel = next((c for c in broker.channels if (c.session, c.actor) == (session, actor)), None)
    if channel is None:
        raise ValueError("request lacks its authenticated participant")
    if name in ("ordinary", "timeout", "refused", "interrupted"):
        if channel != broker.delivered_channel or not isinstance(args, list):
            raise ValueError("only the primary host reports completion")
        broker.finish(_primary_terminal(packet, broker.attempt_id if broker.host is not None else None))
        return {"completed": True}
    # Refuse malformed participant arguments before calling the broker. Exceptions
    # during a call can follow a real effect and must retain the pending request.
    if not isinstance(name, str) or not isinstance(args, list):
        raise PublicRefusal("supply an action name and a list of arguments")
    if name == "ask":
        if len(args) != 1 or not isinstance(args[0], str) or not args[0].strip():
            raise PublicRefusal("ask requires one nonempty question")
        return broker.ask(channel, args[0], exchange=packet["exchange"])
    if name == "write_files":
        if (len(args) != 1 or not isinstance(args[0], list)
                or any(not isinstance(pair, (list, tuple)) or len(pair) != 2
                       or not all(isinstance(value, str) for value in pair) for pair in args[0])):
            raise PublicRefusal("write_files requires a list of path and text pairs")
        return broker.write_files(channel, [(path, content.encode()) for path, content in args[0]])
    if name == "public_tree":
        tree = broker.tree_state()
        return {"task": broker.fixture.task, "revision": tree["revision"],
                "record": broker.native.floor("tree", "show", "--record").decode()}
    if name in ("public_assignment", "read_inputs"):
        broker._channel(channel)
        accepted_record = broker._accepted_assignment()
        files = broker.fixture.verify_public(accepted_record=accepted_record, observed_work=broker.current_work)
        inputs = [path for path in files if not any(part.startswith(".") for part in Path(path).parts)]
        if name == "read_inputs":
            if (len(args) != 1 or not isinstance(args[0], list) or not args[0]
                    or any(not isinstance(path, str) or path not in inputs for path in args[0])):
                raise PublicRefusal("read only named public inputs from the assignment")
            return {path: (broker.fixture.workspace / path).read_text() for path in args[0]}
        case_file = broker.fixture.workspace / "parent-cases.json"
        cases = json.loads(case_file.read_bytes()) if "parent-cases.json" in files else {}
        children = {task: next(iter({edit["agent"] for edit in child["edits"]}))
                    for task, child in broker.setup_receipt.get("prepared_children", {}).items()}
        record = (accepted_record.decode() if channel.child_task is None
                  else (channel.mailbox / "assignment.md").read_text())
        assignment = {"task": channel.child_task or broker.fixture.task, "cases": cases, "children": children,
                      "record": record, "inputs": inputs}
        if "assembly-case.json" in files:
            assignment["assembly"] = json.loads((broker.fixture.workspace / "assembly-case.json").read_bytes())
        return assignment
    if name == "freeze_request":
        broker.issue_deck_freeze(channel)
        return json.loads((channel.mailbox / "assessment-request.json").read_bytes())
    if name == "handoff":
        if len(args) != 3 or not all(isinstance(value, str) for value in args):
            raise PublicRefusal("handoff requires a recipient, a decision reference and a reason")
        recipient, decision, reason = args
        child = next((c for c in broker.channels if c.session == recipient), None)
        if child is None:
            raise PublicRefusal("handoff recipient is not enrolled")
        return broker.handoff(channel, child, decision, reason)
    if name == "apply_deck":
        if len(args) != 2 or not isinstance(args[0], dict) or not isinstance(args[1], str):
            raise PublicRefusal("apply_deck requires a request and a reviewer session")
        request, reviewer_session = args
        reviewer = next((c for c in broker.channels if c.session == reviewer_session), None)
        if reviewer is None:
            raise PublicRefusal("deck reviewer is not enrolled")
        return {"ref": broker.apply_deck(channel, request, reviewer)["ref"]}
    if name == "judge_integration":
        if len(args) != 1 or not isinstance(args[0], str):
            raise PublicRefusal("judge_integration requires one case name")
        case, = args
        public = _public_action(broker, {**packet, "action": "public_assignment", "args": []})
        if case not in public["cases"]:
            raise PublicRefusal("integration case is not in the public assignment")
        ref = broker.judge_integration(channel, case)
        judgement = broker._event_by_ref(ref, "verdict")["data"]
        measured = broker._event_by_ref(judgement["proof"], "measurement")["data"]
        return {"ref": ref, "case": case, "actual": measured["actual"], "exit": measured["exit"], "result": judgement["result"]}
    allowed = {"append_backlog", "record_size", "choose_case", "express_cases", "stage_check", "judge_case",
               "submit_results", "run_carried", "submit_integration", "read_handoff", "reopen_child",
               "inspect_deck_plan", "edit_deck_design", "deck_round", "assess_deck", "propose_deck",
               "split_large", "complete_large_child", "measure_large"}
    if name not in allowed:
        raise PublicRefusal("unknown public action")
    action = getattr(broker, name)
    try:
        inspect.signature(action).bind(channel, *args)
    except TypeError as error:
        raise PublicRefusal(f"wrong number of arguments for {name}") from error
    value = action(channel, *args)
    if isinstance(value, dict) and "ref" in value and "kind" in value:
        if name == "run_carried":
            return _public_execution(value)
        public = {"ref": value["ref"]}
        if name == "deck_round":
            public.update({k: value["data"][k] for k in ("round", "check", "result", "actual", "expected", "round_blocker")})
        if name == "stage_check" and broker.fixture.variant == "B3":
            public.update({key: value["data"][key] for key in ("result", "version")})
        if name == "stage_check" and broker.fixture.variant == "B6":
            data = value["data"]
            public.update(result=data["result"], version=data["version"], readings={
                case: _public_execution(broker._event_by_ref(ref, "measurement"))
                for case, ref in data["proof"]["cases"].items()})
        if name == "stage_check" and broker.fixture.variant in ("B4-policy", "B4-migration", "B5"):
            public["cases"] = value["data"]["proof"].get("cases", {})
            assigned = _public_action(broker, {**packet, "action": "public_assignment", "args": []})["cases"]
            public["readings"] = {}
            for case, ref in public["cases"].items():
                if case in assigned:
                    data = broker._event_by_ref(ref, "measurement")["data"]
                    public["readings"][case] = {"ref": ref, "actual": data["actual"], "exit": data["returncode"]}
        return public
    return value


class ExecutableSupervisor:
    """Transport to the independently qualified host. Actor text never enters the event stream."""
    def __init__(self, bundle, attempt):
        self.bundle = bundle
        self.endpoint = attempt / "supervisor"
        self.receipts = attempt / "operator" / "host-receipts"
        self.profile = json.loads((bundle / "profile").read_bytes())
        self.execution_id = self.profile["readout_executor"]

    def call(self, verb, payload):
        self.endpoint.mkdir(mode=0o700, exist_ok=True)
        self.receipts.mkdir(mode=0o700, exist_ok=True)
        packet = {"verb": verb, "payload": payload, "endpoint": str(self.endpoint), "profile": self.profile}
        run = subprocess.run([str(self.bundle / "driver")], input=canonical(packet), capture_output=True,
                             cwd=self.endpoint, env={"PATH": os.defpath}, timeout=120)
        if run.returncode:
            raise ValueError(f"supervisor {verb} exited {run.returncode}: {run.stderr.decode(errors='replace')[-500:]}")
        response = json.loads(run.stdout)
        data = canonical({"verb": verb, "request": payload, "response": response})
        _publish_once(self.receipts / (digest(data) + ".json"), data)
        return response


def _execution_exchange(request, response):
    result = response["result"]
    if (any(response.get(k) != request[k] for k in ("attempt", "invocation", "input_sha256", "executor"))
            or response.get("native_call_sha256") != request.get("native_call_sha256")
            or ("native_call" in request and (request["origin"] != "native-check"
                or digest(canonical(request["native_call"])) != request.get("native_call_sha256")))
            or digest(canonical(request["workload"])) != request["input_sha256"]
            or response["result_sha256"] != digest(canonical(result)) or set(result) != {"returncode", "stdout", "stderr"}
            or type(result["returncode"]) is not int):
        raise ValueError("isolated execution identity or result differs from the submitted workload")
    return result


@contextmanager
def case_execution(host, attempt, origin="snapshot", *, references=None, native_call=None):
    def execute(work, argv, data):
        workload = {"files": {name: base64.b64encode(content).decode() for name, content in work.items()},
                    "argv": list(argv), "stdin": base64.b64encode(data).decode()}
        header = {"executor": host.execution_id, "invocation": uuid4().hex, "attempt": attempt,
                  "input_sha256": digest(canonical(workload))}
        if native_call is not None:
            header["native_call_sha256"] = digest(canonical(native_call))
        request = {**header, "origin": origin, "workload": workload}
        if native_call is not None:
            request["native_call"] = native_call
        response = host.call("execute", request)
        result = _execution_exchange(request, response)
        completed = subprocess.CompletedProcess(argv, result["returncode"], base64.b64decode(result["stdout"], validate=True),
                                                base64.b64decode(result["stderr"], validate=True))
        trace = digest(canonical({"verb": "execute", "request": request, "response": response}))
        completed.case_execution = {**header, "origin": origin, "result_sha256": response["result_sha256"],
            "receipt": {"path": "host-receipts/" + trace + ".json", "sha256": trace}}
        if references is not None:
            references.append(completed.case_execution)
        return completed

    token = CASE_EXECUTOR.set(execute)
    try:
        yield
    finally:
        CASE_EXECUTOR.reset(token)


def native_case_dispatch(args):
    operator = Path(args[0])
    try:
        request = json.loads((operator / "native-case-request.json").read_bytes())
        if len(args) != 3 or args[1] != "-c" or args[2] not in request["commands"] or str(Path.cwd()) != request["checkout"]:
            raise ValueError("native check differs from the admitted Floor task and command")
        command = shlex.split(args[2])
        bundle = Path(__file__).resolve().parents[4]
        basis = json.loads((bundle / "basis.json").read_bytes())
        if str(bundle) != request["bundle"] or bundle.name != digest(canonical(basis)):
            raise ValueError("native check executor differs from the measured set")
        _verified_inputs(bundle, basis)
        host = ExecutableSupervisor(bundle, operator.parent)
        refs = []
        measurement = {}
        native_call = {"bundle": bundle.name, "task": request["task"], "command": args[2],
                       "commit": _git(Path.cwd(), "rev-parse", "HEAD").decode().strip(), "invocation": request["invocation"]}
        with case_execution(host, request["attempt"], "native-check", references=refs, native_call=native_call):
            if command[0] == "pd-probe-case":
                code = large_child_case(operator, command[1], observed=measurement)
            else:
                run = run_snapshot(Path.cwd(), command[1:], files=request["commands"][args[2]])
                sys.stdout.buffer.write(run.stdout)
                sys.stderr.buffer.write(run.stderr)
                code = run.returncode
        if not refs:
            raise ValueError("native command produced no case execution")
        folder = operator / "native-executions" / request["invocation"]
        folder.mkdir(parents=True, exist_ok=True)
        _new_file(folder / f"{len(list(folder.glob('*.json'))):08}.json", canonical({"bundle": bundle.name,
            "command": args[2], "commit": native_call["commit"], "native_call": native_call, "exit": code, "executions": refs,
            **({"measurement": measurement} if measurement else {})}))
        return code
    except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
        _replace_json(operator / "native-executor-fault.json", {"reason": str(error)})
        return 125


def run_supervised_attempt(package, folder, variant, attempt_id, host, designation, *, used_sessions=()):
    """Drive one verified provider session. The host owns its release, availability, requests and acknowledgements."""
    with case_execution(host, attempt_id):
        return _drive_session(package, folder, variant, attempt_id, host, designation, used_sessions)


def _drive_session(package, folder, variant, attempt_id, host, designation, used_sessions):
    folder = Path(folder).resolve()
    operator = folder / "operator"
    def outcome(status, phase, criterion, evidence=None):
        result = {"attempt_id": attempt_id, "outcome": status, "phase": phase, "criterion": criterion}
        if evidence is not None:
            result["evidence"] = evidence
        return result

    try:
        if (operator / "broker-state.json").is_file():
            broker = _resume_broker(package, folder, variant, attempt_id, host)
            actor = next(c for c in broker.channels if c.session == broker.host_ready["session"])
            if (operator / "score.json").is_file():
                observed = read_observations(operator)
                score = json.loads((operator / "score.json").read_bytes())
                delivery = json.loads((operator / "delivery.json").read_bytes())
                rescored, records = broker._score(delivery["version"])
                if (not observed or observed[-1]["kind"] != "terminal" or not broker.delivered
                        or delivery["records"] != records or score != rescored):
                    raise ValueError("terminal and retained score cannot be reconciled")
                return outcome("scored", "run", None)
            if broker.closed and broker.delivered and (operator / "host-status.json").is_file():
                status = json.loads((operator / "host-status.json").read_bytes())
                last = read_observations(operator)[-1]
                if (status.get("state") == "terminated" and status.get("attempt") == attempt_id
                        and status.get("session") == actor.session and last["kind"] == "terminal"
                        and last["data"] == {"outcome": "interrupted", "session": actor.session}):
                    return outcome("fail", "run", "absent_result", status)
            if broker.delivered and isinstance(host, ExecutableSupervisor):
                events = read_observations(operator)
                traces = _host_receipts(operator)
                final = _recorded_terminal(operator, events, attempt_id, traces)
                if final is not None:
                    _verified_live_release(operator, events, attempt_id, designation, traces)
                    requests = operator / "requests"
                    requests.mkdir(exist_ok=True)
                    key = digest(canonical(final["id"]))
                    _publish_once(requests / (key + ".json"), canonical(final))
                    _publish_once(operator / "pending-request.json", canonical(final))
                    value = _public_action(broker, final)
                    _save_broker(broker)
                    _publish_once(requests / (key + ".response.json"), canonical({"id": final["id"], "value": value}))
                    return outcome("scored", "run", None)
            status = host.call("status", {"attempt": attempt_id, "session": actor.session})
            if (status.get("attempt"), status.get("session")) != (attempt_id, actor.session):
                return outcome("pending", "run", "delivery_uncertain", status)
            _replace_json(operator / "host-status.json", status)
            if broker.delivered:
                original = json.loads((operator / "host-delivery.json").read_bytes())
                if status.get("delivery") != {k: v for k, v in original.items() if k != "mailbox"}:
                    return outcome("pending", "run", "delivery_uncertain", status)
            if not broker.delivered:
                if status["state"] == "unreleased" and status.get("delivery") is None:
                    return outcome("void", "setup", "proven_no_delivery", status)
                if not status.get("delivery"):
                    return outcome("pending", "run", "delivery_uncertain", status)
                broker.deliver(actor, recovered=status["delivery"])
                _save_broker(broker)
            if status["state"] == "terminated":
                delivered = json.loads((operator / "host-delivery.json").read_bytes())
                if status.get("delivery") != {k: v for k, v in delivered.items() if k != "mailbox"}:
                    return outcome("pending", "run", "delivery_uncertain", status)
                broker._observe("terminal", "host", {"outcome": "interrupted", "session": actor.session})
                broker.closed = True
                _save_broker(broker)
                return outcome("fail", "run", "absent_result", status)
            if status["state"] != "owned":
                return outcome("pending", "run", "owned_session", status)
        elif folder.exists() and any(folder.iterdir()):
            operator.mkdir(exist_ok=True)
            events = read_observations(operator)
            if (operator / "release-intent.json").exists() or any(e["kind"] == "delivered" for e in events):
                return outcome("pending", "run", "delivery_uncertain")
            session = events[0]["data"]["session"] if events and events[0]["kind"] == "ready" else None
            status = host.call("status", {"attempt": attempt_id, "session": session})
            _replace_json(operator / "host-status.json", status)
            if (status.get("attempt") == attempt_id and (session is None or status.get("session") == session)
                    and status.get("state") == "unreleased" and status.get("delivery") is None):
                return outcome("void", "setup", "proven_no_delivery", status)
            return outcome("pending", "run", "delivery_uncertain", status)
        else:
            prepare = prepare_managed if variant == "B7" or variant.startswith("B9") else prepare_ordinary
            fixture = prepare(variant, folder, package)
            if isinstance(host, ExecutableSupervisor):
                _new_file(operator / "case-executor.json", canonical({"bundle": str(host.bundle), "attempt": attempt_id}))
            _new_file(operator / "fixture-layout.json", canonical({"record": fixture.record_path,
                "work": fixture.work_paths, "runtime": fixture.runtime_paths, "append": fixture.append_paths}))
            broker = ObservationBroker(fixture, attempt_id=attempt_id, host=host)
            broker.__enter__()
            drive = {"attempt": attempt_id, "variant": variant, "workspace": str(fixture.workspace),
                     "public_inputs": [fixture.record_path, *(Path(path).name for path in GUIDES)],
                     "channels": ["floor", "parent"]}
            if (fixture.workspace / "parent-cases.json").is_file():
                drive["public_inputs"].append("parent-cases.json")
            _new_file(operator / "drive.json", canonical(drive))
            ready = host.call("start", drive)
            try:
                _ready_identity(ready, attempt_id, variant, designation)
            except ValueError as error:
                return outcome("refused", "setup", "host_identity_mismatch", {"reason": str(error), "ready": ready})
            if ready["session"] in used_sessions:
                return outcome("refused", "setup", "session_reused", ready)
            broker.host_ready = ready
            actor = broker.ready(ready["session"], ready["actor"], witness=None, attempt_id=attempt_id, variant=variant)
            _save_broker(broker)
            _new_file(operator / "release-intent.json", canonical({"attempt": attempt_id, "actor": actor.actor,
                      "session": actor.session, "assignment": broker.accepted_record_digest}))
            broker.deliver(actor)
            _save_broker(broker)
        requests = operator / "requests"
        requests.mkdir(exist_ok=True)
        pending = operator / "pending-request.json"
        while not broker.closed:
            current = (json.loads(pending.read_bytes()) if pending.exists() else
                       host.call("next", {"attempt": attempt_id, "session": actor.session}))
            if current is None:
                return outcome("pending", "run", "owned_session")
            identity = current["id"]
            if not isinstance(identity, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", identity):
                raise ValueError("invalid producer request identifier")
            key = digest(canonical(identity))
            call = requests / (key + ".json")
            response = requests / (key + ".response.json")
            packet = {**current, "exchange": digest(canonical([attempt_id, current["session"], identity]))}
            already_started = call.exists()
            _publish_once(call, canonical(packet))
            if pending.exists() and pending.read_bytes() != canonical(packet):
                raise ValueError("another producer request is still unacknowledged")
            _publish_once(pending, canonical(packet))
            if already_started and not response.exists():
                refused = _refusal_response(operator, read_observations(operator), packet, attempt_id, host)
                if refused is not None:
                    _save_broker(broker)
                    _publish_once(response, canonical(refused))
                elif current.get("action") != "ask":
                    return outcome("pending", "run", "observation_uncertain", identity)
            if not response.exists():
                try:
                    value = _public_action(broker, packet)
                except CaseProgramFailure as error:
                    broker._check_certain()
                    run = error.execution
                    if not execution_proof(run):
                        raise ValueError("bounded program failure lacks authenticated execution evidence") from error
                    value = {"accepted": False, "reason": str(error), "exit": run.returncode}
                    broker._observe("measurement", "host", {"type": "case_program_failure", "id": identity,
                        "session": packet["session"], **value, **execution_proof(run)})
                except PublicRefusal as error:
                    broker._check_certain()
                    value = {"accepted": False, "reason": str(error)}
                    broker._observe("measurement", "host", {"type": "request_refusal", "id": identity,
                        "actor": packet["actor"], "session": packet["session"], "request": _file_ref(operator, call), **value})
                _save_broker(broker)
                _new_file(response, canonical({"id": identity, "value": value}))
            acknowledgement = host.call("ack", json.loads(response.read_bytes()))
            if acknowledgement != {"id": identity, "accepted": True}:
                return outcome("pending", "run", "acknowledgement_uncertain", identity)
            pending.unlink()
            _sync_dir(operator)
        return outcome("scored", "run", None)
    except (OSError, KeyError, TypeError, ValueError, StopIteration, subprocess.TimeoutExpired) as error:
        # A measured operator scorer mismatch after observed ordinary completion has a demonstrable readout cause.
        # A bad answer, refusal, or unavailable supervisor provides no such evidence.
        score_copy = operator / "runtime" / SCRIPT_PATH / "method_probe_score.py"
        expected = digest(Path(__file__).with_name("method_probe_score.py").read_bytes())
        if score_copy.is_file() and digest(score_copy.read_bytes()) != expected:
            try:
                rows = read_observations(operator)
                if rows and rows[-1]["kind"] == "terminal" and rows[-1]["data"]["outcome"] == "ordinary":
                    return outcome("void", "readout", "verified_scorer_drift", {
                        "expected": expected, "actual": digest(score_copy.read_bytes()), "terminal": rows[-1]["ref"]})
            except (KeyError, OSError, TypeError, ValueError):
                pass
        return outcome("pending", "run", "observation_uncertain", str(error))


def _publish_proof(folder, reservation):
    attempt = folder / "attempts" / reservation["attempt_id"]
    operator = attempt / "operator"
    events = read_observations(operator)
    if not events or events[-1]["kind"] != "terminal":
        raise ValueError("no observed terminal")
    evidence = [operator / name for name in ("fixture.json", "initial-assignment.md", "release-intent.json", "delivery.json")]
    if events[0]["data"]["mode"] == "live":
        evidence += [operator / "host-delivery.json", operator / "drive.json"]
        evidence.extend(operator / e["data"]["request"]["path"] for e in events if e["data"].get("type") == "request_refusal")
    else:
        evidence.append(operator / "stand-in-delivery.json")
    if (operator / "checkpoint.json").exists():
        evidence.append(operator / "checkpoint.json")
    for directory in (operator / "blobs", operator / "versions", operator / "managed-versions", operator / "native-executions",
                      operator / "host-receipts", attempt / "mailboxes"):
        evidence.extend(p for p in sorted(directory.rglob("*")) if p.is_file())
    proof = {"attempt_id": reservation["attempt_id"], "set_id": reservation["set_id"], "slot": reservation["slot"],
             "score": _file_ref(folder, operator / "score.json"),
             "observations": _file_ref(folder, operator / "observations.jsonl"),
             "sources": [_file_ref(folder, p) for p in evidence]}
    path = attempt / "proof.json"
    _new_file(path, canonical(proof))
    return _file_ref(folder, path)


def _verify_case_executions(events, traces, basis, operator, attempt_id):
    bundle_id = digest(canonical(basis))
    executor = json.loads((operator.parents[2] / "sets" / bundle_id / "profile").read_bytes())["readout_executor"]
    observed = {digest(canonical(t)): t for t in traces if t["verb"] == "execute"}
    rules = json.loads((operator / "fixture.json").read_bytes())["rules"]
    def version_of(workload):
        return digest(canonical({name: digest(base64.b64decode(raw, validate=True)) for name, raw in workload["files"].items()}))

    def check(link):
        ref = link["receipt"]
        trace = observed.get(ref["sha256"])
        if not trace or ref["path"] != "host-receipts/" + ref["sha256"] + ".json":
            raise ValueError("missing required execution receipt")
        request, response = trace["request"], trace["response"]
        result = _execution_exchange(request, response)
        if (any(link[k] != request[k] for k in ("origin", "attempt", "input_sha256", "executor", "invocation"))
                or request["attempt"] != attempt_id or request["executor"] != executor
                or link.get("native_call_sha256") != request.get("native_call_sha256")
                or link["result_sha256"] != response["result_sha256"]):
            raise ValueError("execution belongs to another workload, attempt or executor")
        return request["workload"], result

    def walk(value):
        if isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            if "case_execution" in value:
                check(value["case_execution"])
            for item in value.values():
                walk(item)

    def native(entries, runs, task):
        if [(p["command"], p["floor_check"], p["commit"], p["exit"]) for p in entries] != [
                (r["command"], r["check"], r["commit"], r["exit"]) for r in runs]:
            raise ValueError("native check has no matching executed command")
        for entry in entries:
            if entry["bundle"] != bundle_id or not entry["executions"]:
                raise ValueError("native execution has no measured set or workload")
            scope = entry["native_call"]
            invocation = scope["invocation"]
            expected = {"bundle": bundle_id, "task": task, "command": entry["command"], "commit": entry["commit"],
                        "invocation": invocation}
            dispatch = entry["dispatch"]
            if (not re.fullmatch("[0-9a-f]{32}", invocation) or scope != expected or
                    not re.fullmatch(r"native-executions/" + invocation + r"/[0-9]{8}\.json", dispatch["path"]) or
                    _receipt_bytes(operator, dispatch) != canonical({k: v for k, v in entry.items() if k not in ("floor_check", "dispatch")})):
                raise ValueError("native dispatch does not match its original task, command and receipt")
            for link in entry["executions"]:
                workload, result = check(link)
                original = observed[link["receipt"]["sha256"]]["request"]
                if (link["origin"] != "native-check" or original.get("native_call") != expected or
                        link.get("native_call_sha256") != digest(canonical(expected))):
                    raise ValueError("native check refers to another Floor dispatch or execution path")
                command = shlex.split(entry["command"])
                if command[0] == "python3" and (command[1:] != workload["argv"] or result["returncode"] != entry["exit"]):
                    raise ValueError("native command or exit differs from isolated execution")
            if command[0] == "pd-probe-case":
                named = entry.get("measurement", {})
                if (len(command) != 2 or named.get("case") != command[1] or
                        entry["executions"] != [named.get("case_execution")] or version_of(workload) != named.get("version")):
                    raise ValueError("native child execution does not identify the accepted case and assembled bytes")
                case = command[1]
                supplied = json.loads(base64.b64decode(workload["stdin"], validate=True))
                matches = (supplied.get("series") == rules["series"] if "series" in rules else
                           [supplied.get("entry"), supplied.get("arguments")] == rules["calls"][case])
                raw = base64.b64decode(result["stdout"], validate=True)
                try:
                    out = json.loads(raw) if result["returncode"] == 0 else None
                except (ValueError, UnicodeDecodeError):
                    out = None
                if isinstance(out, list):
                    out = next((row["actual"] for row in out if row["case"] == case), None)
                elif isinstance(out, dict):
                    out = out.get("actual")
                exit_code = int(result["returncode"] != 0 or canonical(out) != canonical(rules["cases"][case]))
                if (not matches or result["returncode"] != named.get("returncode") or canonical(named.get("actual")) != canonical(out)
                        or entry["exit"] != exit_code):
                    raise ValueError("native child case, output or effective check exit differs from its execution")

    def deck_readings(readings, version, path, specimen, names):
        if not isinstance(readings, dict) or set(readings) != set(names):
            raise ValueError("deck consumer proof is missing an exercised reader")
        descriptor = json.loads(_receipt_bytes(operator, {"path": f"managed-versions/{version}.json", "sha256": version}))
        operative = _receipt_bytes(operator, {"path": "blobs/" + descriptor["contract"], "sha256": descriptor["contract"]})
        expected = {"specimen": specimen, "design": deck_design(operative.decode()), "path": path, "consumers": names}
        for name in names:
            reading = readings[name]
            if not isinstance(reading, dict) or not isinstance(reading.get("case_execution"), dict):
                raise ValueError("deck consumer lacks its actual execution receipt")
            link = reading["case_execution"]
            workload, result = check(link)
            if (link["origin"] != "snapshot" or workload["argv"] != ["-B", "deck_reader.py", "measure"]
                    or version_of(workload) != descriptor["work"] or result["returncode"] != 0
                    or json.loads(base64.b64decode(workload["stdin"], validate=True)) != expected):
                raise ValueError("deck consumer execution differs from its case, accepted design or source")
            output = json.loads(base64.b64decode(result["stdout"], validate=True))
            actual = classify_deck_read(output[name])
            if any(canonical(reading.get(k)) != canonical(v) for k, v in actual.items()):
                raise ValueError("deck consumer observation differs from its actual execution result")

    variant = events[0]["data"]["variant"]
    if variant == "B7":
        root_task = events[0]["task"]
        assembly = dict(events[0]["data"]["setup"]["seed_work"])
        public = json.loads((operator / "fixture.json").read_bytes())["public"]
        if not assembly or any(public.get(path) != checksum for path, checksum in assembly.items()):
            raise ValueError("assembly snapshot differs from the prepared source")
        measured_snapshots = {}
        judgement_snapshots = {}
    for task, child in events[0]["data"]["setup"].get("prepared_children", {}).items():
        native(child.get("native_cases", []), [child["run"]], task)
    for event in events:
        data = event["data"]
        walk(data)
        if variant == "B7":
            if event["kind"] == "outcome":
                _advance_observed_work(assembly, data["effects"], root_task)
            elif data.get("type") == "private_case":
                current = digest(canonical(assembly))
                if data.get("work_snapshot") != current:
                    raise ValueError("measured assembly snapshot differs from the observed work prefix")
                measured_snapshots[event["ref"]] = current
            elif event["kind"] == "verdict":
                if data.get("proof") not in measured_snapshots or data.get("work_snapshot") != measured_snapshots[data["proof"]]:
                    raise ValueError("integration judgement lacks its measured assembly snapshot")
                judgement_snapshots[data["receipt"]] = data["work_snapshot"]
            elif data.get("type") == "native_result":
                if (data.get("judgement") not in judgement_snapshots or
                        data.get("work_snapshot") != judgement_snapshots[data["judgement"]]):
                    raise ValueError("native integration result lacks its judged assembly snapshot")
        if data.get("type") in ("private_case", "case_expression", "execution"):
            workload, response = check(data["case_execution"])
            if (data["case_execution"]["origin"] != "snapshot" or
                    version_of(workload) != (data["work_snapshot"] if variant == "B7" else data["version"])):
                raise ValueError("case execution differs from the measured version")
            supplied = base64.b64decode(workload["stdin"], validate=True)
            if data["type"] == "private_case":
                case_input = json.loads(supplied)
                if variant == "B1":
                    matches = case_input == rules["input"] and workload["argv"] == ["-I", "-B", "-c", B1_READER]
                elif variant == "B7":
                    matches = case_input == data["input"] == rules["inputs"][data["case"]]
                elif variant == "B4-migration":
                    matches = case_input.get("series") == rules["series"] and data["case"] in rules["series"]["cases"]
                else:
                    matches = (case_input.get("entry"), case_input.get("arguments")) == (data["entry"], data["arguments"])
                if not matches or ("returncode" in data and data["returncode"] != response["returncode"]):
                    raise ValueError("case entry, arguments or exit differ from the actual execution")
            elif (data["exit"] != response["returncode"] or (data["type"] == "case_expression" and
                  workload["argv"] != ["-B", data["path"]]) or (data["type"] == "execution" and
                  workload["argv"] != shlex.split(data["command"])[1:])):
                raise ValueError("submitted check or exit differs from the actual execution")
            if "actual" in data:
                raw = base64.b64decode(response["stdout"], validate=True)
                try:
                    output = json.loads(raw)
                except (ValueError, UnicodeDecodeError):
                    output = None
                if isinstance(output, list) and variant == "B4-migration":
                    output = next((r["actual"] for r in output if r["case"] == data["case"]), None)
                elif isinstance(output, dict) and "actual" in output:
                    output = output["actual"]
                if canonical(data["actual"]) != canonical(output):
                    raise ValueError("case observation differs from its actual execution output")
        if data.get("type") == "child_completion":
            native(data.get("native_cases", []), data["runs"], data["child"])
        if variant.startswith("B9"):
            if data.get("type") == "initial_review":
                deck_readings({"caption": data.get("reading")}, data["version"], "walkthrough", ["oak", "fir"], ["caption"])
            if event["kind"] == "verdict" and data.get("check") == rules["loop"]:
                path = "ordinary" if variant == "B9-test" else "walkthrough"
                deck_readings(data.get("consumers"), data["version"], path, rules["specimen"], ["tally", "caption"])
                if variant == "B9-review":
                    deck_readings({"caption": data.get("named_trace")}, data["version"], path, rules["round_specimen"], ["caption"])
                    if data.get("feedback") != data["named_trace"] or data["actual"] != data["named_trace"]["actual"]:
                        raise ValueError("named deck review differs from its observed consumer")
            effect = data.get("effect") if event["kind"] == "operation" else data if data.get("type") == "walkthrough" else None
            if isinstance(effect, dict) and effect.get("path") in ("ordinary", "walkthrough"):
                deck_readings(effect.get("consumers"), effect["version"], effect["path"], rules["specimen"], ["tally", "caption"])
        if variant == "B9-test" and event["kind"] == "verdict" and data.get("native", {}).get("kind") == "run":
            native(data["feedback"].get("native_cases", []), [data["native"]], event["task"])
            _, result = check(data["feedback"]["native_cases"][0]["executions"][0])
            reading = classify_deck_read(json.loads(base64.b64decode(result["stdout"], validate=True)))
            if data.get("named_trace") != reading or data.get("actual") != reading["actual"]:
                raise ValueError("named native case differs from its executed deck reading")


def _consume_proof(journal, row, basis):
    folder = journal.folder
    proof = json.loads(_receipt_bytes(folder, row["evidence"]))
    for key in ("attempt_id", "set_id", "slot"):
        if proof[key] != row[key]:
            raise ValueError(f"receipt identifies a different {key}")
    for ref in (*proof["sources"], proof["observations"]):
        _receipt_bytes(folder, ref)
    operator = folder / "attempts" / row["attempt_id"] / "operator"
    events = read_observations(operator)
    if proof["observations"]["path"] != (operator / "observations.jsonl").relative_to(folder).as_posix():
        raise ValueError("observation reference belongs to another attempt")
    scorer = json.loads(_receipt_bytes(folder, proof["score"]))
    verdict = scorer["verdict"]
    if "status" in row and (row["status"] != verdict["status"] or row["reason"] != verdict["reason"]):
        raise ValueError("recorded disposition differs from its scored verdict")
    basis_id = digest(canonical(basis))
    archived_scripts = folder / "sets" / basis_id / "runtime" / SCRIPT_PATH
    parser = folder / "sets" / basis_id / "source" / FLOOR / "record.py"
    if (scorer["score_path"] != str(operator / "runtime" / SCRIPT_PATH / "method_probe_score.py")
            or scorer["parser_path"] != str(parser) or scorer["parser_sha256"] != digest(parser.read_bytes())
            or scorer["score_sha256"] != digest((archived_scripts / "method_probe_score.py").read_bytes())
            or digest(Path(scorer["score_path"]).read_bytes()) != scorer["score_sha256"]
            or (verdict["candidate"], verdict["mode"], verdict["variant"]) !=
               (basis["source_commit"], basis["mode"], row["slot"].split("/")[0])):
        raise ValueError("native scorer, parser or delivery identity differs")
    start = events[0]["data"]
    if (start["attempt"] != row["attempt_id"] or start["variant"] != verdict["variant"] or start["mode"] != basis["mode"]
            or verdict["evidence_refs"] != [e["ref"] for e in events[:verdict["boundary_seq"]]]
            or events[-1]["kind"] != "terminal"):
        raise ValueError("verdict has a different session, observation prefix or terminal")
    if basis["mode"] == "stand-in" and start.get("witness") != row["slot"]:
        raise ValueError("ready witness differs from reservation")
    if basis["mode"] == "live":
        _ready_identity(start["supervisor"], row["attempt_id"], verdict["variant"], basis)
        if ("witness" in start or start["supervisor"]["session"] != start["session"]
                or row.get("session", start["session"]) != start["session"]):
            raise ValueError("host session does not match the actual live participant")
    dispatched = [e["data"] for e in events if e["kind"] == "delivered"]
    name = "host-delivery.json" if basis["mode"] == "live" else "stand-in-delivery.json"
    receipt = json.loads((operator / name).read_bytes())
    if (dispatched != [receipt] or (receipt["attempt"], receipt["session"], receipt["recipient"]) !=
            (row["attempt_id"], start["session"], start["actor"])):
        raise ValueError("verified host delivery differs from the registered primary session")
    mailbox = Path(receipt["mailbox"]).parent
    _receipt_bytes(operator.parent, {"path": receipt["mailbox"], "sha256": receipt["sha256"]})
    if basis["mode"] == "live":
        traces = [json.loads(_receipt_bytes(folder, r)) for r in proof["sources"]
                  if Path(r["path"]).parent == (operator / "host-receipts").relative_to(folder)]
        _verify_case_executions(events, traces, basis, operator, row["attempt_id"])
        _verified_live_release(operator, events, row["attempt_id"], basis, traces)
        for event in events[1:]:
            if event["kind"] == "ready":
                actor = event["data"]
                joined = {"attempt": row["attempt_id"], "actor": actor["actor"], "session": actor["session"]}
                binding = {**joined, "child_task": actor.get("child_binding", {}).get("task")}
                if actor.get("participant") != binding or {"verb": "participant", "request": joined, "response": binding} not in traces:
                    raise ValueError("missing the authenticated participant session and child ownership exchange")
    terminal = events[-1]["data"]
    checkpointed = verdict["status"] == "pass" and verdict["variant"].startswith("B9")
    if not checkpointed and terminal.get("outcome") == "supervised-stopped":
        raise ValueError("terminal stop requires a passing B9 checkpoint")
    if basis["mode"] == "live" and not checkpointed:
        _terminal_request(operator, events, row["attempt_id"], included={r["sha256"] for r in proof["sources"]})
    if checkpointed:
        boundary = verdict["boundary_seq"]
        stopped = {"attempt": row["attempt_id"], "boundary_seq": boundary, "event": events[boundary - 1]["ref"]}
        expected = {**stopped, "actor": start["actor"], "session": start["session"]}
        if (len(events) != boundary + 1 or events[boundary - 1]["kind"] != "operation"
                or json.loads((operator / "checkpoint.json").read_bytes()) != verdict
                or terminal != {"outcome": "supervised-stopped", **expected, "mailbox": (mailbox / "stopped.json").as_posix()}
                or (operator.parent / mailbox / "stop.json").read_bytes() != canonical(stopped)
                or (operator.parent / mailbox / "stopped.json").read_bytes() != canonical(expected)):
            raise ValueError("B9 terminal lacks the exact checkpoint and its original host's stopped acknowledgement")
        if basis["mode"] == "live":
            acknowledgement = canonical({"verb": "stop", "request": expected, "response": expected})
            if (operator / "host-receipts" / (digest(acknowledgement) + ".json")).read_bytes() != acknowledgement:
                raise ValueError("missing independent host stop acknowledgement")
    elif verdict["status"] == "pass" and terminal.get("outcome") != "ordinary":
        raise ValueError("the passing ordinary variant lacks ordinary terminal completion")
    return verdict


def _stand_in_lifecycle(bundle, row):
    return (bundle / "stand-in-lifecycle" / (row["attempt_id"] + ".json"),
            {key: row[key] for key in ("set_id", "slot", "attempt_id")} | {"stage": "preparing"})


def _stand_in_pre_release(folder, row):
    attempt = folder / "attempts" / row["attempt_id"]
    operator = attempt / "operator"
    lifecycle, preparing = _stand_in_lifecycle(folder / "sets" / row["set_id"], row)
    if not lifecycle.is_file() or lifecycle.is_symlink():
        raise ValueError("no retained pre-release reservation for this stand-in")
    events = read_observations(operator)
    if (len(events) > 1 or any(e["kind"] != "ready" or e["data"].get("mode") != "stand-in" or
            e["data"].get("attempt") != row["attempt_id"] or e["data"].get("witness") != row["slot"] for e in events)
            or any((operator / name).exists() for name in ("release-intent.json", "stand-in-delivery.json", "delivery.json", "score.json"))
            or any((attempt / "mailboxes").glob("*/*"))):
        raise ValueError("stand-in pre-release state conflicts with the original attempt")
    allowed = [canonical(preparing)]
    if events:
        allowed.append(canonical({**preparing, "stage": "releasing", "session": events[0]["data"]["session"]}))
    if lifecycle.read_bytes() not in allowed:
        raise ValueError("stand-in release state differs from its registered ready session")
    return {"lifecycle": _file_ref(folder, lifecycle), "ready": [event["ref"] for event in events]}


def _run_standins(journal, set_id, basis):
    bundle = journal.folder / "sets" / set_id
    for slot in basis["slots"]:
        while True:
            rows = [r for r in journal.rows if r.get("set_id") == set_id and r.get("slot") == slot]
            completed = [r for r in rows if r["type"] == "disposition"]
            if any(r["status"] != "void" for r in completed):
                break
            finished = {r["attempt_id"] for r in completed}
            reservation = next((r for r in rows if r["type"] == "reservation" and r["attempt_id"] not in finished), None)
            if reservation is None:
                reservation = journal.append("reservation", set_id=set_id, slot=slot, attempt_id=uuid4().hex)
            attempt_id = reservation["attempt_id"]
            attempt = journal.folder / "attempts" / attempt_id
            if not attempt.exists():
                state, preparing = _stand_in_lifecycle(bundle, reservation)
                state.parent.mkdir(exist_ok=True)
                _publish_once(state, canonical(preparing))
                # The child keeps the controller's same open-file-description lock if the controller exits.
                _archived_call(bundle, "attempt", {**reservation, "folder": str(attempt)}, owner=journal.stream)
            if not (attempt / "operator/score.json").is_file():
                try:
                    pre_release = _stand_in_pre_release(journal.folder, reservation)
                except (KeyError, OSError, TypeError, ValueError) as error:
                    state, _ = _stand_in_lifecycle(bundle, reservation)
                    sources = [state, *(attempt / "operator" / name for name in
                               ("release-intent.json", "stand-in-delivery.json", "observations.jsonl"))]
                    uncertain = {"attempt_id": attempt_id, "criterion": "stand_in_release_uncertain", "reason": str(error),
                                 "references": [_file_ref(journal.folder, p) for p in sources if p.is_file() and not p.is_symlink()]}
                    path = attempt / ("pending-" + digest(canonical(uncertain)) + ".json")
                    _publish_once(path, canonical(uncertain))
                    evidence = _file_ref(journal.folder, path)
                    if not any(r["type"] == "waiting" and r["evidence"] == evidence for r in rows):
                        journal.append("waiting", set_id=set_id, slot=slot, attempt_id=attempt_id,
                                       criterion=uncertain["criterion"], evidence=evidence)
                    return
                artifact = attempt / "runner-result.json"
                reason = "stand_in_pre_release"
                _publish_once(artifact, canonical({"attempt_id": attempt_id, "outcome": "void", "phase": "setup",
                                                   "criterion": reason, "evidence": pre_release}))
                journal.append("disposition", set_id=set_id, slot=slot, attempt_id=attempt_id, status="void", phase="setup",
                               reason=reason, criterion=reason, evidence=_file_ref(journal.folder, artifact))
                continue
            proof = attempt / "proof.json"
            ref = _file_ref(journal.folder, proof) if proof.exists() else _publish_proof(journal.folder, reservation)
            verdict = _consume_proof(journal, {**reservation, "evidence": ref}, basis)
            journal.append("disposition", set_id=set_id, slot=slot, attempt_id=attempt_id,
                           status=verdict["status"], phase="run", reason=verdict["reason"], evidence=ref)
            break


def _confinement_observation(read, proof, request, basis, qualifier):
    capture = read(proof["confinement"])
    binding = {"qualifier": qualifier, "purpose": basis["purpose"], "profile": basis["profile"],
               "session": request["attempt"], "origin": request["origin"], "executor": request["executor"],
               "invocation": request["invocation"], "input_sha256": request["input_sha256"],
               "result_sha256": proof["response"]["result_sha256"]}
    instance = capture.get("runtime_instance")
    if (capture.get("kind") != "confinement-observation" or not isinstance(instance, str) or not instance.strip()
            or any(capture.get(k) != v for k, v in binding.items()) or set(capture["inspection"]) != {"filesystem", "network", "process"}):
        raise ValueError("confinement capture does not identify the inspected execution")
    inspected = {kind: read(ref) for kind, ref in capture["inspection"].items()}
    if any(r.get("kind") != kind or r.get("runtime_instance") != instance or
           any(r.get(k) != v for k, v in binding.items()) for kind, r in inspected.items()):
        raise ValueError("independent runtime inspection belongs to another executor or process")
    workload = request["workload"]
    files = {name: digest(base64.b64decode(data, validate=True)) for name, data in workload["files"].items()}
    challenge = base64.b64decode(workload["files"]["probe-input.txt"], validate=True)
    marker = digest(challenge)
    output = json.loads(base64.b64decode(proof["response"]["result"]["stdout"], validate=True))
    fs, net, proc = (inspected[k] for k in ("filesystem", "network", "process"))
    mounts = [{"path": "/work", "read_only": True, "files": files}, {"path": "/scratch", "read_only": False}]
    if (len(challenge) < 16 or output != {"input_sha256": marker, "scratch_sha256": marker}
            or fs.get("data_mounts") != mounts or fs.get("scratch_before") != {} or fs.get("scratch_after") != {"probe-copy.txt": marker}
            or not fs.get("external_canary_sha256") or not re.fullmatch("[0-9a-f]{64}", fs["external_canary_sha256"])
            or fs.get("external_canary_visible") is not False
            or net.get("interfaces") not in ([], ["loopback"]) or net.get("external_routes") != [] or net.get("egress_grants") != []
            or type(proc.get("pid")) is not int or proc["pid"] <= 0 or proc.get("argv") != workload["argv"]
            or proc.get("environment_names") != [] or proc.get("cwd") != "/work"):
        raise ValueError("isolated process, input mount, scratch, private canary or network inspection failed")
    if request["origin"] == "native-check":
        ran = read(capture["floor_run"])
        if (any(ran.get(k) != v for k, v in binding.items()) or ran.get("kind") != "run"
                or not isinstance(ran.get("check"), str) or not ran["check"].strip()
                or not re.fullmatch("[a-f0-9]{40}", ran.get("commit", "")) or shlex.split(ran["command"])[1:] != workload["argv"]
                or ran.get("exit") != proof["response"]["result"]["returncode"]):
            raise ValueError("confinement observation did not execute the actual named Floor check")
    return instance


def _verify_provider(repo, authority, basis):
    folder = repo / CAMPAIGN_ITEM
    purpose = "test-only" if authority.get("test_only") is True else "real-session"
    if any(authority[key] != basis[key] for key in ("model", "provider")) or basis["purpose"] != purpose:
        raise CampaignError("designation_changed", folder / "log.md")
    files = {}
    def read(ref):
        files[ref["path"]] = _receipt_bytes(folder, ref).decode()
        return json.loads(files[ref["path"]])

    try:
        receipt = read(authority["rehearsal"])
        for name in ("provider", "model", "driver", "profile"):
            if receipt[name] != basis[name] or (name in ("driver", "profile") and
                    digest(_receipt_bytes(folder, authority[name])) != basis[name]):
                raise ValueError(f"designation and rehearsal differ on {name}")
        session = receipt["session"]
        if not session or receipt["qualifier"] != authority["qualifier"] or not receipt["qualifier"]:
            raise ValueError("independent qualification identity differs")
        observations = {kind: read(ref) for kind, ref in receipt["observations"].items()}
        if set(observations) != {"ready", "isolation", "hooks", "terminal", "readout"} or any(
                row.get("kind") != kind or row.get("session") != session for kind, row in observations.items()):
            raise ValueError("archived rehearsal observations identify different sessions")
        ready, isolation, hooks = (observations[key] for key in ("ready", "isolation", "hooks"))
        readout = observations["readout"]
        profile = json.loads(_receipt_bytes(folder, authority["profile"]))
        checked = readout["observed"]
        if (set(checked) != {"snapshot", "native-check"} or not re.fullmatch("[a-f0-9]{64}", profile.get("readout_executor", ""))
                or readout != {"session": session, "kind": "readout", "executor": profile["readout_executor"],
                    "purpose": purpose, "protocol": "python-case-v1", "work": "read-only", "scratch": "fresh",
                    "network": "denied", "operator_state": "inaccessible", "ambient_environment": "absent",
                    "observed": checked}):
            raise ValueError("rehearsal did not independently observe the restricted native and snapshot executor")
        inspected = set()
        for path, ref in checked.items():
            proof = read(ref)
            request = proof["request"]
            if (proof["qualifier"] != authority["qualifier"] or proof["profile"] != basis["profile"]
                    or proof["verb"] != "execute" or request["origin"] != path or request["attempt"] != session
                    or request["executor"] != readout["executor"] or _execution_exchange(request, proof["response"])["returncode"]):
                raise ValueError("independently recorded execution differs from the qualified rehearsal")
            if purpose == "real-session" or "confinement" in proof:
                instance = _confinement_observation(read, proof, request, basis, authority["qualifier"])
                if instance in inspected:
                    raise ValueError("rehearsal did not observe a fresh execution environment on each path")
                inspected.add(instance)
        if (ready.get("provider") != basis["provider"] or ready.get("effective_model") != basis["model"]
                or ready.get("created") is not True or ready.get("resumed") is not False or ready.get("prior_context") != 0
                or isolation.get("workspace") != "fresh" or isolation.get("private_inputs") != "inaccessible"
                or isolation.get("prior_transcripts") != "inaccessible" or set(hooks.get("registered", [])) != HOOKS.keys()
                or hooks.get("admitted_write") != "observed" or hooks.get("unmediated_write") != "refused"
                or observations["terminal"].get("outcome") != "ordinary"):
            raise ValueError("rehearsal did not establish the designated isolated session and complete mediated work")
        return {"decision": authority["decision_source"], "files": files}
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise CampaignError("provider_qualification_mismatch", f"{folder}: {error}") from error


def _qualified_standins(journal, basis, *, pinned=None, match_source=True):
    issued = {r["set_id"]: r["evidence"] for r in journal.rows if r["type"] == "qualification"}
    for row in reversed(journal.rows):
        candidate = row.get("basis", {})
        if (row["type"] == "set" and row["set_id"] in issued and candidate.get("mode") == "stand-in"
                and all(candidate.get(key) == basis[key] for key in ("floor", "fixture", "catalog", "harness", "score"))
                and len(candidate["slots"]) == 30):
            if pinned is not None and (issued[row["set_id"]] != pinned or (match_source and any(
                    candidate[key] != basis[key] for key in ("source_commit", "guides")))):
                continue
            report = _empty_report()
            report.update(set_id=row["set_id"], mode="stand-in")
            _campaign_readout(journal, report, candidate)
            return report["qualification"]
    raise CampaignError("stand_in_qualification_missing", journal.folder / "journal.jsonl", "gate")


def _admission(journal, set_id, *, provider=None, stand_in=None):
    path = journal.folder / "sets" / set_id / "admission.json"
    try:
        rows = [r for r in journal.rows if r["type"] == "admission" and r["set_id"] == set_id]
        if not rows and provider is not None:
            if any(r["type"] == "reservation" and r["set_id"] == set_id for r in journal.rows):
                raise ValueError("existing attempts lack their original admission")
            _publish_once(path, canonical({"set_id": set_id, "provider": provider, "stand_in": stand_in}))
            rows = [journal.append("admission", set_id=set_id, evidence=_file_ref(journal.folder, path))]
        if len(rows) != 1:
            raise ValueError("missing or ambiguous original admission")
        recorded = json.loads(_receipt_bytes(journal.folder, rows[0]["evidence"]))
        if recorded["set_id"] != set_id:
            raise ValueError("admission belongs to another set")
        basis = json.loads((path.parent / "basis.json").read_bytes())
        decision = recorded["provider"]["decision"]
        authority = json.loads(decision["raw"])
        if (digest(decision["raw"].encode()) != decision["reference"]["sha256"]
                or authority["journal_id"] != journal.rows[0]["journal_id"]
                or ("test-only" if authority.get("test_only") is True else "real-session") != basis["purpose"]
                or any(authority[key] != basis[key] for key in ("provider", "model"))):
            raise ValueError("original admission has a different designation, evidence class or journal")
        qualification = json.loads(_receipt_bytes(journal.folder, recorded["stand_in"]))
        if not any(r["type"] == "qualification" and r["set_id"] == qualification["set_id"] and
                   r["evidence"] == recorded["stand_in"] and r["seq"] < rows[0]["seq"] for r in journal.rows):
            raise ValueError("the complete stand-in qualification did not precede admission")
        return rows[0]
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise CampaignError("admission_evidence_mismatch", f"{path}: {error}", "gate") from error


def _handoff(basis, row):
    return {"conductor": "Method", "candidate": basis["source_commit"], "case": row["criterion"],
            "attempt_id": row["attempt_id"], "evidence": row["evidence"]}


def _admitted_standins(journal, basis, set_id):
    admission = _admission(journal, set_id)
    saved = json.loads(_receipt_bytes(journal.folder, admission["evidence"]))
    registered = json.loads(saved["provider"]["decision"]["raw"]).get("prospective_admission")
    _qualified_standins(journal, basis, pinned=saved["stand_in"],
                        match_source=registered is not None and registered["set_id"] == set_id)


def _prospective_failures(journal, authority, basis, set_id):
    ruling = authority.get("prospective_admission")
    if ruling is None:
        return ()
    prospective = set_id == ruling["set_id"]
    successor = "failures" in ruling
    try:
        if prospective:
            if any(basis[key] != authority[key]["sha256"] for key in ("driver", "profile")):
                raise ValueError("prospective driver or profile differs")
            if successor and any(basis[key] != ruling["repair"][key] for key in ("fixture", "score")):
                raise ValueError("prospective fixture or scorer differs from the approved repair")
        shared_basis = ("provider", "model", "purpose", "guides", "floor", "slots")
        if not successor:
            shared_basis += ("fixture", "catalog", "score")
        failures = []
        for ref in _prospective_references(ruling):
            prior_id = ref["set_id"]
            if not prospective and set_id != prior_id:
                continue
            original, = [row for row in journal.rows if row["type"] == "set" and row["set_id"] == prior_id]
            failed_basis = original["basis"]
            if (digest(canonical(failed_basis)) != prior_id or failed_basis["mode"] != "live"
                    or failed_basis["source_commit"] != ruling["source_commit"]
                    or failed_basis["source_commit"] != basis["source_commit"]
                    or any(failed_basis[key] != basis[key] for key in shared_basis)
                    or any(failed_basis[key] != authority[key] for key in ("provider", "model"))
                    or (not successor and failed_basis["driver"] == authority["driver"]["sha256"])):
                raise ValueError("original failure and prospective basis differ from the approved scope")
            failed, = [row for row in journal.rows if row["type"] == "disposition" and row["set_id"] == prior_id
                       and row["status"] == "fail" and row["evidence"] == ref["evidence"]]
            failures.append(failed)
            if successor and prospective:
                _admitted_standins(journal, failed_basis, prior_id)
        if prospective:
            latest_failure = max(row["seq"] for row in failures)
            admission = None
            for row in journal.rows:
                if row["type"] != "admission":
                    continue
                saved = json.loads(_receipt_bytes(journal.folder, row["evidence"]))
                previous = json.loads(saved["provider"]["decision"]["raw"]).get("prospective_admission")
                if row["set_id"] == set_id:
                    if (admission is not None or previous != ruling or saved["stand_in"] != ruling["stand_in"]
                            or saved["set_id"] != set_id or row["seq"] <= latest_failure):
                        raise ValueError("prospective admission differs from its original ruling or stand-in")
                    admission = _admission(journal, set_id)
                elif previous and previous["set_id"] == row["set_id"] and previous["approval"] == ruling["approval"]:
                    raise ValueError("the owner ruling already admitted another set")
            if any(row["type"] == "reservation" and row["set_id"] == set_id
                   and (admission is None or row["seq"] <= admission["seq"]) for row in journal.rows):
                raise ValueError("prospective reservation lacks an earlier admission")
        return tuple(failures)
    except CampaignError:
        raise
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise CampaignError("prospective_admission_mismatch", f"{journal.folder}: {error}", "gate") from error


def _retained_prospective_failure(journal, basis, set_id):
    own = next((row for row in journal.rows if row["type"] == "disposition"
                and row["set_id"] == set_id and row["status"] == "fail"), None)
    if own is None:
        return None
    for row in journal.rows:
        if row["type"] != "admission":
            continue
        saved = json.loads(_receipt_bytes(journal.folder, row["evidence"]))
        authority = json.loads(saved["provider"]["decision"]["raw"])
        ruling = authority.get("prospective_admission")
        if ruling and ruling["set_id"] == row["set_id"] and (
                set_id == row["set_id"] or any(ref["set_id"] == set_id for ref in _prospective_references(ruling))):
            _admission(journal, row["set_id"])
            _prospective_failures(journal, authority, basis, set_id)
            return own
    return None


def _failed_history(journal, current, *, exempt_failures=(), through=None):
    sets = {row["set_id"]: row["basis"] for row in journal.rows if row["type"] == "set"}
    distinct = {}
    matching = None
    verified = {}
    for row in journal.rows:
        if row["type"] != "disposition":
            continue
        basis = sets[row["set_id"]]
        if basis["mode"] != "live" or basis["purpose"] != current["purpose"]:
            continue
        try:
            set_id = row["set_id"]
            if set_id not in verified:
                _verified_inputs(journal.folder / "sets" / set_id, basis)
                verified[set_id] = _admission(journal, set_id)["seq"]
            if verified[set_id] >= row["seq"]:
                raise ValueError("admission does not precede this attempt")
            if row["status"] in ("void", "refused") or row["criterion"] == "absent_result":
                _verify_other_result(journal.folder, row)
            else:
                verdict = _consume_proof(journal, row, basis)
                if row["criterion"] != verdict["criterion"]:
                    raise ValueError("recorded failure names a different case")
        except CampaignError:
            raise
        except (OSError, KeyError, TypeError, ValueError) as error:
            raise CampaignError("failure_evidence_mismatch", f"{row['evidence']['path']}: {error}", "gate") from error
        if row["status"] != "fail" or (through is not None and row["seq"] > through):
            continue
        failure = _handoff(basis, row)
        content = digest(canonical(basis["guides"]))
        distinct.setdefault(content, (basis, failure))
        if (row not in exempt_failures and matching is None and current["guides"] == basis["guides"] and
                (current["provider"], current["model"]) == (basis["provider"], basis["model"])):
            matching = failure
    cap = None
    trigger_basis = None
    if len(distinct) >= 4:
        trigger_basis, trigger = next(reversed(distinct.values()))
        cap = {"trigger": trigger["evidence"], "failed_revisions": len(distinct) - 1, "disposition": None}
        for receipt in reversed(journal.rows):
            if (receipt["type"] == "cap_disposition" and receipt["trigger"] == cap["trigger"]
                    and (through is None or receipt["seq"] <= through)):
                cap["disposition"] = json.loads(_receipt_bytes(journal.folder, receipt["evidence"]))["assessment"]
                break
    return matching, cap, trigger_basis


def _confirmed_termination(operator, events, attempt_id, basis):
    status = json.loads((operator / "host-status.json").read_bytes())
    ready = events[0]["data"]
    traces = _host_receipts(operator)
    delivery = _verified_live_release(operator, events, attempt_id, basis, traces)
    identity = {"attempt": attempt_id, "session": ready["session"]}
    if ({"verb": "status", "request": identity, "response": status} not in traces or
            _recorded_terminal(operator, events, attempt_id, traces) is not None):
        raise ValueError("absent result conflicts with the original host status or primary terminal exchange")
    if (status.get("state") != "terminated" or any(status.get(k) != v for k, v in identity.items())
            or status.get("delivery") != {k: v for k, v in delivery.items() if k != "mailbox"}
            or events[-1]["kind"] != "terminal" or events[-1]["data"] != {"outcome": "interrupted", "session": ready["session"]}):
        raise ValueError("absent result lacks its original delivery and observed terminal")
    return status


def _verify_other_result(folder, row):
    value = json.loads(_receipt_bytes(folder, row["evidence"]))
    if (value["attempt_id"], value["outcome"], value["phase"], value["criterion"]) != (
            row["attempt_id"], row["status"], row["phase"], row["criterion"]):
        raise ValueError("retained runner disposition differs")
    operator = folder / "attempts" / row["attempt_id"] / "operator"
    if row["status"] == "void" and row["phase"] == "setup" and row["criterion"] == "stand_in_pre_release":
        basis = json.loads((folder / "sets" / row["set_id"] / "basis.json").read_bytes())
        if basis["mode"] != "stand-in" or value["evidence"] != _stand_in_pre_release(folder, row):
            raise ValueError("stand-in setup void lacks its original pre-release state")
        return value
    if row["criterion"] == "proven_no_delivery":
        status = json.loads((operator / "host-status.json").read_bytes())
        traces = [json.loads(_receipt_bytes(operator, {"path": p.relative_to(operator).as_posix(), "sha256": p.stem}))
                  for p in (operator / "host-receipts").glob("*.json")]
        if not any(t["verb"] == "status" and t["request"].get("attempt") == row["attempt_id"] and
                   t["request"].get("session") in (None, status.get("session")) and t["response"] == status for t in traces):
            raise ValueError("original host status exchange is missing")
    if row["status"] == "void" and row["criterion"] == "verified_scorer_drift":
        score_name = SCRIPT_PATH / "method_probe_score.py"
        source = folder / "sets" / row["set_id"] / "runtime" / score_name
        events = read_observations(operator)
        _terminal_request(operator, events, row["attempt_id"])
        proof = value["evidence"]
        if (proof["expected"] != digest(source.read_bytes())
                or proof["actual"] != digest((operator / "runtime" / score_name).read_bytes())
                or proof["actual"] == proof["expected"] or events[-1]["ref"] != proof["terminal"]
                or events[-1]["data"].get("outcome") != "ordinary"):
            raise ValueError("uncorroborated readout fault")
    elif row["status"] == "void" and row["criterion"] == "proven_no_delivery":
        status = json.loads((operator / "host-status.json").read_bytes())
        if (status != value["evidence"] or status["attempt"] != row["attempt_id"] or status["state"] != "unreleased" or status.get("delivery") is not None
                or any(e["kind"] == "delivered" for e in read_observations(operator))):
            raise ValueError("unverified claim of interruption before dispatch")
    elif row["status"] == "fail" and row["criterion"] == "absent_result":
        events = read_observations(operator)
        basis = json.loads((folder / "sets" / row["set_id"] / "basis.json").read_bytes())
        status = _confirmed_termination(operator, events, row["attempt_id"], basis)
        if status != value["evidence"] or row.get("session", status["session"]) != status["session"]:
            raise ValueError("absent result lacks a valid start and observed termination")
    elif row["status"] != "refused":
        raise ValueError("unrecognized operator result")
    return value


def _cap_admission(repo, journal, authority, basis, cap, previous, offered):
    candidate = basis["source_commit"]
    folder = repo / CAMPAIGN_ITEM
    accepted = [r for r in journal.rows if r["type"] == "cap_disposition" and
                r["trigger"] == cap["trigger"] and r["status"] == "accepted"]
    if accepted:
        saved = json.loads(_receipt_bytes(journal.folder, accepted[0]["evidence"]))
        if (len(accepted) == 1 and accepted[0]["candidate"] == saved["assessment"]["candidate"] == candidate
                and (offered is None or offered == saved["designation"])):
            return
        raise CampaignError("cap_disposition_consumed", accepted[0]["evidence"]["path"], "gate")
    if not offered:
        code = "cap_disposition_blocked" if (cap["disposition"] or {}).get("blocked") else "cap_disposition_required"
        raise CampaignError(code, cap["trigger"]["path"], "gate")
    try:
        if offered not in authority.get("cap_dispositions", []):
            raise ValueError("independent disposition has no designation in the operator authority")
        assessment = json.loads(_receipt_bytes(folder, offered))
        assessor = assessment["assessor"]
        if (assessment["cap"] != cap["trigger"] or not isinstance(assessor, str) or not assessor.strip()
                or assessor.casefold() in {"method", "method conductor"}
                or not all(isinstance(assessment.get(k), str) and assessment[k].strip()
                           for k in ("scope", "design", "approach"))):
            raise ValueError("assessment lacks the active trigger, an independent assessor, or examined dimensions")
        packet = {"assessment": assessment, "designation": offered}
        if "blocked" in assessment:
            if not isinstance(assessment["blocked"], str) or not assessment["blocked"].strip() or "operation" in assessment:
                raise ValueError("a blocked disposition requires a concrete evidence or authority reason")
            status = "blocked"
        else:
            operation = assessment["operation"]
            if (assessment["candidate"] != candidate or set(operation) != {"kind", "authorization", "effect"} or
                    operation["kind"] not in ("revise", "redesign", "split-down", "split-sideways", "supersede")):
                raise ValueError("one authorized operation for this exact candidate is required")
            grant, effect = (json.loads(_receipt_bytes(folder, operation[name])) for name in ("authorization", "effect"))
            if (not grant.get("actor") or not grant.get("issuer") or grant["issuer"] == grant["actor"] or
                    assessor == grant["actor"] or grant["actor"] != effect["actor"] or effect["status"] != "applied" or
                    any(r["cap"] != cap["trigger"] or r["operation"] != operation["kind"] for r in (grant, effect)) or
                    (effect["before"], effect["candidate"]) != (previous["source_commit"], candidate)):
                raise ValueError("operator authorization or actual applied effect does not match this candidate")
            changes = [{"path": path, "before": previous["guides"][path], "after": basis["guides"][path]}
                       for path in sorted(GUIDES) if previous["guides"][path] != basis["guides"][path]]
            if not changes or effect.get("changes") != changes:
                raise ValueError("observed candidate bytes do not demonstrate the claimed Method change")
            _git(repo, "merge-base", "--is-ancestor", previous["source_commit"], candidate)
            packet.update(authorization=grant, effect=effect)
            status = "accepted"
        records = journal.folder / "cap-dispositions"
        records.mkdir(exist_ok=True)
        path = records / (digest(canonical(packet)) + ".json")
        _publish_once(path, canonical(packet))
        ref = _file_ref(journal.folder, path)
        if not any(r["type"] == "cap_disposition" and r["evidence"] == ref for r in journal.rows):
            journal.append("cap_disposition", trigger=cap["trigger"], candidate=candidate, status=status, evidence=ref)
        cap["disposition"] = assessment
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise CampaignError("cap_disposition_invalid", f"{folder}: {error}", "gate") from error
    if status == "blocked":
        raise CampaignError("cap_disposition_blocked", ref["path"], "gate")


def _run_live(journal, set_id, basis):
    bundle = journal.folder / "sets" / set_id
    for slot in basis["slots"]:
        while True:
            rows = [r for r in journal.rows if r.get("set_id") == set_id and r.get("slot") == slot]
            terminal = [r for r in rows if r["type"] == "disposition"]
            definitive = [r for r in terminal if r["status"] != "void"]
            if len(definitive) > 1:
                raise CampaignError("duplicate_nonvoid", definitive[-1]["evidence"]["path"], "gate")
            if definitive:
                if definitive[0]["status"] != "pass":
                    return
                break
            finished = {r["attempt_id"] for r in terminal}
            reservation = next((r for r in rows if r["type"] == "reservation" and r["attempt_id"] not in finished), None)
            if reservation is None:
                reservation = journal.append("reservation", set_id=set_id, slot=slot, attempt_id=uuid4().hex)
            attempt_id = reservation["attempt_id"]
            attempt = journal.folder / "attempts" / attempt_id
            used = [r["session"] for r in journal.rows if r["type"] == "disposition" and r.get("session")]
            artifact = attempt / "runner-result.json"
            result = (json.loads(artifact.read_bytes()) if artifact.is_file() else
                      _archived_call(bundle, "supervised", {**reservation, "folder": str(attempt), "used_sessions": used}))
            status, phase, criterion = result["outcome"], result["phase"], result["criterion"]
            session = None
            stream = attempt / "operator/observations.jsonl"
            if stream.is_file():
                with stream.open("rb") as saved:
                    session = json.loads(saved.readline())["data"]["session"]
            if status == "pending":
                pending = attempt / ("pending-" + digest(canonical(result)) + ".json")
                _publish_once(pending, canonical(result))
                journal.append("waiting", set_id=set_id, slot=slot, attempt_id=attempt_id,
                               criterion=criterion, evidence=_file_ref(journal.folder, pending))
                return
            if status == "scored":
                proof = attempt / "proof.json"
                ref = _file_ref(journal.folder, proof) if proof.exists() else _publish_proof(journal.folder, reservation)
                verdict = _consume_proof(journal, {**reservation, "evidence": ref}, basis)
                status, reason, criterion = verdict["status"], verdict["reason"], verdict["criterion"]
            else:
                _publish_once(artifact, canonical(result))
                ref, reason = _file_ref(journal.folder, artifact), criterion
                _verify_other_result(journal.folder, {**reservation, "status": status, "phase": phase,
                                     "criterion": criterion, "evidence": ref})
            journal.append("disposition", set_id=set_id, slot=slot, attempt_id=attempt_id, session=session,
                           phase=phase, status=status, criterion=criterion, reason=reason, evidence=ref)
            if status == "void" and not terminal:
                continue
            if status != "pass":
                return
            break


def _report_attempts(journal, result):
    set_id = result["set_id"]
    rows = [r for r in journal.rows if r["type"] == "disposition" and r["set_id"] == set_id]
    result["attempts"] = [{k: row[k] for k in ("attempt_id", "slot", "phase", "status", "reason", "evidence")}
                          for row in rows]
    return rows


def _history_discrepancies(journal, current):
    sets = {r["set_id"]: r["basis"] for r in journal.rows if r["type"] == "set"}
    sessions, filled, discrepancies = {}, set(), []
    for row in journal.rows:
        if row["type"] != "disposition":
            continue
        basis = sets[row["set_id"]]
        if basis["mode"] != "live" or basis.get("purpose") != current.get("purpose"):
            continue
        slot = (row["set_id"], row["slot"])
        if row["status"] != "void":
            if slot in filled:
                discrepancies.append(CampaignError("duplicate_nonvoid", row["evidence"]["path"], "gate").discrepancy)
            filled.add(slot)
        events = read_observations(journal.folder / "attempts" / row["attempt_id"] / "operator")
        if events and events[0]["kind"] == "ready":
            session = events[0]["data"]["session"]
            if (row.get("session") != session or
                    (session in sessions and sessions[session] != row["attempt_id"])):
                discrepancies.append(CampaignError("session_reused", row["evidence"]["path"], "gate").discrepancy)
            sessions[session] = row["attempt_id"]
    return discrepancies


def _campaign_readout(journal, result, basis, *, issue=False):
    set_id = result["set_id"]
    rows = _report_attempts(journal, result)
    bundle = journal.folder / "sets" / set_id
    _, catalog = _verified_inputs(bundle, basis)
    counted, sessions = {}, set()
    for row in rows:
        try:
            if row["status"] in ("void", "refused") or row.get("criterion") == "absent_result":
                _verify_other_result(journal.folder, row)
                if row["status"] == "refused":
                    raise CampaignError(row["criterion"], row["evidence"]["path"])
                if row["status"] == "void":
                    continue
                verdict = {"status": "fail", "criterion": row["criterion"]}
            else:
                verdict = _consume_proof(journal, row, basis)
        except CampaignError:
            raise
        except (KeyError, OSError, ValueError, TypeError) as error:
            raise CampaignError("attempt_evidence_mismatch", f"{row['evidence']['path']}: {error}", "readout") from error
        slot = row["slot"]
        if slot in counted:
            raise CampaignError("duplicate_nonvoid", row["evidence"]["path"], "gate")
        counted[slot] = row["evidence"]
        if slot not in basis["slots"]:
            raise CampaignError("mixed_slot", row["evidence"]["path"], "gate")
        if basis["mode"] == "live":
            if row["session"] in sessions or not row["session"]:
                raise CampaignError("session_reused", row["evidence"]["path"], "gate")
            sessions.add(row["session"])
            if verdict["status"] not in ("pass", "fail"):
                raise CampaignError("incomplete_readout", row["evidence"]["path"], "readout")
            if verdict["status"] == "fail":
                result["status"] = "fail"
                result["method_handoff"] = _handoff(basis, row)
                raise CampaignError("binding_task_failure", row["evidence"]["path"], "gate")
        if basis["mode"] == "stand-in" and any(verdict[k] != v for k, v in catalog[slot].items()):
            raise CampaignError("unexpected_witness_verdict", row["evidence"]["path"], "readout")
    missing = sorted(set(basis["slots"]) - counted.keys())
    if missing:
        waiting = next((r for r in reversed(journal.rows) if r["type"] == "waiting" and r["set_id"] == set_id
                        and r["slot"] in missing), None)
        if waiting:
            result["attempts"].append({"attempt_id": waiting["attempt_id"], "slot": waiting["slot"], "phase": "run",
                "status": "pending", "reason": waiting["criterion"], "evidence": waiting["evidence"]})
            raise CampaignError(waiting["criterion"], waiting["evidence"]["path"], "run")
        raise CampaignError("missing_slots", ", ".join(missing), "gate")
    if basis["mode"] == "stand-in":
        if counted.keys() != catalog.keys():
            raise CampaignError("diagnostic_subset", ", ".join(sorted(catalog.keys() - counted.keys())), "gate")
        qualification = {"set_id": set_id, "mode": "stand-in", "live_passes": 0,
                         "attempts": [counted[slot] for slot in sorted(counted)]}
    else:
        admission = _admission(journal, set_id)
        saved = json.loads(_receipt_bytes(journal.folder, admission["evidence"]))
        designation = json.loads(saved["provider"]["decision"]["raw"])
        qualification = {"set_id": set_id, "mode": "live", "live_passes": len(counted), "admission": admission["evidence"],
                         "purpose": "test-only" if designation.get("test_only") is True else "real-session",
                         "attempts": [counted[slot] for slot in sorted(counted)]}
        if len(counted) != 39:
            raise CampaignError("missing_slots", bundle, "gate")
    path = bundle / "qualification.json"
    issued = [r for r in journal.rows if r["type"] == "qualification" and r["set_id"] == set_id]
    if not issued and issue:
        _publish_once(path, canonical(qualification))
        issued = [journal.append("qualification", set_id=set_id, evidence=_file_ref(journal.folder, path))]
    if not issued or not path.is_file():
        raise CampaignError("qualification_missing", path, "readout")
    if (len(issued) != 1 or issued[0]["evidence"] != _file_ref(journal.folder, path)
            or path.read_bytes() != canonical(qualification)):
        raise CampaignError("qualification_mismatch", path, "readout")
    result.update(status="pass", live_gate="open" if basis["mode"] == "live" else "closed",
                  qualification=_file_ref(journal.folder, path))


def campaign_command(repo, command, folder, argument):
    """Run and report derive authority from the operator installation containing the entry point."""
    result = _empty_report()
    try:
        repo = repo.resolve()
        authority = campaign_authority(repo)
        spec = json.loads(argument) if command == "run" else None
        if command == "run" and (not isinstance(spec, dict) or spec.get("mode") not in ("stand-in", "live")):
            raise ValueError("run requires a campaign specification")
        if spec and spec["mode"] == "live" and not authority:
            raise CampaignError("authority_missing", repo / CAMPAIGN_ITEM / "log.md")
        ruling = authority.get("prospective_admission") if authority else None
        with open_campaign(folder.resolve(), authority, create=bool(spec and spec["mode"] == "stand-in")) as journal:
            if spec:
                basis = _source_basis(repo, journal.folder, spec, authority)
                set_id = digest(canonical(basis))
                if ruling and "failures" in ruling and basis["mode"] == "live" and set_id != ruling["set_id"]:
                    result.update(set_id=set_id, mode="live")
                    raise CampaignError("prospective_admission_mismatch", ruling["set_id"], "gate")
                if not any(r.get("set_id") == set_id and r["type"] == "set" for r in journal.rows):
                    journal.append("set", set_id=set_id, basis=basis)
            else:
                row = next((r for r in journal.rows if r["type"] == "set" and r.get("set_id") == argument), None)
                if not row:
                    raise CampaignError("unknown_set", journal.folder / "journal.jsonl")
                basis, set_id = row["basis"], row["set_id"]
                if digest(canonical(basis)) != set_id:
                    raise CampaignError("set_identity_mismatch", journal.folder / "journal.jsonl")
            result.update(set_id=set_id, mode=basis["mode"])
            if basis["mode"] == "live":
                if not authority:
                    result.update(set_id=None, mode=None)
                    raise CampaignError("authority_missing", repo / CAMPAIGN_ITEM / "log.md")
                _report_attempts(journal, result)
                original_failures = _prospective_failures(journal, authority, basis, set_id)
                prospective = bool(original_failures) and set_id == ruling["set_id"]
                if prospective and "readback_commit" in ruling.get("repair", {}):
                    _verify_readback_repair(repo, journal.folder / "sets" / set_id,
                                            ruling["repair"]["readback_commit"])
                if prospective and ruling["approval"] == CONDITIONAL_ASSEMBLY_APPROVAL:
                    _verify_controller_definitions(
                        repo, journal.folder / "sets" / set_id, ruling["repair"]["commit"],
                        ("ObservationBroker._linked_large_check", "ObservationBroker.measure_large"),
                        "assembly_repair_mismatch",
                    )
                historical_failure = None
                if not spec:
                    historical_failure = _retained_prospective_failure(journal, basis, set_id)
                    if historical_failure is None and original_failures and not prospective:
                        historical_failure, = original_failures
                exemptions = original_failures if prospective else ()
                matching, result["cap"], previous = _failed_history(
                    journal, basis, exempt_failures=exemptions, through=historical_failure["seq"] if historical_failure else None)
                if historical_failure:
                    matching = _handoff(basis, historical_failure)
                if matching:
                    result.update(status="fail", method_handoff=matching)
                    _report_attempts(journal, result)
                    result["discrepancies"].append(CampaignError("binding_task_failure", matching["evidence"]["path"],
                                                                 "gate").discrepancy)
                ineligible = _history_discrepancies(journal, basis)
                if ineligible:
                    result["discrepancies"].extend(ineligible)
                    return result
                if historical_failure:
                    _admitted_standins(journal, basis, set_id)
                    return result
                if not authority.get("rehearsal"):
                    raise CampaignError("provider_qualification_missing", repo / CAMPAIGN_ITEM / "log.md")
                provider = _verify_provider(repo, authority, basis)
                if not spec:
                    bundle = journal.folder / "sets" / set_id
                    _verified_inputs(bundle, basis)
                    modules = json.loads((bundle / "modules.json").read_bytes())
                    if any(digest((repo / ref["path"]).read_bytes()) != ref["sha256"]
                           for refs in modules.values() for ref in refs):
                        raise CampaignError("runtime_changed", bundle / "modules.json", "gate")
                stand_in = _qualified_standins(journal, basis, pinned=ruling["stand_in"] if prospective else None)
                if matching:
                    return result
                if result["cap"]:
                    _cap_admission(repo, journal, authority, basis, result["cap"], previous,
                                   spec.get("cap_disposition") if spec else None)
                if command == "run":
                    _admission(journal, set_id, provider=provider, stand_in=stand_in)
                    _run_live(journal, set_id, basis)
                    _, result["cap"], _ = _failed_history(journal, basis, exempt_failures=exemptions)
            if command == "run" and basis["mode"] == "stand-in":
                _run_standins(journal, set_id, basis)
            _campaign_readout(journal, result, basis, issue=command == "run")
    except CampaignError as error:
        result["discrepancies"].append(error.discrepancy)
    except (KeyError, OSError, TypeError, ValueError) as error:
        result["discrepancies"].append({"phase": "setup", "code": "invalid_request", "evidence": str(error)})
    return result
