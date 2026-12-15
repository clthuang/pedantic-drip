"""B14–B16. Resume a phase without replaying it or widening the request."""
import pytest
from secretary_fixtures import ITEM, commit, git, item, project, put, request, route
from test_secretary_recovery import begin, pause, write

STAMP = "2026-01-01 12:00+08:00"


@pytest.mark.parametrize("phase", ["specify","design","create-plan","implement","verify","finish"])
def test_phase(project,phase):
    item(phase=phase)
    commit()
    result = route(stopAfter="delivery",authority={"merge":"current explicit decision"})
    assert result["outcome"] == "ready" and result["step"] == phase
    assert result["receiver"]["entry"] == ("finish-workitem" if phase == "finish" else phase)
    if phase == "finish":
        assert route()["outcome"] == "blocked"


def test_after_intake(project):
    data = request(intent="new",stopAfter="delivery", evidence=dict(kind="migration",
                   goal="Keep old files readable", limits="Specify draft only", scope=[]))
    claim = begin(data)["claim"]
    item()
    commit()
    pause(claim,result="recorded",next="specify",receipt="README.md",item=ITEM)
    result = route(host={"session":"new","client":"claude","conductor":True})
    assert result["step"] == "specify" and result["receiver"]["item"] == ITEM
    assert result["continuation"]["intent"]["limits"] == "Specify draft only"


@pytest.mark.parametrize("status", ["unknown","interrupted","complete","active"])
def test_verify_marker(project,status):
    item(phase="verify", now="run in flight: verify-change session abc")
    commit()
    source = dict(item=ITEM,session="abc",run="verify-change",head=git("rev-parse","HEAD"),state=status,
                  source="conductor receipt", attempts=2)
    result = route(runObservation=source)
    assert result["receiver"] is None
    assert result["step"] == {"active":"observe", "complete":"record result",
                              "interrupted":"reconcile limits","unknown":"reconcile run"}[status]
    assert route(runObservation=dict(source,session="other"))["step"] == "reconcile run"


def test_verify_rejection(project):
    item(phase="verify",log=f"""## {STAMP} review verify
- R2 blocker module:6 — unmet requirement
## {STAMP} qa
Rejects: review@{STAMP}#R2 — counterexample
""")
    commit()
    answer = route()
    assert answer["receiver"] is None and answer["owner"] == "user"
    assert "R2" in answer["step"] and len(answer["boundary"]["completed"]) == 2


@pytest.mark.parametrize("kind,entry",[("discovery","brainstorm"),("systemic","root-cause-analysis"),
                                      ("formal","create-workitem"),("roadmap","roadmap"),("specialist","specialist")])
def test_intake(project,kind,entry):
    result = route(intent="new",stopAfter="delivery",evidence={"kind":kind})
    assert result["receiver"]["entry"] == entry
    assert not (project/"docs").exists()


def test_caps_and_narrow_stop(project):
    item(phase="design",log=f"## {STAMP} capped Plan\n")
    commit()
    assert route()["outcome"] == "blocked"
    item(phase="design")
    commit()
    answer = route(stopAfter="design")
    assert answer["receiver"]["type"] == "bounded" and "entry" not in answer["receiver"]
    item(phase="implement",now="Plan invalidated. Approval required.")
    commit()
    assert route()["outcome"] == "blocked"


def test_source_and_promotion(project):
    source = "2026-01-01-source"
    path = f"docs/dev_artifacts/brainstorms/{source}.md"
    put(path,f"---\nid: {source}\ntype: brainstorm\nstatus: active\n---\n## Now\nClarify next use.\n## Log\n")
    commit()
    query = dict(stopAfter="delivery", target={"id":source})
    assert route(**query)["receiver"]["section"] == "brainstorm"
    directory = item()
    readme = directory/"README.md"
    readme.write_text(readme.read_text().replace("status: active",f"status: active\norigin: brainstorms/{source}.md"))
    commit()
    assert route(**query)["subject"]["id"] == ITEM


def test_backlog_and_dependency(project):
    backlog = put("docs/dev_artifacts/backlog.md",f"- [ ] {ITEM} — original request\n")
    plan = put("docs/dev_artifacts/plans/outcome.md","---\nid: outcome\ntype: plan\nstatus: active\nroadmap:\n  - planned: second\n    after: [missing]\n---\n## Now\nPending\n## Log\n")
    commit()
    before = backlog.read_bytes()
    assert route(target={"id":ITEM,"kind":"backlog"})["step"] == "confirm promotion"
    assert route(target={"id":"outcome"})["outcome"] == "blocked"
    assert backlog.read_bytes() == before and plan.is_file()
