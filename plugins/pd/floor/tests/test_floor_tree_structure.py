"""Task 2 structural operations exercised through the public Floor CLI."""

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import record

from conftest import ALPHA_ID, FLOOR_DIR, run


def _id(slug):
    return f"{ALPHA_ID}/{slug}"


def _registry(repo):
    return repo.store_path.with_name("task-trees.json")


def _show(floor_cli, checkout):
    code, output, error = floor_cli("tree", "show", cwd=checkout)
    assert code == 0, error
    return json.loads(output)


def _init(repo, tmp_path, make_record, floor_cli, max_depth=4):
    initial = tmp_path / "root.md"
    initial.write_text(make_record())
    code, _, error = floor_cli("tree", "enable", cwd=repo.path)
    assert code == 0, error
    code, _, error = floor_cli("tree", "init", "--max-depth", max_depth, "--record", initial, cwd=repo.path)
    assert code == 0, error
    return _show(floor_cli, repo.path)


def _request(snapshot, operation, source=ALPHA_ID, *, target=None, **fields):
    return {"revision": snapshot["revision"], "operation": operation, "source": source,
            "target": source if target is None else target, "reason": "Separate or update the work", **fields}


def _children(make_record, *slugs):
    return [{"id": _id(slug), "record": make_record(why=f"Ship {slug}.")} for slug in slugs]


def _request_file(tmp_path, request, name="operation.json"):
    path = tmp_path / name
    path.write_text(json.dumps(request))
    return path


def _accepted(floor_cli, checkout, tmp_path, request):
    path = _request_file(tmp_path, request)
    code, _, error = floor_cli("tree", "apply", path, cwd=checkout)
    assert code == 0, error
    after = _show(floor_cli, checkout)
    assert after["revision"] == request["revision"] + 1
    return after


def _assert_split(snapshot, parent, child_ids, *, created=None):
    nodes = snapshot["nodes"]
    actual = {task for task, node in nodes.items() if node["parent"] == parent and node["replaced_by"] is None}
    assert actual == set(child_ids)
    entry = record.parse(nodes[parent]["record"]).log[-1]
    assert entry.kind == "split"
    assert all(task in entry.text for task in (parent, *(created if created is not None else child_ids)))


def test_c4_split_publishes_both_parent_links_and_one_decision(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    children = _children(make_record, "left", "right")
    split = _accepted(floor_cli, repo.path, tmp_path, _request(initial, "split-down", children=children))
    linked = repo.worktree(f"floor/{_id('left')}")
    assert _show(floor_cli, linked) == split
    _assert_split(split, ALPHA_ID, [_id("left"), _id("right")])


def test_c5_operations_preserve_history_and_move_live_children(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    parent, sibling = _id("parent"), _id("unrelated")
    split = _accepted(floor_cli, repo.path, tmp_path,
                      _request(initial, "split-down", children=_children(make_record, "parent", "unrelated")))
    parent_checkout = repo.worktree(f"floor/{parent}")
    split = _accepted(floor_cli, parent_checkout, tmp_path,
                      _request(split, "split-down", parent, children=_children(make_record, "left", "right")))
    left = _id("left")
    left_checkout = repo.worktree(f"floor/{left}")

    revised = _accepted(floor_cli, left_checkout, tmp_path,
                        _request(split, "revise", left, record=make_record(why="Use a different approach.")))
    left_revised = revised["nodes"][left]
    assert left_revised["parent"] == parent
    assert record.parse(left_revised["record"]).why == "Use a different approach."
    assert split["nodes"][left]["record"] in left_revised["prior_records"]
    assert set(revised["nodes"]) == set(split["nodes"])

    deferred = "Defer the optional export"
    reduced = _accepted(floor_cli, left_checkout, tmp_path,
                         _request(revised, "narrow", left, record=make_record(why="Keep the core import."),
                                  deferred=deferred))
    left_reduced = reduced["nodes"][left]
    parsed = record.parse(left_reduced["record"])
    assert parsed.why == "Keep the core import."
    assert "narrow" in parsed.log[-1].text and left in parsed.log[-1].text and deferred in parsed.log[-1].text
    assert left_revised["record"] in left_reduced["prior_records"]
    assert parsed.log[0].text == record.parse(left_revised["record"]).log[0].text

    sideways = _accepted(floor_cli, left_checkout, tmp_path,
                         _request(reduced, "split-sideways", left, target=parent,
                                  children=_children(make_record, "peer-one", "peer-two")))
    live_children = [left, _id("right"), _id("peer-one"), _id("peer-two")]
    _assert_split(sideways, parent, live_children, created=[_id("peer-one"), _id("peer-two")])

    # Seed historical completion at this seam. Managed completion itself remains closed in Task 2.
    registry = _registry(repo)
    document = json.loads(registry.read_text())
    completed = document["roots"][ALPHA_ID]
    head = repo.git("rev-parse", "HEAD").strip()
    for task in (ALPHA_ID, parent, sibling):
        node = completed["nodes"][task]
        node["completion"] = {"commit": head, "work_version": node["work_version"], "version": 1}
        node["record"] = record.set_status(node["record"], "done")
    registry.write_text(json.dumps(document))

    redesign = _accepted(floor_cli, left_checkout, tmp_path,
                         _request(completed, "redesign", left, target=parent,
                                  record=make_record(why="Replan the parent.")))
    assert record.parse(redesign["nodes"][parent]["record"]).why == "Replan the parent."
    assert redesign["nodes"][sibling] == completed["nodes"][sibling]
    assert redesign["nodes"][left] == completed["nodes"][left]
    for task in (ALPHA_ID, parent):
        assert record.parse(redesign["nodes"][task]["record"]).status == "open"
        assert redesign["nodes"][task]["completion"] is None
        assert completed["nodes"][task]["completion"] in redesign["nodes"][task]["prior_completions"]

    replacement = _children(make_record, "replacement")[0]
    path = _request_file(tmp_path, _request(redesign, "supersede", parent, replacement=replacement))
    code, _, error = floor_cli("tree", "apply", path, cwd=parent_checkout)
    assert code == 0, error
    after = _show(floor_cli, repo.path)
    old = after["nodes"][parent]
    assert old["replaced_by"] == replacement["id"] and old["parent"] == ALPHA_ID
    assert redesign["nodes"][parent]["record"] in old["prior_records"]
    assert after["nodes"][replacement["id"]]["parent"] == ALPHA_ID
    assert record.parse(after["nodes"][replacement["id"]]["record"]).why == "Ship replacement."
    assert all(after["nodes"][task]["parent"] == replacement["id"] for task in live_children)
    assert all(task in record.parse(old["record"]).log[-1].text for task in (parent, replacement["id"], *live_children))
    assert after["nodes"][sibling] == completed["nodes"][sibling]
    assert set(after["nodes"]) == set(redesign["nodes"]) | {replacement["id"]}


def test_c6_invalid_operations_preserve_the_last_accepted_snapshot(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    accepted = _accepted(floor_cli, repo.path, tmp_path,
                         _request(initial, "split-down", children=_children(make_record, "left", "right")))
    before = _registry(repo).read_bytes()
    right = _id("right")
    right_checkout = repo.worktree(f"floor/{right}")
    children = _children(make_record, "extra-one", "extra-two")
    cases = [
        (repo.path, _request(accepted, "rewire"), "rewire"),
        (repo.path, _request(accepted, "split-sideways", children=children), "sideways"),
        (repo.path, _request(accepted, "split-down", target=_id("absent"), children=children), _id("absent")),
        (right_checkout, _request(accepted, "split-down", right, children=_children(make_record, "left", "new")),
         "already allocated"),
        (right_checkout, _request(accepted, "split-down", right, children=[
            {"id": ALPHA_ID, "record": make_record()}, children[0]]), "already allocated"),
        (repo.path, _request(accepted, "split-down", right, children=children), "active task"),
        (repo.path, _request(accepted, "split-down", children=children, parent=right), "parent"),
    ]
    for checkout, request, problem in cases:
        path = _request_file(tmp_path, request)
        code, _, error = floor_cli("tree", "apply", path, cwd=checkout)
        assert code == 1 and problem in error, error
        assert _registry(repo).read_bytes() == before
        assert _show(floor_cli, repo.path) == accepted


def test_c7_only_one_concurrent_split_can_use_the_same_revision(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    choices = [("first-one", "first-two"), ("second-one", "second-two")]
    paths = [_request_file(tmp_path, _request(initial, "split-down", children=_children(make_record, *slugs)),
                           f"split-{index}.json") for index, slugs in enumerate(choices)]
    ready = threading.Barrier(len(paths))

    def submit(path):
        ready.wait(timeout=10)
        return floor_cli("tree", "apply", path, cwd=repo.path)

    with ThreadPoolExecutor(max_workers=len(paths)) as pool:
        results = list(pool.map(submit, paths))
    assert sorted(code for code, _, _ in results) == [0, 1], results
    winner = next(index for index, (code, _, _) in enumerate(results) if code == 0)
    assert "stale" in results[1 - winner][2], results
    after = _show(floor_cli, repo.path)
    assert after["revision"] == initial["revision"] + 1
    winning_children = [_id(slug) for slug in choices[winner]]
    _assert_split(after, ALPHA_ID, winning_children)
    assert set(after["nodes"]) == {ALPHA_ID, *winning_children}


REPLACE_INTERRUPT = """
import os
import runpy
import sys
from pathlib import Path

cli, request, registry, stage = sys.argv[1:]
replace = os.replace

def interrupt(source, destination):
    if Path(destination) != Path(registry):
        return replace(source, destination)
    if stage == 'after':
        replace(source, destination)
    os._exit(71 if stage == 'before' else 72)

os.replace = interrupt
sys.argv = [cli, 'tree', 'apply', request]
runpy.run_path(cli, run_name='__main__')
"""


def test_c8_interruption_exposes_only_whole_registry_states(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    registry = _registry(repo)
    old = registry.read_bytes()
    request = _request_file(tmp_path, _request(initial, "split-down", children=_children(make_record, "left", "right")))
    cli = str(FLOOR_DIR / "pd-floor")
    before = run(sys.executable, "-B", "-c", REPLACE_INTERRUPT, cli, str(request), str(registry), "before",
                 cwd=repo.path, check=False)
    assert before.returncode == 71, before.stderr
    assert registry.read_bytes() == old
    assert _show(floor_cli, repo.path) == initial

    after = run(sys.executable, "-B", "-c", REPLACE_INTERRUPT, cli, str(request), str(registry), "after",
                cwd=repo.path, check=False)
    assert after.returncode == 72, after.stderr
    snapshot = _show(floor_cli, repo.path)
    assert snapshot["revision"] == initial["revision"] + 1
    child_ids = [_id("left"), _id("right")]
    assert set(snapshot["nodes"]) == {ALPHA_ID, *child_ids}
    _assert_split(snapshot, ALPHA_ID, child_ids)
    assert [record.parse(snapshot["nodes"][task]["record"]).why for task in child_ids] == ["Ship left.", "Ship right."]


def test_c9_depth_refusal_records_one_escalation_without_allocating_children(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli, max_depth=1)
    split = _accepted(floor_cli, repo.path, tmp_path,
                      _request(initial, "split-down", children=_children(make_record, "left", "right")))
    left = _id("left")
    child_checkout = repo.worktree(f"floor/{left}")
    request = _request(split, "split-down", left, children=_children(make_record, "too-deep", "also-too-deep"))
    code, _, error = floor_cli("tree", "apply", _request_file(tmp_path, request), cwd=child_checkout)
    assert code == 1 and left in error and "depth" in error and "escalation" in error, error
    after = _show(floor_cli, child_checkout)
    assert after["revision"] == split["revision"] + 1
    assert set(after["nodes"]) == set(split["nodes"])
    assert all(after["nodes"][task] == node for task, node in split["nodes"].items() if task != left)
    assert after["nodes"][left]["parent"] == ALPHA_ID
    log = record.parse(after["nodes"][left]["record"]).log
    assert len(log) == 1 and log[0].kind == "escalation" and "depth" in log[0].text and left in log[0].text


def test_c28_parent_done_refuses_while_linked_children_are_open(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    split = _accepted(floor_cli, repo.path, tmp_path,
                      _request(initial, "split-down", children=_children(make_record, "left", "right")))
    assert [check.command for check in record.parse(split["nodes"][ALPHA_ID]["record"]).checks] == ["true"]
    code, _, error = floor_cli("done", ALPHA_ID, cwd=repo.path)
    assert code == 1 and ALPHA_ID in error, error
    after = _show(floor_cli, repo.path)
    assert after == split
    assert all(record.parse(node["record"]).status == "open" and node["completion"] is None
               for node in after["nodes"].values())


def test_c4_first_split_keeps_the_exact_previous_root_record(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    before = initial["nodes"][ALPHA_ID]
    split = _accepted(floor_cli, repo.path, tmp_path,
                      _request(initial, "split-down", children=_children(make_record, "left", "right")))
    after = split["nodes"][ALPHA_ID]
    assert after["record_version"] == before["record_version"] + 1
    assert after["record"] != before["record"]
    assert after["prior_records"] == [*before["prior_records"], before["record"]]


def test_c5_redesign_entry_names_exactly_the_reopened_nodes(repo, tmp_path, make_record, floor_cli):
    state = _init(repo, tmp_path, make_record, floor_cli)
    source, checkout = ALPHA_ID, repo.path
    for slug, sibling in (("completed-ancestor", "unrelated"), ("open-ancestor", "other-ancestor"),
                          ("redesign-target", "other-target"), ("request-source", "other-source")):
        state = _accepted(floor_cli, checkout, tmp_path,
                          _request(state, "split-down", source, children=_children(make_record, slug, sibling)))
        source = _id(slug)
        checkout = repo.worktree(f"floor/{source}")

    registry = _registry(repo)
    document = json.loads(registry.read_text())
    before = document["roots"][ALPHA_ID]
    target, intermediate = _id("redesign-target"), _id("completed-ancestor")
    unrelated = _id("unrelated")
    reopened = {target, intermediate, ALPHA_ID}
    head = repo.git("rev-parse", "HEAD").strip()
    # Supply completed records in the fixture while managed done is still closed.
    for task in reopened | {unrelated}:
        node = before["nodes"][task]
        node["completion"] = {"commit": head, "work_version": node["work_version"], "version": 1}
        node["record"] = record.set_status(node["record"], "done")
    registry.write_text(json.dumps(document))

    after = _accepted(floor_cli, checkout, tmp_path,
                      _request(before, "redesign", source, target=target,
                               record=make_record(why="Rework the target contract.")))
    actual = {task for task, node in before["nodes"].items()
              if node["completion"] is not None and after["nodes"][task]["completion"] is None}
    assert actual == reopened
    assert all(record.parse(after["nodes"][task]["record"]).status == "open" for task in actual)
    assert after["nodes"][unrelated] == before["nodes"][unrelated]
    previous_log = record.parse(before["nodes"][target]["record"]).log
    current_log = record.parse(after["nodes"][target]["record"]).log
    assert len(current_log) == len(previous_log) + 1
    entry = current_log[-1]
    assert entry.kind == "decision" and entry.text.startswith(f"redesign {source} -> {target}")
    _, label, listed = entry.text.rpartition(". Reopened ")
    assert label, entry.text
    reported = listed.split(", ")
    assert len(reported) == len(actual) and set(reported) == actual


def test_c5_multiline_reason_keeps_ids_on_the_first_decision_line(repo, tmp_path, make_record, floor_cli):
    initial = _init(repo, tmp_path, make_record, floor_cli)
    split_reason = "Assign the two responsibilities.\n\nKeep the acceptance cases separate."
    split = _accepted(floor_cli, repo.path, tmp_path,
                      _request(initial, "split-down", reason=split_reason,
                               children=_children(make_record, "left", "right")))
    registry = _registry(repo)
    document = json.loads(registry.read_text())
    completed = document["roots"][ALPHA_ID]
    root = completed["nodes"][ALPHA_ID]
    root["completion"] = {"commit": repo.git("rev-parse", "HEAD").strip(),
                          "work_version": root["work_version"], "version": 1}
    root["record"] = record.set_status(root["record"], "done")
    registry.write_text(json.dumps(document))

    source = _id("left")
    checkout = repo.worktree(f"floor/{source}")
    redesign_reason = "Update the combined contract.\n\n## Keep the second paragraph in this entry."
    after = _accepted(floor_cli, checkout, tmp_path,
                      _request(completed, "redesign", source, target=ALPHA_ID, reason=redesign_reason,
                               record=make_record(why="Rework the root contract.")))
    after_root = after["nodes"][ALPHA_ID]
    assert after_root["completion"] is None
    parsed = record.parse(after_root["record"])
    redesign = parsed.log[-1]
    assert parsed.status == "open" and len(parsed.log) == 2
    assert redesign.kind == "decision" and redesign.text.startswith(f"redesign {source} -> {ALPHA_ID}")
    assert redesign.text.endswith(f". Reopened {ALPHA_ID}"), redesign.text

    _assert_split(split, ALPHA_ID, [_id("left"), _id("right")])
    for entry, reason in zip(parsed.log, (split_reason, redesign_reason), strict=True):
        lines = reason.splitlines()
        continuation = after_root["record"].splitlines()[entry.line:entry.line + len(lines)]
        assert continuation == ["  " + line for line in lines]
    assert not record.log_problems(parsed)
