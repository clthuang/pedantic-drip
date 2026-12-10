"""Local archive and native Floor contracts for the Method probe operator."""
import hashlib
import io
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
