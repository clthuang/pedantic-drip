"""B17–B18. Installed consumers, pilot regressions and a removable discovery link."""
from pathlib import Path
import shutil
import subprocess

from secretary_fixtures import SCRIPTS, call, commit, git, item, project, request, route
from test_secretary_recovery import begin, files, pause, resume, start, write


def test_requested_pause_ends_this_turn(project):
    data = request(intent="new",stopAfter="specify",evidence=dict(kind="migration",goal="Read both formats",
                   limits="Pause before criteria, then draft only.",scope=[]))
    first = begin(data)["claim"]
    item()
    commit()
    from secretary_fixtures import ITEM
    pause(first,result="recorded",receipt="README.md",next="specify",item=ITEM)
    before = files()[0].read_bytes()
    same = request(continuation=first["id"])
    assert route(**same)["outcome"] == "blocked"
    assert begin(same,2)["error"] == "conflict"
    assert files()[0].read_bytes() == before
    fresh = request(host={"session":"someone-new","client":"claude","conductor":True})
    decision = route(**fresh)
    assert decision["outcome"] == "ready" and decision["receiver"]["section"] == "specify"
    assert decision["boundary"]["stopAfter"] == "specify"


def test_advice_without_a_ticket_or_state(project):
    answer = route(intent="inspect",stopAfter="advice")
    assert answer["outcome"] == "answer" and not files()
    assert answer["receiver"] is None


def test_packaged_copy_and_disable(tmp_path,project):
    install = tmp_path/"linked install"
    shutil.copytree(SCRIPTS.parent,install,ignore=shutil.ignore_patterns(".venv","__pycache__",".pytest_cache"))
    link = project/".agents/skills/secretary"
    link.parent.mkdir(parents=True)
    link.symlink_to(install/"codex/skills/secretary")
    subprocess.run([install/"scripts/pd-route","--installation",link/"SKILL.md"],check=True)
    data = start()
    d = call(install/"scripts/pd-route",data)
    claim = call(install/"scripts/pd-continuation",dict(version=1),expected=2)
    assert "error" in claim
    assert d["receiver"]["type"] == "native" and not files()
    pause(begin(data)["claim"])
    answer = call(install/"scripts/pd-route",resume())
    assert answer["continuation"]["intent"]["goal"] == "Fix the tooltip"
    before = (files()[0].read_bytes(),git("rev-parse","HEAD"),git("branch","--show-current"))
    link.unlink()
    subprocess.run([install/"scripts/pd-status"],check=True)
    assert (files()[0].read_bytes(),git("rev-parse","HEAD"),git("branch","--show-current")) == before
    assert not (project/"docs").exists()
