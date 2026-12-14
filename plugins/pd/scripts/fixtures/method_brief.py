"""Run in a disposable plugin copy with the real Floor fixtures."""
import hashlib
import json
import shutil
import sys

import test_floor_tree_integration as integration
from conftest import ALPHA_ID, FLOOR_DIR, run
from test_floor_tree_integration import task_tree

PD_ROOT = FLOOR_DIR.parent


def _brief(repo, *args, plugin=PD_ROOT, refused=None):
    result = run(sys.executable, "-B", plugin / "scripts/pd-method-brief", *args, cwd=repo.path, check=False)
    if refused is not None:
        assert result.returncode == 1 and not result.stdout and refused in result.stderr, result
        return
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _assign(repo, text):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_method_brief_preserves_contract_and_uses_relocated_review_schema(repo, make_record, tmp_path):
    installed = tmp_path / "installed plugin"
    for folder in ("floor", "scripts", "references", "commands"):
        shutil.copytree(PD_ROOT / folder, installed / folder, ignore=shutil.ignore_patterns("tests", "__pycache__"))
    text = make_record(why="An operator needs both rows.", stages="- design: avoid loss (proved by: compare)",
                       checks=["- compare (test): cases 1; command: `touch should-not-run`",
                               "- inspect (review): cases 1"],
                       log=["- 2026-01-01 10:00+08:00 decision: keep both rows", "  Order matters on replay."])
    path = _assign(repo, text)
    head = repo.git("rev-parse", "HEAD").strip()
    before = repo.git("status", "--porcelain")
    initial = _brief(repo, plugin=installed)
    review = _brief(repo, "--review", head, plugin=installed)
    assert initial["record"] == review["record"]
    assert (repo.path / initial["record"]["path"]).read_text() == text
    assert initial["record"]["sha256"] == hashlib.sha256(text.encode()).hexdigest()
    assert "Order matters" not in json.dumps(review)
    assert initial["task"] == ALPHA_ID and initial["writer"] == "direct"
    assert initial["head"] == head and initial["role"] == "builder"
    assert review["role"] == "reviewer" and "schema" not in initial
    schema = review["schema"]
    assert schema["path"] == "references/workflow-results.md" and schema["heading"] == "The review call"
    schema_file = installed / schema["path"]
    assert schema["sha256"] == hashlib.sha256(schema_file.read_bytes()).hexdigest()
    source = schema_file.read_text().split(f"## {schema['heading']}\n")[1]
    assert "approved" in json.loads(source.split("```json\n")[1].split("```")[0])["required"]
    assert "properties" not in json.dumps(review)
    schema_file.write_text(schema_file.read_text().replace("## The review call\n", "## The review call\nRevised.\n"))
    refreshed = _brief(repo, "--review", head, plugin=installed)
    assert refreshed["schema"] != schema and refreshed["record"] == review["record"]
    schema_file.write_text("# Missing the review contract\n")
    _brief(repo, "--review", head, plugin=installed, refused="schema heading")
    assert path.read_text() == text and not (repo.path / "should-not-run").exists()
    assert repo.git("status", "--porcelain") == before
    path.write_text(text.replace("both rows", "all rows" * 5000))
    changed = _brief(repo, "--review", head)
    assert changed["record"] != review["record"]
    assert len(json.dumps(changed)) == len(json.dumps(review))
    (repo.path / "a.py").write_text("changed\n")
    _brief(repo, "--review", head, refused="dirty")
    repo.git("commit", "-qam", "advance")
    _brief(repo, "--review", head, refused="HEAD")


def test_method_brief_rejects_inactive_and_invalid_assignments(repo, make_record):
    config = repo.path / ".claude/pd.local.md"
    previous = config.read_text()
    config.write_text("---\nfloor_checks: off\n---\n")
    _brief(repo, refused="floor_checks")
    config.write_text(previous)
    _brief(repo, refused="task.md")
    _assign(repo, make_record(status="done"))
    _brief(repo, refused="open")
    _assign(repo, make_record(dod="- no observable outcome"))
    _brief(repo, refused="DoD")
    _assign(repo, make_record(checks="- misplaced (test): cases 8"))
    _brief(repo, refused="checks")
    repo.git("switch", "-q", "main")
    _brief(repo, refused="no active task")


def test_method_brief_stops_at_a_cap_without_running_another_round(repo, make_record, floor_cli, home):
    _assign(repo, make_record(checks="- failing (test): cases 1; command: `exit 17`"))
    for _ in range(3):
        code, _, error = floor_cli("done", cwd=repo.path)
        assert code == 1 and "exit 17" in error
    history = home._store_dir() / "facts.jsonl"
    before = history.read_bytes()
    _brief(repo, refused="failing")
    assert history.read_bytes() == before


def test_method_brief_uses_writer_record_and_current_child_basis(repo, floor_cli, task_tree, write_call, hook):
    left, right = task_tree([integration.REVIEW_CHECK])
    parent = repo.path
    head = integration._assemble(repo, left, right)
    first = _brief(repo, "--review", head)
    proof = integration._basis(floor_cli, parent)
    assert first["writer"] == "managed" and first["integration"]["integrate"] == proof["digest"]
    assert "path" not in first["record"] and first["record"]["read"] == ["tree", "show", "--record"]
    accepted = integration._call(floor_cli, parent, *first["record"]["read"])
    assert first["record"]["sha256"] == hashlib.sha256(accepted.encode()).hexdigest()
    assert {"left-executor", "right-executor"} <= set(first["executors"])
    repo.git("commit", "--allow-empty", "-qm", "child ref only", cwd=left)
    assert integration._head(repo, parent) == head
    _brief(repo, "--review", head, refused="integrate")
    integration._finish_child(repo, floor_cli, write_call, left, integration.LEFT, "left.txt", "revised\n", "left-executor")
    updated = integration._assemble(repo, left)
    current = integration._basis(floor_cli, parent)
    assert _brief(repo, "--review", updated)["integration"]["integrate"] == current["digest"]
    assert current != proof
    integration._review(repo, floor_cli, write_call, hook, proof, "independent", refusal="basis")
    integration._review(repo, floor_cli, write_call, hook, current, "left-executor", refusal="independence")
    integration._review(repo, floor_cli, write_call, hook, current, "independent")
    integration._call(floor_cli, parent, "done", ALPHA_ID)
    _brief(repo, refused="open")


def test_method_review_matches_floor_text_without_changing_raw_record_hash(repo, make_record):
    path = _assign(repo, make_record())
    text = path.read_bytes().replace(b"\n", b"\r\n")
    path.write_bytes(text)
    head = integration._head(repo, repo.path)
    pointer = _brief(repo, "--review", head)["record"]
    assert pointer["sha256"] == hashlib.sha256(text).hexdigest()
    assert path.read_bytes() == text


def test_method_requires_checks_at_review_but_allows_planning(repo, make_record):
    for empty in (None, []):
        _assign(repo, make_record(checks=empty))
        assert _brief(repo)["role"] == "builder"
        _brief(repo, "--review", integration._head(repo, repo.path), refused="checks")


def test_method_managed_review_needs_checks(repo, make_record, floor_cli, tmp_path, monkeypatch):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    root = tmp_path / "root.md"
    root.write_text(make_record(checks=[]))
    integration._call(floor_cli, repo.path, "tree", "enable")
    integration._call(floor_cli, repo.path, "tree", "init", "--max-depth", 1, "--record", root)
    _brief(repo, "--review", integration._head(repo, repo.path), refused="checks")


def test_direct_review_sees_observed_edits_after_restore(repo, make_record, write_call, monkeypatch):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    _assign(repo, make_record(checks="- inspect (review): cases 1"))
    head = integration._head(repo, repo.path)
    before = _brief(repo, "--review", head)
    original = (repo.path / "a.py").read_text()
    for text in ("# temporary change\n", original):
        integration._observe_source(write_call, repo.path, "a.py", text, "former-reviewer")
    after = _brief(repo, "--review", head)
    assert after["record"] == before["record"]
    assert after["executors"] == ["former-reviewer"]
    assert after["observed_edits"] > before["observed_edits"]


def test_method_leaf_keeps_prior_executors_across_restored_bytes(repo, make_record, floor_cli,
                                                               write_call, tmp_path, monkeypatch):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    root = tmp_path / "root.md"
    root.write_text(make_record(checks="- inspect (review): cases 1"))
    integration._call(floor_cli, repo.path, "tree", "enable")
    integration._call(floor_cli, repo.path, "tree", "init", "--max-depth", 1, "--record", root)
    head = integration._head(repo, repo.path)
    before = _brief(repo, "--review", head)
    original = (repo.path / "a.py").read_text()
    for text in ("# temporary change\n", original):
        integration._observe_source(write_call, repo.path, "a.py", text, "former-reviewer")
    after = _brief(repo, "--review", head)
    assert after["record"] == before["record"]
    assert after["executors"] == ["former-reviewer"]
    assert after["work_version"] > before["work_version"]
