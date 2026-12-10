"""Task-tree enrollment, initialization and the singleton boundary."""

import json
import os

import pytest

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR, run


ENROLLMENT_KEY = "pd.floorTaskTree"


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    monkeypatch.setenv("PATH", str(FLOOR_DIR) + os.pathsep + os.environ["PATH"])


def _registry(repo):
    return repo.store_path.with_name("task-trees.json")


def _enable(floor_cli, checkout):
    code, _, error = floor_cli("tree", "enable", cwd=checkout)
    assert code == 0, error


def _init(floor_cli, checkout, path, depth=2):
    return floor_cli("tree", "init", "--max-depth", depth, "--record", path, cwd=checkout)


def _show(floor_cli, checkout):
    code, output, error = floor_cli("tree", "show", cwd=checkout)
    assert code == 0, error
    return json.loads(output)


def test_c1_owner_enrolls_and_hook_initializes_a_shared_root(
        repo, tmp_path, make_record, floor_cli, bash_call, write_call):
    alias = repo.worktree(f"pd/{ALPHA_ID}/task-1")
    registry = _registry(repo)

    code, _, error = floor_cli("tree", "enable", cwd=alias, claudecode=True)
    assert code == 1 and "owner" in error, error
    lookup = run("git", "config", "--local", "--get", ENROLLMENT_KEY, cwd=repo.path, check=False)
    assert lookup.returncode == 1 and not lookup.stdout
    assert not registry.exists()

    _enable(floor_cli, alias)
    assert repo.git("config", "--local", "--get", ENROLLMENT_KEY).strip() == "on"
    assert json.loads(registry.read_text()) == {"format": 1, "roots": {}}
    assert not repo.record_path(ALPHA_ID).exists()
    start = write_call("a.py", "print('premature')\n", repo.path)
    assert start.pre_exit == 2 and not start.ran and ALPHA_ID in start.pre_stderr
    assert "tree init" in start.pre_stderr

    contract = tmp_path / "root.md"
    text = make_record()
    contract.write_text(text)
    result = bash_call("pd-floor tree init --max-depth 2 --record ../root.md", repo.path)
    assert result.pre_exit == 0 and result.ran, result.pre_stderr
    assert result.exit == 0 and result.post_exit == 0, result.stderr + result.post_stderr
    expected = _show(floor_cli, repo.path)
    assert expected == _show(floor_cli, alias)
    assert expected["max_depth"] == 2
    assert set(expected["nodes"]) == {ALPHA_ID}
    assert expected["nodes"][ALPHA_ID]["parent"] is None
    assert expected["nodes"][ALPHA_ID]["record"] == text
    assert expected["nodes"][ALPHA_ID]["completion"] is None
    start = write_call("a.py", "print('canonical record')\n", alias)
    assert start.pre_exit == 0 and start.ran and start.post_exit == 0, start.pre_stderr + start.post_stderr
    accepted = _show(floor_cli, repo.path)

    code, _, error = _init(floor_cli, repo.path, contract, depth=4)
    assert code == 1 and ALPHA_ID in error and "already" in error, error
    _enable(floor_cli, repo.path)
    assert _show(floor_cli, repo.path) == _show(floor_cli, alias) == accepted


def test_c2_missing_or_unreadable_registry_refuses_without_singleton_fallback(
        repo, tmp_path, make_record, floor_cli, write_call):
    text = make_record()
    record_path = repo.record_path(ALPHA_ID)
    record_path.parent.mkdir(parents=True)
    record_path.write_text(text)
    singleton = write_call("a.py", "print('singleton')\n", repo.path)
    assert singleton.pre_exit == 0 and singleton.ran and singleton.post_exit == 0
    code, _, error = floor_cli("done", ALPHA_ID, cwd=repo.path)
    assert code == 0, error
    assert "status: done" in record_path.read_text()

    contract = tmp_path / "root.md"
    contract.write_text(text)
    _enable(floor_cli, repo.path)
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    assert _show(floor_cli, repo.path)["nodes"][ALPHA_ID]["record"] == text

    registry = _registry(repo)
    for unusable in (None, b"{"):
        if unusable is None:
            registry.unlink()
        else:
            registry.write_bytes(unusable)
        write = write_call("a.py", "print('lost managed state')\n", repo.path)
        assert write.pre_exit == 2 and not write.ran, write.pre_stderr
        assert ALPHA_ID in write.pre_stderr and "registry" in write.pre_stderr, write.pre_stderr
        code, _, error = _init(floor_cli, repo.path, contract)
        assert code == 1 and ALPHA_ID in error and "registry" in error, error
        code, _, error = floor_cli("tree", "enable", cwd=repo.path)
        assert code == 1 and "registry" in error, error
        observed = registry.read_bytes() if registry.exists() else None
        assert observed == unusable
        assert (repo.path / "a.py").read_text() == "print('singleton')\n"


def test_c3_invalid_initialization_leaves_the_accepted_registry_intact(repo, tmp_path, make_record, floor_cli):
    contract = tmp_path / "root.md"
    contract.write_text(make_record())
    malformed = tmp_path / "malformed.md"
    malformed.write_text("The file has no frontmatter.\n")
    _enable(floor_cli, repo.path)
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    accepted = _show(floor_cli, repo.path)
    accepted_bytes = _registry(repo).read_bytes()

    invalid = repo.worktree("workitem/invalid-root")
    uninitialized = repo.worktree("workitem/2026-01-02-uninitialized")
    for checkout, path, depth, problem in (
        (invalid, contract, 2, "canonical root"),
        (uninitialized, contract, -1, "max-depth"),
        (uninitialized, malformed, 2, "record"),
    ):
        code, _, error = _init(floor_cli, checkout, path, depth=depth)
        assert code == 1 and problem in error, error
        assert _registry(repo).read_bytes() == accepted_bytes
        assert _show(floor_cli, repo.path) == accepted


def _merge_admission(hook, checkout, operand, call_id):
    return hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": f"git merge {operand}"},
                               "tool_use_id": call_id}, cwd=checkout)


def test_c26_managed_done_and_merge_cannot_reuse_singleton_proof(
        repo, tmp_path, make_record, floor_cli, hook):
    independent_checks = ("review", "qa", "security")
    text = make_record(checks=[f"- {name} ({name}): cases 1" for name in independent_checks])
    record_path = repo.record_path(ALPHA_ID)
    record_path.parent.mkdir(parents=True)
    record_path.write_text(text)
    for check in independent_checks:
        code, _, error = floor_cli("result", ALPHA_ID, check, "pass", cwd=repo.path)
        assert code == 0, error
    code, _, error = floor_cli("done", ALPHA_ID, cwd=repo.path)
    assert code == 0, error
    completed_record = record_path.read_text()
    assert "status: done" in completed_record
    repo.git("add", "--", str(record_path))
    repo.git("commit", "-qm", "complete the singleton")
    head = repo.git("rev-parse", "HEAD").strip()
    base = repo.worktree("main")
    code, error = _merge_admission(hook, base, ALPHA_BRANCH, "singleton-merge")
    assert code == 0, error

    contract = tmp_path / "root.md"
    contract.write_text(text)
    _enable(floor_cli, repo.path)
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    before = _show(floor_cli, repo.path)
    code, _, error = floor_cli("done", ALPHA_ID, cwd=repo.path)
    assert code == 1 and ALPHA_ID in error, error
    code, error = _merge_admission(hook, base, ALPHA_BRANCH, "managed-branch-merge")
    assert code == 2 and ALPHA_ID in error, error
    code, error = _merge_admission(hook, base, head, "managed-oid-merge")
    assert code == 2, error
    after = _show(floor_cli, repo.path)
    assert before == after
    assert after["nodes"][ALPHA_ID]["record"] == text
    assert after["nodes"][ALPHA_ID]["completion"] is None
    assert record_path.read_text() == completed_record


def test_c29_init_rechecks_the_selected_binding_under_the_writer_lock(repo, tmp_path, make_record,
                                                                  floor_cli, monkeypatch):
    from contextlib import contextmanager

    import facts
    import tree

    contract = tmp_path / "root.md"
    contract.write_text(make_record())
    _enable(floor_cli, repo.path)
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    accepted = _show(floor_cli, repo.path)
    accepted_bytes = _registry(repo).read_bytes()
    task_id = "2026-01-02-uninitialized"
    checkout = repo.worktree(f"workitem/{task_id}")
    observe_checkout = facts.checkout
    lock_registry = tree._locked_registry
    writer_locked = False
    observations = []

    @contextmanager
    def observed_lock(directory):
        nonlocal writer_locked
        with lock_registry(directory) as state:
            writer_locked = True
            try:
                yield state
            finally:
                writer_locked = False

    def observe_binding(directory):
        root, branch = observe_checkout(directory)
        observations.append((branch, writer_locked))
        return (root, "workitem/2026-01-03-changed") if writer_locked else (root, branch)

    monkeypatch.setattr(tree, "_locked_registry", observed_lock)
    monkeypatch.setattr(facts, "checkout", observe_binding)
    with pytest.raises(facts.BindingUnreadable, match="binding changed") as refused:
        tree.initialize(checkout, 2, contract)
    assert refused.value.task == task_id
    assert observations[0] == (f"workitem/{task_id}", False)
    assert (f"workitem/{task_id}", True) in observations
    assert _registry(repo).read_bytes() == accepted_bytes
    assert _show(floor_cli, repo.path) == accepted


def test_c30_local_merge_admission_keeps_the_effective_repository(repo, tmp_path, make_record, floor_cli, hook):
    record_path = repo.record_path(ALPHA_ID)
    record_path.parent.mkdir(parents=True)
    record_path.write_text(make_record(checks=[
        f"- {kind} ({kind}): cases 1; command: `true`" for kind in ("review", "qa", "security")
    ]))
    code, _, error = floor_cli("done", ALPHA_ID, cwd=repo.path)
    assert code == 0, error
    linked_base = repo.worktree("main")

    foreign = tmp_path / "foreign"
    foreign.mkdir()
    run("git", "init", "-q", "-b", "main", cwd=foreign)
    run("git", "-c", "user.name=Floor Test", "-c", "user.email=floor@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "initial", cwd=foreign)
    run("git", "branch", ALPHA_BRANCH, cwd=foreign)
    foreign_head = run("git", "rev-parse", "HEAD", cwd=foreign).stdout
    linked_head = repo.git("rev-parse", "HEAD", cwd=linked_base)

    code, error = _merge_admission(hook, linked_base, ALPHA_BRANCH, "local-singleton-admission")
    assert code == 0, error

    def admit_from_task(directory, call_id):
        command = f"git -C ../{directory.name} merge {ALPHA_BRANCH}"
        return hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": command},
                                   "tool_use_id": call_id}, cwd=repo.path)

    code, error = admit_from_task(linked_base, "linked-singleton-admission")
    assert code == 0, error
    code, error = admit_from_task(foreign, "foreign-singleton-admission")
    assert code == 2 and ALPHA_ID in error and "another repository" in error, error

    integration_branch = "workitem/2026-01-03-integration"
    repo.git("branch", integration_branch)
    code, error = _merge_admission(hook, repo.path, integration_branch, "local-integration-admission")
    assert code == 0, error

    run("git", "branch", "-m", "trunk", cwd=foreign)
    foreign_config = foreign / ".claude" / "pd.local.md"
    foreign_config.parent.mkdir()
    foreign_config.write_text("---\nfloor_checks: on\nbase_branch: trunk\n---\n")
    code, error = admit_from_task(foreign, "foreign-different-base-admission")
    assert code == 2 and ALPHA_ID in error and "another repository" in error, error
    assert repo.git("rev-parse", "HEAD", cwd=linked_base) == linked_head
    assert run("git", "rev-parse", "HEAD", cwd=foreign).stdout == foreign_head


def test_verify_r4_managed_init_needs_single_status(repo, tmp_path, make_record, floor_cli):
    _enable(floor_cli, repo.path)
    registry = _registry(repo)
    initial = registry.read_bytes()
    contract = tmp_path / "status-record.md"
    contract.write_text(make_record(status="done", extra_frontmatter=["status: open"]))
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 1 and ALPHA_ID in error and "status" in error, error
    assert registry.read_bytes() == initial

    contract.write_text(make_record())
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    assert _show(floor_cli, repo.path)["nodes"][ALPHA_ID]["record"].count("\nstatus:") == 1


def test_verify_r4_native_proposal_needs_single_status(repo, tmp_path, make_record, floor_cli, write_call, hook):
    _enable(floor_cli, repo.path)
    contract = tmp_path / "status-record.md"
    contract.write_text(make_record())
    code, _, error = _init(floor_cli, repo.path, contract)
    assert code == 0, error
    code, projection, error = floor_cli("tree", "show", "--record", cwd=repo.path)
    assert code == 0, error
    path = repo.record_path(ALPHA_ID)
    refreshed = write_call(path, projection, repo.path, agent_id="reviewer")
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran
    registry = _registry(repo)
    accepted, local = registry.read_bytes(), path.read_bytes()
    proposed = projection.replace("status: open\n", "status: done\nstatus: open\n", 1)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
               "tool_use_id": "duplicate-managed-status"}
    code, error = hook("PreToolUse", payload, cwd=repo.path, agent_id="reviewer")
    assert code == 2 and ALPHA_ID in error and "status" in error, error
    assert registry.read_bytes() == accepted and path.read_bytes() == local
