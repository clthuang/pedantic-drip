"""Managed merge admission and ancestor invalidation in disposable Git worktrees."""

import json
import os
import shlex
import shutil

import pytest

import record

from conftest import ALPHA_BRANCH, ALPHA_ID, run


LEFT = f"{ALPHA_ID}/left"
RIGHT = f"{ALPHA_ID}/right"
LEAF = f"{ALPHA_ID}/leaf"
PEER = f"{ALPHA_ID}/peer"
SECOND_ROOT = "2026-01-02-beta"
MERGE_CHECKS = ["- root-review (review): cases 1",
                "- root-qa (qa): cases 1; command: `true`",
                "- root-security (security): cases 1; command: `true`"]


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def _cli(floor_cli, checkout, *args):
    code, out, error = floor_cli(*args, cwd=checkout)
    assert code == 0, error
    return out


def _snapshot(floor_cli, checkout):
    return json.loads(_cli(floor_cli, checkout, "tree", "show"))


def _head(repo, checkout):
    return repo.git("rev-parse", "HEAD", cwd=checkout).strip()


def _observe(write_call, checkout, path, content, writer):
    result = write_call(path, content, checkout, agent_id=writer)
    assert result.pre_exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr


def _apply(floor_cli, checkout, tmp_path, *, source, target, operation, **inputs):
    revision = _snapshot(floor_cli, checkout)["revision"]
    request = tmp_path / "tree-operation.json"
    request.write_text(json.dumps({"revision": revision, "source": source, "target": target,
                                   "operation": operation, "reason": "Change fixture responsibilities", **inputs}))
    _cli(floor_cli, checkout, "tree", "apply", request)


def _init(floor_cli, checkout, tmp_path, task, canonical):
    contract = tmp_path / f"{task}.md"
    contract.write_text(canonical)
    _cli(floor_cli, checkout, "tree", "init", "--max-depth", 2, "--record", contract)


def _commit_work(repo, checkout, path):
    repo.git("add", "--", path, cwd=checkout)
    repo.git("commit", "-qm", "Commit fixture work", cwd=checkout)


def _assemble(repo, checkout, *child_checkouts):
    for child in child_checkouts:
        repo.git("merge", "--no-edit", _head(repo, child), cwd=checkout)


def _finish_root(floor_cli, checkout, task=ALPHA_ID):
    _cli(floor_cli, checkout, "result", task, "root-review", "pass", "Independently reviewed this fixture commit")
    _cli(floor_cli, checkout, "done", task)


def _integration(*paths):
    command = " && ".join(f"test -f {path}" for path in paths)
    return f"- combine-work (integration): cases 1; command: `{command}`"


@pytest.fixture
def completed_tree(repo, floor_cli, write_call, make_record, tmp_path):
    def setup(*, children=False, nested=False, security=True, review_left=False):
        checks = list(MERGE_CHECKS if security else MERGE_CHECKS[:-1])
        if children:
            checks.append(_integration("left.txt", "right.txt"))
        _cli(floor_cli, repo.path, "tree", "enable")
        _init(floor_cli, repo.path, tmp_path, ALPHA_ID, make_record(checks=checks))
        checkouts = {}

        def split(parent, contracts):
            _apply(floor_cli, checkouts.get(parent, repo.path), tmp_path, source=parent, target=parent,
                   operation="split-down", children=[{"id": task, "record": text} for task, text in contracts])
            checkouts.update({task: repo.worktree(f"floor/{task}") for task, _ in contracts})

        def finish_part(task):
            checkout = checkouts[task]
            slug = task.rpartition("/")[2]
            path = f"{slug}.txt"
            _observe(write_call, checkout, path, f"Fixture work for {slug}\n", f"{slug}-executor")
            _commit_work(repo, checkout, path)
            if review_left and task == LEFT:
                _cli(floor_cli, checkout, "result", task, "child-review", "pass", "Owner reviewed the current child")
            _cli(floor_cli, checkout, "done", task)

        if children:
            left = make_record(checks=[_integration("leaf.txt", "peer.txt")]) if nested else make_record()
            if review_left:
                left = make_record(checks=["- child-review (review): cases 1"])
            split(ALPHA_ID, [(LEFT, left), (RIGHT, make_record())])
            if nested:
                split(LEFT, [(LEAF, make_record()), (PEER, make_record())])
                finish_part(LEAF)
                finish_part(PEER)
                _assemble(repo, checkouts[LEFT], checkouts[LEAF], checkouts[PEER])
            finish_part(LEFT)
            finish_part(RIGHT)
            _assemble(repo, repo.path, checkouts[LEFT], checkouts[RIGHT])
        else:
            _observe(write_call, repo.path, "root.txt", "Root fixture work\n", "root-executor")
            _commit_work(repo, repo.path, "root.txt")
        _finish_root(floor_cli, repo.path)
        return checkouts
    return setup


def _combines(node):
    return [entry.text for entry in record.parse(node["record"]).log if entry.kind == "combine"]


def _local(operand):
    return f"git --no-replace-objects merge --ff-only {operand}"


def _merge_payload(command, call_id):
    return {"tool_name": "Bash", "tool_input": {"command": command}, "tool_use_id": call_id}


def _admit(hook, checkout, command, call_id):
    return hook("PreToolUse", _merge_payload(command, call_id), cwd=checkout)


@pytest.mark.parametrize("change", ["source-edit", "reopen", "ancestor-redesign", "replacement", "add-siblings"])
def test_c21_changed_descendant_reopens_affected_ancestors(repo, floor_cli, write_call, make_record, completed_tree,
                                                         tmp_path, change):
    checkouts = completed_tree(children=True, nested=True)
    snapshot = _snapshot(floor_cli, repo.path)
    before = snapshot["nodes"]
    assert all(node["completion"] and record.parse(node["record"]).status == "done" for node in before.values())
    assert _combines(before[ALPHA_ID]) and _combines(before[LEFT])
    leaf = checkouts[LEAF]
    affected = [ALPHA_ID, LEFT, LEAF]

    if change == "source-edit":
        _observe(write_call, leaf, "leaf.txt", "Changed leaf fixture work\n", "leaf-executor")
    elif change == "reopen":
        projection = _cli(floor_cli, leaf, "tree", "show", "--record")
        path = repo.record_path(LEAF, leaf)
        _observe(write_call, leaf, path, projection, "leaf-executor")
        _observe(write_call, leaf, path, record.set_status(projection, "open"), "leaf-executor")
    elif change == "ancestor-redesign":
        _apply(floor_cli, leaf, tmp_path, source=LEAF, target=LEFT, operation="redesign",
               record=make_record(why="Revised parent fixture work", checks=[_integration("leaf.txt", "peer.txt")]))
        affected = [ALPHA_ID, LEFT]
    elif change == "replacement":
        _apply(floor_cli, leaf, tmp_path, source=LEAF, target=LEAF, operation="supersede",
               replacement={"id": f"{ALPHA_ID}/new-leaf", "record": make_record()})
    else:
        _apply(floor_cli, leaf, tmp_path, source=LEAF, target=LEFT, operation="split-sideways",
               children=[{"id": f"{ALPHA_ID}/{slug}", "record": make_record()} for slug in ("new-first", "new-second")])
        affected = [ALPHA_ID, LEFT]

    changed = _snapshot(floor_cli, repo.path)
    assert changed["revision"] == snapshot["revision"] + 1
    after = changed["nodes"]
    for task in affected:
        assert after[task]["completion"] is None and record.parse(after[task]["record"]).status == "open"
        assert after[task]["prior_completions"][-1] == before[task]["completion"]
        assert before[task]["record"] in after[task]["prior_records"]
        assert _combines(after[task]) == _combines(before[task])
    for task in set(before) - set(affected):
        assert after[task] == before[task]
    if change == "replacement":
        assert after[LEAF]["replaced_by"] == f"{ALPHA_ID}/new-leaf"
        assert after[f"{ALPHA_ID}/new-leaf"]["parent"] == LEFT
    if change == "add-siblings":
        for slug in ("new-first", "new-second"):
            new = after[f"{ALPHA_ID}/{slug}"]
            assert new["parent"] == LEFT and new["completion"] is None


def test_c22_local_merge_uses_the_proved_oid_after_root_ref_advance(repo, floor_cli, write_call, make_record,
                                                                  completed_tree, hook, tmp_path):
    checkouts = completed_tree(children=True)
    old = _head(repo, repo.path)
    base = repo.worktree("main")
    base_before = _head(repo, base)
    complete = _snapshot(floor_cli, repo.path)["nodes"][ALPHA_ID]["completion"]
    assert complete["commit"] == old
    left = checkouts[LEFT]
    _observe(write_call, left, "left.txt", "Fresh fixture work\n", "left-executor")
    stale, reason = _admit(hook, base, _local(old), "stale-root-proof")
    assert stale == 2, reason
    assert _head(repo, base) == base_before

    _commit_work(repo, left, "left.txt")
    _cli(floor_cli, left, "done", LEFT)
    _assemble(repo, repo.path, left)
    _finish_root(floor_cli, repo.path)
    proved = _head(repo, repo.path)
    root = _snapshot(floor_cli, repo.path)["nodes"][ALPHA_ID]
    assert proved != old and root["completion"]["commit"] == proved
    assert root["prior_completions"][-1] == complete
    fresh, error = _admit(hook, base, _local(proved), "current-root-proof")
    assert fresh == 0, error
    assert ALPHA_ID in reason and "completion" in reason

    repo.git("tag", "fixture-root-tag", proved)
    alias = f"pd/{ALPHA_ID}/task-1"
    repo.git("branch", alias, proved)
    refused = {"branch": ALPHA_BRANCH, "tag": "fixture-root-tag", "unproved-oid": base_before,
               "child-branch": f"floor/{LEFT}", "child-oid": _head(repo, left), "task-alias": alias}
    for kind, operand in refused.items():
        code, error = _admit(hook, base, _local(operand), f"refuse-{kind}")
        assert code == 2, (kind, error)
    assert _head(repo, base) == base_before

    repo.git("branch", f"workitem/{SECOND_ROOT}", proved)
    second = repo.worktree(f"workitem/{SECOND_ROOT}")
    _init(floor_cli, second, tmp_path, SECOND_ROOT, make_record(checks=MERGE_CHECKS))
    _finish_root(floor_cli, second, SECOND_ROOT)
    assert _snapshot(floor_cli, second)["nodes"][SECOND_ROOT]["completion"]["commit"] == proved
    code, error = _admit(hook, base, _local(proved), "ambiguous-roots")
    assert code == 2 and "ambiguous" in error, error
    assert _head(repo, base) == base_before
    repo.git("commit", "--allow-empty", "-qm", "Advance the second fixture root", cwd=second)

    command = _local(proved)
    payload = _merge_payload(command, "execute-current-root-proof")
    code, error = hook("PreToolUse", payload, cwd=base)
    assert code == 0, error
    (repo.path / "after-admission.txt").write_text("Later fixture work\n")
    _commit_work(repo, repo.path, "after-admission.txt")
    advanced = _head(repo, repo.path)
    assert advanced != proved

    actual_git = shutil.which("git")
    assert actual_git is not None
    witness = tmp_path / "approved-git-argv.txt"
    bin_dir = tmp_path / "observe-approved-git"
    bin_dir.mkdir()
    git = bin_dir / "git"
    git.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > {shlex.quote(str(witness))}\nexec {shlex.quote(actual_git)} "$@"\n')
    git.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
    merged = run("bash", "-c", command, cwd=base, env=env, check=False)
    assert merged.returncode == 0, merged.stderr
    assert witness.read_text().splitlines() == ["--no-replace-objects", "merge", "--ff-only", proved]
    assert _head(repo, base) == proved and not (base / "after-admission.txt").exists()
    assert _head(repo, repo.path) == advanced
    code, error = hook("PostToolUse", {**payload, "tool_response": {"exit_code": 0}}, cwd=base)
    assert code == 0, error


def test_c23_github_merge_requires_named_root_and_current_expected_head(repo, home, floor_cli, completed_tree,
                                                                       fake_gh, bash_call, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    base_head = _head(repo, base)
    command = f"gh pr merge {ALPHA_BRANCH} --match-head-commit {proved}"
    called = home.path / "gh-ran"

    for label, checkout, unapproved in (
        ("missing-head", base, f"gh pr merge {ALPHA_BRANCH}"),
        ("wrong-head", base, f"gh pr merge {ALPHA_BRANCH} --match-head-commit {base_head}"),
        ("missing-root", repo.path, f"gh pr merge --match-head-commit {proved}"),
    ):
        code, error = _admit(hook, checkout, unapproved, label)
        assert code == 2, (label, error)
    assert not called.exists()

    result = bash_call(command, base)
    assert result.pre_exit == result.exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr
    expected = f"pr merge {ALPHA_BRANCH} --match-head-commit {proved}\n"
    assert called.read_text() == expected and _head(repo, base) == base_head


def test_c23_github_merge_refuses_a_stale_checked_child_at_the_same_root_head(repo, home, floor_cli, completed_tree,
                                                                            fake_gh, hook):
    checkouts = completed_tree(children=True)
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    before = _snapshot(floor_cli, repo.path)
    assert before["nodes"][ALPHA_ID]["completion"]["commit"] == proved
    child = checkouts[LEFT]
    original_child = _head(repo, child)
    repo.git("commit", "--allow-empty", "-qm", "Advance the checked fixture child", cwd=child)
    assert _head(repo, child) != original_child
    assert _head(repo, repo.path) == proved and _snapshot(floor_cli, repo.path) == before

    command = f"gh pr merge {ALPHA_BRANCH} --match-head-commit {proved}"
    code, error = _admit(hook, base, command, "stale-github-descendant")
    assert code == 2 and ALPHA_ID in error and LEFT in error and "canonical head" in error, error
    assert not (home.path / "gh-ran").exists()
    assert _snapshot(floor_cli, repo.path) == before


def test_c23_completed_root_without_security_refuses_github_merge(repo, home, floor_cli, completed_tree, fake_gh, hook):
    completed_tree(security=False)
    proved = _head(repo, repo.path)
    assert _snapshot(floor_cli, repo.path)["nodes"][ALPHA_ID]["completion"]["commit"] == proved
    base = repo.worktree("main")
    code, error = _admit(hook, base, f"gh pr merge {ALPHA_BRANCH} --match-head-commit {proved}", "github-no-security")
    assert code == 2 and "security" in error, error
    assert not (home.path / "gh-ran").exists()


def test_c47_local_merge_requires_one_operand_and_its_own_original_object_global(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    base_before = _head(repo, base)
    git = f"git -C ../{base.name}"
    merge = f"{git} --no-replace-objects merge --ff-only"
    one_commit = "one full commit OID"
    original_objects = "--no-replace-objects before merge"
    unapproved = {
        "zero-operands": (merge, one_commit),
        "missing-global": (f"{git} merge {proved}", original_objects),
        "misplaced-global": (f"{git} merge --no-replace-objects {proved}", original_objects),
        "global-on-status": (f"git --no-replace-objects status && {git} merge {proved}", original_objects),
        "additional-oid": (f"{merge} {proved} {proved}", one_commit),
        "additional-base-name": (f"{merge} {proved} main", one_commit),
    }
    for label, (command, reason) in unapproved.items():
        code, error = _admit(hook, repo.path, command, label)
        assert code == 2 and reason in error, (label, error)
    code, error = _admit(hook, repo.path, f"{merge} {proved}", "original-object-local-merge")
    assert code == 0, error
    assert _head(repo, base) == base_before


def test_c48_linked_destination_uses_its_own_configured_base(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    repo.git("branch", "release", "main")
    destination = repo.worktree("release")
    assembly = repo.worktree("main")
    (destination / ".claude/pd.local.md").write_text("---\nfloor_checks: on\nbase_branch: release\n---\n")
    (assembly / ".claude/pd.local.md").write_text("---\nfloor_checks: on\nbase_branch: assembly-base\n---\n")
    destination_before, assembly_before = _head(repo, destination), _head(repo, assembly)
    assert destination_before != proved

    local_base = f"git -C ../{destination.name} --no-replace-objects merge --ff-only"
    code, error = _admit(hook, repo.path, f"{local_base} {destination_before}", "linked-destination-unproved")
    assert code == 2, error
    code, error = _admit(hook, repo.path, f"{local_base} {proved}", "linked-destination-proved")
    assert code == 0, error
    code, error = _admit(hook, repo.path, f"git -C ../{assembly.name} merge {ALPHA_BRANCH}", "linked-non-base-assembly")
    assert code == 0, error
    assert _head(repo, destination) == destination_before and _head(repo, assembly) == assembly_before
    assert _head(repo, repo.path) == proved


def test_c49_relative_merge_destination_requires_established_directory(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    directory = repo.path / "fixture-directory"
    directory.mkdir()
    base = repo.path / "fixture-destination"
    assembly = repo.path.parent / base.name
    repo.git("worktree", "add", "-q", str(base), "main")
    repo.git("worktree", "add", "-q", "-b", "assembly", str(assembly), "main")
    base_before, assembly_before = _head(repo, base), _head(repo, assembly)
    target = f"../{base.name}"
    assert (repo.path / target).resolve() == assembly.resolve()
    assert (directory / target).resolve() == base.resolve()
    assert repo.git("symbolic-ref", "--short", "HEAD", cwd=assembly).strip() == "assembly"
    assert repo.git("symbolic-ref", "--short", "HEAD", cwd=base).strip() == "main"
    for checkout in (base, assembly):
        assert "base_branch: main" in (checkout / ".claude/pd.local.md").read_text()
    command = f"git -C {target} --no-replace-objects merge --ff-only {proved}"
    for label, dispatch in (("direct", "cd"), ("builtin", "builtin cd"),
                            ("command", "command cd"), ("command-path", "command -p cd")):
        code, error = _admit(hook, repo.path, f"{dispatch} {directory.name} && {command}", f"relative-after-{label}")
        assert code == 2 and "separate Bash call" in error, (label, error)
    absolute = f"git -C {base} --no-replace-objects merge --ff-only {proved}"
    for label, checkout, submitted in (
        ("established-directory", directory, command),
        ("same-directory", directory, f"cd . && {command}"),
        ("builtin-same-directory", directory, f"builtin cd . && {command}"),
        ("command-lookup", directory, f"command -v cd && {command}"),
        ("absolute-after-cd", repo.path, f"cd {directory.name} && {absolute}"),
    ):
        code, error = _admit(hook, checkout, submitted, label)
        assert code == 0, (label, error)
    assert _head(repo, base) == base_before and _head(repo, assembly) == assembly_before
    assert _head(repo, repo.path) == proved


def test_c49_legacy_singleton_base_merge_still_accepts_named_branch(repo, floor_cli, make_record, hook):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True)
    path.write_text(make_record(checks=MERGE_CHECKS))
    _finish_root(floor_cli, repo.path)
    _commit_work(repo, repo.path, path)
    base = repo.worktree("main")
    base_before = _head(repo, base)
    code, error = _admit(hook, base, f"git merge {ALPHA_BRANCH} && git status --short", "legacy-singleton-named-merge")
    assert code == 0, error
    relative = f"cd . && git -C ../{base.name} merge {ALPHA_BRANCH}"
    assert (repo.path / ".." / base.name).resolve() == base.resolve()
    code, error = _admit(hook, repo.path, relative, "legacy-singleton-relative-after-cd-dot")
    assert code == 0, error
    assert _head(repo, base) == base_before


def test_c50_ordinary_assembly_requires_start_even_with_proved_base_merge(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    assembly = repo.worktree("assembly")
    base_before, assembly_before = _head(repo, base), _head(repo, assembly)
    proved_merge = _local(proved)
    ordinary_merge = f"git -C ../{assembly.name} merge {ALPHA_BRANCH}"

    code, error = _admit(hook, base, f"{proved_merge} && git status --short", "proved-with-reader")
    assert code == 0, error
    for label, command in (
        ("assembly-alone", ordinary_merge),
        ("proved-before-assembly", f"{proved_merge} && {ordinary_merge}"),
        ("assembly-before-proved", f"{ordinary_merge} && {proved_merge}"),
    ):
        code, error = _admit(hook, base, command, label)
        assert code == 2 and "no active task" in error, (label, error)
    assert _head(repo, base) == base_before and _head(repo, assembly) == assembly_before


def test_c51_paginated_non_base_assembly_still_uses_normal_start(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    assembly = repo.worktree("assembly")
    base_before, assembly_before = _head(repo, base), _head(repo, assembly)
    for option in ("--paginate", "-p"):
        command = f"git -C ../{assembly.name} {option} merge {ALPHA_BRANCH}"
        code, error = _admit(hook, repo.path, command, f"active-assembly-{option}")
        assert code == 0, error
        code, error = _admit(hook, base, command, f"unbound-assembly-{option}")
        assert code == 2 and "no active task" in error, error
    assert _head(repo, base) == base_before and _head(repo, assembly) == assembly_before
    assert _head(repo, repo.path) == proved


def test_c52_github_terminator_preserves_exactly_one_positional_root(repo, home, completed_tree, fake_gh, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    base_before = _head(repo, base)
    command = f"gh pr merge --match-head-commit {proved} -- {ALPHA_BRANCH}"
    code, error = _admit(hook, base, command, "github-one-root-after-terminator")
    assert code == 0, error
    for extra in ("another-branch", "--squash", "--body", "--body fixture-message", "--repo"):
        label = extra.replace(" ", "-")
        code, error = _admit(hook, base, f"{command} {extra}", f"github-extra-operand-{label}")
        assert code == 2 and "explicitly name one registered workitem branch" in error, (extra, error)
    assert not (home.path / "gh-ran").exists()
    assert _head(repo, base) == base_before and _head(repo, repo.path) == proved


def _append_review(text, name, note):
    before, heading, after = text.partition("\n## Decision log")
    assert heading and "## Results\n" in before
    return before.rstrip("\n") + f"\n- {name}: pass - {note}\n" + heading + after


@pytest.mark.parametrize("ineligible", ["dirty", "executor"])
def test_verify_r1_ineligible_later_review_reopens_only_its_proved_chain(
        repo, floor_cli, write_call, completed_tree, ineligible):
    checkouts = completed_tree(children=True, review_left=True)
    left = checkouts[LEFT]
    path = repo.record_path(LEFT, left)
    child_commit = _head(repo, left)

    def review(writer, note):
        projection = _cli(floor_cli, left, "tree", "show", "--record")
        _observe(write_call, left, path, projection, writer)
        _observe(write_call, left, path, _append_review(projection, "child-review", note), writer)

    complete = _snapshot(floor_cli, left)["nodes"]
    review("independent-reviewer", "Reviewed the same clean commit again")
    before = _snapshot(floor_cli, left)
    saved = before["nodes"]
    assert saved[LEFT]["completion"] == complete[LEFT]["completion"] and saved[ALPHA_ID] == complete[ALPHA_ID]
    assert saved[LEFT]["evidence"][-1]["commit"] == child_commit
    _cli(floor_cli, left, "done", LEFT)
    assert _snapshot(floor_cli, left) == before

    source = left / "left.txt"
    original = source.read_bytes()
    if ineligible == "dirty":
        source.write_bytes(original + b"Temporary fixture draft\n")
    writer = "left-executor" if ineligible == "executor" else "independent-reviewer"
    review(writer, f"Latest {ineligible} review")
    after = _snapshot(floor_cli, left)
    assert after["revision"] == before["revision"] + 1
    for task in (LEFT, ALPHA_ID):
        node = after["nodes"][task]
        assert node["completion"] is None and record.parse(node["record"]).status == "open"
        assert node["prior_completions"][-1] == saved[task]["completion"]
        assert node["prior_records"][-1] == saved[task]["record"]
        assert _combines(node) == _combines(saved[task])
    assert after["nodes"][RIGHT] == saved[RIGHT]
    latest = after["nodes"][LEFT]["evidence"][-1]
    assert latest["writer"] == writer and latest["verdict"] == "pass"
    assert latest.get("commit") == (None if ineligible == "dirty" else child_commit)
    if ineligible == "dirty":
        source.write_bytes(original)
    review("independent-reviewer", "Reviewed the clean child for completion")
    _cli(floor_cli, left, "done", LEFT)
    _finish_root(floor_cli, repo.path)
    restored = _snapshot(floor_cli, left)["nodes"]
    child_proof = restored[LEFT]["completion"]
    assert child_proof["commit"] == child_commit and child_proof["version"] == saved[LEFT]["completion"]["version"] + 1
    combined = restored[ALPHA_ID]["completion"]["integration"][0]["basis"]["children"]
    assert {"task": LEFT, "commit": child_commit, "version": child_proof["version"]} in combined
    assert restored[RIGHT] == saved[RIGHT]


@pytest.mark.parametrize("ineligible", ["missing-commit", "executor"])
def test_verify_r1_saved_completion_requires_latest_independent_exact_commit(repo, completed_tree, hook, ineligible):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    base_before = _head(repo, base)
    code, error = _admit(hook, base, _local(proved), "proved-before-later-result")
    assert code == 0, error

    registry = repo.store_path.with_name("task-trees.json")
    imported = json.loads(registry.read_bytes())
    root = imported["roots"][ALPHA_ID]["nodes"][ALPHA_ID]
    accepted = next(fact for fact in root["evidence"] if fact.get("check") == "root-review")
    assert accepted["commit"] == proved and accepted["writer"] == "owner"
    note = f"Imported {ineligible} result"
    root["record"] = _append_review(root["record"], "root-review", note)
    root["record_version"] += 1
    latest = {**accepted, "note": note, "record_version": root["record_version"]}
    if ineligible == "missing-commit":
        del latest["commit"]
        reason = "current clean commit"
    else:
        latest["writer"] = "root-executor"
        reason = "independence"
    root["evidence"].append(latest)
    registry.write_text(json.dumps(imported))
    preserved = registry.read_bytes()
    code, error = _admit(hook, base, _local(proved), "latest-result-is-unusable")
    assert code == 2 and ALPHA_ID in error and "root-review" in error and reason in error, error
    assert registry.read_bytes() == preserved and root["completion"]["commit"] == proved
    assert _head(repo, base) == base_before and _head(repo, repo.path) == proved


def test_verify_r2_saved_completion_rejects_duplicate_check_names(repo, completed_tree, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    code, error = _admit(hook, base, _local(proved), "unique-checks-admit")
    assert code == 0, error
    registry = repo.store_path.with_name("task-trees.json")
    imported = json.loads(registry.read_bytes())
    root = imported["roots"][ALPHA_ID]["nodes"][ALPHA_ID]
    root["record"] = root["record"].replace("\n## Results", "\n- root-review (qa): cases 1\n\n## Results", 1)
    assert [check.name for check in record.parse(root["record"]).checks].count("root-review") == 2
    registry.write_text(json.dumps(imported))
    preserved, base_head = registry.read_bytes(), _head(repo, base)
    code, error = _admit(hook, base, _local(proved), "duplicate-checks-refuse")
    assert code == 2 and ALPHA_ID in error and "ambiguous" in error and "root-review" in error, error
    assert registry.read_bytes() == preserved and _head(repo, base) == base_head


def test_verify_r3_singleton_merge_uses_linked_destination_base(repo, floor_cli, make_record, hook):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True)
    path.write_text(make_record(checks=MERGE_CHECKS))
    _finish_root(floor_cli, repo.path)
    _commit_work(repo, repo.path, path)

    unproved_branch = f"workitem/{SECOND_ROOT}"
    repo.git("branch", unproved_branch, "main")
    unproved = repo.worktree(unproved_branch)
    draft = repo.record_path(SECOND_ROOT, unproved)
    draft.parent.mkdir(parents=True)
    draft.write_text(make_record())
    repo.git("branch", "release", "main")
    base, assembly = repo.worktree("release"), repo.worktree("main")
    config = "---\nfloor_checks: on\nbase_branch: release\n---\n"
    for checkout in (base, assembly):
        (checkout / ".claude/pd.local.md").write_text(config)
    heads = [_head(repo, checkout) for checkout in (repo.path, base, assembly, unproved)]

    def admit(destination, branch, label):
        return _admit(hook, repo.path, f"git -C ../{destination.name} merge {branch}", label)

    code, error = admit(base, unproved_branch, "unproved-destination-base")
    assert code == 2 and SECOND_ROOT in error and "task is not done" in error, error
    assert admit(base, ALPHA_BRANCH, "proved-destination-base") == (0, "")
    assert admit(assembly, unproved_branch, "ordinary-linked-assembly") == (0, "")
    assert [_head(repo, checkout) for checkout in (repo.path, base, assembly, unproved)] == heads


def test_verify_r3_retained_registry_keeps_child_operands_managed(repo, completed_tree, hook):
    checkouts = completed_tree(children=True)
    proved = _head(repo, repo.path)
    child = _head(repo, checkouts[LEFT])
    base = repo.worktree("main")
    base_before = _head(repo, base)
    registry = repo.store_path.with_name("task-trees.json")
    saved = registry.read_bytes()
    assert LEFT in json.loads(saved)["roots"][ALPHA_ID]["nodes"]
    repo.git("config", "--local", "--unset", "pd.floorTaskTree")
    for operand in (f"floor/{LEFT}", f"refs/heads/floor/{LEFT}"):
        code, error = _admit(hook, base, _local(operand), f"retained-{operand}")
        assert code == 2 and "managed local base merge requires one full commit OID" in error, error
    code, error = _admit(hook, base, _local(proved), "retained-registry-proved-root")
    assert code == 0, error
    assert registry.read_bytes() == saved and _head(repo, base) == base_before and _head(repo, checkouts[LEFT]) == child


def test_verify_r4_imported_ambiguous_status_cannot_prove_and_can_repair_open(
        repo, floor_cli, completed_tree, write_call, hook):
    completed_tree()
    proved = _head(repo, repo.path)
    base = repo.worktree("main")
    code, error = _admit(hook, base, _local(proved), "single-done-status")
    assert code == 0, error

    registry = repo.store_path.with_name("task-trees.json")
    imported = json.loads(registry.read_bytes())
    root = imported["roots"][ALPHA_ID]["nodes"][ALPHA_ID]
    root["record"] = root["record"].replace("status: done\n", "status: open\nstatus: done\n", 1)
    registry.write_text(json.dumps(imported))
    preserved, base_head = registry.read_bytes(), _head(repo, base)
    code, error = _admit(hook, base, _local(proved), "ambiguous-imported-status")
    assert code == 2 and ALPHA_ID in error and "status" in error, error
    assert registry.read_bytes() == preserved and _head(repo, base) == base_head

    projection = _cli(floor_cli, repo.path, "tree", "show", "--record")
    path = repo.record_path(ALPHA_ID)
    _observe(write_call, repo.path, path, projection, "independent-reviewer")
    still_done = projection.replace("status: open\nstatus: done\n", "status: done\n", 1)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": still_done},
               "tool_use_id": "duplicate-status-cannot-authorize-done"}
    code, error = hook("PreToolUse", payload, cwd=repo.path, agent_id="independent-reviewer")
    assert code == 2 and "completion" in error, error
    fixed = projection.replace("status: open\nstatus: done\n", "status: open\n", 1)
    _observe(write_call, repo.path, path, fixed, "independent-reviewer")
    after = _snapshot(floor_cli, repo.path)["nodes"][ALPHA_ID]
    assert after["completion"] is None and after["prior_completions"][-1] == root["completion"]
    assert after["prior_records"][-1] == root["record"]
    assert after["record"].count("\nstatus:") == 1 and record.parse(after["record"]).status == "open"
