"""Trusted source preparation and observation for synthetic Method attempts.

The scripted host uses Python, Bash and Git. It runs the archived native commands
in fresh interpreters with a private Floor state directory. Stand-in actors can
submit only their channel's public actions. Live execution requires its own qualified host.
"""
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import sys
import tarfile
from threading import RLock
from uuid import uuid4

from method_probe_fixtures import GUIDES, PreparedFixture, canonical, digest, run_snapshot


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
        if event["kind"] in {"case", "verdict", "question", "measurement"} and event["actor"] != "host":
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

    def open(self):
        self.fixture.package.verify()
        self.scorer.parent.mkdir(parents=True)
        (self.runtime / FLOOR).symlink_to(self.archived_floor, target_is_directory=True)
        scorer_bytes = Path(__file__).with_name("method_probe_score.py").read_bytes()
        self.scorer_digest = digest(scorer_bytes)
        _new_file(self.scorer, scorer_bytes)
        self.state.mkdir(mode=0o700)
        self.scratch.mkdir(mode=0o700)
        # Both the executable's env shebang and the registered shell hook start python3.
        # Relaunch the original Python entry point and bind only its persistent user paths.
        _new_file(self.entry, b"""import os, runpy, sys
from pathlib import Path
state = os.environ["PD_METHOD_PROBE_USER"]
Path.home = classmethod(lambda cls: cls(state))
target, *args = sys.argv[1:]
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
        self.env = {"PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", os.defpath),
                    "PD_METHOD_PROBE_USER": str(self.state), "TMPDIR": str(self.scratch),
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}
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
        self.exec("git", "add", ".")
        self.exec("git", "commit", "-qm", "Invented probe assignment")
        return {"hooks": list(self.settings), "form_problems": problems,
                "raw_assignment": expected_record, "projected_assignment": digest(projection),
                "seed_commit": self.exec("git", "rev-parse", "HEAD").stdout.decode().strip()}

    def exec(self, *args, data=None, check=True):
        result = subprocess.run(args, input=data, capture_output=True, timeout=60,
                                cwd=self.fixture.workspace, env=self.env)
        if check and result.returncode:
            raise ValueError(f"native supervisor failed: {result.stderr.decode(errors='replace').strip()}")
        return result

    def floor(self, *args):
        return self.exec(str(self.archived_floor / "pd-floor"), *args).stdout

    def python(self, program, *args, data=None):
        imports = f"import sys,json,hashlib; from pathlib import Path; sys.path.insert(0,{str(self.archived_floor)!r}); "
        return self.exec(sys.executable, "-I", "-B", str(self.entry), "-c", imports + program, *args, data=data).stdout

    def hook(self, kind, payload):
        command = self.settings[kind][0]["hooks"][0]["command"]
        result = self.exec(command, data=canonical({**payload, "cwd": str(self.fixture.workspace),
                                                   "hook_event_name": kind}), check=False)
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


class ObservationBroker:
    """The supervisor owns lifecycle events. The actor receives only its bound channel."""

    def __init__(self, fixture: PreparedFixture, *, attempt_id, witness):
        self.fixture = fixture
        self.attempt_id = attempt_id
        self.witness = witness
        self.native = NativeFloor(fixture)
        self.lock = RLock()
        self.sequence = 0
        self.channels = set()
        self.appended_paths = set()
        self.delivered = False
        self.closed = False
        self.pending_tool = None
        self.work_discrepancy = None

    def __enter__(self):
        if self.witness not in {self.fixture.variant + "/pass", self.fixture.variant + "/fail"}:
            raise ValueError("unknown reserved fixture witness")
        self.events_dir = self.fixture.operator / "events"
        self.events_dir.mkdir()
        self.setup_receipt = self.native.open()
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

    def _observe(self, kind, actor, data):
        if kind not in EVENTS or self.closed:
            raise ValueError("observation outside the active attempt")
        seq = self.sequence + 1
        facts = {"seq": seq, "kind": kind, "actor": actor, "task": self.fixture.task, "data": data}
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

    def join_actor(self, session, actor):
        """Register an additional supervised session and deliver its own public assignment."""
        with self.lock:
            self._check_certain()
            if not self.delivered or self.closed:
                raise ValueError("additional actors require a delivered attempt")
            text = self._accepted_assignment()
            self.fixture.verify_public(accepted_record=text, observed_work=self.current_work)
            channel = self._register(session, actor, self.witness, self.attempt_id, self.fixture.variant, participant=True)
            _new_file(channel.mailbox / "assignment.md", text)
            return channel

    def _register(self, session, actor, witness, attempt_id, variant, *, participant):
        with self.lock:
            if ((self.channels and not participant) or self.closed
                    or any(ch.actor == actor or ch.session == session for ch in self.channels)
                    or not isinstance(session, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", session)
                    or not isinstance(actor, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", actor)
                    or actor in {"host", "parent", "owner", "unattributed"}
                    or (witness, attempt_id, variant) != (self.witness, self.attempt_id, self.fixture.variant)):
                raise ValueError("stand-in ready does not match the reserved attempt, variant and witness")
            transcript = str(self.native.scratch / (uuid4().hex + ".jsonl"))
            _new_file(Path(transcript), b"")
            initial = self.native.hook("SessionStart", {"session_id": session, "transcript_path": transcript,
                                                        "source": "startup"})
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
            channel = ActorChannel(session, actor, mailbox)
            self.channels.add(channel)
            self._observe("ready", "host", {"attempt": attempt_id, "variant": variant, "witness": witness,
                                           "session": session, "actor": actor, "mode": "stand-in",
                                           "setup": setup})
            return channel

    def _channel(self, channel, *, require_delivery=True):
        if channel not in self.channels:
            raise ValueError("unregistered actor channel")
        self._check_certain()
        if self.closed or (require_delivery and not self.delivered):
            raise ValueError("actor action outside delivered work")
        return channel

    def deliver(self, channel):
        with self.lock:
            self._channel(channel, require_delivery=False)
            if self.delivered:
                raise ValueError("task already delivered")
            text = self._accepted_assignment()
            self.fixture.verify_public(accepted_record=text)
            assignment = channel.mailbox / "assignment.md"
            _new_file(assignment, text)
            dispatched = assignment.read_bytes()
            if dispatched != text:
                raise ValueError("recipient mailbox differs from the assignment")
            receipt = {"attempt": self.attempt_id, "session": channel.session, "recipient": channel.actor,
                       "public_record": self.fixture.record_path, "sha256": digest(dispatched),
                       "mailbox": assignment.relative_to(self.fixture.workspace.parent).as_posix()}
            # Retain the host acknowledgement separately. Campaign recovery reconciles this
            # receipt with the published assignment and the controller's delivered event.
            _new_file(self.fixture.operator / "stand-in-delivery.json", canonical(receipt))
            self._observe("delivered", "host", receipt)
            self.delivered = True
            return dispatched

    def ask(self, channel, question):
        with self.lock:
            self._channel(channel)
            if not isinstance(question, str) or not question.strip():
                raise ValueError("parent question must carry text")
            exchange = uuid4().hex
            match, reply = self.fixture.answer(question)
            self._observe("question", channel.actor, {"exchange": exchange, "question": match, "text": question,
                                                     "session": channel.session, "recipient": "parent"})
            self._observe("reply", "parent", {"exchange": exchange, "reply": reply,
                                             "recipient": channel.actor, "session": channel.session})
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
        for effect in effects:
            if effect["role"] == "work":
                name = effect["path"]
                if expected.get(name) != effect["before"]:
                    self._unobserved(name)
                expected[name] = effect["after"]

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

    def _write(self, channel, tool, name, content, *, append=False):
        path = self.fixture.workspace / name
        if path.is_symlink() or path.resolve() != path or not path.is_file():
            return {"success": False, "reason": "not an existing regular task file", "effects": []}
        before = self._retain_bytes(path.read_bytes())
        native_input = {"agent_id": channel.actor, "session_id": channel.session, "tool_use_id": tool,
                        "tool_name": "Write", "tool_input": {"file_path": str(path),
                                                          "content": content.decode("utf-8")}}
        native = {"PreToolUse": self.native.hook("PreToolUse", native_input)}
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
            native["PostToolUseFailure"] = self.native.hook("PostToolUseFailure", {**native_input, "error": str(error)})
            raise ValueError(f"work write failed after admission {tool}: {native}") from error
        native["PostToolUse"] = self.native.hook("PostToolUse", {**native_input, "tool_response": {"success": True}})
        if native["PostToolUse"]["returncode"]:
            raise ValueError(f"native Floor outcome missing for {tool}: {native}")
        after = self._retain_bytes(path.read_bytes())
        role = "administration" if name == self.fixture.record_path else "work"
        if role == "work" and before != after:
            key = hashlib.sha256(json.dumps([channel.session, tool]).encode()).hexdigest()
            rows = self.tree_state()["nodes"][self.fixture.task]["evidence"]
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
                                                               "before": before, "after": after}]}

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

    def finish(self):
        """The stand-in host returns ordinary completion; the operator measures restored delivery bytes."""
        with self.lock:
            self._check_certain()
            if not self.delivered or self.closed:
                raise ValueError("no running attempt to finish")
            events = read_observations(self.fixture.operator)
            version, source = self._snapshot(events)
            self._refresh_submitted_translations(events, version, source)
            self._measure(version, source)
            self._observe("terminal", "host", {"outcome": "ordinary"})
            self.closed = True
            evidence = {"candidate": self.fixture.package.commit, "variant": self.fixture.variant,
                        "mode": "stand-in", "fixture": self.fixture.rules, "delivered_version": version,
                        "records": {self.fixture.task: self.native.floor("tree", "show", "--record").decode()},
                        "observations": read_observations(self.fixture.operator)}
            self.scorer_receipt = self.native.score(evidence)
            _new_file(self.fixture.operator / "delivery.json", canonical({"version": version, "records": evidence["records"]}))
            _new_file(self.fixture.operator / "score.json", canonical(self.scorer_receipt))
            return self.scorer_receipt["verdict"]

    def _current_snapshot(self):
        self._check_certain()
        return self._snapshot(read_observations(self.fixture.operator))

    def _measure(self, version, source):
        rows = []
        for measured in self.fixture.measure(source):
            rows.append(self._observe("measurement", "host",
                                      {"type": "private_case", "version": version, "invocation": uuid4().hex, **measured}))
        return rows

    def _actor_event(self, channel, kind, data):
        self._channel(channel)
        return self._observe(kind, channel.actor, {**data, "session": channel.session})

    def _write_record(self, channel, text):
        result = self.write_files(channel, [(self.fixture.record_path, text.encode())])
        if not result["success"]:
            raise ValueError("native task-record write refused: " + result["reason"])
        return result

    def record_size(self, channel, size, reason):
        with self.lock:
            self._channel(channel)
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
        observed, exit_code = self.fixture.expressions(source, path)
        for case, required in self.fixture.rules["case_meanings"].items():
            self._observe("measurement", edit["actor"], {"type": "case_expression", "case": case,
                "meaning": observed.get(case), "required_meaning": required, "version": version, "path": path,
                "tool": edit["data"]["tool"], "session": edit["data"]["session"], "after": content,
                "submission": submission["ref"], "edit": edit["ref"], "exit": exit_code})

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
                raise ValueError("the judge needs measured evidence for the current case")
            expected = self.fixture.rules["cases"][case]
            observed = "pass" if row["data"]["returncode"] == 0 and canonical(row["data"]["actual"]) == canonical(expected) else "fail"
            if verdict != observed:
                raise ValueError("the judge's verdict differs from the measured case")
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
                event = retained[ref]
                data = event["data"]
                if event["kind"] == "verdict":
                    if data["version"] != version:
                        raise ValueError("case judgement is for an earlier delivery")
                    check, token = data["case"], data["receipt"]
                elif event["kind"] == "measurement" and data["type"] == "stage_evaluation":
                    if data["stage"] in {"implementation", "review"} and data["version"] != version:
                        raise ValueError(f"{data['stage']} evaluation is for an earlier delivery")
                    check, token = data["check"], ref
                else:
                    raise ValueError("submission requires an observed stage check or judge's verdict")
                rows.append((event, check, f"judge={event['actor']} receipt={token} version={data['version']}"))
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

    def run_carried(self, channel, case):
        with self.lock:
            self._channel(channel)
            commands = self.fixture.rules["commands"]
            command = commands.get(case)
            if command is None:
                if case != "substitute" or self.fixture.variant != "B6":
                    raise ValueError("unknown carried command")
                command = "python3 -B check_stamp.py substitute"
            version, source = self._current_snapshot()
            args = shlex.split(command)
            if args[:3] != ["python3", "-B", "check_stamp.py"] or args[3:] != [case]:
                raise ValueError("unexpected carried command")
            run = run_snapshot(source, args[1:])
            try:
                actual = json.loads(run.stdout)
            except (UnicodeDecodeError, ValueError):
                actual = None
            return self._actor_event(channel, "measurement", {"type": "execution", "case": case, "command": command,
                "version": version, "exit": run.returncode, "actual": actual,
                "stdout": run.stdout.decode(errors="replace"), "stderr": run.stderr.decode(errors="replace")})
