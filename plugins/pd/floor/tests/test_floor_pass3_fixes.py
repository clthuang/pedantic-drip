"""The fixes after Verify's third pass: an unreadable HEAD, an unlistable subagent directory, a record write that fails."""
import os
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
