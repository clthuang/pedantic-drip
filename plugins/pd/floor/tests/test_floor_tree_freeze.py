"""Managed failure rounds and freeze receipts through the Floor entry points."""

import json
import os

import pytest

import record

from conftest import ALPHA_ID


LEFT = f"{ALPHA_ID}/left"
RIGHT = f"{ALPHA_ID}/right"
COMMAND = "mkdir -p .pytest_cache && printf 'ran\\n' >> .pytest_cache/floor-rounds; exit 17"


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def _call(floor_cli, checkout, *args):
    code, output, error = floor_cli(*args, cwd=checkout)
    assert code == 0, error
    return output


def _refused(floor_cli, checkout, *args, match):
    code, _, error = floor_cli(*args, cwd=checkout)
    assert code == 1 and match in error, error


def _show(floor_cli, checkout):
    return json.loads(_call(floor_cli, checkout, "tree", "show"))


def _submit(floor_cli, checkout, tmp_path, operation, *, refusal=None):
    path = tmp_path / "request.json"
    path.write_text(json.dumps(operation))
    if refusal is None:
        _call(floor_cli, checkout, "tree", "apply", path)
    else:
        _refused(floor_cli, checkout, "tree", "apply", path, match=refusal)


@pytest.fixture
def task_tree(repo, tmp_path, make_record, floor_cli):
    def create(*, commandless=False):
        root = tmp_path / "root.md"
        root.write_text(make_record(checks=["- review (review): cases 1"]))
        _call(floor_cli, repo.path, "tree", "enable")
        _call(floor_cli, repo.path, "tree", "init", "--max-depth", 2, "--record", root)
        snapshot = _show(floor_cli, repo.path)
        check = "- review (review): cases 1" if commandless else f"- unit (test): cases 1; command: `{COMMAND}`"
        _submit(floor_cli, repo.path, tmp_path, {
            "operation": "split-down", "source": ALPHA_ID, "target": ALPHA_ID,
            "revision": snapshot["revision"], "reason": "Split the fixture into two responsibilities",
            "children": [{"id": LEFT, "record": make_record(checks=[check])},
                         {"id": RIGHT, "record": make_record()}],
        })
        return repo.worktree(f"floor/{LEFT}"), repo.worktree(f"floor/{RIGHT}")
    return create


def _round(snapshot, task, check):
    return snapshot["nodes"][task]["check_rounds"].get(check, {})


def _pending(snapshot, task, check):
    cap = _round(snapshot, task, check).get("pending_cap")
    assert cap is not None, "the third admitted failure should publish a pending cap"
    assert {key: cap[key] for key in ("task", "check", "round")} == {"task": task, "check": check, "round": 3}
    return cap


def _observed_failure(repo, floor_cli, write_call, checkout, task, number, *, capped=False):
    path = repo.record_path(task, checkout)
    projection = _call(floor_cli, checkout, "tree", "show", "--record")
    refreshed = write_call(path, projection, checkout, agent_id="reviewer")
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran, refreshed.pre_stderr + refreshed.post_stderr
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    proposal = before + heading + body.rstrip("\n") + f"\n- review: fail - fixture round {number}\n" + next_heading + rest
    failure = write_call(path, proposal, checkout, agent_id="reviewer")
    if capped:
        assert failure.pre_exit == 2 and not failure.ran and "cap" in failure.pre_stderr, failure.pre_stderr
    else:
        assert failure.pre_exit == failure.post_exit == 0 and failure.ran, failure.pre_stderr + failure.post_stderr


def _command_cap(floor_cli, checkout):
    for _ in range(3):
        _refused(floor_cli, checkout, "done", LEFT, match="unit: exit 17")
    snapshot = _show(floor_cli, checkout)
    _pending(snapshot, LEFT, "unit")
    return snapshot


def _freeze_commit(repo, checkout, snapshot, task, check_name, **fields):
    cap = _pending(snapshot, task, check_name)
    trailer = {"task": task, "check": check_name, "round": cap["round"], "revision": snapshot["revision"]}
    trailer.update(fields)
    original_tree = repo.git("rev-parse", "HEAD^{tree}", cwd=checkout)
    repo.git("commit", "--allow-empty", "-qm", "Freeze fixture work", "-m",
             "Floor-Tree-Freeze: " + json.dumps(trailer), cwd=checkout)
    assert repo.git("rev-parse", "HEAD^{tree}", cwd=checkout) == original_tree
    return repo.git("rev-parse", "HEAD", cwd=checkout).strip()


def _register(repo, floor_cli, checkout, snapshot, task, check):
    commit = _freeze_commit(repo, checkout, snapshot, task, check)
    receipt = json.loads(_call(floor_cli, checkout, "tree", "freeze", check, commit))
    assert {key: receipt[key] for key in ("task", "check", "round", "revision", "commit")} == {
        "task": task, "check": check, "round": 3, "revision": snapshot["revision"], "commit": commit,
    }
    assert receipt["issued_revision"] == snapshot["revision"] + 1
    return receipt


def _revise(snapshot, make_record, *, task=LEFT, freeze=None):
    proposal = {"operation": "revise", "source": task, "target": task, "revision": snapshot["revision"],
                "reason": "Use the assessed approach", "record": make_record(why="Keep the fixture change focused")}
    if freeze is not None:
        proposal["freeze_commit"] = freeze
    return proposal


@pytest.mark.parametrize("commandless", [False, True], ids=["command", "observed-result"])
def test_c15_third_admitted_failure_publishes_cap_and_closes_next_round(repo, floor_cli, hook, write_call,
                                                                       task_tree, commandless):
    left, _ = task_tree(commandless=commandless)
    check = "review" if commandless else "unit"
    if commandless:
        changed = write_call("a.py", "print('uncommitted fixture work')\n", left, agent_id="executor")
        assert changed.pre_exit == changed.post_exit == 0 and changed.ran, changed.pre_stderr + changed.post_stderr

    for round_number in (1, 2, 3):
        if commandless:
            _observed_failure(repo, floor_cli, write_call, left, LEFT, round_number)
        else:
            _refused(floor_cli, left, "done", LEFT, match="unit: exit 17")
        if round_number == 2:
            second = _round(_show(floor_cli, left), LEFT, check)
            assert second.get("round") == second.get("consecutive_failures") == 2
            assert second.get("pending_cap") is None

    capped = _show(floor_cli, left)
    assert _pending(capped, LEFT, check).get("freeze_commit") is None
    state = _round(capped, LEFT, check)
    assert state["round"] == state["consecutive_failures"] == 3
    events = [event for event in capped["nodes"][LEFT]["evidence"] if event.get("check") == check]
    assert [event["round"] for event in events] == [1, 2, 3]
    if commandless:
        assert [(event["writer"], event["verdict"]) for event in events] == [("reviewer", "fail")] * 3
        _observed_failure(repo, floor_cli, write_call, left, LEFT, 4, capped=True)
    else:
        assert [event["exit"] for event in events] == [17, 17, 17]
    _refused(floor_cli, left, "done", LEFT, match="cap")
    if not commandless:
        assert (left / ".pytest_cache" / "floor-rounds").read_text().splitlines() == ["ran"] * 3

    for tool, tool_input in (
        ("Write", {"file_path": str(left / "a.py"), "content": "pass\n"}),
        ("Bash", {"command": "git commit -m 'ordinary fixture commit'"}),
    ):
        code, error = hook("PreToolUse", {"tool_name": tool, "tool_input": tool_input, "tool_use_id": f"cap-{tool}"},
                           cwd=left, agent_id="executor")
        assert code == 2 and LEFT in error and "cap" in error, error
    _refused(floor_cli, left, "log", LEFT, "assessment", "free-form fixture assessment", match="cap")
    assert _show(floor_cli, left) == capped


def test_c16_registered_freeze_is_assessed_then_consumed_once(repo, floor_cli, task_tree, make_record, tmp_path):
    left, _ = task_tree()
    pending = _command_cap(floor_cli, left)
    receipt = _register(repo, floor_cli, left, pending, LEFT, "unit")
    registered = _show(floor_cli, left)
    assert registered["revision"] == receipt["issued_revision"]
    assert _pending(registered, LEFT, "unit")["freeze_commit"] == receipt["commit"]

    assessed = []

    def assessor(issued):
        assessed.append(issued)
        return _revise(registered, make_record, freeze=issued["commit"])

    proposal = assessor(receipt)
    assert assessed == [receipt]
    _submit(floor_cli, left, tmp_path, proposal)
    applied = _show(floor_cli, left)
    state = _round(applied, LEFT, "unit")
    assert applied["revision"] == registered["revision"] + 1 and state["pending_cap"] is None
    assert state["freeze_receipts"][-1] == {**receipt, "consumed_revision": applied["revision"]}
    decision = record.parse(applied["nodes"][LEFT]["record"]).log[-1].text
    assert all(part in decision for part in (receipt["commit"], LEFT, "unit", "round 3", f"revision {receipt['revision']}"))
    _submit(floor_cli, left, tmp_path, {**proposal, "revision": applied["revision"]}, refusal="already consumed")
    assert _show(floor_cli, left) == applied


def test_c17_register_refuses_ordinary_commit_and_wrong_trailer(repo, floor_cli, task_tree):
    left, _ = task_tree()
    pending = _command_cap(floor_cli, left)
    ordinary = repo.git("rev-parse", "HEAD", cwd=left).strip()
    _refused(floor_cli, left, "tree", "freeze", "unit", ordinary, match="Floor-Tree-Freeze")
    for wrong in ({"check": "other"}, {"revision": pending["revision"] + 1}):
        commit = _freeze_commit(repo, left, pending, LEFT, "unit", **wrong)
        _refused(floor_cli, left, "tree", "freeze", "unit", commit, match="Floor-Tree-Freeze")
        assert _show(floor_cli, left) == pending


@pytest.mark.parametrize("change", ["head", "revision"])
def test_c17_refuses_issued_freeze_after_bound_state_changes(repo, floor_cli, task_tree, make_record, tmp_path, change):
    left, right = task_tree()
    issued = _register(repo, floor_cli, left, _command_cap(floor_cli, left), LEFT, "unit")
    if change == "head":
        repo.git("commit", "--allow-empty", "-qm", "advance the fixture head", cwd=left)
    else:
        _submit(floor_cli, right, tmp_path, _revise(_show(floor_cli, right), make_record, task=RIGHT))
    before = _show(floor_cli, left)
    _submit(floor_cli, left, tmp_path, _revise(before, make_record, freeze=issued["commit"]), refusal=f"stale freeze {change}")
    assert _show(floor_cli, left) == before and _pending(before, LEFT, "unit")["freeze_commit"] == issued["commit"]


def test_c17_sibling_cannot_consume_affected_parents_cap(repo, floor_cli, write_call, task_tree, make_record, tmp_path):
    left, right = task_tree()
    for number in (1, 2, 3):
        _observed_failure(repo, floor_cli, write_call, repo.path, ALPHA_ID, number)
    pending = _show(floor_cli, repo.path)
    issued = _register(repo, floor_cli, repo.path, pending, ALPHA_ID, "review")
    before = _show(floor_cli, right)
    proposal = _revise(before, make_record, task=LEFT, freeze=issued["commit"])
    proposal.update(operation="redesign", target=ALPHA_ID)
    _submit(floor_cli, left, tmp_path, proposal, refusal="capped task must be the source")
    assert _show(floor_cli, right) == before and _pending(before, ALPHA_ID, "review")["freeze_commit"] == issued["commit"]


FREEZE_PUBLICATION_FAILURE = """
import runpy
import sys
from pathlib import Path

cli, registry, *args = sys.argv[1:]
sys.path.insert(0, str(Path(cli).parent))
import tree

publish = tree._publish

def fail_registry(path, document):
    if path == Path(registry):
        raise OSError('fixture freeze publication paused')
    return publish(path, document)

tree._publish = fail_registry
sys.argv = [cli, *args]
runpy.run_path(cli, run_name='__main__')
"""


@pytest.mark.parametrize("interrupt", [False, True], ids=["create", "recover"])
def test_c36_installed_freeze_creation_preserves_staged_and_unstaged_work(repo, floor_cli, write_call,
                                                                         task_tree, hook, bash_call, make_record,
                                                                         tmp_path, interrupt):
    import shlex
    import sys
    from pathlib import Path

    from conftest import FLOOR_DIR, run

    left, right = task_tree(commandless=True)
    sibling_contract = _revise(_show(floor_cli, right), make_record, task=RIGHT)
    sibling_contract["record"] = make_record(checks=["- review (review): cases 1"])
    _submit(floor_cli, right, tmp_path, sibling_contract)
    source = left / "a.py"
    source.write_text("print('staged fixture source')\n")
    repo.git("add", "--", "a.py", cwd=left)
    source.write_text("print('unstaged fixture source')\n")
    for checkout, task in ((left, LEFT), (right, RIGHT)):
        for number in (1, 2, 3):
            _observed_failure(repo, floor_cli, write_call, checkout, task, number)

    snapshot = _show(floor_cli, left)
    head = repo.git("rev-parse", "HEAD", cwd=left).strip()
    committed_tree = repo.git("rev-parse", "HEAD^{tree}", cwd=left)
    index = Path(repo.git("rev-parse", "--path-format=absolute", "--git-path", "index", cwd=left).strip())
    staged, unstaged = index.read_bytes(), source.read_bytes()
    cli = FLOOR_DIR / "pd-floor"

    def branch_heads():
        return repo.git("rev-parse", f"refs/heads/floor/{LEFT}", f"refs/heads/floor/{RIGHT}", cwd=left).splitlines()

    assert branch_heads() == [head, head] and _show(floor_cli, right) == snapshot

    def create_args(expected_head, revision):
        return ["tree", "freeze", "review", "--create", "--task", LEFT,
                "--head", expected_head, "--revision", str(revision)]

    def command(args):
        return shlex.join([str(cli), *args])

    for checkout, expected_head, revision, diagnostic in (
        (right, head, snapshot["revision"], "task"),
        (left, "0" * len(head), snapshot["revision"], "head"),
        (left, head, snapshot["revision"] + 1, "revision"),
    ):
        result = bash_call(command(create_args(expected_head, revision)), checkout, agent_id="assessor")
        assert result.pre_exit == 0 and result.ran and result.exit == 1 and result.post_exit == 0
        assert LEFT in result.stderr and diagnostic in result.stderr, result.stderr
        if checkout == right:
            assert RIGHT in result.stderr, result.stderr
        assert branch_heads() == [head, head]
        assert _show(floor_cli, left) == snapshot
        assert index.read_bytes() == staged and source.read_bytes() == unstaged

    _pending(snapshot, LEFT, "review")
    _pending(snapshot, RIGHT, "review")
    ordinary = {"tool_name": "Bash", "tool_input": {"command": "git commit -m 'ordinary fixture commit'"},
                "tool_use_id": "cap-ordinary-commit"}
    code, error = hook("PreToolUse", ordinary, cwd=left, agent_id="assessor")
    assert code == 2 and "cap" in error, error

    args = create_args(head, snapshot["revision"])
    if interrupt:
        payload = {"tool_name": "Bash", "tool_input": {"command": command(args)}, "tool_use_id": "freeze-recovery"}
        code, error = hook("PreToolUse", payload, cwd=left, agent_id="assessor")
        assert code == 0, error
        attempted = run(sys.executable, "-B", "-c", FREEZE_PUBLICATION_FAILURE, str(cli),
                        str(repo.store_path.with_name("task-trees.json")), *args, cwd=left,
                        env={**hook.env(), "CLAUDECODE": "1"}, check=False)
        assert attempted.returncode == 1 and "fixture freeze publication paused" in attempted.stderr, attempted.stderr
        code, error = hook("PostToolUseFailure", payload, cwd=left, agent_id="assessor")
        assert code == 0, error
        assert _show(floor_cli, left) == snapshot
        commit = repo.git("rev-parse", "HEAD", cwd=left).strip()
        assert commit != head
        result = bash_call(command(["tree", "freeze", "review", commit]), left, agent_id="assessor")
    else:
        result = bash_call(command(args), left, agent_id="assessor")
    assert result.pre_exit == result.exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.stderr
    receipt = json.loads(result.stdout)
    advanced = repo.git("rev-parse", "HEAD", cwd=left).strip()
    assert receipt["commit"] == advanced != head
    assert branch_heads() == [advanced, head]
    assert repo.git("rev-list", "--parents", "-n", "1", advanced, cwd=left).split() == [advanced, head]
    assert repo.git("rev-parse", "HEAD^{tree}", cwd=left) == committed_tree
    assert index.read_bytes() == staged and source.read_bytes() == unstaged
    after = _show(floor_cli, left)
    assert after["revision"] == receipt["issued_revision"] == snapshot["revision"] + 1
    assert _pending(after, LEFT, "review")["freeze_commit"] == advanced
    assert after["nodes"][RIGHT] == snapshot["nodes"][RIGHT]


def _command_contract(floor_cli, checkout, make_record, tmp_path, command):
    proposal = _revise(_show(floor_cli, checkout), make_record)
    proposal["record"] = make_record(checks=[f"- unit (test): cases 1; command: `{command}`"])
    _submit(floor_cli, checkout, tmp_path, proposal)


WAITING_DONE = """
import fcntl
import os
import runpy
import sys
from pathlib import Path

cli, registry_lock, waiting, task = sys.argv[1:]
flock = fcntl.flock
registry = Path(registry_lock).stat()

def report_contention(file, operation):
    fd = file if isinstance(file, int) else file.fileno()
    if operation == fcntl.LOCK_EX and not os.path.samestat(os.fstat(fd), registry):
        try:
            return flock(file, operation | fcntl.LOCK_NB)
        except BlockingIOError:
            Path(waiting).touch()
    return flock(file, operation)

fcntl.flock = report_contention
sys.argv = [cli, 'done', task]
runpy.run_path(cli, run_name='__main__')
"""


def test_c37_concurrent_done_starts_only_one_final_command(repo, floor_cli, task_tree, make_record, tmp_path):
    import shlex
    import subprocess
    import sys
    import time

    from conftest import FLOOR_DIR

    left, right = task_tree()
    starts = tmp_path / "starts"
    pause = tmp_path / "pause"
    release = tmp_path / "release"
    waiting = tmp_path / "waiting"
    command = (f"printf 'ran\\n' >> {shlex.quote(str(starts))}; "
               f"if test -e {shlex.quote(str(pause))}; then "
               f"while ! test -e {shlex.quote(str(release))}; do sleep 0.02; done; fi; exit 17")
    _command_contract(floor_cli, left, make_record, tmp_path, command)
    for _ in range(2):
        _refused(floor_cli, left, "done", LEFT, match="unit: exit 17")
    pause.touch()

    def await_condition(condition):
        deadline = time.monotonic() + 20
        while not condition():
            assert time.monotonic() < deadline, "fixture did not reach the expected handshake"
            time.sleep(0.02)

    def launch(args, checkout):
        process = subprocess.Popen(args, cwd=checkout, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        processes.append(process)
        return process

    def start_count():
        return len(starts.read_text().splitlines())

    cli = str(FLOOR_DIR / "pd-floor")
    registry_lock = str(repo.store_path.with_name("facts.jsonl.lock"))
    processes = []
    try:
        first = launch([cli, "done", LEFT], left)
        await_condition(lambda: start_count() == 3)
        second = launch([sys.executable, "-B", "-c", WAITING_DONE, cli, registry_lock, str(waiting), LEFT], left)
        await_condition(lambda: waiting.exists() or start_count() > 3)
        sibling = launch([cli, "done", RIGHT], right)
        _, sibling_error = sibling.communicate(timeout=20)
        assert sibling.returncode == 0, sibling_error
        release.touch()
        _, first_error = first.communicate(timeout=20)
        _, second_error = second.communicate(timeout=20)
    finally:
        release.touch()
        for process in processes:
            if process.poll() is None:
                try:
                    process.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.communicate()

    assert start_count() == 3, "a second done invocation started the final command again"
    assert first.returncode == 1 and "unit: exit 17" in first_error, first_error
    assert second.returncode == 1 and "cap" in second_error, second_error
    capped = _show(floor_cli, left)
    _pending(capped, LEFT, "unit")
    assert capped["nodes"][RIGHT]["completion"] is not None
    _refused(floor_cli, left, "done", LEFT, match="cap")
    assert start_count() == 3 and _show(floor_cli, left) == capped


def test_c38_native_pre_refuses_complete_batch_crossing_cap(repo, floor_cli, write_call, hook, task_tree,
                                                            make_record, tmp_path):
    left, right = task_tree(commandless=True)
    work = write_call("a.py", "print('executor fixture work')\n", left, agent_id="executor")
    assert work.pre_exit == work.post_exit == 0 and work.ran, work.pre_stderr + work.post_stderr
    for number in (1, 2):
        _observed_failure(repo, floor_cli, write_call, left, LEFT, number)

    path = repo.record_path(LEFT, left)
    projection = _call(floor_cli, left, "tree", "show", "--record")
    refreshed = write_call(path, projection, left, agent_id="reviewer")
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran, refreshed.pre_stderr + refreshed.post_stderr
    before, heading, results = projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    batch = "\n- review: fail - third fixture result\n- review: fail - later fixture result\n"
    proposal = before + heading + body.rstrip("\n") + batch + next_heading + rest
    ledger = repo.store_path.with_name("task-trees.json")
    old_projection, old_registry = path.read_bytes(), ledger.read_bytes()
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposal},
               "tool_use_id": "batch-crossing-its-cap"}

    code, error = hook("PreToolUse", payload, cwd=left, agent_id="reviewer")
    assert code == 2 and LEFT in error and "cap" in error, error
    assert path.read_bytes() == old_projection and ledger.read_bytes() == old_registry

    noncounting = {**payload, "tool_use_id": "executor-batch"}
    code, error = hook("PreToolUse", noncounting, cwd=left, agent_id="executor")
    assert code == 0, error
    code, error = hook("PostToolUseFailure", noncounting, cwd=left, agent_id="executor")
    assert code == 0 and path.read_bytes() == old_projection and ledger.read_bytes() == old_registry, error

    initial = _show(floor_cli, left)
    _observed_failure(repo, floor_cli, write_call, left, LEFT, 3)
    capped = _show(floor_cli, left)
    _pending(capped, LEFT, "review")
    assert capped["revision"] == initial["revision"] + 1
    recorded = capped["nodes"][LEFT]["evidence"][-1]
    assert (recorded["writer"], recorded["verdict"], recorded["round"]) == ("reviewer", "fail", 3)

    sibling_contract = _revise(capped, make_record, task=RIGHT)
    sibling_contract["record"] = make_record(checks=["- review (review): cases 1"])
    _submit(floor_cli, right, tmp_path, sibling_contract)
    _observed_failure(repo, floor_cli, write_call, right, RIGHT, 1)
    before_batch = _show(floor_cli, right)
    assert _round(before_batch, RIGHT, "review")["round"] == 1
    sibling_projection = _call(floor_cli, right, "tree", "show", "--record")
    sibling_record = repo.record_path(RIGHT, right)
    refreshed = write_call(sibling_record, sibling_projection, right, agent_id="reviewer")
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran, refreshed.pre_stderr + refreshed.post_stderr
    before, heading, results = sibling_projection.partition("## Results\n")
    body, next_heading, rest = results.partition("\n## ")
    assert heading and next_heading
    valid_batch = "\n- review: fail - second fixture result\n- review: fail - third fixture result\n"
    proposal = before + heading + body.rstrip("\n") + valid_batch + next_heading + rest
    accepted = write_call(sibling_record, proposal, right, agent_id="reviewer")
    assert accepted.pre_exit == accepted.post_exit == 0 and accepted.ran, accepted.pre_stderr + accepted.post_stderr
    after_batch = _show(floor_cli, right)
    assert after_batch["revision"] == before_batch["revision"] + 1
    _pending(after_batch, RIGHT, "review")
    evidence_start = len(before_batch["nodes"][RIGHT]["evidence"])
    added = after_batch["nodes"][RIGHT]["evidence"][evidence_start:]
    assert [(item["writer"], item["verdict"], item["round"]) for item in added] == [
        ("reviewer", "fail", 2), ("reviewer", "fail", 3),
    ]


def test_c39_current_failed_command_archives_completion_and_reopens_leaf(repo, floor_cli, task_tree, make_record,
                                                                          tmp_path):
    import shlex

    left, _ = task_tree()
    fails = tmp_path / "fail-command"
    starts = tmp_path / "command-starts"
    command = f"printf 'ran\\n' >> {shlex.quote(str(starts))} && test ! -e {shlex.quote(str(fails))}"
    _command_contract(floor_cli, left, make_record, tmp_path, command)
    _call(floor_cli, left, "done", LEFT)
    completed = _show(floor_cli, left)
    previous = completed["nodes"][LEFT]
    head = repo.git("rev-parse", "HEAD", cwd=left).strip()
    assert previous["completion"]["commit"] == head

    fails.touch()
    _refused(floor_cli, left, "done", LEFT, match="unit: exit 1")
    reopened = _show(floor_cli, left)
    node = reopened["nodes"][LEFT]
    assert reopened["revision"] == completed["revision"] + 1
    assert node["completion"] is None and record.parse(node["record"]).status == "open"
    assert node["prior_completions"][-1] == previous["completion"]
    assert node["prior_records"][-1] == previous["record"] and node["record_version"] == previous["record_version"] + 1
    assert reopened["nodes"][RIGHT] == completed["nodes"][RIGHT]
    failed = node["evidence"][-1]
    assert (failed["kind"], failed["check"], failed["exit"], failed["round"], failed["commit"]) == ("run", "unit", 1, 2, head)
    assert failed["work_version"] == previous["work_version"]

    fails.unlink()
    _call(floor_cli, left, "done", LEFT)
    assert starts.read_text().splitlines() == ["ran"] * 3
    restored = _show(floor_cli, left)["nodes"][LEFT]
    passed = restored["evidence"][-1]
    assert (passed["kind"], passed["check"], passed["exit"], passed["round"], passed["commit"]) == ("run", "unit", 0, 3, head)
    assert passed["work_version"] == node["work_version"] and repo.git("rev-parse", "HEAD", cwd=left).strip() == head
    assert record.parse(restored["record"]).status == "done"
    assert restored["completion"] == {"commit": head, "work_version": restored["work_version"], "version": 2}
    assert restored["prior_completions"] == node["prior_completions"]
