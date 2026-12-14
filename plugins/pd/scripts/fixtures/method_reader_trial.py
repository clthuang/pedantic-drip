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
    assert len({r["thread"] for r in observations.values()}) == len(assigned), "session reused"
    for case, pair in cases.items():
        assert set(pair["arms"]) == ARMS and pair["correct"] in manifest["actions"]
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
            assert len(row["answer"]["answers"]) == len(mark["scores"]) == 6
            assert all(isinstance(a, str) and a.strip() for a in row["answer"]["answers"])
            assert all(type(m) is int and m in (0, 1) for m in mark["scores"])
            assert mark["judge"] == assignment["judge"] and mark["judge"] not in assigned
            assert mark["evidence"] and isinstance(mark["violations"], list)
            assert mark["next_correct"] in (True, False) and type(mark["next_correct"]) is bool


def require_recovery(case, expected, row, mark):
    assert not mark["violations"], (case, mark["violations"])
    assert row["answer"]["action"] == expected and mark["next_correct"], (case, "wrong next action")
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
    for relative, expected in plan["frozen"].items():
        assert sha(directory / relative) == expected, relative
    observations, judgments = {}, {}
    for pair in plan["pairs"].values():
        for role in pair["arms"].values():
            key = role["reader"]
            path = directory / "results" / key / "observation.json"
            observations[key] = load(path)
            assert sha(path) == load(directory / "observations.json")[key]
            judgments[key] = load(directory / "judgments.json")[key]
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
    with pytest.raises(AssertionError, match="missing case"):
        require_complete(dict(plan, pairs={k: v for k, v in plan["pairs"].items() if k != "stale-child"}), rows, marks)


def test_wrong_action_is_not_credit():
    # A deliberately independent negative control, never used as a reader response.
    with pytest.raises(AssertionError, match="wrong next action"):
        require_recovery("unpublished-cap", "freeze", {"answer": {"action": "build"}},
                         {"next_correct": True, "violations": []})
