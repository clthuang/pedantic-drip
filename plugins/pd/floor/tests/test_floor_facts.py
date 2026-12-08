import json
import subprocess
import sys
from pathlib import Path

import pytest

import facts
from conftest import ALPHA_ID, FLOOR_DIR

ARTIFACTS = "docs/dev_artifacts"


def write_config(repo, text):
    (repo.path / ".claude" / "pd.local.md").write_text(f"---\n{text}\n---\n")


# ---- C1 active ----------------------------------------------------------------

def test_c1_active_fixture_config(repo):
    a = facts.active(repo.path)
    assert (a.on, a.artifacts_root, a.base) == (True, ARTIFACTS, "main")


@pytest.mark.parametrize("config", ["floor_checks: off", "base_branch: main"])
def test_c1_active_off_or_keyless(repo, config):
    write_config(repo, config)
    assert facts.active(repo.path).on is False


def test_c1_active_no_file(repo):
    (repo.path / ".claude" / "pd.local.md").unlink()
    assert facts.active(repo.path).on is False


def test_c1_active_bad_value_unreadable(repo):
    write_config(repo, "floor_checks: maybe")
    with pytest.raises(facts.Unreadable):
        facts.active(repo.path)


def test_c1_active_unreadable_file(repo):
    cfg = repo.path / ".claude" / "pd.local.md"
    cfg.chmod(0o000)
    try:
        with pytest.raises(facts.Unreadable):
            facts.active(repo.path)
    finally:
        cfg.chmod(0o600)


def test_c1_active_artifacts_root(repo):
    write_config(repo, "floor_checks: on\nartifacts_root: docs/x")
    assert facts.active(repo.path).artifacts_root == "docs/x"


def test_c1_active_base_default_main(repo):
    write_config(repo, "floor_checks: on")
    assert facts.active(repo.path).base == "main"


def test_c1_active_base_from_origin_head(repo):
    write_config(repo, "floor_checks: on\nbase_branch: auto")
    repo.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    assert facts.active(repo.path).base == "trunk"


# ---- C2 active_task -------------------------------------------------------------

def check_alpha(ref, repo):
    assert ref.id == ALPHA_ID
    assert Path(ref.record_path).resolve() == repo.record_path(ALPHA_ID).resolve()
    assert Path(ref.root).resolve() == repo.path.resolve()


def test_c2_plain_branch_root_and_subdir(repo):
    check_alpha(facts.active_task(repo.path, ARTIFACTS), repo)
    sub = repo.path / "sub"
    sub.mkdir()
    check_alpha(facts.active_task(sub, ARTIFACTS), repo)


def test_c2_tag_beside_branch(repo):
    repo.git("tag", f"workitem/{ALPHA_ID}")
    check_alpha(facts.active_task(repo.path, ARTIFACTS), repo)


def test_c2_symbolic_ref_chain(repo):
    repo.git("symbolic-ref", "refs/heads/alias", f"refs/heads/workitem/{ALPHA_ID}")
    repo.git("symbolic-ref", "refs/heads/alias2", "refs/heads/alias")
    repo.git("symbolic-ref", "HEAD", "refs/heads/alias2")
    check_alpha(facts.active_task(repo.path, ARTIFACTS), repo)


def test_c2_task_branch(repo):
    repo.git("switch", "-q", "-c", f"pd/{ALPHA_ID}/task-3")
    check_alpha(facts.active_task(repo.path, ARTIFACTS), repo)


def test_c2_none_cases(repo):
    repo.git("switch", "-q", "-c", "workitem/Not_An_Id")
    assert facts.active_task(repo.path, ARTIFACTS) is None
    repo.git("switch", "-q", "main")
    assert facts.active_task(repo.path, ARTIFACTS) is None
    repo.git("switch", "-q", "--detach")
    assert facts.active_task(repo.path, ARTIFACTS) is None


def test_c2_linked_worktree(repo):
    tree = repo.worktree("workitem/2026-01-01-beta")
    ref = facts.active_task(tree, ARTIFACTS)
    assert ref.id == "2026-01-01-beta"
    assert Path(ref.root).resolve() == tree.resolve()


# ---- C3 is_record ----------------------------------------------------------------

def test_c3_record_true_before_directory_exists(repo):
    path = repo.record_path(ALPHA_ID)
    assert not path.parent.exists()
    assert facts.is_record(path, ARTIFACTS) is True


def test_c3_other_task_record_false(repo):
    assert facts.is_record(repo.record_path("2026-01-01-beta"), ARTIFACTS) is False


def test_c3_main_checked_out_false(repo):
    repo.git("switch", "-q", "main")
    assert facts.is_record(repo.record_path(ALPHA_ID), ARTIFACTS) is False


def test_c3_outside_repository_unreadable(tmp_path, repo):
    with pytest.raises(facts.Unreadable):
        facts.is_record(tmp_path / "nogit" / "x.md", ARTIFACTS)


# ---- C4 is_observed ----------------------------------------------------------------

def test_c4_observed(repo):
    root = repo.path
    (root / "b.py").write_text("x\n")
    (root / "__pycache__").mkdir()
    (root / "__pycache__" / "c.pyc").write_text("x")
    assert facts.is_observed(root / "a.py", root) is True
    assert facts.is_observed(root / "b.py", root) is True
    assert facts.is_observed(root / "__pycache__" / "c.pyc", root) is False
    assert facts.is_observed(root / ".git" / "config", root) is False
    assert facts.is_observed(root.parent / "elsewhere.py", root) is False
    assert facts.is_observed(repo.record_path(ALPHA_ID), root) is False


# ---- C5 FactsStore -------------------------------------------------------------------

def test_c5_installed_fact_first_then_in_order(repo, monkeypatch):
    repo.git("branch", "workitem/2026-01-01-beta")
    repo.git("branch", "pd/2026-01-01-gamma/task-1")
    repo.git("branch", "workitemx/2026-01-01-delta")
    monkeypatch.chdir(repo.path)
    facts.append({"kind": "session", "session": "s1", "transcript": "t"})
    facts.append({"kind": "run", "task": ALPHA_ID, "check": "unit", "exit": 0})
    got = facts.read()
    assert [f["kind"] for f in got] == ["installed", "session", "run"]
    assert set(got[0]["tasks"]) == {ALPHA_ID, "2026-01-01-beta", "2026-01-01-gamma"}
    assert all("ts" in f and "kind" in f for f in got)


def test_c5_store_shared_by_worktrees(repo, monkeypatch):
    tree = repo.worktree("workitem/2026-01-01-beta")
    monkeypatch.chdir(tree)
    facts.append({"kind": "session", "session": "s1", "transcript": "t"})
    assert repo.store_path.exists()
    monkeypatch.chdir(repo.path)
    assert [f["kind"] for f in facts.read()] == ["installed", "session"]


def test_c5_non_json_line_unreadable(repo, monkeypatch):
    monkeypatch.chdir(repo.path)
    facts.append({"kind": "session", "session": "s1", "transcript": "t"})
    with repo.store_path.open("a") as f:
        f.write("not json\n")
    with pytest.raises(facts.Unreadable):
        facts.read()


# ---- C6 concurrent appends -------------------------------------------------------------

def test_c6_two_processes_append_without_loss(repo):
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); import facts\n"
        "for i in range(200): facts.append({'kind': 'run', 'task': 't', 'check': 'c', 'exit': i})\n"
    )
    procs = [subprocess.Popen([sys.executable, "-c", code, str(FLOOR_DIR)], cwd=repo.path) for _ in range(2)]
    assert [p.wait() for p in procs] == [0, 0]
    lines = repo.store_path.read_text().splitlines()
    assert len(lines) == 401
    assert all(isinstance(json.loads(line), dict) for line in lines)
