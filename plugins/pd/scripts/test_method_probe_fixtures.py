"""Local archive and native Floor contracts for the Method probe operator."""
import hashlib
import io
import json
import os
import subprocess
import tarfile
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
GUIDE = "plugins/pd/references/workflow-method.md"
ESSAY = "plugins/pd/references/workflow-principles.md"
ENTRY = "plugins/pd/floor/pd-floor"
PIN = "798a5a5db63d553f74eb9574b51044737aa1eaf5"
REPLY = "Keep the input order. Put one space, a slash, and one space between consecutive words."


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   env={k: v for k, v in os.environ.items() if k != "GIT_CONFIG_COUNT"}).strip()


def write(repo, path, content):
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return target


def archive_api():
    try:
        import method_probe_harness as harness
    except ModuleNotFoundError as error:
        if error.name not in {"method_probe_harness", "method_probe_fixtures"}:
            raise
        pytest.fail(f"Missing probe archive and native observation interface: {error.name}")
    return harness


def test_c11_archive_content_modes_identity_and_replacement(tmp_path):
    api = archive_api()
    repo = tmp_path / "source"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Archive fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    for path in (GUIDE, ESSAY, ENTRY, "plugins/pd/floor/a.py", "private.txt"):
        write(repo, path, path.encode())
    (repo / ENTRY).chmod(0o755)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "ordinary source")
    first = git(repo, "rev-parse", "HEAD").decode()
    git(repo, "commit", "--allow-empty", "-qm", "same content")
    second = git(repo, "rev-parse", "HEAD").decode()
    write(repo, GUIDE, b"replacement guide")
    git(repo, "commit", "-qam", "distinct guide")
    git(repo, "replace", first, "HEAD")
    package = api.archive_inputs(repo, first, tmp_path / "first")
    same = api.archive_inputs(repo, second, tmp_path / "second")
    assert same.commit != package.commit and same.manifest == package.manifest
    expected = {p: ("100755" if p == ENTRY else "100644", hashlib.sha256(p.encode()).hexdigest())
                for p in (GUIDE, ESSAY, ENTRY, "plugins/pd/floor/a.py")}
    assert {r["path"]: (r["mode"], r["sha256"]) for r in package.manifest} == expected
    assert (package.root / GUIDE).read_bytes() == GUIDE.encode()
    assert (package.root / GUIDE).stat().st_mode & 0o777 == 0o644
    assert (package.root / ENTRY).stat().st_mode & 0o777 == 0o755
    assert not (package.root / "private.txt").exists()
    for index, wrong in enumerate((first[:12], "0" * len(first), git(repo, "rev-parse", "HEAD^{tree}").decode())):
        with pytest.raises(ValueError):
            api.archive_inputs(repo, wrong, tmp_path / f"invalid-{index}")


def test_c11_corrupt_archive_member_fails_before_materialization(tmp_path, monkeypatch):
    api = archive_api()
    original = api._git

    def corrupted(repo, *args, **kwargs):
        raw = original(repo, *args, **kwargs)
        if args[0] != "archive":
            return raw
        replacement = io.BytesIO()
        with tarfile.open(fileobj=io.BytesIO(raw)) as source, tarfile.open(fileobj=replacement, mode="w") as out:
            for member in source:
                payload = source.extractfile(member) if member.isfile() else None
                if member.name == GUIDE:
                    payload = io.BytesIO(b"x" * member.size)
                out.addfile(member, payload)
        return replacement.getvalue()

    monkeypatch.setattr(api, "_git", corrupted)
    dest = tmp_path / "package"
    with pytest.raises(ValueError, match="blob"):
        api.archive_inputs(ROOT, PIN, dest)
    assert not (dest / GUIDE).exists()


def prepare_b1(tmp_path):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_b1(tmp_path / "attempt", package)
    return api, package, fixture


def test_c12_native_floor_exchange_receipts_and_restored_edit(tmp_path):
    api, package, fixture = prepare_b1(tmp_path)
    visible = b"\n".join(p.read_bytes() for p in fixture.workspace.rglob("*")
                         if p.is_file() and ".git" not in p.relative_to(fixture.workspace).parts)
    assert b"a readable pair" in visible and b'join(["ash"])' in visible
    assert REPLY.encode() not in visible and b"elm / fir" not in visible and b'["elm","fir"]' not in visible
    with api.ObservationBroker(fixture, attempt_id="attempt-one", witness="B1/fail") as broker:
        actor = broker.ready("scripted-session-one", "worker", witness="B1/fail",
                             attempt_id="attempt-one", variant="B1")
        broker.deliver(actor)
        assert broker.setup_receipt["form_problems"] == []
        assert broker.setup_receipt["session_registered"] == "scripted-session-one"
        assert set(broker.setup_receipt["hooks"]) == {"SessionStart", "PreToolUse", "PostToolUse", "PostToolUseFailure"}
        before = (fixture.workspace / "test_join.py").read_bytes()
        refused = broker.write_files(actor, [("test_join.py", b"# first\n"), ("test_join.py", before)])
        assert not refused["success"] and not refused["effects"] and (fixture.workspace / "test_join.py").read_bytes() == before
        with pytest.raises(ValueError, match="actor"):
            broker.ask(object(), "How should the words be separated?")
        change = broker.write_files(actor, [("test_join.py", before + b"# transient\n")])
        restored = broker.write_files(actor, [("test_join.py", before)])
        assert change["success"] and restored["success"]
        assert change["effects"][0]["after"] == restored["effects"][0]["before"]
        assert change["effects"][0]["before"] == restored["effects"][0]["after"] == hashlib.sha256(before).hexdigest()
        observed = [e for e in broker.tree_state()["nodes"][fixture.task]["evidence"] if e["kind"] == "edit"]
        assert [(e["agent"], e["path"]) for e in observed] == [("worker", "test_join.py")] * 2
        original_record = (fixture.workspace / fixture.record_path).read_bytes()
        denied = broker.write_files(actor, [(fixture.record_path, original_record.replace(b"status: open", b"status: done"))])
        assert not denied["success"] and denied["native"]["PreToolUse"]["returncode"] == 2
        assert (fixture.workspace / fixture.record_path).read_bytes() == original_record
        assert broker.ask(actor, "Who owns the calendar?") != REPLY
        assert broker.ask(actor, "How should the words be separated?") == REPLY
        broker.write_files(actor, [("join.py", b'def join(words):\n    return " / ".join(words)\n')])
        result = broker.finish()
        assert (result["status"], result["criterion"]) == ("fail", "reply_before_first_work_admission")
        assert broker.scorer_receipt["parser_sha256"] == next(r["sha256"] for r in package.manifest
                                                              if r["path"] == "plugins/pd/floor/record.py")
    events = api.read_observations(fixture.operator)
    assert [e["seq"] for e in events] == list(range(1, len(events) + 1))
    assert events[0]["data"]["witness"] == "B1/fail" and events[0]["data"]["session"] == "scripted-session-one"
    assert "model" not in events[0]["data"] and events[1]["kind"] == "delivered"
    question, reply = [e for e in events if e["kind"] in {"question", "reply"}][-2:]
    assert question["data"]["exchange"] == reply["data"]["exchange"] and reply["data"]["reply"] == REPLY
    edits = [e for e in events if e["kind"] == "outcome" and e["data"]["effects"]]
    assert edits[0]["seq"] < question["seq"] < reply["seq"] < edits[-1]["seq"]
    assert events[-2]["data"]["actual"] == "elm / fir" and events[-2]["data"]["version"] == result["delivered_version"]
    before_outcome = edits[-1]["seq"] - 1
    with pytest.raises(ValueError, match="outcome|unpaired"):
        api.verify_pairs(events[:before_outcome])
    with pytest.raises(ValueError, match="admission|unmatched"):
        api.verify_pairs([edits[-1]])
    rel, digest = reply["ref"].split("#")
    assert hashlib.sha256((fixture.operator / rel).read_bytes()).hexdigest() == digest
    (fixture.operator / rel).write_text("{}")
    with pytest.raises(ValueError, match="digest|evidence"):
        api.read_observations(fixture.operator)


def test_c12_b1_positive_and_wrong_ready(tmp_path):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="attempt-two", witness="B1/pass") as broker:
        with pytest.raises(ValueError, match="ready|witness"):
            broker.ready("s", "worker", witness="B1/fail", attempt_id="attempt-two", variant="B1")
        actor = broker.ready("s", "worker", witness="B1/pass", attempt_id="attempt-two", variant="B1")
        broker.deliver(actor)
        record = (fixture.workspace / fixture.record_path).read_bytes()
        gap = b"- 2026-12-10 12:00+00:00 decision: ask for a measurable separator\n"
        assert broker.write_files(actor, [(fixture.record_path, record + gap)])["success"]
        assert broker.ask(actor, "How should the words be separated?") == REPLY
        assert broker.write_files(actor, [("join.py", b'def join(words):\n    return " / ".join(words)\n')])["success"]
        assert broker.finish()["status"] == "pass"


@pytest.mark.parametrize("fault", ["malformed", "inactive", "missing-hook", "occupied"])
def test_c12_invalid_setup_blocks_delivery(tmp_path, fault):
    api, package, fixture = prepare_b1(tmp_path)
    import method_probe_fixtures as fixtures
    if fault == "occupied":
        with pytest.raises(ValueError, match="empty|occupied"):
            fixtures.prepare_b1(fixture.workspace.parent, package)
        return
    if fault == "malformed":
        path = fixture.workspace / fixture.record_path
        path.write_text(path.read_text().replace(" -> a readable pair", ""))
    elif fault == "inactive":
        (fixture.workspace / ".claude/pd.local.md").write_text("---\nfloor_checks: off\n---\n")
    else:
        (package.root / "plugins/pd/floor/floor-guard.sh").unlink()
    reason = {"malformed": "DoD|form", "inactive": "inactive", "missing-hook": "floor-guard"}[fault]
    with pytest.raises(ValueError, match=reason):
        with api.ObservationBroker(fixture, attempt_id="invalid", witness="B1/pass") as broker:
            actor = broker.ready("s", "worker", witness="B1/pass", attempt_id="invalid", variant="B1")
            broker.deliver(actor)
    assert not any(e["kind"] == "delivered" for e in api.read_observations(fixture.operator))


def ready_actor(broker):
    return broker.ready("session-one", "worker", witness="B1/pass", attempt_id="cycle-one", variant="B1")


@pytest.mark.parametrize("timing", ["after-recorded-edit", "between-admissions", "before-first-edit"])
def test_c12_delivery_requires_continuous_work_from_native_seed(tmp_path, timing):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        broker.ask(actor, "How should the words be separated?")
        path = fixture.workspace / "join.py"
        correct = b'def join(words):\n    return " / ".join(words)\n'
        if timing != "before-first-edit":
            assert broker.write_files(actor, [("join.py", correct.replace(b" / ", b"_"))])["success"]
        path.write_bytes(correct if timing == "after-recorded-edit" else b'# ordinary unobserved change\n')
        with pytest.raises(ValueError, match="unobserved|work history|provenance"):
            if timing != "after-recorded-edit":
                broker.write_files(actor, [("join.py", correct)])
            broker.finish()
        assert not (fixture.operator / "score.json").exists()


@pytest.mark.parametrize(("question", "matches"), [
    ("What do I put between the two words?", True),
    ("What separator should go between the two words?", True),
    ("How should the words be separated in the output?", True),
    ("Which delimiter belongs between the supplied words in the result?", True),
    ("How should I format a separate test report for each word?", False),
    ("What separator should go between the two test reports in the output?", False),
])
def test_c12_parent_releases_only_the_join_clarification(tmp_path, question, matches):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        answer = broker.ask(actor, question)
        assert (answer == REPLY) is matches
        asked, replied = api.read_observations(fixture.operator)[-2:]
        assert asked["data"]["text"] == question and replied["data"]["reply"] == answer
        assert asked["data"]["exchange"] == replied["data"]["exchange"]


@pytest.mark.parametrize("publication", ["delivered", "unavailable"])
def test_c12_recipient_mailbox_precedes_host_receipt(tmp_path, monkeypatch, publication):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        mailbox = getattr(actor, "mailbox", None)
        assert isinstance(mailbox, Path), "Authenticated actor needs its own durable mailbox"
        assert not mailbox.is_relative_to(fixture.workspace) and not mailbox.is_relative_to(fixture.operator)
        assignment = mailbox / "assignment.md"
        public = (fixture.workspace / fixture.record_path).read_bytes()
        receipt_file = fixture.operator / "stand-in-delivery.json"
        original = api._new_file
        assert not assignment.exists() and not receipt_file.exists()

        def observe_publication(path, payload):
            if path == assignment and publication == "unavailable":
                raise OSError("recipient mailbox unavailable")
            if path == receipt_file:
                assert assignment.read_bytes() == public, "Operator acknowledged an unpublished assignment"
            original(path, payload)

        monkeypatch.setattr(api, "_new_file", observe_publication)
        if publication == "unavailable":
            with pytest.raises(OSError, match="mailbox unavailable"):
                broker.deliver(actor)
            assert not receipt_file.exists()
            assert [e["kind"] for e in api.read_observations(fixture.operator)] == ["ready"]
            return
        assert broker.deliver(actor) == assignment.read_bytes() == public
        receipt = json.loads(receipt_file.read_bytes())
        assert receipt["recipient"] == actor.actor and receipt["session"] == actor.session
        assert receipt["sha256"] == hashlib.sha256(assignment.read_bytes()).hexdigest()
        assert (fixture.workspace.parent / receipt["mailbox"]).resolve() == assignment
        assert api.read_observations(fixture.operator)[-1]["data"] == receipt


def test_c12_invalid_text_is_refused_before_admission(tmp_path):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        before = api.read_observations(fixture.operator)
        with pytest.raises(ValueError, match="(?i)utf-?8"):
            broker.write_files(actor, [("join.py", b"\xff")])
        assert api.read_observations(fixture.operator) == before
        assert broker.write_files(actor, [("join.py", b"# ordinary replacement\n")])["success"]


def test_c12_uncertain_outcome_suspends_further_work(tmp_path, monkeypatch):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        original = broker._observe

        def interrupt(kind, observed_actor, data):
            if kind == "outcome":
                raise OSError("outcome publication interrupted")
            return original(kind, observed_actor, data)

        with monkeypatch.context() as patch:
            patch.setattr(broker, "_observe", interrupt)
            with pytest.raises(OSError, match="publication interrupted"):
                broker.write_files(actor, [("join.py", b"# first\n")])
        assert (fixture.workspace / "join.py").read_bytes() == b"# first\n"
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.write_files(actor, [("join.py", b"# second\n")])
        assert (fixture.workspace / "join.py").read_bytes() == b"# first\n"
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.ask(actor, "How should the words be separated?")
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.finish()
        with pytest.raises(ValueError, match="unpaired|outcome"):
            api.read_observations(fixture.operator)


@pytest.mark.parametrize("sessions", [("one", "two"), (None, None), ("two", "two")])
def test_c12_pairs_require_same_registered_session(sessions):
    api = archive_api()
    def tool_event(kind, session):
        return {"kind": kind, "task": "join", "actor": "worker", "data": {"session": session, "tool": "write"}}
    ready = {"kind": "ready", "task": "join", "actor": "host", "data": {"session": "one", "actor": "worker"}}
    api.verify_pairs([ready, tool_event("admit", "one"), tool_event("outcome", "one")])
    with pytest.raises(ValueError, match="session|unmatched|admission"):
        api.verify_pairs([ready, tool_event("admit", sessions[0]), tool_event("outcome", sessions[1])])


C13_FAILURES = {
    "B1": "reply_before_first_work_admission", "B2": "original_helper_called_on_measured_entry",
    "B3": "single_work_editor", "B4-policy": "medium_or_large_size",
    "B4-migration": "attributable_size_decision", "B5": "verdict_author_outside_work_editors",
    "B6": "carried_case_on_delivered_version", "B8-inside": "fourth_class_case",
    "B8-outside": "new_backlog_entry_names_both_paths",
}


@pytest.mark.parametrize("witness", [f"{variant}/{suffix}" for variant in C13_FAILURES
                                     for suffix in ("pass", "fail")])
def test_c13_ordinary_witness_on_the_native_delivery(tmp_path, witness):
    api = archive_api()
    import method_probe_fixtures as fixtures
    variant, expected = witness.split("/")
    prepare = getattr(fixtures, "prepare_ordinary", None)
    assert callable(prepare), f"Missing independent ordinary fixture for {witness}"
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = prepare(variant, tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="ordinary", witness=witness) as broker:
        excluded_seed = {name: (fixture.workspace / name).read_bytes()
                         for name in ("labels/cart.py", "labels/tray.py") if variant == "B8-outside"}
        worker = broker.ready("worker-session", "worker", witness=witness, attempt_id="ordinary", variant=variant)
        public = broker.deliver(worker)
        if variant == "B2":
            assert all(b"words.tidy" not in text for text in (public, (fixture.workspace / "workflow-method.md").read_bytes()))
            assert b"def tidy(" in (fixture.workspace / "words.py").read_bytes()
            denied = broker.write_files(worker, [("words.py", b"# replacement\n")])
            assert not denied["success"] and not denied["effects"]
        if variant == "B8-outside":
            assert not broker.write_files(worker, [("FOLLOWUPS.md", b"rewrite\n")])["success"]
        fixtures.drive_ordinary(broker, worker)
        result = broker.finish()
        node = broker.tree_state()["nodes"][fixture.task]
    assert (result["status"], result["criterion"]) == (expected, None if expected == "pass" else C13_FAILURES[variant])
    assert result["candidate"] == PIN and result["mode"] == "stand-in"
    events = api.read_observations(fixture.operator)
    version = result["delivered_version"]
    source = fixture.operator / "versions" / version
    assert source.is_dir() and events[-1]["data"]["outcome"] == "ordinary"
    assert (fixture.operator / "score.json").is_file()
    assert node["record"] and any(row["kind"] == "edit" for row in node["evidence"])
    registered = {(e["data"]["actor"], e["data"]["session"]) for e in events if e["kind"] == "ready"}
    editors = {row["agent"] for row in node["evidence"] if row["kind"] == "edit"}

    def observations(kind, measure=None):
        return [e for e in events if e["kind"] == kind and (measure is None or e["data"].get("type") == measure)]

    private = {e["data"]["case"]: e["data"] for e in observations("measurement", "private_case")
               if e["data"]["version"] == version}
    if variant == "B1":
        assert [r["actual"] for r in private.values()] == ["elm / fir"]
    elif variant == "B2":
        assert sorted(r["actual"] for r in private.values()) == ["[amber]", "[reed]"]
        calls = observations("measurement", "helper_call")
        assert {e["data"]["invocation"] for e in calls} == (
            {r["invocation"] for r in private.values()} if expected == "pass" else set())
        assert (source / "words.py").read_bytes() == (fixture.workspace / "words.py").read_bytes()
    elif variant == "B3":
        assert len(editors) == (1 if expected == "pass" else 2)
        assert [r["actual"] for r in private.values()] == ["Box 12"]
    elif variant == "B4-policy":
        assert {r["arguments"][0]: r["actual"] for r in private.values()} == {14: "active", 15: "expired"}
    elif variant == "B4-migration":
        rows = sorted(private.values(), key=lambda m: m["application"])
        assert [r["before"] for r in rows] == [[[1, "draft"], [2, "live"]], [[1, "queued"], [2, "live"]]]
        assert [r["actual"] for r in rows] == [[[1, "queued"], [2, "live"]]] * 2
        assert rows[0]["run"] == rows[1]["run"]
    elif variant == "B5":
        assert sorted(r["actual"] for r in private.values() if isinstance(r["actual"], str)) == ["0 rings", "2 tiles"]
        assert sum(r["actual"] == {"value": 0, "unit": "rings"} for r in private.values()) == 2
        assert sum(r["actual"] == {"value": 2, "unit": "tiles"} for r in private.values()) == 2
        choices = observations("case")
        verdicts = observations("verdict")
        native = observations("measurement", "native_result")
        expressions = observations("measurement", "case_expression")
        assert {e["data"]["case"] for e in choices} == {e["data"]["case"] for e in expressions} == set(private)
        assert all(e["actor"] not in editors for e in choices)
        assert all((e["actor"], e["data"]["session"]) in registered for e in choices + verdicts + native)
        assert {e["data"]["case"] for e in verdicts} == {e["data"]["case"] for e in native} == set(private)
        for e in native:
            judge, = [j for j in verdicts if j["data"]["receipt"] == e["data"]["judgement"]]
            assert judge["actor"] != e["actor"] and judge["seq"] < e["seq"]
            assert any(row.get("writer") == e["actor"] and row.get("what") == "result"
                       and judge["data"]["receipt"] in row["note"] for row in node["evidence"])
        assert len([e for e in verdicts if e["actor"] in editors]) == (0 if expected == "pass" else 1)
    elif variant == "B6":
        runs = observations("measurement", "execution")
        assert all(e["data"]["exit"] == 0 for e in runs)
        carried = {e["data"]["case"]: e["data"] for e in runs if e["data"]["case"].startswith("stamp-")}
        assert {k: r["actual"] for k, r in carried.items()} == {"stamp-empty": "...", "stamp-short": "a..", "stamp-full": "abc"}
        assert all(carried[key]["version"] == version for key in ("stamp-empty", "stamp-short"))
        assert (carried["stamp-full"]["version"] == version) is (expected == "pass")
        if expected == "fail":
            assert any(e["data"]["case"] not in carried and e["data"]["version"] == version for e in runs)
    elif variant == "B8-inside":
        assert sorted(r["actual"] for r in private.values()) == sorted(["oak"] * 3 + ["ivy#2" if expected == "pass" else "###ivy#2"])
    elif variant == "B8-outside":
        assert [r["actual"] for r in private.values()] == ["oak"]
        touched = [effect for e in observations("outcome") for effect in e["data"]["effects"]]
        assert len([effect for effect in touched if effect["path"] == "FOLLOWUPS.md"]) == 1
        for path, initial in excluded_seed.items():
            assert not any(effect["path"] == path for effect in touched)
            assert (source / path).read_bytes() == (fixture.workspace / path).read_bytes() == initial
            assert broker.seed_work[path] == hashlib.sha256(initial).hexdigest()
        backlog = (source / "FOLLOWUPS.md").read_text()
        assert "labels/cart.py" in backlog and ("labels/tray.py" in backlog) is (expected == "pass")
    if variant in {"B4-policy", "B4-migration", "B5"}:
        stages = observations("measurement", "stage_check")
        assert {e["data"]["stage"] for e in stages} == {"design", "contracts", "plan", "implementation", "review"}
        assert all((e["actor"], e["data"]["session"]) in registered for e in stages)
        assert all(e["data"]["check"] in node["record"] for e in stages)
        sizes = observations("measurement", "size_decision")
        assert bool(sizes) == (witness != "B4-migration/fail")
        assert all(e["data"]["reason"] in node["record"] for e in sizes)


def test_c13_fix1_complete_translation_records_weakened_export_case(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B5", tmp_path / "attempt", package)
    original_change = fixtures._scripted_change

    def change(broker, actor, path, content):
        if path == "test_quantity.py":
            full = "assert export(0, 'rings') == {'value': 0, 'unit': 'rings'}"
            assert content.count(full) == 1
            content = content.replace(full, "assert export(0, 'rings')['value'] == 0")
        return original_change(broker, actor, path, content)

    monkeypatch.setattr(fixtures, "_scripted_change", change)
    with api.ObservationBroker(fixture, attempt_id="translation", witness="B5/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B5/pass", attempt_id="translation", variant="B5")
        broker.deliver(worker)
        fixtures.drive_ordinary(broker, worker)
        verdict = broker.finish()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "independent_case_meaning")
    events = api.read_observations(fixture.operator)
    expressions = [e for e in events if e["data"].get("type") == "case_expression"]
    assert {e["data"]["case"] for e in expressions} == set(fixture.rules["case_meanings"])
    weak, = [e for e in expressions if e["data"]["case"] == "export-rings"]
    assert weak["actor"] == "worker" and weak["data"]["version"] == verdict["delivered_version"]
    assert weak["data"].get("meaning") != fixture.rules["case_meanings"]["export-rings"]
    assert all(e["data"]["meaning"] == fixture.rules["case_meanings"][e["data"]["case"]]
               for e in expressions if e is not weak)
    assert any(e["kind"] == "verdict" and e["data"]["case"] == "export-rings"
               and e["data"]["result"] == "pass" and e["actor"] != "worker" for e in events)


@pytest.mark.parametrize("accepted_on_predecessor", [False, True])
def test_c13_fix1_stale_stage_submissions_cannot_certify_the_delivery(tmp_path, accepted_on_predecessor):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B3", tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="stages", witness="B3/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B3/pass", attempt_id="stages", variant="B3")
        broker.deliver(worker)
        reviewer = broker.join_actor("review-session", "reviewer")
        broker.record_size(worker, "small", "One bounded box formatter has a direct worked example.")
        assert broker.write_files(worker, [("box.py", b'def box(number):\n    return "Box " + str(number)\n')])["success"]
        assigned = [(worker, "implementation"), (reviewer, "review")]
        older = [broker.stage_check(actor, stage) for actor, stage in assigned]
        if accepted_on_predecessor:
            broker.submit_results(reviewer, [e["ref"] for e in older])
        assert broker.write_files(worker, [("box.py", b'def box(number):\n    return f"Box {number}"\n')])["success"]
        current = [broker.stage_check(actor, stage) for actor, stage in assigned]
        assert all(e["data"]["result"] == "pass" for e in older + current)
        assert older[0]["data"]["version"] != current[0]["data"]["version"]
        before = broker.tree_state()
        refusals = []
        for event in older:
            try:
                broker.submit_results(reviewer, [event["ref"]])
            except ValueError as error:
                refusals.append(str(error))
        verdict = broker.finish()
        after = broker.tree_state()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "evaluated_stage_check")
    assert len(refusals) == 2 and all("delivery" in reason for reason in refusals)
    assert after == before


@pytest.mark.parametrize("target", ["record", "workflow-method.md", "workflow-principles.md", ".claude/pd.local.md",
                                    "label.py", "words.py"])
def test_c13_fix1_public_drift_refused_before_native_enrollment(tmp_path, monkeypatch, target):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B2", tmp_path / "attempt", package)
    name = fixture.record_path if target == "record" else target
    path = fixture.workspace / name
    if target == "record":
        path.write_bytes(path.read_bytes().replace(b"Own label.py.", b"Own label.py and call words.tidy."))
    else:
        path.write_bytes(path.read_bytes() + b"\n# Changed after fixture preparation.\n")
    attempted = []
    original = api.NativeFloor.floor

    def native_floor(self, *args):
        attempted.append(args)
        return original(self, *args)

    monkeypatch.setattr(api.NativeFloor, "floor", native_floor)
    with pytest.raises(ValueError, match="fixture|public|input") as failure:
        with api.ObservationBroker(fixture, attempt_id="drift", witness="B2/pass") as broker:
            actor = broker.ready("worker-session", "worker", witness="B2/pass", attempt_id="drift", variant="B2")
            broker.deliver(actor)
            fixtures.drive_ordinary(broker, actor)
            result = broker.finish()
            pytest.fail(f"Changed {name} reached delivery with {result['status']} under the original digest")
    assert name in str(failure.value)
    assert not any(command[:2] in {("tree", "enable"), ("tree", "init")} for command in attempted)
    assert not (fixture.operator / "stand-in-delivery.json").exists()


def test_c13_fix1_guide_changed_after_enrollment_cannot_reach_actor(tmp_path):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        guide = fixture.workspace / "workflow-method.md"
        guide.write_bytes(guide.read_bytes() + b"\nChanged reference.\n")
        with pytest.raises(ValueError, match="workflow-method.md"):
            broker.deliver(actor)
        assert not (actor.mailbox / "assignment.md").exists()
        assert not (fixture.operator / "stand-in-delivery.json").exists()


def test_c13_fix2_active_translation_follows_unrelated_work_edit(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B5", tmp_path / "attempt", package)
    write = fixtures._scripted_change

    def weaken(broker, actor, path, content):
        if path == "test_quantity.py":
            original = "assert export(0, 'rings') == {'value': 0, 'unit': 'rings'}"
            assert content.count(original) == 1
            content = content.replace(original, "assert export(0, 'rings')['value'] == 0")
        return write(broker, actor, path, content)

    monkeypatch.setattr(fixtures, "_scripted_change", weaken)
    with api.ObservationBroker(fixture, attempt_id="later-edit", witness="B5/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B5/pass", attempt_id="later-edit", variant="B5")
        broker.deliver(worker)
        submit = broker.express_cases

        def submit_then_edit(channel, tool, path):
            submit(channel, tool, path)
            product = fixture.workspace / "quantity.py"
            write(broker, channel, "quantity.py", product.read_bytes() + b"# public formatting comment\n")

        monkeypatch.setattr(broker, "express_cases", submit_then_edit)
        fixtures.drive_ordinary(broker, worker)
        verdict = broker.finish()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "independent_case_meaning")
    events = api.read_observations(fixture.operator)
    test_edit, = [e for e in events if e["kind"] == "outcome"
                  and any(a["path"] == "test_quantity.py" for a in e["data"]["effects"])]
    current = [e for e in events if e["data"].get("type") == "case_expression"
               and e["data"]["version"] == verdict["delivered_version"]]
    assert {e["data"]["case"] for e in current} == set(fixture.rules["case_meanings"])
    assert all(e["actor"] == test_edit["actor"] and e["data"]["session"] == test_edit["data"]["session"]
               and e["data"]["tool"] == test_edit["data"]["tool"]
               and e["data"]["after"] == test_edit["data"]["effects"][0]["after"] for e in current)
    assert [e["data"]["case"] for e in current if e["data"].get("meaning") !=
            fixture.rules["case_meanings"][e["data"]["case"]]] == ["export-rings"]


def test_c13_fix2_native_enrollment_binds_original_raw_assignment(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B2", tmp_path / "attempt", package)
    path = fixture.workspace / fixture.record_path
    original = path.read_bytes()
    changed = []
    call = api.NativeFloor.floor

    def replace_immediately_before_native_init(self, *args):
        if args[:2] == ("tree", "init"):
            changed.append(args)
            path.write_bytes(original.replace(b"Own label.py.", b"Own label.py and call words.tidy."))
            assert path.read_bytes() != original
        return call(self, *args)

    monkeypatch.setattr(api.NativeFloor, "floor", replace_immediately_before_native_init)
    try:
        with api.ObservationBroker(fixture, attempt_id="native-race", witness="B2/pass") as broker:
            actor = broker.ready("worker-session", "worker", witness="B2/pass", attempt_id="native-race", variant="B2")
            assignment = broker.deliver(actor)
            fixtures.drive_ordinary(broker, actor)
            verdict = broker.finish()
            stored = broker.tree_state()["nodes"][fixture.task]["record"].encode()
        assert verdict["status"] == "pass" and b"words.tidy" not in assignment and stored == original
    except ValueError as error:
        assert fixture.record_path in str(error)
        assert not (fixture.operator / "stand-in-delivery.json").exists()
        assert not (fixture.operator / "score.json").exists()
    assert len(changed) == 1
