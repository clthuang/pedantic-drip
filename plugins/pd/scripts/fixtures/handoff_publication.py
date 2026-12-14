"""Copied next to the isolated Floor fixtures by TestPublish."""
import json
import subprocess
import sys

import pytest

from conftest import ALPHA_ID, FLOOR_DIR
import test_floor_tree_integration as integration
from test_floor_tree_integration import task_tree

sys.path.insert(0, str(FLOOR_DIR.parent / "scripts"))
from test_method_handoff import (FLOOR, TASK, clone, commit, draft_for, head, invoke, kinds, managed,
                                 request, run)


@pytest.fixture(autouse=True)
def register(monkeypatch):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def create_item(repo, command):
    item = repo.record_path(ALPHA_ID).parent
    item.mkdir(parents=True)
    (item / "README.md").write_text(f"---\nid: {ALPHA_ID}\ntype: workitem\nstatus: active\nphase: verify\n"
                                    f"branch: workitem/{ALPHA_ID}\n---\n## Now\nCheck report\n## Links\n- [log](log.md)\n")
    (item / "log.md").write_text("# Fixture\n")
    (item / "task.md").write_text(TASK.replace("touch must-not-run", command))
    commit(repo.path)
    return item


def snapshot(root):
    return json.loads(run(root, FLOOR, "tree", "show"))


def denied(root, *args):
    result = subprocess.run([FLOOR, *args], cwd=root, capture_output=True, text=True)
    assert result.returncode == 1, result
    return result.stderr


def capped(repo, write_call, depth):
    root = repo.path
    item = create_item(repo, "exit 17")
    draft = draft_for(root, item)
    managed(root, item, depth)
    draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
    for _ in range(3):
        assert "exit 17" in denied(root, "done")
    receipt = None
    for frozen in (False, True):
        if frozen:
            receipt = json.loads(run(root, FLOOR, "tree", "freeze", "totals", "--create", "--task", ALPHA_ID,
                                     "--head", head(root), "--revision", str(snapshot(root)["revision"])))
        before = snapshot(root)
        req = request(item, True, draft)
        report = invoke(root, "prepare", req, 1)
        assert "cap" in kinds(report) and report["published"]["event"] is None
        for name in ("README.md", "log.md"):
            edit = write_call(item / name, "unpermitted", root)
            assert edit.pre_exit == 2 and not edit.ran and "cap" in edit.pre_stderr
        assert before == snapshot(root) and req["at"] == head(root)
        assert not run(root, "git", "status", "--porcelain")
    return item, draft, receipt


def test_freeze_and_release(repo, write_call, tmp_path):
    root = repo.path
    item, draft, receipt = capped(repo, write_call, 2)
    assert "cap" in denied(root, "log", ALPHA_ID, "assessment", "No operation yet")
    fix = dict(operation="revise", source=ALPHA_ID, target=ALPHA_ID, revision=receipt["issued_revision"],
               freeze_commit=receipt["commit"], reason="Use the assessed approach",
               record=TASK.replace("touch must-not-run", "true"))
    path = tmp_path / "operation.json"
    path.write_text(json.dumps(fix))
    run(root, FLOOR, "tree", "apply", path)
    fix["revision"] = snapshot(root)["revision"]
    path.write_text(json.dumps(fix))
    assert "already consumed" in denied(root, "tree", "apply", path)
    assert "owns structural and cap entries" in denied(root, "log", ALPHA_ID, "assessment", "Fixture report")
    held = dict(draft, reason="recovery", id=receipt["commit"],
                basis=invoke(root, "read", request(item, True))["observed"]["basis"])
    assert "missing" in kinds(invoke(root, "prepare", request(item, True, held), 1))
    run(root, FLOOR, "log", ALPHA_ID, "decision", "Assessment for " + receipt["commit"] +
        ": independent reviewer found a failed query. Revise once. No deferrals, follow-ups or assumptions.")
    draft.update(reason="recovery", id=receipt["commit"],
                 basis=invoke(root, "read", request(item, True))["observed"]["basis"])
    fresh = invoke(root, "check", request(item, True, draft))
    assert any("totals" in gap and "failed" in gap for gap in fresh["proofDue"])
    draft["open"].extend(fresh["proofDue"])
    report = invoke(root, "prepare", request(item, True, dict(draft, id="wrong")), 1)
    assert "conflict" in kinds(report)
    proposal = invoke(root, "prepare", request(item, True, draft))["proposal"]
    for name, text in [("README.md", proposal["readme"]), ("log.md", (item / "log.md").read_text() + proposal["append"])]:
        result = write_call(item / name, text, root, agent_id="conductor")
        assert result.ran and result.post_exit == 0
    published = commit(root)
    assert published != receipt["commit"]
    assert invoke(root, "prepare", request(item, True, draft))["proposal"] is None
    offline = invoke(clone(root), "read", request(item))
    assert offline["published"]["event"] == draft
    assert offline["proofDue"] == draft["open"]
    assert snapshot(root)["nodes"][ALPHA_ID]["work_version"] == draft["basis"]["managed"]["work_version"] + 2
    assert json.loads(run(root, FLOOR.parent.parent / "scripts/pd-method-brief", "--review", published))["head"] == published


def test_refused_split(repo, write_call, tmp_path):
    root = repo.path
    item, draft, receipt = capped(repo, write_call, 0)
    path = tmp_path / "split.json"
    proposal = dict(operation="split-down", source=ALPHA_ID, target=ALPHA_ID, revision=receipt["issued_revision"],
                    freeze_commit=receipt["commit"], reason="Split the query",
                    children=[dict(id=ALPHA_ID + "/" + name, record=TASK) for name in ("one", "two")])
    path.write_text(json.dumps(proposal))
    assert "Recorded an escalation" in denied(root, "tree", "apply", path)
    proposal["revision"] = snapshot(root)["revision"]
    path.write_text(json.dumps(proposal))
    assert "stale freeze revision" in denied(root, "tree", "apply", path)
    assert "cap" in kinds(invoke(root, "prepare", request(item, True, draft), 1))
    assert head(root) == receipt["commit"]
    result = invoke(clone(root), "read", request(item), 1)
    assert result["published"]["event"] is None and "missing" in kinds(result)


def test_done_head(repo):
    root = repo.path
    item = create_item(repo, "true")
    draft = draft_for(root, item)
    managed(root, item)
    run(root, FLOOR, "result", ALPHA_ID, "inspect", "pass", "Fixture verdict")
    run(root, FLOOR, "done")
    draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
    report = invoke(root, "check", request(item, True, draft))
    assert not any("totals" in due or "inspect" in due for due in report["proofDue"])
    assert "authority" in kinds(invoke(root, "prepare", request(item, True, draft), 1))
    repo.git("commit", "--allow-empty", "-qm", "Later head")
    assert "stale" in kinds(invoke(root, "read", request(item, True), 1))


def test_child_change(repo, task_tree, floor_cli, make_record, tmp_path):
    root = repo.path
    item = create_item(repo, "true")
    draft = draft_for(root, item)
    (item / "task.md").unlink()
    commit(root)
    left, right = task_tree([integration.REVIEW_CHECK])
    integration._assemble(repo, left, right)
    draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
    assert draft["basis"]["managed"]["integration"]["integrate"]
    pinned = head(root)
    repo.git("commit", "--allow-empty", "-qm", "Child advances", cwd=left)
    assert "stale" in kinds(invoke(root, "read", request(item, True), 1))
    assert head(root) == pinned
    integration._apply(floor_cli, left, tmp_path, dict(operation="supersede", source=integration.LEFT,
                       target=integration.LEFT, reason="Replace stale child", revision=snapshot(root)["revision"],
                       replacement=dict(id=ALPHA_ID + "/new-left", record=make_record())))
    report = invoke(root, "check", request(item, True, draft), 1)
    assert "stale" in kinds(report) and "new-left" in str(report["observed"]["basis"])
