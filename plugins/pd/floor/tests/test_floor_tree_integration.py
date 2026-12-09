"""Managed parent integration with observed work and real local commits."""

import json
import os

import pytest

import record

from conftest import ALPHA_ID


LEFT = f"{ALPHA_ID}/left"
RIGHT = f"{ALPHA_ID}/right"
CHECK = "integrate"
REVIEW_CHECK = "- integrate (integration): cases 1"


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def _call(floor_cli, checkout, *args):
    code, output, error = floor_cli(*args, cwd=checkout)
    assert code == 0, error
    return output


def _refuse(floor_cli, checkout, *args, messages):
    code, _, error = floor_cli(*args, cwd=checkout)
    assert code == 1 and all(message in error for message in messages), error


def _show(floor_cli, checkout):
    return json.loads(_call(floor_cli, checkout, "tree", "show"))


def _basis(floor_cli, checkout):
    return json.loads(_call(floor_cli, checkout, "tree", "basis", CHECK))


def _apply(floor_cli, checkout, tmp_path, operation):
    request = tmp_path / "request.json"
    request.write_text(json.dumps(operation))
    _call(floor_cli, checkout, "tree", "apply", request)


def _head(repo, checkout):
    return repo.git("rev-parse", "HEAD", cwd=checkout).strip()


def _observe_source(write_call, checkout, path, text, writer):
    edit = write_call(path, text, checkout, agent_id=writer)
    assert edit.pre_exit == edit.post_exit == 0 and edit.ran, edit.pre_stderr + edit.post_stderr


def _finish_child(repo, floor_cli, write_call, checkout, task, path, text, writer):
    _observe_source(write_call, checkout, path, text, writer)
    repo.git("add", "--", path, cwd=checkout)
    repo.git("commit", "-qm", "commit the child fixture", cwd=checkout)
    _call(floor_cli, checkout, "done", task)


@pytest.fixture
def task_tree(repo, tmp_path, make_record, floor_cli, write_call):
    def create(parent_checks):
        root = tmp_path / "root.md"
        root.write_text(make_record(checks=parent_checks))
        _call(floor_cli, repo.path, "tree", "enable")
        _call(floor_cli, repo.path, "tree", "init", "--max-depth", 2, "--record", root)
        snapshot = _show(floor_cli, repo.path)
        _apply(floor_cli, repo.path, tmp_path, {
            "operation": "split-down", "source": ALPHA_ID, "target": ALPHA_ID,
            "revision": snapshot["revision"], "reason": "Separate the two fixture responsibilities",
            "children": [{"id": LEFT, "record": make_record()}, {"id": RIGHT, "record": make_record()}],
        })
        left, right = repo.worktree(f"floor/{LEFT}"), repo.worktree(f"floor/{RIGHT}")
        _finish_child(repo, floor_cli, write_call, left, LEFT, "left.txt", "left fixture work\n", "left-executor")
        _finish_child(repo, floor_cli, write_call, right, RIGHT, "right.txt", "right fixture work\n", "right-executor")
        return left, right
    return create


def _assemble(repo, *children):
    for checkout in children:
        repo.git("merge", "--no-edit", _head(repo, checkout), cwd=repo.path)
    return _head(repo, repo.path)


def _proposed_review(repo, floor_cli, write_call, proof, writer):
    path = repo.record_path(ALPHA_ID)
    projection = _call(floor_cli, repo.path, "tree", "show", "--record")
    refreshed = write_call(path, projection, repo.path, agent_id=writer)
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran, refreshed.pre_stderr + refreshed.post_stderr
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    line = f"\n- {CHECK}: pass - reviewed fixture work basis={proof['digest']}\n"
    proposed = before + heading + body.rstrip("\n") + line + next_heading + rest
    return path, projection, proposed


def _review(repo, floor_cli, write_call, hook, proof, writer, *, refusal=None):
    path, projection, proposed = _proposed_review(repo, floor_cli, write_call, proof, writer)
    if refusal is None:
        reviewed = write_call(path, proposed, repo.path, agent_id=writer)
        assert reviewed.pre_exit == reviewed.post_exit == 0 and reviewed.ran, reviewed.pre_stderr + reviewed.post_stderr
    else:
        payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
                   "tool_use_id": f"integration-review-{writer}"}
        code, error = hook("PreToolUse", payload, cwd=repo.path, agent_id=writer)
        assert code == 2 and ALPHA_ID in error and CHECK in error and refusal in error, error
        assert path.read_bytes() == projection.encode("utf-8")


def _combines(node):
    return [entry.text for entry in record.parse(node["record"]).log if entry.kind == "combine"]


def _assert_completion(node, proof):
    completion = node["completion"]
    assert completion["commit"] == proof["basis"]["commit"]
    assert completion["work_version"] == proof["basis"]["work_version"] == node["work_version"]
    assert completion["integration"] == [proof] and record.parse(node["record"]).status == "done"
    entries = _combines(node)
    assert len(entries) == 1
    assert all(value in entries[0] for value in (CHECK, f"basis={proof['digest']}", completion["commit"]))
    for child in proof["basis"]["children"]:
        assert f"{child['task']} at {child['commit']} version {child['version']}" in entries[0]


def test_c18_parent_requires_assembly_and_records_matching_command_and_combine(repo, floor_cli, task_tree,
                                                                            make_record, tmp_path):
    import shlex

    left, right = task_tree(["- unit (test): cases 1; command: `true`"])
    parent = repo.path
    _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(ALPHA_ID, "integration"))

    starts, fail_check = tmp_path / "integration-starts", tmp_path / "fail-integration"
    check = (f"printf 'ran\\n' >> {shlex.quote(str(starts))}; "
             "if test -f left.txt && test -f right.txt; then "
             "printf '%s + %s\\n' \"$(cat left.txt)\" \"$(cat right.txt)\"; "
             "printf 'parent commit %s\\n' \"$(git rev-parse HEAD)\"; fi; "
             f"if test -e {shlex.quote(str(fail_check))}; then exit 17; fi")
    preassembly = _show(floor_cli, parent)
    _apply(floor_cli, parent, tmp_path, {
        "operation": "revise", "source": ALPHA_ID, "target": ALPHA_ID, "revision": preassembly["revision"],
        "reason": "Declare the exact combined-work check",
        "record": make_record(checks=[f"{REVIEW_CHECK}; command: `{check}`"]),
    })
    unassembled = _show(floor_cli, parent)
    _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(ALPHA_ID, CHECK, "assembled"))
    assert not starts.exists() and _show(floor_cli, parent) == unassembled

    assembled = _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    assert proof["basis"]["commit"] == assembled
    assert proof["basis"]["check"] == {"name": CHECK, "kind": "integration", "cases": [1], "command": check}
    assert proof["basis"]["children"] == [
        {"task": LEFT, "commit": _head(repo, left), "version": 1},
        {"task": RIGHT, "commit": _head(repo, right), "version": 1},
    ]
    assert len(proof["digest"]) == 64
    fail_check.touch()
    _refuse(floor_cli, parent, "done", ALPHA_ID,
            messages=(CHECK, "exit 17", f"basis={proof['digest']}", LEFT, RIGHT, _head(repo, left), _head(repo, right), "version 1"))
    not_done = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert not_done["completion"] is None and record.parse(not_done["record"]).status == "open" and not _combines(not_done)
    assert not_done["evidence"][-1]["integration"] == proof and not_done["evidence"][-1]["exit"] == 17

    fail_check.unlink()
    output = _call(floor_cli, parent, "done", ALPHA_ID)
    assert "left fixture work + right fixture work" in output and f"parent commit {assembled}\n" in output
    completed = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert starts.read_text().splitlines() == ["ran", "ran"]
    assert completed["evidence"][-1]["integration"] == proof and completed["evidence"][-1]["exit"] == 0
    assert completed["record_version"] == not_done["record_version"] + 1
    _assert_completion(completed, proof)


def test_c19_both_record_routes_require_current_basis_and_subtree_independence(repo, floor_cli, write_call,
                                                                               hook, task_tree):
    left, right = task_tree([REVIEW_CHECK])
    parent = repo.path
    _assemble(repo, left, right)
    _observe_source(write_call, parent, "parent.txt", "parent fixture work\n", "parent-executor")
    repo.git("add", "--", "parent.txt", cwd=parent)
    repo.git("commit", "-qm", "commit the parent fixture contribution", cwd=parent)
    former = _basis(floor_cli, parent)
    _finish_child(repo, floor_cli, write_call, left, LEFT, "left.txt", "revised left fixture\n", "left-executor")
    _assemble(repo, left)
    current = _basis(floor_cli, parent)
    assert current["digest"] != former["digest"]
    assert current["basis"]["children"] == [
        {"task": LEFT, "commit": _head(repo, left), "version": 2},
        {"task": RIGHT, "commit": _head(repo, right), "version": 1},
    ]
    initial = _show(floor_cli, parent)

    _review(repo, floor_cli, write_call, hook, former, "reviewer", refusal="basis")
    _refuse(floor_cli, parent, "result", ALPHA_ID, CHECK, "pass", f"basis={former['digest']}",
            messages=(ALPHA_ID, CHECK, "basis"))
    for executor in ("left-executor", "right-executor", "parent-executor"):
        _review(repo, floor_cli, write_call, hook, current, executor, refusal="independence")
    assert _show(floor_cli, parent) == initial

    _review(repo, floor_cli, write_call, hook, current, "independent-reviewer")
    approved = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert approved["evidence"][-1]["writer"] == "independent-reviewer" and approved["evidence"][-1]["integration"] == current
    _call(floor_cli, parent, "done", ALPHA_ID)
    _assert_completion(_show(floor_cli, parent)["nodes"][ALPHA_ID], current)


@pytest.mark.parametrize("change", ["observed-work", "canonical-ref"])
def test_c20_integration_command_discards_output_when_child_basis_changes(repo, floor_cli, write_call,
                                                                         task_tree, tmp_path, change):
    import shlex
    import subprocess
    import time
    from concurrent.futures import ThreadPoolExecutor

    from conftest import FLOOR_DIR

    started, release = tmp_path / "command-started", tmp_path / "command-release"
    check = (f"touch {shlex.quote(str(started))}; "
             f"while ! test -e {shlex.quote(str(release))}; do sleep 0.02; done")
    left, right = task_tree([f"{REVIEW_CHECK}; command: `{check}`"])
    parent = repo.path
    _assemble(repo, left, right)
    initial = _show(floor_cli, parent)
    call = subprocess.Popen([str(FLOOR_DIR / "pd-floor"), "done", ALPHA_ID], cwd=parent,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            deadline = time.monotonic() + 20
            while not started.exists() and call.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            assert started.exists(), "the assembled parent never started its integration command"
            if change == "observed-work":
                edit = pool.submit(_observe_source, write_call, left, "left.txt", "work during integration\n", "left-executor")
                edit.result(timeout=20)
            else:
                repo.git("commit", "--allow-empty", "-qm", "advance the child fixture ref", cwd=left)
                assert _show(floor_cli, parent) == initial
        finally:
            release.touch()
            try:
                _, error = call.communicate(timeout=20)
            except subprocess.TimeoutExpired:
                call.kill()
                _, error = call.communicate()

    assert call.returncode == 1 and CHECK in error and "basis" in error, error
    node = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert node["completion"] is None and not _combines(node)
    assert node["evidence"] == initial["nodes"][ALPHA_ID]["evidence"]


def test_c27_stored_result_requires_new_basis_after_reassembly(repo, floor_cli, write_call, hook, task_tree):
    left, right = task_tree([REVIEW_CHECK])
    parent = repo.path
    _assemble(repo, left, right)
    former = _basis(floor_cli, parent)
    _review(repo, floor_cli, write_call, hook, former, "independent-reviewer")
    recorded = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert recorded["evidence"][-1]["integration"] == former and recorded["completion"] is None
    assert record.parse(recorded["record"]).status == "open" and not _combines(recorded)

    _finish_child(repo, floor_cli, write_call, left, LEFT, "left.txt", "reassembled left fixture\n", "left-executor")
    _assemble(repo, left)
    current = _basis(floor_cli, parent)
    assert current["digest"] != former["digest"]
    before = _show(floor_cli, parent)
    _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(CHECK, "basis"))
    assert _show(floor_cli, parent) == before

    _call(floor_cli, parent, "result", ALPHA_ID, CHECK, "pass", f"basis={current['digest']}")
    approved = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert approved["evidence"][-1]["writer"] == "owner" and approved["evidence"][-1]["integration"] == current
    _call(floor_cli, parent, "done", ALPHA_ID)
    _assert_completion(_show(floor_cli, parent)["nodes"][ALPHA_ID], current)


def test_c40_native_post_rejects_a_basis_after_the_child_ref_advances(repo, floor_cli, write_call, hook, task_tree):
    left, right = task_tree([REVIEW_CHECK])
    parent = repo.path
    _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    writer = "independent-reviewer"
    path, _, proposed = _proposed_review(repo, floor_cli, write_call, proof, writer)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
               "tool_use_id": "integration-result-before-child-advance"}
    code, error = hook("PreToolUse", payload, cwd=parent, agent_id=writer)
    assert code == 0, error
    initial = _show(floor_cli, parent)
    former_head = _head(repo, left)
    repo.git("commit", "--allow-empty", "-qm", "advance the child fixture ref", cwd=left)
    assert _head(repo, left) != former_head and _show(floor_cli, parent) == initial
    path.write_text(proposed)
    post = {**payload, "tool_response": {"success": True}}
    code, error = hook("PostToolUse", post, cwd=parent, agent_id=writer)
    assert code == 2 and ALPHA_ID in error and CHECK in error and "canonical head" in error, error
    assert _show(floor_cli, parent) == initial
    node = initial["nodes"][ALPHA_ID]
    assert node["completion"] is None and not _combines(node)


OBSERVE_PUBLICATIONS = """
import json
import os
import runpy
import sys
from pathlib import Path

cli, registry, witness, task = sys.argv[1:]
registry = Path(registry)
replace = os.replace

def capture_publication(source, target):
    replace(source, target)
    if Path(target) == registry:
        document = json.loads(registry.read_text())
        with open(witness, 'a') as captured:
            captured.write(json.dumps(document['roots'][task]) + '\\n')

os.replace = capture_publication
sys.argv = [cli, 'done', task]
runpy.run_path(cli, run_name='__main__')
"""


def test_c41_completion_and_combine_share_the_same_registry_publication(repo, floor_cli, task_tree, tmp_path):
    import sys

    from conftest import FLOOR_DIR, run

    left, right = task_tree([f"{REVIEW_CHECK}; command: `test -f left.txt && test -f right.txt`"])
    parent = repo.path
    _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    initial = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert initial["completion"] is None and not _combines(initial)
    witness = tmp_path / "integration-publications.jsonl"
    registry = repo.store_path.with_name("task-trees.json")
    result = run(sys.executable, "-B", "-c", OBSERVE_PUBLICATIONS, str(FLOOR_DIR / "pd-floor"), str(registry),
                 str(witness), ALPHA_ID, cwd=parent, check=False)
    assert result.returncode == 0, result.stderr

    writes = [json.loads(line) for line in witness.read_text().splitlines()]
    introduced = 0
    has_pair = False
    for published in writes:
        node = published["nodes"][ALPHA_ID]
        complete = node["completion"] is not None
        assert complete == bool(_combines(node))
        if complete and not has_pair:
            _assert_completion(node, proof)
            introduced += 1
        has_pair = complete
    assert introduced == 1
    assert writes[-1] == _show(floor_cli, parent)
    _assert_completion(writes[-1]["nodes"][ALPHA_ID], proof)


@pytest.mark.parametrize("missing", [LEFT, RIGHT], ids=["left-oid-missing", "right-oid-missing"])
def test_c42_matching_file_changes_do_not_replace_a_child_ancestor(repo, floor_cli, task_tree, tmp_path, missing):
    import shlex

    from conftest import run

    marker = tmp_path / "unassembled-command-started"
    left, right = task_tree([f"{REVIEW_CHECK}; command: `touch {shlex.quote(str(marker))}`"])
    parent = repo.path
    omitted, included = (left, right) if missing == LEFT else (right, left)
    _assemble(repo, included)
    omitted_oid, included_oid = _head(repo, omitted), _head(repo, included)
    repo.git("cherry-pick", omitted_oid, cwd=parent)
    assembled = _head(repo, parent)
    for path in ("left.txt", "right.txt"):
        assert repo.git("show", f"{assembled}:{path}") == (left if path.startswith("left") else right).joinpath(path).read_text()
    assert repo.git("status", "--porcelain", cwd=parent) == ""
    assert run("git", "--no-replace-objects", "merge-base", "--is-ancestor", included_oid, assembled, cwd=parent).returncode == 0
    absent = run("git", "--no-replace-objects", "merge-base", "--is-ancestor", omitted_oid, assembled, cwd=parent, check=False)
    assert absent.returncode == 1, absent.stderr
    initial = _show(floor_cli, parent)
    _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(ALPHA_ID, CHECK, "assembled", missing, omitted_oid))
    assert not marker.exists() and _show(floor_cli, parent) == initial


def test_c43_ordinary_parent_result_uses_parent_local_independence(repo, floor_cli, write_call, hook, task_tree):
    qa_check = "parent-qa"
    left, right = task_tree([f"- {qa_check} (qa): cases 1", REVIEW_CHECK])
    parent = repo.path
    _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    _review(repo, floor_cli, write_call, hook, proof, "independent-reviewer")
    awaiting_qa = _show(floor_cli, parent)
    _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(ALPHA_ID, qa_check, "no result since the last edit"))
    assert _show(floor_cli, parent) == awaiting_qa

    path = repo.record_path(ALPHA_ID)
    projection = _call(floor_cli, parent, "tree", "show", "--record")
    _observe_source(write_call, parent, path, projection, "left-executor")
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    qa = before + heading + body.rstrip("\n") + f"\n- {qa_check}: pass\n" + next_heading + rest
    reviewed = write_call(path, qa, parent, agent_id="left-executor")
    assert reviewed.pre_exit == reviewed.post_exit == 0 and reviewed.ran, reviewed.pre_stderr + reviewed.post_stderr

    nodes = _show(floor_cli, parent)["nodes"]
    assert any(event["kind"] == "edit" and event["agent"] == "left-executor" for event in nodes[LEFT]["evidence"])
    assert not any(event["kind"] == "edit" and event["agent"] == "left-executor" for event in nodes[ALPHA_ID]["evidence"])
    results = {event["check"]: event for event in nodes[ALPHA_ID]["evidence"] if event.get("what") == "result"}
    assert results[qa_check]["writer"] == "left-executor" and results[qa_check]["counts"] is True
    assert results[qa_check]["commit"] == proof["basis"]["commit"]
    assert results[CHECK]["writer"] == "independent-reviewer" and results[CHECK]["integration"] == proof
    _call(floor_cli, parent, "done", ALPHA_ID)
    _assert_completion(_show(floor_cli, parent)["nodes"][ALPHA_ID], proof)


@pytest.mark.parametrize("origin", ["native-edit", "stored-record"])
def test_c44_malformed_child_check_invalidates_current_completion(repo, floor_cli, write_call, task_tree, origin):
    left, right = task_tree([f"{REVIEW_CHECK}; command: `test -f left.txt && test -f right.txt`"])
    parent = repo.path
    _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    _call(floor_cli, parent, "done", ALPHA_ID)
    initial = _show(floor_cli, parent)["nodes"]
    _assert_completion(initial[ALPHA_ID], proof)
    malformed = "## Checks\n- incomplete check declaration\n"

    if origin == "stored-record":
        registry = repo.store_path.with_name("task-trees.json")
        document = json.loads(registry.read_text())
        child = document["roots"][ALPHA_ID]["nodes"][LEFT]
        child["record"] = child["record"].replace("## Checks\n", malformed, 1)
        registry.write_text(json.dumps(document))
        stored = _show(floor_cli, parent)
        assert stored["nodes"][LEFT]["completion"] == initial[LEFT]["completion"]
        assert record.check_problems(record.parse(stored["nodes"][LEFT]["record"]))
        _refuse(floor_cli, parent, "tree", "basis", CHECK, messages=(ALPHA_ID, LEFT, "checks line"))
        assert _show(floor_cli, parent) == stored
        _refuse(floor_cli, parent, "done", ALPHA_ID, messages=(ALPHA_ID, CHECK, LEFT, "checks line"))
        assert _show(floor_cli, parent) == stored
        return

    projection = _call(floor_cli, left, "tree", "show", "--record")
    path = repo.record_path(LEFT, left)
    _observe_source(write_call, left, path, projection, "left-executor")
    proposed = projection.replace("## Checks\n", malformed, 1)
    assert record.parse(proposed).checks == record.parse(projection).checks
    assert record.check_problems(record.parse(proposed))
    _observe_source(write_call, left, path, proposed, "left-executor")
    changed = _show(floor_cli, parent)["nodes"]
    assert "incomplete check declaration" in changed[LEFT]["record"]
    for task in (LEFT, ALPHA_ID):
        assert changed[task]["completion"] is None and record.parse(changed[task]["record"]).status == "open"
        assert changed[task]["prior_completions"][-1] == initial[task]["completion"]
        assert changed[task]["work_version"] == initial[task]["work_version"] + 1
    assert changed[RIGHT] == initial[RIGHT]


def test_c45_managed_basis_status_and_integration_command_use_original_objects(repo, floor_cli, write_call, hook,
                                                                               task_tree, tmp_path, monkeypatch):
    import shlex
    import shutil
    import sys

    import facts

    check = "read-assembled"
    output = tmp_path / "command-basis.txt"
    output_path = shlex.quote(str(output))
    command = f'printf "%s\\n" "${{GIT_NO_REPLACE_OBJECTS:-}}" > {output_path} && git rev-parse HEAD >> {output_path}'
    left, right = task_tree([REVIEW_CHECK, f"- {check} (integration): cases 1; command: `{command}`"])
    parent = repo.path
    assembled = _assemble(repo, left, right)
    monkeypatch.delenv("GIT_NO_REPLACE_OBJECTS", raising=False)
    actual_git = shutil.which("git")
    assert actual_git is not None
    trace = tmp_path / "git-status.jsonl"
    bin_dir = tmp_path / "observe-git"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text(f'''#!{sys.executable}
import json
import os
import sys

args = sys.argv[1:]
if "status" in args:
    with open({str(trace)!r}, "a") as file:
        call = {{"arguments": args, "no_replace_objects": os.environ.get("GIT_NO_REPLACE_OBJECTS")}}
        file.write(json.dumps(call) + "\\n")
os.execv({actual_git!r}, [{actual_git!r}, *args])
''')
    git.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")

    def status_count():
        return len(trace.read_text().splitlines()) if trace.exists() else 0

    proof = _basis(floor_cli, parent)
    command_basis = json.loads(_call(floor_cli, parent, "tree", "basis", check))
    basis_end = status_count()
    writer = "independent-reviewer"
    path, _, proposed = _proposed_review(repo, floor_cli, write_call, proof, writer)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
               "tool_use_id": "integration-original-object-status"}
    code, error = hook("PreToolUse", payload, cwd=parent, agent_id=writer)
    assert code == 0, error
    native_admission_end = status_count()
    path.write_text(proposed)
    code, error = hook("PostToolUse", {**payload, "tool_response": {"success": True}}, cwd=parent, agent_id=writer)
    assert code == 0, error
    native_publication_end = status_count()
    _call(floor_cli, parent, "done", ALPHA_ID)
    done_end = status_count()
    facts.tree_paths(parent)

    calls = [json.loads(line) for line in trace.read_text().splitlines()]
    phases = [("basis", calls[:basis_end], 2), ("native admission", calls[basis_end:native_admission_end], 2),
              ("native publication", calls[native_admission_end:native_publication_end], 1),
              ("done admission, audit and completion", calls[native_publication_end:done_end], 3)]
    for phase, phase_calls, least in phases:
        assert len(phase_calls) >= least and all("--no-replace-objects" in call["arguments"]
                                                 for call in phase_calls), (phase, phase_calls)
    assert len(calls[done_end:]) == 1 and "--no-replace-objects" not in calls[-1]["arguments"]
    assert calls[-1]["no_replace_objects"] is None
    assert output.read_text().splitlines() == ["1", assembled]
    node = _show(floor_cli, parent)["nodes"][ALPHA_ID]
    assert node["completion"]["commit"] == assembled == command_basis["basis"]["commit"]
    assert node["completion"]["integration"] == [proof, command_basis]
    run = next(event for event in node["evidence"] if event["kind"] == "run" and event["check"] == check)
    assert run["exit"] == 0 and run["integration"] == command_basis


@pytest.mark.parametrize("advanced", ["child", "parent"])
def test_c46_final_completion_refuses_changed_commit_with_captured_basis(repo, floor_cli, task_tree, monkeypatch,
                                                                        capsys, advanced):
    import runpy

    import tree

    from conftest import FLOOR_DIR

    left, right = task_tree([f"{REVIEW_CHECK}; command: `test -f left.txt && test -f right.txt`"])
    parent = repo.path
    _assemble(repo, left, right)
    proof = _basis(floor_cli, parent)
    initial = _show(floor_cli, parent)
    complete = tree.complete
    audited = []
    checkout = left if advanced == "child" else parent
    previous_head = _head(repo, checkout)

    def advance_after_audit(task_ref, prepared):
        snapshot = _show(floor_cli, parent)
        node = snapshot["nodes"][ALPHA_ID]
        assert node["completion"] is None and not _combines(node)
        audit = node["evidence"][-1]
        assert audit["kind"] == "run" and audit["exit"] == 0 and audit["integration"] == proof
        assert snapshot["revision"] == initial["revision"] + 1
        audited.append(snapshot)
        repo.git("commit", "--allow-empty", "-qm", "advance fixture after command audit", cwd=checkout)
        if advanced == "parent":
            current = _basis(floor_cli, parent)
            assert current["basis"] == {**proof["basis"], "commit": _head(repo, parent)}
            assert current["digest"] != proof["digest"]
        return complete(task_ref, prepared)

    monkeypatch.setattr(tree, "complete", advance_after_audit)
    monkeypatch.chdir(parent)
    cli = runpy.run_path(str(FLOOR_DIR / "pd-floor"))["main"]
    code = cli(["done", ALPHA_ID])
    error = capsys.readouterr().err
    assert len(audited) == 1 and _show(floor_cli, parent) == audited[0]
    assert _head(repo, checkout) != previous_head
    assert code == 1 and all(value in error for value in (ALPHA_ID, CHECK, proof["digest"])), error
    for child in proof["basis"]["children"]:
        assert f"{child['task']} at {child['commit']} version {child['version']}" in error
