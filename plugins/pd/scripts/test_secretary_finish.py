"""Bound recovery to the work item's actual Verify pass."""
import pytest

from secretary_fixtures import ITEM, SCRIPTS, commit, git, item, project, put, request, route
from test_secretary_recovery import begin, pause, resume, start, write

PERMISSION = dict(stopAfter="delivery",authority={"merge":"current specific ruling"})


def test_named_item_is_never_a_ticket(project):
    put("request.md","Correct spelling only")
    commit()
    data = start(source="request.md")
    data.update(intent="resume",target={"kind":"native","id":ITEM})
    pause(begin(data)["claim"])
    assert route(**resume(target={"id":ITEM}))["outcome"] == "blocked"
    assert route(**resume(target=data["target"]))["outcome"] == "ready"
    policy = (SCRIPTS.parent/"references/secretary-routing.md").read_text()
    assert '--workitem=<id>' in policy and '{"kind":"workitem","id":"<id>"}' in policy


def test_security_review_after_verify_is_a_different_step(project):
    log = item(phase="finish")/"log.md"
    put(log,log.read_text()+"## 2026-01-03 13:02+08:00 review security-reviewer\nSummary: no blockers\n")
    commit()
    assert route(**PERMISSION)["outcome"] == "ready"
    put(log,log.read_text()+"- R3 blocker src/test.py:1 — a new blocker\n")
    commit()
    assert route(**PERMISSION)["outcome"] == "blocked"


@pytest.mark.parametrize("issue", ["Q1","R1","QB1","QX1"])
@pytest.mark.parametrize("invalid", [None,"no repair","unrelated","later edit"])
def test_only_a_traceable_repair_may_follow_review(project,issue,invalid):
    log = item(phase="finish")/"log.md"
    review_head = git("rev-parse","HEAD")
    text = log.read_text()
    if issue=="R1":
        text = text.replace("approved.","changes requested.").replace("Stage: mvp","Stage: mvp\n- R1 blocker app:1 — fix the tooltip")
    put("tooltip.txt","repaired")
    commit()
    fixed = git("rev-parse","HEAD")
    if invalid=="later edit":
        put("tooltip.txt","unrelated change")
        commit()
    qa_head = git("rev-parse","HEAD")
    receipt = "Ran: `check` -> pass"
    if invalid!="no repair":
        recorded = review_head if invalid=="unrelated" else fixed
        receipt += f"\nFixed: {issue} by {recorded} — tooltip test"
    if issue=="R1":
        receipt += "\nCloses: review@2026-01-03 12:00+08:00#R1"
    put(log,text.replace("\nCommit: "+review_head,"\nCommit: "+qa_head).replace("Ran: `check` -> pass",receipt))
    commit()
    decision = route(**PERMISSION)
    assert decision["outcome"] == ("ready" if not invalid else "blocked"), decision["reason"]


@pytest.mark.parametrize("mode,decision,proof,ready",[
    ("express","Skip code review","pass",True),
    ("express","Do not skip code review","pass",False),
    ("express","Skip code review","fail",False),
    ("standard","Skip code review","pass",False)])
def test_express_skip_needs_reason_and_both_checks(project,mode,decision,proof,ready):
    express_log(mode,decision,proof)
    commit()
    result = route(**PERMISSION)
    assert result["outcome"] == ("ready" if ready else "blocked"), result["reason"]


def express_log(mode="express",decision="Skip code review",proof="pass"):
    folder = item(phase="finish")
    log, readme, plan = folder/"log.md", folder/"README.md", folder/"plan.md"
    if mode=="express":
        put(readme,readme.read_text().replace("mode: standard","mode: express"))
        put(folder/"shape.md","## Requirements\n"+plan.read_text().partition("## Plan\n")[2])
        plan.unlink()
    before = log.read_text().partition("## 2026-01-03")[0]
    after = log.read_text().partition("## 2026-01-03 12:01")[2]
    put(log,before+f"## 2026-01-03 12:00+08:00 decision\nDecision: {decision}\nReason: Known one-line edit.\n"
        +"## 2026-01-03 12:01"+after.replace("Ran: `check`",f"Ran: `true` -> {proof}\nRan: `check`"))
    return log


WITHDRAWAL = ('## 2026-01-03 12:01+08:00 decision\nQ: Skip code review?\n'
              'A (user, verbatim): "Do not skip code review."\n')


@pytest.mark.parametrize("ruling,after_qa,ready",[
    (WITHDRAWAL,False,False),
    (WITHDRAWAL,True,False),
    (WITHDRAWAL.replace("Do not skip code review.","No."),False,False),
    (WITHDRAWAL + "## 2026-01-03 12:01+08:00 decision\nA (conductor): Skip code review\nReason: Small edit.\n",False,False),
    ('## 2026-01-03 12:01+08:00 decision\nQ: Change scope?\nA (user, verbatim): "No."\n',False,True)])
def test_express_review_ruling_stays_current(project,ruling,after_qa,ready):
    log = express_log()
    boundary = "## 2026-01-03 12:02" if after_qa else "## 2026-01-03 12:01"
    put(log,log.read_text().replace(boundary,ruling+boundary))
    commit()
    result = route(**PERMISSION)
    assert result["outcome"] == ("ready" if ready else "blocked"), result["reason"]


MISSING_REVIEW = "review@2026-01-03 12:00+08:00#R0"
WAIVER = ('## 2026-01-03 12:02+08:00 decision\nQ: Waive the missing review?\n'
          f'A (user, verbatim): "Yes."\nCloses: {MISSING_REVIEW}\n')


@pytest.mark.parametrize("ruling,ready",[
    ("",False),
    (WAIVER,True),
    (WAIVER.replace("Yes.","Waive the missing review."),True),
    (WAIVER.replace("Yes.","Do not waive it."),False),
    (WAIVER.replace("user, verbatim","conductor"),False),
    (WAIVER.replace("12:00","11:00"),False),
    (WAIVER.replace("Waive the missing review?","Approve the tooltip?"),False),
    (WAIVER + WITHDRAWAL.replace("12:01","12:02"),False)])
def test_only_the_owner_can_waive_a_missing_review(project,ruling,ready):
    log = item(phase="finish")/"log.md"
    text = log.read_text().replace("review verify — reviewer","review verify — none")
    text = text.replace("approved.","changes requested.").replace("Stage: mvp","Stage: mvp\n- R0 blocker app:1 — missing review")
    # A QA closure must never substitute for an applicable user decision.
    if not ready:
        text = text.replace("Ran: ",f"Closes: {MISSING_REVIEW}\nRan: ")
    put(log,text.replace("## 2026-01-03 12:02",ruling+"## 2026-01-03 12:02"))
    commit()
    result = route(**PERMISSION)
    assert result["outcome"] == ("ready" if ready else "blocked"), result["reason"]


def test_none_cannot_look_like_an_approved_review(project):
    log = item(phase="finish")/"log.md"
    put(log,log.read_text().replace("review verify — reviewer","review verify — none"))
    commit()
    assert route(**PERMISSION)["outcome"] == "blocked"


def test_replacement_review_supplies_the_missing_proof(project):
    log = item(phase="finish")/"log.md"
    text = log.read_text()
    start = "## 2026-01-03 12:00+08:00 review verify — "
    missing = (f"{start}none\nVerdict: changes requested. Commit: {git('rev-parse','HEAD')}.\n"
               "Stage: mvp\n- R0 blocker app:1 — missing review\n")
    text = text.replace(start,missing+start.replace("12:00","12:01"))
    put(log,text.replace("reviewer\n",f"reviewer\nCloses: {MISSING_REVIEW}\n"))
    commit()
    assert route(**PERMISSION)["outcome"] == "ready"


def test_configured_fixture_inside_artifacts_is_still_qa_input(project):
    path = "docs/dev_artifacts/tests/example.csv"
    file = put(path,"old")
    item(phase="finish")
    put(".claude/pd.local.md","---\nqa_battery:\n  - check\nfixture_paths:\n  - docs/dev_artifacts/tests\n---\n")
    commit()
    claim = begin(request(**PERMISSION))["claim"]
    assert write("check",dict(claim=claim))["valid"]
    put(file,"changed")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    pause(claim,result="unsent")
    assert route(host={"client":"claude","session":"later","conductor":True},**PERMISSION)["outcome"] == "blocked"


@pytest.mark.parametrize("path,ready",[("tests/test_tooltip.py",True),("other.txt",False)])
def test_proof_commit_precedes_fix_without_covering_unrelated_edits(project,path,ready):
    log = item(phase="finish")/"log.md"
    before = git("rev-parse","HEAD")
    text = log.read_text()
    put(path,"regression")
    git("add","--",path)
    git("commit","-qm","Commit the failing test before its fix")
    put("tooltip.txt","fix")
    git("commit","-qm","Apply the correction","--","tooltip.txt")
    fixed = git("rev-parse","HEAD")
    line = f"Fixed: Q3 by {fixed} — tests/test_tooltip.py::test_receipt"
    put(log,text.replace("\nCommit: "+before,"\nCommit: "+fixed).replace("Ran: ",line+"\nRan: "))
    commit()
    decision = route(**PERMISSION)
    assert (decision["outcome"] == "ready") == ready, decision["reason"]


def test_old_verify_approval_does_not_cover_new_qa(project):
    log = item(phase="finish")/"log.md"
    text = log.read_text()
    put(log, text.replace("## 2026-01-03 12:01", "## 2026-01-03 12:00+08:00 run verify-change\n"
                          "## 2026-01-03 12:01"))
    commit()
    assert route(**PERMISSION)["outcome"] == "blocked"


def test_draft_only_exit_closes_local_request_without_approving_or_publishing(project):
    folder = item()
    commit()
    head = git("rev-parse","HEAD")
    claim = begin(request(stopAfter="specify"))["claim"]
    draft = put(folder/"shape.md","## Requirements\nB1: original -> supported\n")
    result = write("close",dict(claim=claim,result="completed",receipt=str(draft)))
    assert result["state"] == "closed" and git("rev-parse","HEAD") == head
    assert draft.is_file() and "phase: specify" in (folder/"README.md").read_text()
    assert not (folder/"log.md").read_text()
    assert "closed" in route(continuation=result["id"])["reason"]
    assert route(stopAfter="delivery")["outcome"] == "blocked"
