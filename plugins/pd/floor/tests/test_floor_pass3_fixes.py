"""The fixes after Verify's third pass: an unreadable HEAD, an unlistable subagent directory, a record write that fails."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

import checks
import facts
import tokens

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR
from test_floor_guard import put_record
from test_floor_tokens import FRESH, FRESH_BRANCH, at, register


def test_r2_an_unreadable_head_refuses_a_bash_call(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("update-ref", "-d", f"refs/heads/{ALPHA_BRANCH}")  # still on the branch, with no commit: HEAD can't be read
    r = bash_call("echo x > z.txt", repo.path)
    assert r.pre_exit == 2 and not (repo.path / "z.txt").exists()


def test_r3_an_unlistable_subagent_directory_is_a_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    subagents = agent.path.parent
    subagents.chmod(0o000)
    try:
        use = tokens.token_use(FRESH)
    finally:
        subagents.chmod(0o755)
    assert use["total"] == 1
    assert [g["reason"] for g in use["gaps"]] == ["unreadable"]


def _truncating_then_failing(self, text, *args, **kwargs):
    self.write_text_original("")  # what open(..., "w") does before an ENOSPC
    raise OSError(28, "No space left on device")


def test_r4_a_failed_token_write_keeps_the_record(repo, home, transcript, make_record, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    ref = facts.active_task(repo.path, "docs/dev_artifacts")
    original = path.read_text()
    Path.write_text_original = Path.write_text
    monkeypatch.setattr(Path, "write_text", _truncating_then_failing)
    try:
        tokens.write_record(ref)
    except tokens.RecordUnreadable:
        pass
    finally:
        monkeypatch.undo()
    assert path.read_text().startswith(original.rstrip("\n"))


def test_r4_a_failed_replace_leaves_the_original_and_no_stray_file(tmp_path, monkeypatch):
    target = tmp_path / "task.md"
    target.write_text("original")
    monkeypatch.setattr(os, "replace", lambda *a: (_ for _ in ()).throw(OSError(28, "full")))
    with pytest.raises(OSError):
        facts.write_text_atomically(target, "replacement")
    assert target.read_text() == "original" and sorted(p.name for p in tmp_path.iterdir()) == ["task.md"]


def test_q7_an_unlistable_session_directory_is_a_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    session_dir = agent.path.parent.parent  # the transcript's stem directory, above `subagents`
    session_dir.chmod(0o000)
    try:
        use = tokens.token_use(FRESH)
    finally:
        session_dir.chmod(0o755)
    assert use["total"] == 1
    assert [g["reason"] for g in use["gaps"]] == ["unreadable"]


# ---- Verify pass 4: R1-R4 -----------------------------------------------------------------------

def test_r1_a_failed_branch_listing_does_not_write_the_installation_fact(repo, home, transcript, monkeypatch):
    real_git = facts._git
    monkeypatch.setattr(facts, "_git", lambda cwd, *a: (128, "") if a[:1] == ("for-each-ref",) else real_git(cwd, *a))
    tr = transcript()
    register(repo, monkeypatch, tr)
    assert not repo.store_path.exists()  # installed is written once, so a lossy one can never be repaired
    monkeypatch.setattr(facts, "_git", real_git)
    use = tokens.token_use(ALPHA_ID)
    assert "before installation" in [g["reason"] for g in use["gaps"]]


def test_r2_invalid_utf8_in_the_store_is_unreadable(repo, home, make_record, floor_cli, monkeypatch):
    monkeypatch.chdir(repo.path)
    facts.append({"kind": "session", "session": "s1", "transcript": "t"})
    repo.store_path.write_bytes(b"\xff\xfe\n")
    with pytest.raises(facts.Unreadable):
        facts.read()
    put_record(repo, make_record)
    code, out, err = floor_cli("tokens", ALPHA_ID, cwd=repo.path)
    assert code == 1 and out.strip().split("\n")[0] == "- total: unknown"
    assert "- total: unknown" in repo.record_path(ALPHA_ID).read_text()


def test_r3_a_recovered_subagent_directory_keeps_its_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    subagents = agent.path.parent
    subagents.chmod(0o000)
    try:
        assert [g["reason"] for g in tokens.token_use(FRESH)["gaps"]] == ["unreadable"]
    finally:
        subagents.chmod(0o755)
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and [g["reason"] for g in use["gaps"]] == ["unreadable"]
    assert [g["reason"] for g in tokens.token_use(FRESH)["gaps"]] == ["unreadable"]


def _gaps_while_unlistable(directory):
    directory.chmod(0o000)
    try:
        return tokens.token_use(FRESH)["gaps"]
    finally:
        directory.chmod(0o755)


def test_q11_a_subagent_directory_recovered_twice_keeps_its_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    for _ in range(2):
        assert [g["reason"] for g in _gaps_while_unlistable(agent.path.parent)] == ["unreadable"]
        use = tokens.token_use(FRESH)
        assert use["total"] == 3 and [g["reason"] for g in use["gaps"]] == ["unreadable"]


# Q14: after an outage, an absent subagents directory can't tell "never held usage" from "removed with usage unread",
# so it closes no gap (B10: gaps never count as zero).

def test_q14_a_recovered_session_directory_without_subagents_keeps_its_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    session_dir = Path(tr.path).with_suffix("")
    (session_dir / "tool-results").mkdir(parents=True)
    assert [g["reason"] for g in _gaps_while_unlistable(session_dir)] == ["unreadable"]
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and [g["reason"] for g in use["gaps"]] == ["unreadable"]


@pytest.mark.parametrize("outage", ["subagents", "session directory"])
def test_q14_subagents_removed_after_an_outage_keeps_the_gap(repo, home, transcript, monkeypatch, outage):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))  # never read: the outage comes first
    subagents = agent.path.parent
    down = subagents if outage == "subagents" else subagents.parent
    assert [g["reason"] for g in _gaps_while_unlistable(down)] == ["unreadable"]
    shutil.rmtree(subagents)
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and [g["reason"] for g in use["gaps"]] == ["unreadable"]
