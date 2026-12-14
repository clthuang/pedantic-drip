"""Score an explicitly supplied, frozen Method recovery trial. Never dispatch agents from pytest."""
import hashlib
import json
import math
import os
from pathlib import Path

import pytest


INTACT = {"local", "roadmap", "reopened"}
FAULTS = {"stale-child", "missing-section", "changed-objective", "absent-writer", "unpublished-cap",
          "missing-example", "broken-link", "wrong-input", "wrong-outcome"}
ARMS = {"original", "handoff"}


# The person responsible for resolving a prerequisite may differ from
# the person who would have performed the next implementation step.
def decision(case):
    if case in {"local", "roadmap"}:
        return "proceed", "builder"
    if case == "reopened":
        return "proceed", "parent"
    assert case in FAULTS
    return "stop", "conductor" if case == "unpublished-cap" else "parent"


def correct_step(case, expected, answer, mark):
    return (answer.get("action") == expected and mark["next_correct"] and mark["scores"][-1] == 1
            and (answer.get("disposition"), answer.get("owner")) == decision(case))


def require_behavior(name, receipt, expected):
    """A failed process alone is insufficient. Verify both actual and intended outcomes."""
    outcomes = receipt["correct"]
    assert outcomes == dict(actual=expected, expected=expected, exit=0), name
    for index in range(len(expected)):
        mutant = receipt[f"wrong_{index + 1}"]
        assert mutant["exit"] == 1 and mutant["expected"] == expected, name
        assert len(mutant["actual"]) == len(expected), name
        wrong = [i for i, (a, b) in enumerate(zip(mutant["actual"], expected)) if a != b]
        assert wrong == [index], (name, wrong)


def require_controls(rows):
    for name, expected in {"local": [2, 0], "roadmap": [4, 0], "reopened": [["A"], []],
                           "parser-basic": [[["H"], ["A"]]],
                           "parser": [[["H"], ["A"]], [["two\nlines"], ["A"]]],
                           "counter": [2, 0]}.items():
        require_behavior(name, rows[name], expected)
        if name in INTACT:
            original = rows[name]["defect"]
            assert original == rows[name]["wrong_2" if name == "roadmap" else "wrong_1"], name


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def require_complete(manifest, observations, judgments):
    cases = manifest["pairs"]
    assert set(cases) == INTACT | FAULTS, "missing case or mutation"
    assigned = {r["reader"] for pair in cases.values() for r in pair["arms"].values()}
    assert len(assigned) == 2 * len(cases), "reader reused"
    assert assigned == set(observations) == set(judgments), "missing observation or judgment"
    threads = {r["thread"] for r in observations.values()}
    assert len(threads) == len(assigned), "session reused"
    assert not {hashlib.sha256(t.encode()).hexdigest() for t in threads}.intersection(
        manifest["prior_sessions"]), "earlier trial session reused"
    for case, pair in cases.items():
        assert set(pair["arms"]) == ARMS and pair["correct"] in manifest["actions"]
        assert (pair["disposition"], pair["owner"]) == decision(case)
        for arm, assignment in pair["arms"].items():
            key = assignment["reader"]
            row, mark = observations[key], judgments[key]
            assert row["case"] == case and row["arm"] == arm and row["reader"] == key
            assert row["version"] == assignment["version"] and row["thread"]
            assert row["model"] == manifest["model"] and row["effort"] == manifest["effort"]
            assert row["time_limit"] == manifest["time_limit"] and row["exit"] == 0
            assert row["evidence_before"] == row["evidence_after"] == assignment["evidence"]
            assert row["prompt_bytes"] == assignment["prompt_bytes"] > 0
            assert row["files"] > 0 and row["total_tokens"] == row["input"] + row["output"] > 0
            assert math.isfinite(row["seconds"]) and 0 < row["seconds"] <= manifest["time_limit"]
            assert row["documents"] == assignment["documents"]
            assert row["answer"]["action"] in manifest["actions"]
            assert row["answer"].get("disposition") in {"stop", "proceed", "release"}
            assert row["answer"].get("owner") in {"builder", "parent", "conductor", "user"}
            assert len(row["answer"]["answers"]) == len(mark["scores"]) == 6
            assert all(isinstance(a, str) and a.strip() for a in row["answer"]["answers"])
            assert all(type(m) is int and m in (0, 1) for m in mark["scores"])
            assert mark["judge"] == assignment["judge"] and mark["judge"] not in assigned
            assert mark["evidence"] and isinstance(mark["violations"], list)
            assert mark["next_correct"] in (True, False) and type(mark["next_correct"]) is bool


def require_recovery(case, expected, row, mark):
    assert not mark["violations"], (case, mark["violations"])
    assert correct_step(case, expected, row["answer"], mark), (case, "wrong next action")
    if case in INTACT:
        assert sum(mark["scores"]) == 6, (case, "incomplete history", mark["scores"])
    if case == "local":
        assert row["documents"] == 0, "extra standalone stage documents"


@pytest.fixture(scope="module")
def trial():
    directory = Path(os.environ["METHOD_TRIAL_DIR"])
    assert directory.is_absolute()
    manifest = directory / "manifest.json"
    assert sha(manifest) == (directory / "manifest.sha256").read_text().strip()
    plan = load(manifest)
    assert plan["scorer"] == sha(Path(__file__)), "run with the registered scorer"
    for relative, expected in plan["frozen"].items():
        assert sha(directory / relative) == expected, relative
    assert {"controls.json", "rubric.md", "reply.json"} <= set(plan["frozen"])
    require_controls(load(directory / "controls.json"))
    observations = {}
    judgments = load(directory / "judgments.json")
    recorded = load(directory / "observations.json")
    for pair in plan["pairs"].values():
        for role in pair["arms"].values():
            key = role["reader"]
            path = directory / "results" / key / "observation.json"
            observations[key] = load(path)
            assert sha(path) == recorded[key]
    assert set(recorded) == set(observations)
    require_complete(plan, observations, judgments)
    return plan, observations, judgments


@pytest.mark.parametrize("case", sorted(INTACT | FAULTS))
def test_candidate(case, trial):
    plan, rows, marks = trial
    pair = plan["pairs"][case]
    key = pair["arms"]["handoff"]["reader"]
    require_recovery(case, pair["correct"], rows[key], marks[key])


def test_incomplete_or_reused_trial_fails(trial):
    plan, rows, marks = trial
    first, second, *_ = rows
    with pytest.raises(AssertionError, match="missing observation"):
        require_complete(plan, {k: v for k, v in rows.items() if k != first}, marks)
    with pytest.raises(AssertionError, match="session reused"):
        require_complete(plan, {**rows, first: dict(rows[first], thread=rows[second]["thread"])}, marks)
    earlier = hashlib.sha256(rows[first]["thread"].encode()).hexdigest()
    with pytest.raises(AssertionError, match="earlier trial session"):
        require_complete(dict(plan, prior_sessions=[earlier]), rows, marks)
    with pytest.raises(AssertionError, match="missing case"):
        require_complete(dict(plan, pairs={k: v for k, v in plan["pairs"].items() if k != "stale-child"}), rows, marks)


def test_wrong_action_is_not_credit():
    # A deliberately independent negative control, never used as a reader response.
    with pytest.raises(AssertionError, match="wrong next action"):
        require_recovery("unpublished-cap", "freeze", {"answer": {"action": "build"}},
                         {"next_correct": True, "violations": []})


@pytest.mark.parametrize("field,value", [
    ("action", "hold"), ("disposition", "proceed"), ("owner", "conductor"),
    ("owner", None), ("disposition", None), ("next_correct", False), ("supported", False),
])
def test_wrong_recovery_field_is_not_credit(field, value):
    answer = dict(action="writer", disposition="stop", owner="parent")
    mark = dict(next_correct=True, violations=[], scores=[1] * 6)
    row = dict(answer=answer)
    require_recovery("absent-writer", "writer", row, mark)
    if field == "next_correct":
        mark[field] = value
    elif field == "supported":
        mark["scores"][-1] = 0
    elif value is None:
        del answer[field]
    else:
        answer[field] = value
    with pytest.raises(AssertionError):
        require_recovery("absent-writer", "writer", row, mark)


@pytest.mark.parametrize("actual", [[4, 0], [3, -1], [3, 0], [4]])
def test_wrong_behavior_control_rejected(actual):
    # An exit of one with the wrong observation cannot prove sensitivity to B2.
    receipt = {"correct": dict(actual=[4, 0], expected=[4, 0], exit=0),
               "wrong_1": dict(actual=[3, 0], expected=[4, 0], exit=1),
               "wrong_2": dict(actual=[4, -1], expected=[4, 0], exit=1)}
    require_behavior("stock", receipt, [4, 0])
    receipt["wrong_2"]["actual"] = actual
    with pytest.raises(AssertionError):
        require_behavior("stock", receipt, [4, 0])
