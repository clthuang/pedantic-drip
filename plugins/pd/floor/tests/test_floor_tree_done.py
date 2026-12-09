"""Managed leaf completion at the installed Floor entry points."""

import json
import os

import pytest

import record

from conftest import ALPHA_ID


LEFT = f"{ALPHA_ID}/left"
RIGHT = f"{ALPHA_ID}/right"


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def _show(floor_cli, checkout, *, projection=False):
    options = ("--record",) if projection else ()
    output = _cli(floor_cli, checkout, "tree", "show", *options)
    return output if projection else json.loads(output)


def _cli(floor_cli, checkout, *args):
    code, output, error = floor_cli(*args, cwd=checkout)
    assert code == 0, error
    return output


@pytest.fixture
def task_tree(repo, tmp_path, make_record, floor_cli):
    def create(command):
        root = tmp_path / "root.md"
        root.write_text(make_record())
        _cli(floor_cli, repo.path, "tree", "enable")
        _cli(floor_cli, repo.path, "tree", "init", "--max-depth", 1, "--record", root)
        snapshot = _show(floor_cli, repo.path)
        request = tmp_path / "split.json"
        request.write_text(json.dumps({
            "operation": "split-down", "source": ALPHA_ID, "target": ALPHA_ID,
            "revision": snapshot["revision"], "reason": "Separate two fixture responsibilities",
            "children": [{"id": LEFT, "record": make_record(checks=["- review (review): cases 1"])},
                         {"id": RIGHT, "record": make_record(checks=[f"- unit (test): cases 1; command: `{command}`"])}],
        }))
        _cli(floor_cli, repo.path, "tree", "apply", request)
        return repo.worktree(f"floor/{LEFT}"), repo.worktree(f"floor/{RIGHT}")
    return create


def _write(write_call, checkout, path, text, actor):
    result = write_call(path, text, checkout, agent_id=actor)
    assert result.pre_exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr


def _observed_review(repo, floor_cli, write_call, checkout, writer, note):
    path = repo.record_path(LEFT, checkout)
    projection = _show(floor_cli, checkout, projection=True)
    _write(write_call, checkout, path, projection, writer)
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    proposal = before + heading + body.rstrip("\n") + f"\n- review: pass - {note}\n" + next_heading + rest
    _write(write_call, checkout, path, proposal, writer)


def _commit_source(repo, checkout):
    repo.git("add", "--", "a.py", cwd=checkout)
    repo.git("commit", "-qm", "commit the fixture source", cwd=checkout)
    return repo.git("rev-parse", "HEAD", cwd=checkout).strip()


def _refuse_done(floor_cli, checkout, task, *reasons):
    code, _, error = floor_cli("done", task, cwd=checkout)
    assert code == 1 and task in error and all(reason in error for reason in reasons), error


def test_c13_observed_independent_check_completes_exact_leaf_commit(repo, floor_cli, write_call, task_tree):
    left, right = task_tree("mkdir -p .pytest_cache && printf ran > .pytest_cache/command-ran")
    _write(write_call, left, "a.py", "print('child work')\n", "executor")
    commit = _commit_source(repo, left)
    _observed_review(repo, floor_cli, write_call, left, "executor", "executor pass")
    self_reviewed = _show(floor_cli, left)
    _refuse_done(floor_cli, left, LEFT, "review", "independence")
    assert _show(floor_cli, left) == self_reviewed

    _observed_review(repo, floor_cli, write_call, left, "independent-reviewer", "independent pass")
    approved = _show(floor_cli, left)
    prior = approved["nodes"][LEFT]
    assert prior["evidence"][-1]["writer"] == "independent-reviewer"
    _cli(floor_cli, left, "done", LEFT)
    completed = _show(floor_cli, left)
    node = completed["nodes"][LEFT]
    assert node["completion"] == {"commit": commit, "work_version": prior["work_version"], "version": 1}
    assert node["record_version"] == prior["record_version"] + 1
    assert record.parse(node["record"]).status == "done" and node["prior_records"][-1] == prior["record"]
    assert completed["revision"] == approved["revision"] + 1
    assert completed["nodes"][ALPHA_ID] == approved["nodes"][ALPHA_ID]
    assert completed["nodes"][RIGHT] == approved["nodes"][RIGHT]
    _cli(floor_cli, left, "done", LEFT)
    assert _show(floor_cli, left) == completed

    _cli(floor_cli, right, "done", RIGHT)
    assert (right / ".pytest_cache" / "command-ran").read_text() == "ran"
    both_completed = _show(floor_cli, repo.path)
    assert both_completed["nodes"][RIGHT]["completion"]["commit"] == repo.git("rev-parse", "HEAD", cwd=right).strip()
    _refuse_done(floor_cli, repo.path, ALPHA_ID, "live children")
    assert _show(floor_cli, repo.path) == both_completed


def test_c14_leaf_needs_current_clean_proof_after_observed_edit(repo, floor_cli, write_call, task_tree):
    left, _ = task_tree("true")
    source = left / "a.py"
    original = "print('initial accepted child work')\n"
    changed = "print('new child work')\n"
    _write(write_call, left, source, original, "executor")
    first_head = _commit_source(repo, left)
    _observed_review(repo, floor_cli, write_call, left, "reviewer", "first review")
    _cli(floor_cli, left, "done", LEFT)
    completion = _show(floor_cli, left)["nodes"][LEFT]["completion"]

    _write(write_call, left, source, changed, "executor")
    reopened = _show(floor_cli, left)
    node = reopened["nodes"][LEFT]
    assert record.parse(node["record"]).status == "open" and node["completion"] is None
    assert node["prior_completions"][-1] == completion
    _refuse_done(floor_cli, left, LEFT, "review", "no result since the last edit")
    assert _show(floor_cli, left) == reopened

    path = repo.record_path(LEFT, left)
    projection = _show(floor_cli, left, projection=True)
    _write(write_call, left, path, projection, "executor")
    direct = write_call(path, record.set_status(projection, "done"), left, agent_id="executor")
    assert direct.pre_exit == 2 and not direct.ran and "owns completion" in direct.pre_stderr, direct.pre_stderr
    assert _show(floor_cli, left) == reopened

    _observed_review(repo, floor_cli, write_call, left, "reviewer", "reviewed the unstaged source")
    dirty_proof = _show(floor_cli, left)
    _refuse_done(floor_cli, left, LEFT, "dirty", "a.py")
    assert _show(floor_cli, left) == dirty_proof
    source.write_text(original)  # The fixture owner discards the uncommitted edit without another observation.
    assert repo.git("rev-parse", "HEAD", cwd=left).strip() == first_head
    _refuse_done(floor_cli, left, LEFT, "review", "clean commit")
    assert _show(floor_cli, left) == dirty_proof

    _write(write_call, left, source, changed, "executor")
    _commit_source(repo, left)
    _cli(floor_cli, left, "result", LEFT, "review", "pass", "owner reviewed the clean commit")
    repo.git("commit", "--allow-empty", "-qm", "advance the fixture commit", cwd=left)
    stale = _show(floor_cli, left)
    _refuse_done(floor_cli, left, LEFT, "review", "clean commit")
    assert _show(floor_cli, left) == stale

    commit = repo.git("rev-parse", "HEAD", cwd=left).strip()
    _cli(floor_cli, left, "result", LEFT, "review", "pass", "owner reviewed the current commit")
    assert repo.git("status", "--porcelain", "--untracked-files=all", cwd=left) == f"?? {path.relative_to(left)}\n"
    approved = _show(floor_cli, left)["nodes"][LEFT]
    _cli(floor_cli, left, "done", LEFT)
    node = _show(floor_cli, left)["nodes"][LEFT]
    assert node["completion"] == {"commit": commit, "work_version": approved["work_version"], "version": 2}


def test_c14_command_result_cannot_complete_changed_checkout(repo, floor_cli, task_tree):
    _, right = task_tree("printf 'print(42)\\n' > a.py")
    before = _show(floor_cli, right)
    _refuse_done(floor_cli, right, RIGHT, "unit", "dirty", "a.py")
    assert (right / "a.py").read_text() == "print(42)\n"
    assert _show(floor_cli, right) == before


def _admit_review(repo, floor_cli, write_call, hook, checkout, verdict):
    path = repo.record_path(LEFT, checkout)
    projection = _show(floor_cli, checkout, projection=True)
    _write(write_call, checkout, path, projection, "reviewer")
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    result_line = f"\n- review: {verdict} - observed fixture review\n"
    proposal = before + heading + body.rstrip("\n") + result_line + next_heading + rest
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposal},
               "tool_use_id": "queued-fixture-review"}
    code, error = hook("PreToolUse", payload, cwd=checkout, agent_id="reviewer")
    assert code == 0, error
    path.write_text(proposal)
    return payload


@pytest.mark.parametrize("change", ["dirty-delivery", "dirty-retry", "clean-head-change"])
def test_c33_native_review_cannot_acquire_a_different_clean_basis(repo, floor_cli, write_call, hook,
                                                                task_tree, monkeypatch, capsys, change):
    import guard

    left, _ = task_tree("true")
    source = left / "a.py"
    original = source.read_text()
    head = repo.git("rev-parse", "HEAD", cwd=left).strip()
    if change != "clean-head-change":
        _write(write_call, left, source, "print('uncommitted fixture work')\n", "executor")
    payload = _admit_review(repo, floor_cli, write_call, hook, left, "pass")
    current = _show(floor_cli, left)
    data = {**payload, "cwd": str(left), "session_id": "s1", "agent_id": "reviewer",
            "tool_response": {"success": True}}
    receipt = guard._managed_pending(data, left)
    queued = receipt.read_bytes()
    attempts = []

    def hold_publication(path, document):
        assert path == repo.store_path.with_name("task-trees.json")
        attempts.append(document["roots"][ALPHA_ID]["nodes"][LEFT]["evidence"][-1].copy())
        raise OSError("fixture registry publication paused")

    with monkeypatch.context() as delivery:
        delivery.chdir(left)
        delivery.setattr(guard.tree, "_publish", hold_publication)
        if change == "dirty-retry":
            assert guard.post(data, failed=False) == 2
            assert "fixture registry publication paused" in capsys.readouterr().err
            assert receipt.read_bytes() == queued
        if change == "clean-head-change":
            repo.git("commit", "--allow-empty", "-qm", "advance the fixture commit", cwd=left)
        else:
            source.write_text(original)
            assert repo.git("rev-parse", "HEAD", cwd=left).strip() == head
        assert guard.post(data, failed=False) == 2
        assert "fixture registry publication paused" in capsys.readouterr().err

    assert receipt.read_bytes() == queued and _show(floor_cli, left) == current
    assert len(attempts) == (2 if change == "dirty-retry" else 1)
    assert all(attempt["what"] == "result" and attempt.get("commit") is None for attempt in attempts)

    code, error = hook("PostToolUseFailure", payload, cwd=left, agent_id="reviewer")
    assert code == 0 and not receipt.exists(), error
    _observed_review(repo, floor_cli, write_call, left, "reviewer", "fresh review on clean fixture source")
    clean = repo.git("rev-parse", "HEAD", cwd=left).strip()
    assert _show(floor_cli, left)["nodes"][LEFT]["evidence"][-1]["commit"] == clean
    _cli(floor_cli, left, "done", LEFT)
    assert _show(floor_cli, left)["nodes"][LEFT]["completion"]["commit"] == clean


def test_c34_current_required_failure_reopens_and_archives_completion(repo, floor_cli, write_call, hook, task_tree):
    left, _ = task_tree("true")
    _observed_review(repo, floor_cli, write_call, left, "reviewer", "first accepted pass")
    _cli(floor_cli, left, "done", LEFT)
    completed = _show(floor_cli, left)
    previous = completed["nodes"][LEFT]

    failure = _admit_review(repo, floor_cli, write_call, hook, left, "fail")
    code, error = hook("PostToolUse", {**failure, "tool_response": {"success": True}}, cwd=left, agent_id="reviewer")
    assert code == 0, error
    reopened = _show(floor_cli, left)
    node = reopened["nodes"][LEFT]
    assert reopened["revision"] == completed["revision"] + 1
    assert node["completion"] is None and record.parse(node["record"]).status == "open"
    assert node["prior_completions"][-1] == previous["completion"]
    assert node["prior_records"][-1] == previous["record"] and node["record_version"] == previous["record_version"] + 1
    assert node["evidence"][-1]["verdict"] == "fail" and node["evidence"][-1]["work_version"] == node["work_version"]
    assert reopened["nodes"][RIGHT] == completed["nodes"][RIGHT]
    _refuse_done(floor_cli, left, LEFT, "review", "fail")
    assert _show(floor_cli, left) == reopened

    _observed_review(repo, floor_cli, write_call, left, "reviewer", "fresh independent pass")
    _cli(floor_cli, left, "done", LEFT)
    restored = _show(floor_cli, left)["nodes"][LEFT]
    assert record.parse(restored["record"]).status == "done"
    assert restored["completion"] == {**previous["completion"], "work_version": restored["work_version"], "version": 2}
    assert restored["prior_completions"] == node["prior_completions"]


def test_c35_clean_leaf_executes_first_check_before_later_missing_result(repo, floor_cli, write_call, task_tree):
    _, right = task_tree("mkdir -p .pytest_cache && printf ran > .pytest_cache/first-check; exit 17")
    path = repo.record_path(RIGHT, right)
    projection = _show(floor_cli, right, projection=True)
    _write(write_call, right, path, projection, "executor")
    before, heading, after = projection.partition("\n## Results")
    assert heading
    proposal = before.rstrip("\n") + "\n- review (review): cases 1\n" + heading + after
    _write(write_call, right, path, proposal, "executor")
    snapshot = _show(floor_cli, right)
    assert [check.name for check in record.parse(snapshot["nodes"][RIGHT]["record"]).checks] == ["unit", "review"]

    _refuse_done(floor_cli, right, RIGHT, "unit", "exit 17")
    assert (right / ".pytest_cache" / "first-check").read_text() == "ran"
    audited = _show(floor_cli, right)
    node = audited["nodes"][RIGHT]
    before_check = snapshot["nodes"][RIGHT]
    assert audited["revision"] == snapshot["revision"] + 1
    assert node["completion"] is before_check["completion"] is None
    assert node["record"] == before_check["record"] and record.parse(node["record"]).status == "open"
    assert node["evidence"][:len(before_check["evidence"])] == before_check["evidence"]
    rounds = node["evidence"][len(before_check["evidence"]):]
    assert [(event["kind"], event["check"], event["exit"], event["round"]) for event in rounds] == [("run", "unit", 17, 1)]
    assert set(node["check_rounds"]) == {"unit"}


@pytest.mark.parametrize("route", ["done", "owner-result", "native-result"])
def test_verify_r2_ambiguous_check_names_cannot_earn_managed_proof(repo, floor_cli, write_call, hook, task_tree, route):
    _, right = task_tree("mkdir -p .pytest_cache && printf ran > .pytest_cache/unique-check")
    path = repo.record_path(RIGHT, right)
    projection = _show(floor_cli, right, projection=True)
    _write(write_call, right, path, projection, "reviewer")
    before, heading, after = projection.partition("\n## Results")
    assert heading
    duplicate = before.rstrip("\n") + "\n- unit (review): cases 1\n" + heading + after
    _write(write_call, right, path, duplicate, "reviewer")
    accepted = _show(floor_cli, right)
    node = accepted["nodes"][RIGHT]
    assert [(check.name, check.kind) for check in record.parse(node["record"]).checks] == [
        ("unit", "test"), ("unit", "review"),
    ]
    registry = repo.store_path.with_name("task-trees.json")
    saved, local = registry.read_bytes(), path.read_bytes()
    marker = right / ".pytest_cache" / "unique-check"

    if route == "done":
        _refuse_done(floor_cli, right, RIGHT, "ambiguous", "unit")
    elif route == "owner-result":
        code, _, error = floor_cli("result", RIGHT, "unit", "fail", "Checked the fixture", cwd=right)
        assert code == 1 and "ambiguous" in error and "unit" in error, error
    else:
        current = _show(floor_cli, right, projection=True)
        _write(write_call, right, path, current, "reviewer")
        local = path.read_bytes()
        proposed = current.replace("## Results\n", "## Results\n- unit: fail - Checked the fixture\n", 1)
        payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
                   "tool_use_id": "ambiguous-check-result"}
        code, error = hook("PreToolUse", payload, cwd=right, agent_id="reviewer")
        assert code == 2 and "ambiguous" in error and "unit" in error, error

    assert registry.read_bytes() == saved and path.read_bytes() == local and not marker.exists()
    current = _show(floor_cli, right, projection=True)
    _write(write_call, right, path, current, "reviewer")
    _write(write_call, right, path, current.replace("- unit (review): cases 1\n", "", 1), "reviewer")
    _cli(floor_cli, right, "done", RIGHT)
    finished = _show(floor_cli, right)["nodes"][RIGHT]
    assert record.parse(finished["record"]).status == "done" and marker.read_text() == "ran"
    runs = [fact for fact in finished["evidence"] if fact["kind"] == "run"]
    assert [(run["check"], run["round"]) for run in runs] == [("unit", 1)]
