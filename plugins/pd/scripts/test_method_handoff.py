"""Exercise the Method pilot through its JSON interface in disposable projects."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from pd_common import make_repo

SCRIPTS = Path(__file__).resolve().parent
TOOL = SCRIPTS / "method_handoff.py"
FLOOR = SCRIPTS.parent / "floor/pd-floor"
TASK = """---
status: open
size: small
---
## Why
An operator needs a daily total. Reports API example: read report -> total 2
## DoD
- read report -> total 2
- read empty report -> total 0
## Stages
- design: What crosses the report boundary? (proved by: totals)
- contracts: What does empty mean? (proved by: totals)
- plan: Can one query answer both cases? (proved by: totals)
- implementation: Are totals correct? (proved by: totals)
- review: Was the report checked independently? (proved by: inspect)
## Checks
- totals (test): cases 1, 2; command: `touch must-not-run`
- inspect (review): cases 1, 2
## Decision log
- 2026-01-02 09:00+08:00 decision: small because the report query is local.
"""
STAMP = "2026-01-02 12:00+08:00"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(root, *args):
    return subprocess.run(args, cwd=root, capture_output=True, check=True).stdout


def head(root):
    return run(root, "git", "rev-parse", "HEAD").decode().strip()


def commit(root, message="Record fixture"):
    run(root, "git", "add", "-A")
    run(root, "git", "commit", "-qm", message)
    return head(root)


def request(item, live=False, draft=None):
    return dict(item=item.name, task=item.name, at=head(item.parents[2]), live=live, draft=draft)


def invoke(root, op, data, code=0, *, script=TOOL):
    raw = data if isinstance(data, str) else json.dumps(data)
    result = subprocess.run([sys.executable, "-B", script, op], input=raw, text=True, cwd=root,
                            capture_output=True)
    assert result.returncode == code, (result.stderr, result.stdout)
    assert not result.stderr
    report = json.loads(result.stdout)
    assert set(report) == {"published", "observed", "issues", "proofDue", "next", "proposal"}
    if code or op != "prepare":
        assert report["proposal"] is None
    if code:
        assert report["issues"] and all(set(i) == {"kind", "where", "owner", "action"} for i in report["issues"])
    else:
        assert not report["issues"]
    return report


def kinds(report):
    return {issue["kind"] for issue in report["issues"]}


@pytest.fixture
def project(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setenv("PD_GOAL_RUN", "1")
    root = make_repo(tmp_path / "project")
    (root / ".claude").mkdir()
    (root / ".claude/pd.local.md").write_text(
        "---\nsop: 1\nartifacts_root: notes\nfloor_checks: on\nbase_branch: main\n---\n")
    run(root, SCRIPTS / "pd-new", "workitem", "Daily report")
    item, = (root / "notes/workitems").iterdir()
    run(root, "git", "switch", "-qc", "workitem/" + item.name)
    (item / "task.md").write_text(TASK)
    commit(root)
    return root, item


def clone(root):
    copy = root.parent / "clean clone"
    run(root, "git", "clone", "--no-local", "-q", root, copy)
    return copy


def managed(root, item, depth=2):
    seed = root.parent / "seed.md"
    (item / "task.md").rename(seed)
    commit(root)
    run(root, FLOOR, "tree", "enable")
    run(root, FLOOR, "tree", "init", "--max-depth", str(depth), "--record", seed)


class TestRead:
    def test_pinned_clone_and_dirty_live(self, project):
        root, item = project
        task, readme = item / "task.md", item / "README.md"
        task.write_bytes(task.read_bytes().replace(b"\n", b"\r\n"))
        commit(root)
        req = request(item)
        saved = invoke(clone(root), "read", req)
        assert saved["observed"] is None and "writer" in saved["next"]
        assert saved["published"]["basis"]["record"] == digest(task.read_bytes())
        assert saved["published"]["event"] is None and "handoff" in str(saved["proofDue"])
        readme.write_text(readme.read_text().replace("phase: specify", "phase: verify"))
        task.write_bytes(task.read_bytes() + b"\r\n")
        assert invoke(root, "read", req) == saved
        before = run(root, "git", "status", "--porcelain")
        live = invoke(root, "read", dict(req, live=True), 1)
        assert "stale" in kinds(live)
        assert live["published"] == saved["published"] and live["observed"]["phase"] == "verify"
        assert live["observed"]["basis"]["record"] == digest(task.read_bytes())
        assert run(root, "git", "status", "--porcelain") == before
        assert head(root) == req["at"] and not (root / "must-not-run").exists()
        assert not (root.parent / "home/.claude/pd/floor").exists()

    def test_closed_assignment_is_not_project_completion(self, project):
        root, item = project
        path = item / "README.md"
        path.write_text(path.read_text().replace("phase: specify", "phase: verify"))
        (item / "task.md").write_text(TASK.replace("status: open", "status: done"))
        commit(root)
        report = invoke(root, "read", request(item, True))
        for view in ("published", "observed"):
            assert report[view]["taskState"] == "done"
            assert report[view]["project"] == "active" and report[view]["phase"] == "verify"

    @pytest.mark.parametrize("missing", ["README.md", "task.md", "log.md"])
    def test_partial(self, project, missing):
        root, item = project
        (item / missing).unlink()
        commit(root)
        report = invoke(root, "read", request(item), 1)
        assert "missing" in kinds(report) and missing in str(report["issues"])
        assert report["published"]["taskState"] == (None if missing == "task.md" else "open")

    def test_managed_projection(self, project):
        root, item = project
        managed(root, item)
        before = run(root, FLOOR, "tree", "show")
        report = invoke(root, "read", request(item, True))
        basis = report["observed"]["basis"]
        assert basis["managed"]["revision"] == json.loads(before)["revision"]
        assert basis["record"] == digest(run(root, FLOOR, "tree", "show", "--record"))
        assert run(root, FLOOR, "tree", "show") == before
        assert not run(root, "git", "status", "--porcelain")
        assert not (root / "must-not-run").exists()

    def test_headings_and_committed_config(self, project):
        root, item = project
        path = item / "README.md"
        path.write_text(path.read_text() + "\n~~~text\n## Now\n~~~\n")
        pin = commit(root)
        old = request(item)
        path.write_text(path.read_text() + "\n## Now\n")
        commit(root)
        assert "ambiguous" in kinds(invoke(root, "read", request(item), 1))
        (root / ".claude/pd.local.md").write_text("---\nartifacts_root: elsewhere\n---\n")
        assert invoke(root, "read", old)["published"]["basis"]["head"] == pin

    def test_missing_object_invalid_shape_and_duplicate_json(self, project):
        root, item = project
        req = request(item)
        assert "missing" in kinds(invoke(root, "read", dict(req, at="f" * 40), 1))
        for bad in ("{", '{"item":"x","item":1}', dict(req, live=1), dict(req, task="../foo"),
                    dict(req, at="HEAD"), dict(req, extra=True), dict(req, draft={})):
            assert kinds(invoke(root, "read", bad, 2)) == {"invalid"}

    def test_reject_symlink(self, project):
        root, item = project
        (item / "task.md").unlink()
        (item / "task.md").symlink_to("README.md")
        commit(root)
        assert "ambiguous" in kinds(invoke(root, "read", request(item), 1))
