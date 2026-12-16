"""B11–B13. The read path is a projection. The real writer owns proof."""
import json
from pathlib import Path
import subprocess

import pytest

from secretary_fixtures import SCRIPTS, TASK, ITEM, call, commit, git, item, project, put, request, route
from test_secretary_recovery import begin, pause, write

FLOOR = SCRIPTS.parent / "floor/pd-floor"


def method(**kwargs):
    return request(preference="dynamic", stopAfter="delivery", host=dict(client="claude",session="builder",
                   method=True, enforcement=True, reviewer=True, submission=True), **kwargs)


def assign(text=TASK):
    put(".claude/pd.local.md","---\nfloor_checks: on\n---\n")
    put(f"docs/dev_artifacts/workitems/{ITEM}/task.md",text)
    commit()


def test_capability_and_brief(project):
    assert "floor_checks" in route(**method())["reason"]
    assign()
    result = route(**method())
    assert result["outcome"] == "ready" and result["receiver"]["type"] == "method"
    assert not (Path.home()/".claude").exists()
    brief = json.loads(subprocess.check_output([SCRIPTS/"pd-method-brief"]))
    assert brief["record"]["sha256"] == result["basis"]["assignment"]["record"]
    for key in ["enforcement","reviewer","submission","method"]:
        data = method()
        data["host"].pop(key)
        answer = route(**data)
        assert answer["outcome"] == ("handoff" if key == "method" else "blocked")
        assert key in answer["reason"]
    assert not Path("MUST_NOT_RUN").exists()


@pytest.mark.parametrize("text,missing",[(TASK.replace("stage: mvp\n",""),"stage"),
    (TASK.replace("Example input alpha,beta gives two fields.",""),"worked"),
    (TASK.replace("status: open","status: done"),"closed")])
def test_assignment_boundaries(project,text,missing):
    assign(text)
    answer = route(**method())
    assert answer["outcome"] == "blocked" and missing in answer["reason"]


def test_project_gate_has_priority(project):
    item(phase="implement",now="Do work.\n\nPaused and on hold.")
    assign()
    assert "README" in route(**method())["reason"]
    item(phase="specify")
    commit()
    assert route(**method())["workflow"] == "full"
    item(phase="implement")
    commit()
    assert "proof due" in route(**method())["reason"]


def test_managed_parent_and_changed_child(project, tmp_path):
    put(".claude/pd.local.md","---\nfloor_checks: on\n---\n")
    commit()
    def writer(*args):
        return subprocess.check_output([FLOOR,*args], text=True).strip()
    seed = put(tmp_path/"seed.md",TASK.replace("(test): cases 1; command: `touch MUST_NOT_RUN`","(integration): cases 1"))
    writer("tree","enable")
    writer("tree","init","--max-depth","2","--record",seed)
    root = json.loads(writer("tree","show"))
    children = [dict(id=ITEM+"/"+name,record=TASK.replace("touch MUST_NOT_RUN","true")) for name in ["parser","counter"]]
    spec = dict(operation="split-down",source=ITEM,target=ITEM,revision=root["revision"],
                reason="two independently checked importers",children=children)
    writer("tree","apply",put(tmp_path/"split.json",json.dumps(spec)))
    for child in children:
        git("switch","-qc","floor/"+child["id"])
        writer("done",child["id"])
        git("switch","-q","workitem/"+ITEM)
    first = route(**method())
    assert first["step"] == "combine" and first["outcome"] == "ready", first["reason"]
    assert len(first["basis"]["assignment"]["children"]) == 2
    claim = begin(method())["claim"]
    assert write("check",dict(claim=claim))["valid"]
    pause(claim,result="recorded",receipt="tree show",next="combine")
    fresh = method()
    fresh["host"]["session"] = "new"
    assert route(**fresh)["step"] == "combine"
    git("switch","-q","floor/"+children[0]["id"])
    git("commit","--allow-empty","-qm","changed child")
    git("switch","-q","workitem/"+ITEM)
    stale = route(**fresh)
    assert stale["outcome"] == "blocked" and children[0]["id"] in stale["reason"]
    assert stale["owner"] == "parent"


def test_current_project_links_and_later_transfer(project):
    import test_method_handoff as history
    directory = item(phase="implement").resolve()
    assign(history.TASK)
    draft = history.draft_for(project, directory)
    history.append_checkpoint(directory, draft)
    commit()
    assert "proof due" in route(**method())["reason"]
    ready = dict(draft, id="resolved", previous=draft["id"], open=[])
    history.append_checkpoint(directory,ready)
    commit()
    assert route(**method())["outcome"] == "ready"
    replacement = dict(ready, id="replace", previous=ready["id"], reason="transfer",
                       basis=dict(ready["basis"],task=ITEM + "/other"))
    history.append_checkpoint(directory,replacement)
    commit()
    assert "transferred" in route(**method())["reason"]


def test_superseded_authority_is_not_restored_by_history(project):
    import test_method_handoff as history
    directory = item(phase="implement").resolve()
    assign(history.TASK)
    draft = history.draft_for(project,directory)
    history.append_checkpoint(directory,dict(draft,open=[]))
    commit()
    assert route(**method())["outcome"] == "ready"
    with (directory/"log.md").open("a") as log:
        log.write('## 2026-01-05 16:00+08:00 decision\nQ: criteria signed off?\nA (user, verbatim): "No"\n')
    commit()
    assert route(**method())["outcome"] == "blocked"


def test_invalid_current_example(project):
    import test_method_handoff as history
    directory = item(phase="implement").resolve()
    assign(history.TASK.replace("Reports API example: read report -> total 2","No example"))
    draft = history.draft_for(project,directory)
    history.append_checkpoint(directory,dict(draft,open=[]))
    commit()
    result = route(**method())
    assert "worked" in result["reason"] and result["outcome"] == "blocked"


def test_linked_authority_checked_again_at_entry(project):
    import test_method_handoff as history
    directory = item(phase="implement").resolve()
    assign(history.TASK)
    draft = history.draft_for(project,directory)
    history.append_checkpoint(directory,dict(draft,open=[]))
    commit()
    claim = begin(method())["claim"]
    assert write("check",dict(claim=claim))["valid"]
    put(directory/"authority.md","## Authority\nOwner: someone else\n")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    pause(claim,result="unsent")
    commit()
    fresh = method()
    fresh["host"]["session"] = "new"
    assert route(**fresh)["outcome"] == "blocked"
