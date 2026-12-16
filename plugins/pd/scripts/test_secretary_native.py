"""B9–B10. Real edits and a real local check in a Git-only project."""
import subprocess
import sys

from secretary_fixtures import commit, git, project, put, route
from test_secretary_recovery import begin, files, pause, resume, start, write


def test_ordinary_edit_then_cold_check(project):
    put("verify.py", "from pathlib import Path\nassert Path('tooltip.txt').read_text()=='received'\n")
    commit()
    put("unrelated","keep")
    base = git("rev-parse","HEAD")
    claim = begin(start())["claim"]
    assert write("check",dict(claim=claim))["valid"]
    tooltip = put("tooltip.txt","received")
    timestamp = tooltip.stat().st_mtime_ns
    pause(claim)
    assert route(**resume())["receiver"] == {"type":"native"}
    assert route(**resume())["step"] == "check"
    claim = begin(resume())["claim"]
    assert write("check",dict(claim=claim))["valid"]
    subprocess.run([sys.executable,"verify.py"],check=True)
    write("close",dict(claim=claim,result="passed",receipt="verify.py"))
    assert tooltip.stat().st_mtime_ns == timestamp and git("diff","--name-only") == "tooltip.txt"
    assert git("rev-parse","HEAD") == base and (project/"unrelated").read_text() == "keep"
    assert not (project/"docs").exists()


def test_risk_escalation_and_host(project):
    pause(begin(start())["claim"])
    assert route()["outcome"] == "handoff"
    decision = route(**resume(evidence={"kind":"migration"}))
    assert decision["outcome"] == "blocked" and "Full" in decision["reason"]
    assert route(**resume(preference="full"))["outcome"] == "blocked"


def test_explicit_adoption_requires_a_durable_request(project):
    data = start(source="ticket.md")
    data.update(intent="resume",target={"kind":"native","id":"ticket"})
    assert route(**data)["outcome"] == "blocked"
    put("ticket.md","Fix the tooltip to show received and run the component test. No commit.")
    commit()
    put("tooltip.txt","received")
    assert route(**data)["outcome"] == "ready"
    assert route(**data)["step"] == "inspect edit"
    assert not files()
