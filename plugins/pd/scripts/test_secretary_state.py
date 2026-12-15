"""B3–B5. Discover project obligations without launching anything."""
from pathlib import Path
import pytest

from secretary_fixtures import ITEM, OTHER, TASK, commit, git, item, project, put, route


def test_precedence_and_no_invention(project):
    assert route()["outcome"] == "clarify"
    item()
    item(OTHER)
    commit()
    assert route()["subject"]["id"] == ITEM
    conflict = route(target={"id": OTHER})
    assert conflict["subject"]["id"] == OTHER and conflict["outcome"] == "handoff"
    assert route(target={"id": "absent"})["outcome"] == "blocked"
    git("checkout", "--detach", "-q")
    assert {v["id"] for v in route()["alternatives"]} == {ITEM, OTHER}
    item(OTHER, status="done")
    commit()
    assert route()["outcome"] == "handoff"
    assert route(target={"id": OTHER})["outcome"] == "blocked"


@pytest.mark.parametrize("hold,blocker", [(True,False),(False,True),(True,True),(False,False)])
def test_entire_now_and_log(project, hold, blocker):
    put(".claude/pd.local.md", "---\nartifacts_root: custom\n---\n")
    directory = item(phase="verify", root="custom", now="Review.\n\n" + ("Formal Verify remains on hold." if hold else "Ready."),
                     log="## 2026-01-01 00:00+08:00 review verify\n- R1 blocker src:1 — open\n" if blocker else "")
    item(OTHER, root="custom")
    commit()
    before = Path(".git/index").read_bytes()
    answer = route(preview=True, stopAfter="delivery")
    assert answer["workflow"] == "full" and answer["subject"]["id"] == ITEM
    assert answer["outcome"] == ("blocked" if hold or blocker else "ready")
    if hold or blocker:
        assert answer["receiver"] is None and ("README.md" if hold else "log.md") in answer["reason"]
    assert before == Path(".git/index").read_bytes()
    assert not (Path.home() / ".claude").exists()
    put(directory / "log.md", "uncommitted")
    assert "uncommitted" in route()["reason"]
    put(directory / "README.md", "bad metadata")
    assert route()["outcome"] == "blocked"


def test_standalone_assignment_does_not_create_store(project):
    put(".claude/pd.local.md", "---\nfloor_checks: on\n---\n")
    path = put(f"docs/dev_artifacts/workitems/{ITEM}/task.md", TASK)
    commit()
    result = route(preview=True, preference="dynamic")
    assert result["workflow"] == "dynamic" and result["basis"]["assignment"]["writer"] == "direct"
    path.write_text(TASK.replace("alpha,beta -> two fields", "alpha,beta ->"))
    assert "DoD" in route(preference="dynamic")["reason"]
    assert not (Path.home() / ".claude").exists()
    assert not Path("MUST_NOT_RUN").exists()


def test_offline_registered_writer_never_falls_back(project):
    put(".claude/pd.local.md", "---\nfloor_checks: on\n---\n")
    put(f"docs/dev_artifacts/workitems/{ITEM}/task.md", TASK)
    commit()
    git("config", "pd.floorTaskTree", "on")
    for branch in ["workitem/" + ITEM, "floor/" + ITEM + "/parser"]:
        if branch.startswith("floor/"):
            git("checkout", "-qb", branch)
        result = route(preference="dynamic")
        assert result["outcome"] == "blocked" and "registry missing" in result["reason"]
        assert not (Path.home() / ".claude").exists()


def test_interleaved_floor_snapshot(project, monkeypatch):
    import secretary_observation as obs
    from secretary_route import route as resolve
    from secretary_fixtures import request
    put(".claude/pd.local.md", "---\nfloor_checks: on\n---\n")
    put(f"docs/dev_artifacts/workitems/{ITEM}/task.md", TASK)
    commit()
    original = obs.facts.read_file

    def appearing(path):
        events = original(path)
        put(path, "")
        return events

    monkeypatch.setattr(obs.facts, "read_file", appearing)
    for name in ("GIT_OPTIONAL_LOCKS", "GIT_NO_LAZY_FETCH", "GIT_NO_REPLACE_OBJECTS"):
        monkeypatch.setenv(name, "1")
    result = resolve(request(preference="dynamic"))
    assert "changed" in result["reason"] and result["outcome"] == "blocked"
