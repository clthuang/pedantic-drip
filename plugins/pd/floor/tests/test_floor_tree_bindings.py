"""Task 3 managed projection writes and native observation bindings."""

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
    args = ("--record",) if projection else ()
    code, output, error = floor_cli("tree", "show", *args, cwd=checkout)
    assert code == 0, error
    return output if projection else json.loads(output)


def _apply(floor_cli, checkout, tmp_path, operation):
    path = tmp_path / "operation.json"
    path.write_text(json.dumps(operation))
    code, _, error = floor_cli("tree", "apply", path, cwd=checkout)
    assert code == 0, error


def _tree(repo, tmp_path, make_record, floor_cli, children):
    path = tmp_path / "root.md"
    path.write_text(make_record())
    code, _, error = floor_cli("tree", "enable", cwd=repo.path)
    assert code == 0, error
    code, _, error = floor_cli("tree", "init", "--max-depth", 2, "--record", path, cwd=repo.path)
    assert code == 0, error
    snapshot = _show(floor_cli, repo.path)
    _apply(floor_cli, repo.path, tmp_path, {"operation": "split-down", "source": ALPHA_ID, "target": ALPHA_ID,
                                         "revision": snapshot["revision"], "reason": "Separate responsibilities",
                                         "children": [{"id": task, "record": text} for task, text in children.items()]})


def _pre(hook, checkout, tool, entry, call, agent):
    payload = {"tool_name": tool, "tool_input": entry, "tool_use_id": call}
    return hook("PreToolUse", payload, cwd=checkout, agent_id=agent)


def _write_payload(path, content, call):
    return {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content},
            "tool_use_id": call}


def _post(hook, checkout, payload, agent, *, success=True):
    event = "PostToolUse" if success else "PostToolUseFailure"
    return hook(event, {**payload, "tool_response": {"success": success}}, cwd=checkout, agent_id=agent)


def _append_result(projection, note):
    heading = "## Results\n"
    before, start, body = projection.partition(heading)
    assert start
    end = body.find("\n## ")
    assert end >= 0
    return before + start + body[:end].rstrip("\n") + f"\n- review: pass - {note}\n" + body[end:]


def _observe_write(hook, checkout, path, text, call, agent):
    payload = _write_payload(path, text, call)
    code, error = hook("PreToolUse", payload, cwd=checkout, agent_id=agent)
    assert code == 0, error
    return payload


def _refresh(floor_cli, write_call, checkout, path):
    projection = _show(floor_cli, checkout, projection=True)
    refresh = write_call(path, projection, checkout, agent_id="refresh-writer")
    assert refresh.pre_exit == 0 and refresh.ran and refresh.post_exit == 0, refresh.pre_stderr + refresh.post_stderr
    return projection


def _child_record(make_record):
    return make_record(checks=["- review (review): cases 1"])


def test_c10_registered_start_and_edits_use_the_target_child(repo, tmp_path, make_record, floor_cli,
                                                            hook, write_call, bash_call):
    retired = f"{ALPHA_ID}/retired"
    _tree(repo, tmp_path, make_record, floor_cli,
          {LEFT: make_record(why=None), RIGHT: make_record(), retired: make_record()})
    incomplete = repo.worktree(f"floor/{LEFT}")
    valid = repo.worktree(f"floor/{RIGHT}")
    retired_checkout = repo.worktree(f"floor/{retired}")
    snapshot = _show(floor_cli, repo.path)
    _apply(floor_cli, retired_checkout, tmp_path,
           {"operation": "supersede", "source": retired, "target": retired, "revision": snapshot["revision"],
            "reason": "Replace the historical task", "replacement": {"id": f"{ALPHA_ID}/replacement",
                                                                       "record": make_record()}})
    before = _show(floor_cli, repo.path)

    for tool, entry in (
        ("Write", {"file_path": str(incomplete / "a.py"), "content": "print('new')\n"}),
        ("Edit", {"file_path": str(incomplete / "a.py"), "old_string": "'a'", "new_string": "'new'"}),
        ("NotebookEdit", {"notebook_path": str(incomplete / "scratch.ipynb"), "new_source": "print('new')"}),
    ):
        code, error = _pre(hook, repo.path, tool, entry, f"incomplete-{tool}", "tester")
        assert code == 2 and LEFT in error and "why" in error, error

    for checkout, binding, problem in (
        (repo.worktree(f"floor/{ALPHA_ID}/unknown"), f"{ALPHA_ID}/unknown", "unknown"),
        (repo.worktree(f"floor/{ALPHA_ID}/bad_slug"), f"floor/{ALPHA_ID}/bad_slug", "malformed"),
        (retired_checkout, retired, "retired"),
    ):
        code, error = _pre(hook, repo.path, "Write", {"file_path": str(checkout / "a.py"), "content": "pass\n"},
                           f"invalid-{problem}", "tester")
        assert code == 2 and binding in error and problem in error, error

    edit = write_call(valid / "a.py", "print('native edit')\n", repo.path, agent_id="sibling-native")
    assert edit.pre_exit == 0 and edit.ran and edit.post_exit == 0, edit.pre_stderr + edit.post_stderr
    after = _show(floor_cli, repo.path)
    assert after["nodes"][LEFT] == before["nodes"][LEFT]
    assert after["nodes"][RIGHT]["work_version"] == before["nodes"][RIGHT]["work_version"] + 1
    evidence = after["nodes"][RIGHT]["evidence"][-1]
    assert (evidence["kind"], evidence["task"], evidence["agent"], evidence["path"]) == (
        "edit", RIGHT, "sibling-native", "a.py")

    bash_edit = bash_call("printf 'pass\\n' > a.py", valid, agent_id="sibling-bash")
    assert bash_edit.pre_exit == bash_edit.exit == bash_edit.post_exit == 0 and bash_edit.ran
    bash_node = _show(floor_cli, valid)["nodes"][RIGHT]
    assert bash_node["work_version"] == after["nodes"][RIGHT]["work_version"] + 1
    evidence = bash_node["evidence"][-1]
    assert (evidence["kind"], evidence["task"], evidence["agent"], evidence["path"]) == (
        "edit", RIGHT, "sibling-bash", "a.py")


def test_c11_record_publication_checks_projection_version_bytes_and_binding(repo, tmp_path, make_record, floor_cli,
                                                                            hook, write_call, edit_call):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: _child_record(make_record), RIGHT: _child_record(make_record)})
    left = repo.worktree(f"floor/{LEFT}")
    right = repo.worktree(f"floor/{RIGHT}")
    path = repo.record_path(LEFT, left)
    initial = _show(floor_cli, left)
    original_projection = _refresh(floor_cli, write_call, left, path)
    assert _show(floor_cli, left) == initial
    proposal = _append_result(original_projection, "first review")
    result = write_call(path, proposal, left, agent_id="first-reviewer")
    assert result.pre_exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr
    after_edit = _show(floor_cli, left)
    assert after_edit["nodes"][LEFT]["record_version"] == initial["nodes"][LEFT]["record_version"] + 1
    assert after_edit["nodes"][LEFT]["evidence"][-1]["writer"] == "first-reviewer"

    path.write_text(original_projection)
    refused = edit_call(path, "## Results\n", "## Results\n- review: pass\n", left, agent_id="stale-reviewer")
    assert refused.pre_exit == 2 and not refused.ran and "stale" in refused.pre_stderr, refused.pre_stderr
    assert _show(floor_cli, left) == after_edit

    current = _refresh(floor_cli, write_call, left, path)
    proposed = _append_result(current, "unobserved bytes")
    pending = _observe_write(hook, left, path, proposed, "content-change", "different-bytes")
    path.write_text(proposed + "\n")
    code, error = _post(hook, left, pending, "different-bytes")
    assert code == 2 and ("content" in error or "bytes" in error), error
    assert _show(floor_cli, left) == after_edit

    current = _refresh(floor_cli, write_call, left, path)
    proposed = _append_result(current, "stale at publication")
    pending = _observe_write(hook, left, path, proposed, "intervening-owner", "pending-reviewer")
    code, _, error = floor_cli("log", LEFT, "decision", "owner changed the decision log", cwd=left)
    assert code == 0, error
    intervened = _show(floor_cli, left)
    assert intervened["nodes"][LEFT]["evidence"][-1]["writer"] == "owner"
    assert record.parse(intervened["nodes"][LEFT]["record"]).log[-1].text == "owner changed the decision log"
    path.write_text(proposed)
    code, error = _post(hook, left, pending, "pending-reviewer")
    assert code == 2 and ("stale" in error or "version" in error), error
    assert _show(floor_cli, left) == intervened

    versions = intervened["nodes"]
    for index in range(versions[LEFT]["record_version"] - versions[RIGHT]["record_version"]):
        code, _, error = floor_cli("log", RIGHT, "decision", f"independent decision {index}", cwd=right)
        assert code == 0, error
    equal_versions = _show(floor_cli, left)
    assert equal_versions["nodes"][LEFT]["record_version"] == equal_versions["nodes"][RIGHT]["record_version"]
    repo.git("switch", "--detach", cwd=right)

    current = _refresh(floor_cli, write_call, left, path)
    proposed = _append_result(current, "proposal from left")
    pending = _observe_write(hook, left, path, proposed, "record-branch-switch", "left-reviewer")
    path.write_text(proposed)
    repo.git("switch", f"floor/{RIGHT}", cwd=left)
    code, error = _post(hook, left, pending, "left-reviewer")
    assert code == 2 and "binding" in error, error
    assert _show(floor_cli, left) == equal_versions

    repo.git("switch", f"floor/{LEFT}", cwd=left)
    changed_path = left / "a.py"
    changed = "print('work from left before switch')\n"
    pending = _observe_write(hook, left, changed_path, changed, "work-branch-switch", "left-editor")
    changed_path.write_text(changed)
    repo.git("switch", f"floor/{RIGHT}", cwd=left)
    code, error = _post(hook, left, pending, "left-editor")
    assert code == 0, error
    observed = _show(floor_cli, left)
    assert observed["nodes"][RIGHT] == equal_versions["nodes"][RIGHT]
    evidence = observed["nodes"][LEFT]["evidence"][-1]
    assert (evidence["task"], evidence["agent"], evidence["path"]) == (LEFT, "left-editor", "a.py")
    assert observed["nodes"][LEFT]["work_version"] == equal_versions["nodes"][LEFT]["work_version"] + 1

    repo.git("switch", f"floor/{LEFT}", cwd=left)
    current = _refresh(floor_cli, write_call, left, path)
    result = write_call(path, _append_result(current, "current review"), left, agent_id="current-reviewer")
    assert result.pre_exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr
    final = _show(floor_cli, left)["nodes"][LEFT]
    assert [entry.note for entry in record.parse(final["record"]).results] == ["first review", "current review"]
    assert final["evidence"][-1]["writer"] == "current-reviewer"


def test_c12_only_a_successful_matched_observation_credits_a_result(repo, tmp_path, make_record, floor_cli, hook):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: _child_record(make_record), RIGHT: _child_record(make_record)})
    left = repo.worktree(f"floor/{LEFT}")
    path = repo.record_path(LEFT, left)
    path.parent.mkdir(parents=True)
    projection = _show(floor_cli, left, projection=True)
    initial = _show(floor_cli, left)
    proposal = _append_result(projection, "review evidence")
    path.write_text(projection)
    _observe_write(hook, left, path, proposal, "missing-post", "missing-reviewer")
    path.write_text(proposal)
    assert _show(floor_cli, left) == initial

    path.write_text(projection)
    pending = _observe_write(hook, left, path, proposal, "failed-post", "failed-reviewer")
    path.write_text(proposal)
    _post(hook, left, pending, "failed-reviewer", success=False)
    assert _show(floor_cli, left) == initial
    _post(hook, left, pending, "failed-reviewer")
    assert _show(floor_cli, left) == initial

    path.write_text(projection)
    pending = _observe_write(hook, left, path, proposal, "successful-post", "observed-reviewer")
    path.write_text(proposal)
    code, error = _post(hook, left, pending, "observed-reviewer")
    assert code == 0, error
    after = _show(floor_cli, left)
    assert after["nodes"][RIGHT] == initial["nodes"][RIGHT]
    node = after["nodes"][LEFT]
    assert [(result.check, result.verdict, result.note) for result in record.parse(node["record"]).results] == [
        ("review", "pass", "review evidence")]
    assert [(fact["kind"], fact["what"], fact["task"], fact["check"], fact["writer"]) for fact in node["evidence"]] == [
        ("write", "result", LEFT, "review", "observed-reviewer")]
    _post(hook, left, pending, "observed-reviewer")
    assert _show(floor_cli, left) == after


def test_c10_partial_native_failure_records_unattributed_work_for_the_pre_task(repo, tmp_path, make_record,
                                                                                floor_cli, hook):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    before = _show(floor_cli, checkout)
    path = checkout / "a.py"
    pending = _observe_write(hook, checkout, path, "print('intended')\n", "partial-edited-file", "tool-actor")
    path.write_text("print('partial')\n")
    repo.git("switch", "-c", f"floor/{RIGHT}", cwd=checkout)
    code, error = _post(hook, checkout, pending, "tool-actor", success=False)
    assert code == 0, error

    after = _show(floor_cli, checkout)
    assert after["nodes"][RIGHT] == before["nodes"][RIGHT]
    node = after["nodes"][LEFT]
    assert node["work_version"] == before["nodes"][LEFT]["work_version"] + 1
    assert [(fact["task"], fact["agent"], fact["path"]) for fact in node["evidence"]] == [
        (LEFT, "unattributed", "a.py")]
    _post(hook, checkout, pending, "tool-actor", success=False)
    assert _show(floor_cli, checkout) == after


def test_c11_intervening_work_rejects_a_result_on_the_old_work_version(repo, tmp_path, make_record, floor_cli,
                                                                        hook, write_call):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: _child_record(make_record), RIGHT: _child_record(make_record)})
    checkout = repo.worktree(f"floor/{LEFT}")
    path = repo.record_path(LEFT, checkout)
    projection = _refresh(floor_cli, write_call, checkout, path)
    before = _show(floor_cli, checkout)["nodes"][LEFT]
    proposal = _append_result(projection, "reviewed the earlier work")
    pending = _observe_write(hook, checkout, path, proposal, "review-before-work-edit", "reviewer")

    work = write_call("a.py", "print('intervening work')\n", checkout, agent_id="editor")
    assert work.pre_exit == work.post_exit == 0 and work.ran, work.pre_stderr + work.post_stderr
    intervened = _show(floor_cli, checkout)
    current = intervened["nodes"][LEFT]
    assert current["work_version"] == before["work_version"] + 1
    assert current["record"] == before["record"] and current["record_version"] == before["record_version"]

    path.write_text(proposal)
    code, error = _post(hook, checkout, pending, "reviewer")
    assert code == 2 and "work version" in error, error
    assert _show(floor_cli, checkout) == intervened


OBSERVATION_REPLACE = """
import os
import runpy
import sys
from pathlib import Path

guard, registry, condition = sys.argv[1:]
sys.path.insert(0, str(Path(guard).parent))
replace = os.replace

def fixture_replace(source, destination):
    if Path(destination) != Path(registry):
        return replace(source, destination)
    if condition == 'before':
        raise OSError('fixture registry replacement failed')
    replace(source, destination)
    os._exit(73)

os.replace = fixture_replace
runpy.run_path(guard, run_name='__main__')
"""


def test_c11_observation_retries_after_a_registry_write_failure_without_duplication(repo, tmp_path, make_record,
                                                                                    floor_cli, hook):
    import sys

    from conftest import FLOOR_DIR, run

    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    before = _show(floor_cli, checkout)
    path = checkout / "a.py"
    changed = "print('one accepted edit')\n"
    pending = _observe_write(hook, checkout, path, changed, "registry-edit", "observed-editor")
    path.write_text(changed)
    data = {**pending, "cwd": str(checkout), "hook_event_name": "PostToolUse", "session_id": "s1",
            "agent_id": "observed-editor", "tool_response": {"success": True}}
    registry = repo.store_path.with_name("task-trees.json")

    def observe_with_fault(condition):
        return run(sys.executable, "-B", "-c", OBSERVATION_REPLACE, str(FLOOR_DIR / "guard.py"),
                   str(registry), condition, cwd=checkout, input=json.dumps(data), check=False)

    failed = observe_with_fault("before")
    assert failed.returncode == 2 and "fixture registry replacement failed" in failed.stderr, failed.stderr
    assert _show(floor_cli, checkout) == before

    stopped = observe_with_fault("after")
    assert stopped.returncode == 73, stopped.stderr
    after = _show(floor_cli, checkout)
    assert after["revision"] == before["revision"] + 1
    node = after["nodes"][LEFT]
    assert node["work_version"] == before["nodes"][LEFT]["work_version"] + 1
    assert len(node["evidence"]) == 1 and node["evidence"][0]["observation"]
    assert node["evidence"][0]["agent"] == "observed-editor"

    code, error = _post(hook, checkout, pending, "observed-editor")
    assert code == 0, error
    assert _show(floor_cli, checkout) == after


def test_c12_pending_observations_outlive_the_current_checkouts_floor_config(repo, tmp_path, make_record,
                                                                              floor_cli, hook, write_call):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: _child_record(make_record), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    inactive = repo.worktree(f"floor/{RIGHT}")
    config = inactive / ".claude" / "pd.local.md"
    config.write_text("---\nfloor_checks: off\nbase_branch: main\n---\n")
    repo.git("add", "--", str(config), cwd=inactive)
    repo.git("commit", "-qm", "disable Floor on alternate fixture branch", cwd=inactive)
    repo.git("switch", "--detach", cwd=inactive)

    initial = _show(floor_cli, checkout)
    path = checkout / "a.py"
    changed = "print('observed before checkout changed')\n"
    pending = _observe_write(hook, checkout, path, changed, "before-inactive-switch", "left-editor")
    path.write_text(changed)
    repo.git("switch", f"floor/{RIGHT}", cwd=checkout)
    code, error = _post(hook, checkout, pending, "left-editor")
    assert code == 0, error
    after = _show(floor_cli, repo.path)
    assert after["nodes"][RIGHT] == initial["nodes"][RIGHT]
    assert after["nodes"][LEFT]["work_version"] == initial["nodes"][LEFT]["work_version"] + 1
    assert after["nodes"][LEFT]["evidence"][-1]["agent"] == "left-editor"

    config = checkout / ".claude" / "pd.local.md"
    config.write_text("---\nfloor_checks: invalid\nbase_branch: main\n---\n")
    repo.git("add", "--", str(config), cwd=checkout)
    repo.git("commit", "-qm", "make alternate fixture configuration unreadable", cwd=checkout)
    repo.git("switch", f"floor/{LEFT}", cwd=checkout)
    projection_path = repo.record_path(LEFT, checkout)
    projection = _refresh(floor_cli, write_call, checkout, projection_path)
    proposal = _append_result(projection, "failed review write")
    pending = _observe_write(hook, checkout, projection_path, proposal, "failed-after-switch", "reviewer")
    projection_path.write_text(proposal)
    repo.git("switch", f"floor/{RIGHT}", cwd=checkout)
    _post(hook, checkout, pending, "reviewer", success=False)
    repo.git("switch", f"floor/{LEFT}", cwd=checkout)
    _post(hook, checkout, pending, "reviewer")
    assert _show(floor_cli, checkout) == after


def test_c31_cached_record_cannot_publish_after_receipt_retirement(repo, tmp_path, make_record, floor_cli,
                                                                   hook, write_call, monkeypatch, capsys):
    import guard

    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: _child_record(make_record), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    path = repo.record_path(LEFT, checkout)
    projection = _refresh(floor_cli, write_call, checkout, path)
    before = _show(floor_cli, checkout)
    proposal = _append_result(projection, "review waiting for publication")
    pending = _observe_write(hook, checkout, path, proposal, "retired-receipt", "reviewer")
    path.write_text(proposal)
    data = {**pending, "cwd": str(checkout), "session_id": "s1", "agent_id": "reviewer",
            "tool_response": {"success": True}}
    receipt = guard._managed_pending(data, checkout)
    observe = guard.tree.observe_record

    def observe_after_retirement(*args, **kwargs):
        assert guard.post(data, failed=True) == 0
        assert not receipt.exists()
        return observe(*args, **kwargs)

    with monkeypatch.context() as cached:
        cached.chdir(checkout)
        cached.setattr(guard.tree, "observe_record", observe_after_retirement)
        code = guard.post(data, failed=False)

    assert _show(floor_cli, checkout) == before
    error = capsys.readouterr().err
    assert code == 2 and "pending observation" in error and "retired" in error, error


def test_c31_unreadable_pending_receipt_is_diagnosed_and_retryable(repo, tmp_path, make_record, floor_cli,
                                                                 hook, monkeypatch, capsys):
    import guard

    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    before = _show(floor_cli, checkout)
    path = checkout / "a.py"
    changed = "print('fixture work waiting for publication')\n"
    pending = _observe_write(hook, checkout, path, changed, "unreadable-receipt", "editor")
    path.write_text(changed)
    data = {**pending, "cwd": str(checkout), "session_id": "s1", "agent_id": "editor",
            "tool_response": {"success": True}}
    receipt = guard._managed_pending(data, checkout)
    observe = guard.tree.observe_edits

    def observe_after_read_failure(*args, **kwargs):
        receipt.chmod(0o000)
        return observe(*args, **kwargs)

    try:
        with monkeypatch.context() as cached:
            cached.chdir(checkout)
            cached.setattr(guard.tree, "observe_edits", observe_after_read_failure)
            code = guard.post(data, failed=False)
        error = capsys.readouterr().err
        assert code == 2 and "pending observation" in error and "unreadable" in error, error
        assert receipt.exists() and _show(floor_cli, checkout) == before

        code, error = _post(hook, checkout, pending, "editor")
        assert code == 2 and "pending observation" in error and "unreadable" in error, error
        assert receipt.exists() and _show(floor_cli, checkout) == before
    finally:
        receipt.chmod(0o600)

    code, error = _post(hook, checkout, pending, "editor")
    assert code == 0, error
    after = _show(floor_cli, checkout)
    assert not receipt.exists()
    assert after["revision"] == before["revision"] + 1
    assert [fact["observation"] for fact in after["nodes"][LEFT]["evidence"]] == [receipt.stem]


@pytest.mark.parametrize(("config_state", "success"), [("missing-file", True), ("missing-key", False)])
def test_c32_bash_terminal_reaches_its_pre_task_without_the_floor_marker(repo, tmp_path, make_record, floor_cli,
                                                                        hook, monkeypatch, config_state, success):
    from conftest import FLOOR_DIR

    def remove_marker(config):
        if config_state == "missing-file":
            config.unlink()
        else:
            config.write_text("---\nbase_branch: main\n---\n")

    config = repo.path / ".claude" / "pd.local.md"
    active = config.read_text()
    remove_marker(config)
    stub = tmp_path / "python-stub"
    stub.mkdir()
    python = stub / "python3"
    python.write_text("#!/bin/sh\n: > python-was-called\nexit 0\n")
    python.chmod(0o755)
    shell_hook = [FLOOR_DIR / "floor-guard.sh"]
    payload = {"tool_name": "Bash", "tool_input": {"command": "printf 'pass\\n' > a.py"},
               "tool_use_id": "before-floor-marker-removed"}
    event = "PostToolUse" if success else "PostToolUseFailure"
    with monkeypatch.context() as fast_path:
        fast_path.setenv("PATH", f"{stub}{os.pathsep}{os.environ['PATH']}")
        assert hook(event, payload, shell_hook, cwd=repo.path) == (0, "")
        assert not (repo.path / "python-was-called").exists()
    config.write_text(active)

    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    inactive = repo.worktree(f"floor/{RIGHT}")
    config = inactive / ".claude" / "pd.local.md"
    remove_marker(config)
    repo.git("add", "--", str(config), cwd=inactive)
    repo.git("commit", "-qm", "remove the Floor marker on the fixture branch", cwd=inactive)
    repo.git("switch", "--detach", cwd=inactive)

    before = _show(floor_cli, checkout)
    code, error = hook("PreToolUse", payload, cwd=checkout, agent_id="bash-editor")
    assert code == 0, error
    (checkout / "a.py").write_text("pass\n")
    repo.git("switch", f"floor/{RIGHT}", cwd=checkout)
    with monkeypatch.context() as fast_path:
        fast_path.setenv("PATH", f"{stub}{os.pathsep}{os.environ['PATH']}")
        fresh = {**payload, "tool_use_id": "after-floor-marker-removed"}
        assert hook("PreToolUse", fresh, shell_hook, cwd=checkout) == (0, "")
        assert not (checkout / "python-was-called").exists()

    code, error = _post(hook, checkout, payload, "bash-editor", success=success)
    assert code == 0, error
    after = _show(floor_cli, repo.path)
    assert after["nodes"][RIGHT] == before["nodes"][RIGHT]
    node = after["nodes"][LEFT]
    assert node["work_version"] == before["nodes"][LEFT]["work_version"] + 1
    assert [(fact["task"], fact["path"], fact["agent"]) for fact in node["evidence"]] == [
        (LEFT, "a.py", "bash-editor")]


@pytest.mark.parametrize("damaged_field", ["kind", "task", "before"])
def test_c31_malformed_pending_receipt_is_retained_without_dispatch(repo, tmp_path, make_record, floor_cli,
                                                                    hook, monkeypatch, capsys, damaged_field):
    import io
    import sys

    import guard

    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    checkout = repo.worktree(f"floor/{LEFT}")
    before = _show(floor_cli, checkout)
    path = checkout / "a.py"
    changed = "print('queued fixture edit')\n"
    pending = _observe_write(hook, checkout, path, changed, "malformed-receipt", "editor")
    path.write_text(changed)
    data = {**pending, "cwd": str(checkout), "hook_event_name": "PostToolUse", "session_id": "s1",
            "agent_id": "editor", "tool_response": {"success": True}}
    receipt = guard._managed_pending(data, checkout)
    payload = json.loads(receipt.read_bytes())
    if damaged_field == "kind":
        payload["kind"] = "unrecognized"
    else:
        del payload[damaged_field]
    malformed = json.dumps(payload).encode("utf-8")
    receipt.write_bytes(malformed)

    publisher_calls = []

    def publisher_stub(*args, **kwargs):
        publisher_calls.append(True)
        raise AssertionError("malformed receipt reached the publisher stub")

    with monkeypatch.context() as delivery:
        delivery.chdir(checkout)
        delivery.setattr(sys, "stdin", io.StringIO(json.dumps(data)))
        delivery.setattr(guard.tree, "observe_edits", publisher_stub)
        delivery.setattr(guard.tree, "observe_record", publisher_stub)
        code = guard.main()

    assert receipt.read_bytes() == malformed and _show(floor_cli, checkout) == before
    assert not publisher_calls, "a malformed receipt reached the publisher stub"
    error = capsys.readouterr().err
    assert code == 2 and "pending observation unreadable" in error and damaged_field in error, error


def _terminal_repo_lookup_recovery(repo, tmp_path, make_record, floor_cli, hook, *, success):
    _tree(repo, tmp_path, make_record, floor_cli, {LEFT: make_record(), RIGHT: make_record()})
    before = _show(floor_cli, repo.path)
    source = repo.path / "a.py"
    changed = "print('fixture edit ready for observation')\n"
    payload = _observe_write(hook, repo.path, source, changed, "terminal-lookup-failure", "fixture-editor")
    source.write_text(changed)
    facts_path = repo.store_path
    registry = facts_path.with_name("task-trees.json")
    receipt, = (facts_path.parent / "pending").glob("managed-*.json")
    accepted, queued, facts_before = registry.read_bytes(), receipt.read_bytes(), facts_path.read_bytes()

    head_path = repo.path / ".git" / "HEAD"
    original_head = head_path.read_bytes()
    try:
        head_path.write_text("unreadable fixture HEAD\n")
        code, error = _post(hook, repo.path, payload, "fixture-editor", success=success)
        assert code == 2 and "repository unreadable" in error and "unrecorded" in error, error
        assert "guard failed" not in error
        assert registry.read_bytes() == accepted and receipt.read_bytes() == queued
        assert facts_path.read_bytes() == facts_before and source.read_text() == changed
    finally:
        head_path.write_bytes(original_head)

    code, error = _post(hook, repo.path, payload, "fixture-editor", success=success)
    assert code == 0, error
    after = _show(floor_cli, repo.path)
    assert after["revision"] == before["revision"] + 1 and not receipt.exists()
    new_evidence = after["nodes"][ALPHA_ID]["evidence"][len(before["nodes"][ALPHA_ID]["evidence"]):]
    author = "fixture-editor" if success else "unattributed"
    assert [(fact["path"], fact["agent"], fact["observation"]) for fact in new_evidence] == [
        ("a.py", author, receipt.stem),
    ]


def test_verify_q1_terminal_repo_lookup_preserves_queued_observation(repo, tmp_path, make_record, floor_cli, hook):
    _terminal_repo_lookup_recovery(repo, tmp_path, make_record, floor_cli, hook, success=True)


def test_verify_q1_failed_partial_write_recovers_as_unattributed(repo, tmp_path, make_record, floor_cli, hook):
    _terminal_repo_lookup_recovery(repo, tmp_path, make_record, floor_cli, hook, success=False)
