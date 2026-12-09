"""Measured usage and protected task records with disposable transcripts."""

import json
import os
import re

import pytest

from conftest import ALPHA_BRANCH, ALPHA_ID, DEFAULT_TS


CHILD = f"{ALPHA_ID}/child"
SIBLING = f"{ALPHA_ID}/sibling"
GRANDCHILD = f"{ALPHA_ID}/grandchild"
PEER = f"{ALPHA_ID}/peer"
REPLACEMENT = f"{ALPHA_ID}/new-grandchild"


@pytest.fixture(autouse=True)
def registered_hooks(monkeypatch):
    if not os.environ.get("FLOOR_REGISTRATION"):
        monkeypatch.setenv("FLOOR_REGISTRATION", "pd")


def _call(floor_cli, checkout, *args):
    code, out, error = floor_cli(*args, cwd=checkout)
    assert code == 0, error
    return out


def _show(floor_cli, checkout):
    return json.loads(_call(floor_cli, checkout, "tree", "show"))


def _facts(repo):
    return [json.loads(line) for line in repo.store_path.read_text().splitlines()]


def _early_installation(repo):
    # Model installation before any fixture task existed, so a later gap has an isolated cause.
    repo.store_path.parent.mkdir(parents=True, exist_ok=True)
    first = {"kind": "installed", "tasks": [], "ts": DEFAULT_TS}
    repo.store_path.write_text(json.dumps(first) + "\n")


def _request(tmp_path, revision, operation, source, **inputs):
    path = tmp_path / "usage-tree-operation.json"
    path.write_text(json.dumps({"revision": revision, "operation": operation, "source": source,
                                "target": source, "reason": "Update fixture responsibilities", **inputs}))
    return path


@pytest.fixture
def usage_tree(repo, floor_cli, make_record, tmp_path):
    def create(*, nested=False, capped_child=False):
        contract = tmp_path / "usage-root.md"
        contract.write_text(make_record())
        _call(floor_cli, repo.path, "tree", "enable")
        _call(floor_cli, repo.path, "tree", "init", "--max-depth", 2, "--record", contract)
        checkouts = {ALPHA_ID: repo.path}

        def split(parent, children):
            checkout = checkouts[parent]
            revision = _show(floor_cli, checkout)["revision"]
            request = _request(tmp_path, revision, "split-down", parent,
                               children=[{"id": task, "record": text} for task, text in children])
            _call(floor_cli, checkout, "tree", "apply", request)
            checkouts.update({task: repo.worktree(f"floor/{task}") for task, _ in children})

        child_record = make_record(checks=["- unit (test): cases 1; command: `exit 17`"]) if capped_child else make_record()
        split(ALPHA_ID, [(CHILD, child_record), (SIBLING, make_record())])
        if nested:
            split(CHILD, [(GRANDCHILD, make_record()), (PEER, make_record())])
        return checkouts
    return create


def _verify_usage(section, *, own, live, spent):
    lines = section.splitlines()
    for label, (total, cached, complete) in (("Own", own), ("Live subtree", live), ("Spent", spent)):
        status = "complete" if complete else "incomplete"
        assert f"- {label} usage totals {total} known tokens and {cached} cache reads ({status})." in lines, section


def _register(hook, checkout, report):
    code, error = hook("SessionStart", {"transcript_path": str(report.path)}, cwd=checkout)
    assert code == 0, error


def test_c24_initial_inventory_includes_managed_child_branches(repo, usage_tree, transcript, hook):
    usage_tree(nested=True)
    repo.git("branch", f"pd/{ALPHA_ID}/task-1")
    report = transcript().usage(ALPHA_BRANCH, 1, 0, 0, 0)
    assert not repo.store_path.exists()
    _register(hook, repo.path, report)
    installed = _facts(repo)[0]
    assert installed["kind"] == "installed"
    assert installed["tasks"] == sorted([ALPHA_ID, CHILD, SIBLING, GRANDCHILD, PEER])


def test_c24_usage_keeps_distinct_cache_counts_and_retained_lineage(repo, floor_cli, hook, transcript,
                                                                  usage_tree, make_record, tmp_path):
    _early_installation(repo)
    checkouts = usage_tree(nested=True)
    report = (transcript().usage(ALPHA_BRANCH, 3, 2, 5, 2)
              .usage(f"floor/{CHILD}", 4, 2, 1, 11)
              .usage(f"floor/{GRANDCHILD}", 1, 3, 1, 19))
    _register(hook, repo.path, report)

    def usage(task):
        return _call(floor_cli, checkouts[task], "tokens", task)

    root = usage(ALPHA_ID)
    _verify_usage(root, own=(10, 2, True), live=(22, 32, True), spent=(22, 32, True))
    points = [fact for fact in _facts(repo) if fact["kind"] == "point"]
    assert len(points) == 1 and points[0]["file"] == str(report.path)
    assert set(points[0]["counted"]) == {ALPHA_ID, CHILD, GRANDCHILD}
    child = usage(CHILD)
    _verify_usage(child, own=(7, 11, True), live=(12, 30, True), spent=(12, 30, True))
    assert usage(ALPHA_ID) == root and usage(CHILD) == child
    report.repeat()
    assert usage(ALPHA_ID) == root and usage(CHILD) == child

    report.usage(f"floor/{GRANDCHILD}", "missing-counter", 0, 0, 0)
    root_with_gap, child_with_gap = usage(ALPHA_ID), usage(CHILD)
    _verify_usage(root_with_gap, own=(10, 2, True), live=(22, 32, False), spent=(22, 32, False))
    _verify_usage(child_with_gap, own=(7, 11, True), live=(12, 30, False), spent=(12, 30, False))
    for section in (root_with_gap, child_with_gap):
        assert f"- Usage gap for {GRANDCHILD} " in section and "unparsable line" in section
    gap = next(fact for fact in _facts(repo) if fact["kind"] == "gap")
    assert gap["task"] == GRANDCHILD and gap["reason"] == "unparsable line"

    grandchild = checkouts[GRANDCHILD]
    snapshot = _show(floor_cli, grandchild)
    request = _request(tmp_path, snapshot["revision"], "supersede", GRANDCHILD,
                       replacement={"id": REPLACEMENT, "record": make_record()})
    _call(floor_cli, grandchild, "tree", "apply", request)
    checkouts[REPLACEMENT] = repo.worktree(f"floor/{REPLACEMENT}")

    root_spent, child_spent, replacement = usage(ALPHA_ID), usage(CHILD), usage(REPLACEMENT)
    _verify_usage(root_spent, own=(10, 2, True), live=(17, 13, True), spent=(22, 32, False))
    _verify_usage(child_spent, own=(7, 11, True), live=(7, 11, True), spent=(12, 30, False))
    _verify_usage(replacement, own=(0, 0, True), live=(0, 0, True), spent=(5, 19, False))
    for section in (root_spent, child_spent, replacement):
        assert section.count(f"- Usage gap for {GRANDCHILD} ") == 1
    nodes = _show(floor_cli, repo.path)["nodes"]
    assert nodes[GRANDCHILD]["replaced_by"] == REPLACEMENT
    assert root_spent.strip() in nodes[ALPHA_ID]["record"]
    assert child_spent.strip() in nodes[CHILD]["record"]
    assert replacement.strip() in nodes[REPLACEMENT]["record"]


def test_c53_usage_projection_respects_native_edits_pending_freeze_and_completion(
        repo, floor_cli, hook, transcript, usage_tree, write_call, make_record, tmp_path):
    _early_installation(repo)
    checkouts = usage_tree(capped_child=True)
    measured, capped = checkouts[SIBLING], checkouts[CHILD]
    local_record = repo.record_path(SIBLING, measured)
    registry = repo.store_path.with_name("task-trees.json")
    _call(floor_cli, measured, "done", SIBLING)
    before = _show(floor_cli, measured)
    accepted = before["nodes"][SIBLING]
    completion = accepted["completion"]
    assert completion is not None and not local_record.exists()
    report = transcript().usage(f"floor/{SIBLING}", 1, 2, 2, 9)
    _register(hook, measured, report)

    first = _call(floor_cli, measured, "tokens", SIBLING)
    _verify_usage(first, own=(5, 9, True), live=(5, 9, True), spent=(5, 9, True))
    snapshot = _show(floor_cli, measured)
    node = snapshot["nodes"][SIBLING]
    assert snapshot["revision"] == before["revision"] + 1
    assert node["record_version"] == accepted["record_version"] + 1
    assert node["work_version"] == accepted["work_version"] and node["completion"] == completion
    assert first.strip() in node["record"] and node["prior_records"][-1] == accepted["record"]
    assert not local_record.exists()

    def write_projection(text):
        result = write_call(local_record, text, measured, agent_id="usage-reviewer")
        assert result.pre_exit == result.post_exit == 0 and result.ran, result.pre_stderr + result.post_stderr

    exported = _call(floor_cli, measured, "tree", "show", "--record")
    assert f"floor_record_version: {node['record_version']}\n" in exported and first.strip() in exported
    write_projection(exported)
    line = "- 2026-01-02 10:00+00:00 decision: Reviewed the accepted usage projection"
    before_log, heading, log = exported.partition("## Decision log\n")
    body, after_heading, rest = log.partition("\n## ")
    assert heading and after_heading
    decision = before_log + heading + body.rstrip("\n") + f"\n{line}\n" + after_heading + rest
    write_projection(decision)
    after_decision = _show(floor_cli, measured)["nodes"][SIBLING]
    assert line in after_decision["record"] and first.strip() in after_decision["record"]
    assert after_decision["completion"] == completion
    assert after_decision["evidence"][-1]["writer"] == "usage-reviewer"
    exported = _call(floor_cli, measured, "tree", "show", "--record")
    write_projection(exported)
    unchanged = registry.read_bytes()
    proposed = exported.replace("Own usage totals 5 known tokens", "Own usage totals 500 known tokens", 1)
    assert proposed != exported
    unpermitted = write_call(local_record, proposed, measured, agent_id="usage-reviewer")
    assert unpermitted.pre_exit == 2 and not unpermitted.ran and "Token use" in unpermitted.pre_stderr
    assert registry.read_bytes() == unchanged and local_record.read_text() == exported

    for _ in range(3):
        code, _, error = floor_cli("done", CHILD, cwd=capped)
        assert code == 1 and "unit: exit 17" in error, error
    cap_snapshot = _show(floor_cli, capped)
    old_head = repo.git("rev-parse", "HEAD", cwd=capped).strip()
    receipt = json.loads(_call(floor_cli, capped, "tree", "freeze", "unit", "--create", "--task", CHILD,
                               "--head", old_head, "--revision", cap_snapshot["revision"]))
    assert receipt["task"] == CHILD and receipt["round"] == 3 and receipt["commit"] != old_head
    frozen = _show(floor_cli, capped)
    assert frozen["revision"] == receipt["issued_revision"]
    frozen_bytes = registry.read_bytes()
    code, out, error = floor_cli("tokens", SIBLING, cwd=measured)
    assert code == 0 and out == first and "deferred" not in error.lower(), error
    assert registry.read_bytes() == frozen_bytes

    draft = (exported + "\n## Local draft\nKeep this unchecked revision.\n").encode()
    local_record.write_bytes(draft)
    report.usage(f"floor/{SIBLING}", 2, 3, 1, 4)
    code, fresh, error = floor_cli("tokens", SIBLING, cwd=measured)
    assert code == 0 and "projection deferred" in (fresh + error).lower(), error
    _verify_usage(fresh, own=(11, 13, True), live=(11, 13, True), spent=(11, 13, True))
    assert registry.read_bytes() == frozen_bytes and local_record.read_bytes() == draft
    assert _call(floor_cli, measured, "tree", "show", "--record") == exported

    proposal = _request(tmp_path, frozen["revision"], "revise", CHILD, record=make_record(),
                        freeze_commit=receipt["commit"])
    _call(floor_cli, capped, "tree", "apply", proposal)
    applied = _show(floor_cli, capped)
    round_state = applied["nodes"][CHILD]["check_rounds"]["unit"]
    assert round_state["pending_cap"] is None
    assert round_state["freeze_receipts"][-1] == {**receipt, "consumed_revision": applied["revision"]}
    consumed = registry.read_bytes()
    retry = {**json.loads(proposal.read_text()), "revision": applied["revision"]}
    proposal.write_text(json.dumps(retry))
    code, _, error = floor_cli("tree", "apply", proposal, cwd=capped)
    assert code == 1 and "already consumed" in error and registry.read_bytes() == consumed, error
    before_publish = _show(floor_cli, measured)
    prior = before_publish["nodes"][SIBLING]
    assert prior["completion"] == completion
    published = _call(floor_cli, measured, "tokens", SIBLING)
    _verify_usage(published, own=(11, 13, True), live=(11, 13, True), spent=(11, 13, True))
    after_publish = _show(floor_cli, measured)
    current = after_publish["nodes"][SIBLING]
    assert after_publish["revision"] == before_publish["revision"] + 1
    assert current["record_version"] == prior["record_version"] + 1
    assert current["work_version"] == prior["work_version"] and current["completion"] == completion
    assert current["prior_records"][-1] == prior["record"] and published.strip() in current["record"]
    exported_after = _call(floor_cli, measured, "tree", "show", "--record")
    assert exported_after.count("\n## Token use\n") == 1
    exported_section = exported_after.split("\n## Token use\n", 1)[1].split("\n## ", 1)[0]
    for label in ("Own", "Live subtree", "Spent"):
        assert sum(row.startswith(f"- {label} usage totals ") for row in exported_section.splitlines()) == 1
    _verify_usage(exported_section, own=(11, 13, True), live=(11, 13, True), spent=(11, 13, True))
    written = registry.read_bytes()
    assert _call(floor_cli, measured, "tokens", SIBLING) == published
    assert registry.read_bytes() == written and local_record.read_bytes() == draft


def test_c54_native_record_cannot_add_an_empty_token_use_heading(repo, floor_cli, usage_tree, transcript,
                                                                 hook, write_call):
    _early_installation(repo)
    usage_tree()
    report = transcript().usage(ALPHA_BRANCH, 2, 3, 1, 7)
    _register(hook, repo.path, report)
    measured = _call(floor_cli, repo.path, "tokens", ALPHA_ID)
    _verify_usage(measured, own=(6, 7, True), live=(6, 7, True), spent=(6, 7, True))
    registry = repo.store_path.with_name("task-trees.json")
    before = registry.read_bytes()
    projection = _call(floor_cli, repo.path, "tree", "show", "--record")
    path = repo.record_path(ALPHA_ID)
    refreshed = write_call(path, projection, repo.path, agent_id="usage-reviewer")
    assert refreshed.pre_exit == refreshed.post_exit == 0 and refreshed.ran
    assert projection.count("\n## Token use\n") == 1
    proposed = projection.replace("\n## Token use\n", "\n## Token use\n\n## Token use\n", 1)
    assert proposed.count("\n## Token use\n") == 2
    call = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": proposed},
            "tool_use_id": "native-duplicate-usage-heading"}
    code, error = hook("PreToolUse", call, cwd=repo.path, agent_id="usage-reviewer")
    assert code == 2 and "owns Token use" in error, error
    assert path.read_text() == projection and registry.read_bytes() == before


def test_c54_managed_writer_normalizes_imported_duplicate_usage_sections(repo, floor_cli, usage_tree,
                                                                        transcript, hook):
    _early_installation(repo)
    usage_tree()
    registry = repo.store_path.with_name("task-trees.json")
    document = json.loads(registry.read_text())
    snapshot = document["roots"][ALPHA_ID]
    node = snapshot["nodes"][ALPHA_ID]
    prefix, heading, rest = node["record"].partition("\n## Token use\n")
    assert heading and not rest.strip()
    imported = (prefix.rstrip("\n") + "\n\n## Before measurements\nKeep the preceding body.\n\n"
                "## Token use\n- Own usage totals 49 known tokens and 0 cache reads (complete).\n\n"
                "## Between measurements\nKeep the middle body.\n\n"
                "## Token use  \n- Spent usage totals 75 known tokens and 0 cache reads (complete).\n\n"
                "## After measurements\nKeep the following body.\n")
    node["record"] = imported
    registry.write_text(json.dumps(document))
    report = transcript().usage(ALPHA_BRANCH, 1, 2, 3, 7)
    _register(hook, repo.path, report)
    section = _call(floor_cli, repo.path, "tokens", ALPHA_ID)
    expected = "\n".join(f"- {label} usage totals 6 known tokens and 7 cache reads (complete)."
                         for label in ("Own", "Live subtree", "Spent"))
    assert section.rstrip("\n") == expected
    current = _show(floor_cli, repo.path)["nodes"][ALPHA_ID]
    exported = _call(floor_cli, repo.path, "tree", "show", "--record")

    def sections(text):
        blocks = re.split(r"(?m)(?=^## )", text)
        usage, surrounding = [], []
        for block in blocks:
            title = block.partition("\n")[0]
            (usage if title.rstrip() == "## Token use" else surrounding).append(block)
        return usage, surrounding

    normalized, surrounding = sections(current["record"])
    assert len(normalized) == 1
    assert normalized[0].partition("\n")[2].rstrip("\n") == expected
    assert sections(exported)[0] == normalized
    assert surrounding == sections(imported)[1]
    assert current["prior_records"][-1] == imported and current["record_version"] == node["record_version"] + 1


def test_c55_pre_inventory_read_keeps_session_start_as_the_inventory_event(repo, floor_cli, usage_tree, hook,
                                                                          transcript):
    checkouts = usage_tree()
    assert not repo.store_path.exists()
    for task in (ALPHA_ID, CHILD):
        section = _call(floor_cli, checkouts[task], "tokens", task)
        _verify_usage(section, own=(0, 0, False), live=(0, 0, False), spent=(0, 0, False))
        assert "installation inventory" in section
        assert not repo.store_path.exists()

    report = transcript().usage(ALPHA_BRANCH, 0, 0, 0, 0).usage(f"floor/{CHILD}", 0, 0, 0, 0)
    _register(hook, repo.path, report)
    installed = _facts(repo)[0]
    assert installed["kind"] == "installed" and installed["tasks"] == sorted([ALPHA_ID, CHILD, SIBLING])
    for task in (ALPHA_ID, CHILD):
        section = _call(floor_cli, checkouts[task], "tokens", task)
        _verify_usage(section, own=(0, 0, False), live=(0, 0, False), spent=(0, 0, False))
        assert any(line.startswith(f"- Usage gap for {task} ") and line.endswith(" (before installation).")
                   for line in section.splitlines())
        assert "installation inventory" not in section


def test_c55_absent_inventory_preserves_known_measurements(repo, floor_cli, usage_tree, tmp_path):
    checkouts = usage_tree()
    assert not repo.store_path.exists()
    # A retained measurement from a journal with no installation evidence.
    point = {"kind": "point", "session": "older-fixture", "file": str(tmp_path / "older-fixture.jsonl"),
             "ts": DEFAULT_TS, "from_byte": 0, "to_byte": 1, "seen": {}, "tasks": [ALPHA_ID, CHILD],
             "counted": {ALPHA_ID: {"input": 2, "output": 1, "cache_creation": 5, "cache_read": 2,
                                    "from": DEFAULT_TS, "to": DEFAULT_TS},
                         CHILD: {"input": 1, "output": 3, "cache_creation": 1, "cache_read": 9,
                                 "from": DEFAULT_TS, "to": DEFAULT_TS}}}
    data = (json.dumps(point) + "\n").encode()
    repo.store_path.write_bytes(data)
    root = _call(floor_cli, repo.path, "tokens", ALPHA_ID)
    child = _call(floor_cli, checkouts[CHILD], "tokens", CHILD)
    _verify_usage(root, own=(8, 2, False), live=(13, 11, False), spent=(13, 11, False))
    _verify_usage(child, own=(5, 9, False), live=(5, 9, False), spent=(5, 9, False))
    assert "installation inventory" in root and "installation inventory" in child
    assert repo.store_path.read_bytes() == data
