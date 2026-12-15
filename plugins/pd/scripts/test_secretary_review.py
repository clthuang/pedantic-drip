"""Production review regressions. Each negative has a matching eligible control."""
from pathlib import Path

import pytest

from secretary_fixtures import ITEM, SCRIPTS, commit, git, item, project, put, request, route
from test_secretary_recovery import begin, files, pause, resume, start, write
from test_secretary_dynamic import method, assign


def test_live_project_excludes_new_native_before_and_after_claim(project):
    claim = begin(start())["claim"]
    item(phase="implement",now="run in flight: implement-tasks session other")
    # Even before another coordinator commits its marker the checkout is busy.
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    pause(claim,result="unsent")
    commit()
    assert route(**start("Another task"))["outcome"] == "blocked"


@pytest.mark.parametrize("scope", ["review","diagnosis","plan","design"])
def test_implement_never_answers_a_narrower_question(project,scope):
    item(phase="implement")
    commit()
    result = route(stopAfter=scope)
    assert result["outcome"] != "ready" and result["boundary"]["action"] is None


@pytest.mark.parametrize("status,owner", [("failed","user"),("wrong-test","conductor")])
def test_recorded_task_stop(project,status,owner):
    item(phase="implement", log=f"## 2026-01-01 10:00+08:00 run implement-tasks\n- task 1: {status}, cycles 3, branch pd/{ITEM}/task-1\n")
    commit()
    result = route(stopAfter="delivery")
    assert result["owner"] == owner and result["receiver"] is None and "task 1" in result["reason"]


def test_narrowing_persists(project):
    pause(begin(start())["claim"])
    claim = begin(resume(stopAfter="review",evidence={"limits":"No writes to the product"}))["claim"]
    pause(claim,next="review",result="recorded")
    decision = route(host={"client":"codex","session":"third"})
    assert decision["boundary"]["stopAfter"] == "review"
    assert decision["step"] == "review" and "No writes" in decision["continuation"]["intent"]["limits"]


def test_adopt_native_then_preserve_original_proof_on_conflict(project):
    put("ticket.md","Fix spelling only")
    commit()
    data = start(source="ticket.md")
    data.update(intent="resume",target={"kind":"native","id":"ticket"})
    claim = begin(data)["claim"]
    assert write("check",dict(claim=claim))["valid"]
    put("tooltip.txt","received")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    pause(claim,result="unsent")
    assert "changed" in route(**resume())["reason"]


def test_join_multiple_owners_before_deciding(project):
    a = begin(start())["claim"]
    pause(a)
    assert route(**start(session="another"))["outcome"] == "blocked"
    item()
    commit()
    answer = route(**resume())
    assert {c["id"] for c in answer["alternatives"]} == {ITEM,a["id"]}
    assert any("reconcile" in c["step"] for c in answer["alternatives"])
    assert answer["receiver"] is None


def test_direct_method_cannot_inherit_without_scope(project):
    assign()
    data = method()
    data["stopAfter"] = "inherit"
    assert route(**data)["outcome"] == "blocked"
    assert not files()


@pytest.mark.parametrize("kind", ["brainstorm","rca"])
def test_bind_new_source_without_workitem_branch(project,kind):
    data = request(intent="new",stopAfter="delivery",evidence=dict(
        kind="discovery" if kind=="brainstorm" else "systemic",goal="Clarify the goal"))
    claim = begin(data)["claim"]
    folder = "brainstorms" if kind=="brainstorm" else "rca"
    put(f"docs/dev_artifacts/{folder}/source.md",f"---\nid: source\ntype: {kind}\nstatus: active\n---\n## Now\nNext question\n## Log\n")
    commit()
    pause(claim,result="recorded",source={"kind":kind,"id":"source"},next="clarify")
    cold = route(host={"session":"another","client":"claude","conductor":True})
    assert cold["outcome"] == "ready" and cold["subject"]["id"] == "source"


def test_verify_requires_artifacts_and_proof(project):
    directory = item(phase="verify")
    for name in ("shape.md","plan.md"):
        (directory/name).unlink(missing_ok=True)
    commit()
    assert route(stopAfter="delivery")["outcome"] == "blocked"


def test_source_revalidation_rejects_new_head_or_recycled_path(project):
    import secretary_route as router
    import secretary_observation as obs
    original = obs.checkout()
    current = dict(basis={**original,"inputs":obs.fingerprint(["tooltip.txt"])},
                   intent={"scope":["tooltip.txt"]})
    router.verify_source(current)
    git("commit","--allow-empty","-qm","source advanced")
    with pytest.raises(obs.Hold):
        router.verify_source(current)
    changed = obs.checkout()
    changed["gitdir"][2] += 1
    with pytest.raises(obs.Hold):
        router.verify_source(dict(current,basis=changed))


def test_current_artifacts_rechecked_before_entry(project):
    directory = item(phase="implement")
    commit()
    data = request(stopAfter="delivery")
    claim = begin(data)["claim"]
    assert write("check",dict(claim=claim))["valid"]
    put(directory/"plan.md","pending replacement")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    pause(claim, result="unsent")
    assert route(host={"session":"fresh","client":"claude","conductor":True})["outcome"] == "blocked"


def test_explicit_managed_child_checks_own_writer_and_project(project):
    directory = item(phase="implement")
    put(".claude/pd.local.md","---\nfloor_checks: on\n---\n")
    commit()
    git("switch","-qc","floor/"+ITEM+"/parser")
    result = route(**method(target={"kind":"task","id":ITEM+"/parser"}))
    assert result["outcome"] == "blocked" and "writer" in result["reason"]
    assert result["owner"] == "parent"
    item(phase="implement",now="Project on hold.")
    commit()
    assert "README" in route(**method(target={"kind":"task","id":ITEM+"/parser"}))["reason"]


def test_express_uses_the_single_task_in_requirements(project):
    directory = item(phase="implement")
    readme, plan = directory/"README.md", directory/"plan.md"
    put(readme, readme.read_text().replace("mode: standard","mode: express"))
    put(directory/"shape.md", "## Requirements\n" + plan.read_text().partition("## Plan\n")[2])
    plan.unlink()
    put(directory/"log.md","")
    commit()
    assert route(stopAfter="delivery")["outcome"] == "ready"


def test_verify_requires_merged_task_proof(project):
    directory = item(phase="verify")
    log = directory/"log.md"
    put(log,log.read_text().partition("## 2026")[0])
    commit()
    assert "missing run proof" in route(stopAfter="delivery")["reason"]


def test_specify_draft_is_not_repeated_on_third_session(project):
    directory = item()
    commit()
    claim = begin(request(stopAfter="specify"))["claim"]
    put(directory/"shape.md","## Requirements\nB1: a -> b\n")
    commit()
    pause(claim, result="edited", receipt="shape.md", next="ask for approval")
    cold = route(host=dict(client="claude",session="later",conductor=True))
    assert cold["outcome"] == "blocked" and cold["owner"] == "user"


def test_completed_review_not_dispatched_again(project):
    assign()
    data = method()
    data["stopAfter"] = "review"
    claim = begin(data)["claim"]
    next_claim = write("checkpoint", dict(claim=claim, result="recorded",
                                         receipt="evidence", next="review"))["claim"]
    pause(next_claim,result="passed",receipt="review submission",next="owner decides")
    data["host"]["session"] = "later"
    data["stopAfter"] = "inherit"
    result = route(**data)
    assert result["outcome"] == "blocked" and result["owner"] == "user"
