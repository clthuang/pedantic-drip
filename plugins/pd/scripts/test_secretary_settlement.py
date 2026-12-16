"""Scoped review. A later operation never borrows an earlier decision."""
import pytest

from secretary_fixtures import ITEM, commit, git, item, project, put, request, route
from test_secretary_recovery import begin, files, pause, resume, start, write


def test_branchless_run_owns_the_checkout(project):
    put("docs/dev_artifacts/brainstorms/current.md",
        "---\nid: current\ntype: brainstorm\nstatus: active\n---\n## Now\nrun in flight: research session who\n## Log\n")
    commit()
    assert route(**start())["outcome"] == "blocked"


@pytest.mark.parametrize("removed", [False, True])
def test_dirty_metadata_cannot_hide_an_owner(project, removed):
    path = item()/"README.md"
    commit()
    if removed:
        path.unlink()
    else:
        put(path,path.read_text().replace("status: active","status: done"))
    assert route(**start())["outcome"] == "blocked"


def test_backward_move_does_not_refund_other_tasks(project):
    item(phase="implement",log=f"""## 2026-01-02 00:00+08:00 run implement-tasks
- task 1: failed, cycles 3, branch pd/{ITEM}/task-1
## 2026-01-02 01:00+08:00 phase implement -> create-plan (back)
Invalidates: task 2
## 2026-01-03 01:00+08:00 phase create-plan -> implement
""")
    commit()
    assert "task 1" in route(stopAfter="delivery")["reason"]


def test_typed_selector_never_starts_a_different_kind(project):
    put("request.md","Correct spelling in the tooltip")
    commit()
    data = start(source="request.md")
    data.update(intent="resume",target={"kind":"native","id":ITEM})
    prior = pause(begin(data)["claim"])
    for continuation in (None, prior["id"]):
        wrong = route(**resume(target=dict(kind="workitem",id=ITEM),continuation=continuation))
        assert wrong["outcome"] == "blocked" and not wrong["receiver"]


def test_alternative_recovers_the_real_phase(project):
    item(phase="design")
    commit()
    pause(begin(request(stopAfter="plan"))["claim"],result="recorded",next="ignore this hint")
    from secretary_route import alternative
    from secretary_state import records
    from secretary_observation import checkout
    basis = checkout()
    [current] = records(basis).values()
    assert "design" in alternative(current,basis)["step"].lower()


@pytest.mark.parametrize("file,old,new",[
    ("log.md",'"Yes"','"Yes, except B1"'),
    ("shape.md","Parse the input.","Use a different plan.")])
def test_applicable_approval_and_current_plan(project,file,old,new):
    path = item(phase="implement")/file
    put(path,path.read_text().replace(old,new))
    commit()
    assert route(stopAfter="delivery")["outcome"] == "blocked"


def release(claim):
    return dict(operation=claim["operation"],session=claim["session"],stopped=True,settled=True,
                source="Verified coordinator exit and checked the actual file")


@pytest.mark.parametrize("action", ["check", "checkpoint", "pause", "close"])
def test_observing_pending_work_does_not_grant_ownership(project, action):
    owner = begin(start())["claim"]
    cold = route(**resume())
    assert cold["outcome"] == "blocked"
    recovery = {k: cold["continuation"][k] for k in ("id", "revision", "session", "operation")}
    saved, = files()
    before = saved.read_bytes()
    body = dict(claim=recovery, result="passed", receipt="tooltip test", next="check")
    assert write(action, body, 2)["error"] == "conflict"
    assert saved.read_bytes() == before
    assert write("check", dict(claim=owner))["valid"]


def test_checkpoint_rotates_ownership_and_preserves_cold_reconciliation(project):
    first = begin(start())["claim"]
    current = write("checkpoint", dict(claim=first, result="edited", receipt="tooltip.txt", next="check"))["claim"]
    assert write("check", dict(claim=current))["valid"]
    cold = route(**resume())
    saved, = files()
    assert current["ownerKey"] not in saved.read_text() and current["ownerKey"] not in str(cold)
    assert write("check", dict(claim=dict(current, ownerKey=first["ownerKey"])), 2)["error"] == "conflict"
    recovery = {k: cold["continuation"][k] for k in ("id", "revision", "session", "operation")}
    body = dict(claim=recovery, result="unsent", receipt="checked worker exit", next="check")
    for invalid in (None, release(first), dict(release(current), settled=False)):
        assert write("pause", dict(body, reconcile=invalid), 2)["error"] == "conflict"
    assert write("pause", dict(body, reconcile=release(current)))["state"] == "paused"
    assert route(**resume())["outcome"] == "ready"
    assert write("check", dict(claim=current), 2)["error"] == "conflict"


def test_interrupted_worker_owns_claim_until_its_own_release(project):
    first = begin(start())["claim"]
    pause(first,result="unsent",next="edit",reconcile=release(first))
    second = begin(resume())["claim"]
    interrupted = pause(second,result="interrupted",next="edit")
    cold = resume()
    cold["host"]["session"] = "third"
    assert route(**cold)["outcome"] == "blocked"
    assert begin(start("Another request"),2)["error"] == "conflict"
    pending = interrupted["claim"]
    assert pending["operation"] == second["operation"] and interrupted["state"] == "active"
    assert write("check",dict(claim=pending),2)["error"] == "conflict"
    for stale in (None,release(first)):
        assert write("pause",dict(claim=pending,result="unsent",receipt="wrong release",
                                  next="edit",reconcile=stale),2)["error"] == "conflict"
    pause(pending,result="unsent",next="edit",reconcile=release(pending))
    assert route(**cold)["outcome"] == "ready"


@pytest.mark.parametrize("failure", ["review", "qa", "gate","code"])
def test_finish_cannot_use_failed_or_unrelated_verify(project,failure):
    directory = item(phase="finish")
    path = directory/"log.md"
    original = path.read_text()
    if failure == "code":
        put("tooltip.txt","change after QA")
    else:
        text = original.replace("review verify","review design") if failure=="review" else (
            original.replace("-> pass","-> fail") if failure=="qa" else original.replace("gate verify — pass","gate verify — fail"))
        put(path,text)
    commit()
    assert route(stopAfter="delivery",authority={"merge":"owner ruling"})["outcome"] == "blocked"


def test_small_design_and_plan_stops_before_implementation(project):
    readme = item(phase="design")/"README.md"
    put(readme,readme.read_text().replace("mode: standard","mode: small"))
    commit()
    result = route(stopAfter="plan")
    assert result["outcome"] == "ready" and result["receiver"]["section"] == "design"
    assert result["receiver"]["stop"] == "plan"


def test_pause_has_same_result_in_preview(project):
    data = start()
    pause(begin(data)["claim"])
    cold = request(host=data["host"])
    before = route(**cold)
    assert before["outcome"] == "blocked"
    assert route(**dict(cold,preview=True))["reason"] == before["reason"]


def test_status_discovers_current_run(project):
    item(phase="verify",now="run in flight: verify-change session other")
    commit()
    decision = route(intent="inspect",stopAfter="status")
    assert decision["workflow"] == "full" and decision["step"] == "reconcile run"
    assert decision["receiver"] is None


def test_finish_rechecks_qa_immediately_before_dispatch(project):
    item(phase="finish")
    commit()
    claim = begin(request(stopAfter="delivery",authority={"merge":"explicit owner approval"}))["claim"]
    assert write("check",dict(claim=claim))["valid"]
    put("tooltip.txt","unreviewed edit")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"


def test_dynamic_status_shows_no_receiver(project):
    from test_secretary_dynamic import assign
    assign()
    result = route(intent="inspect",stopAfter="status",preference="dynamic")
    assert result["workflow"] == "dynamic" and result["receiver"] is None
    assert result["outcome"] == "answer" and result["step"] == "resolve assignment"


def test_handoff_names_the_command_without_authorizing_a_phase(project):
    item()
    commit()
    result = route(host=dict(client="codex",session="next"))
    assert result["outcome"] == "handoff" and result["boundary"]["action"] is None
    assert result["receiver"]["reference"] == {"command":"specify","item":ITEM}
    assert "entry" not in result["receiver"]
