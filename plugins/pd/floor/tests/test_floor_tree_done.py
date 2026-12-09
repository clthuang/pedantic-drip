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
