"""Race real processes, checkout bytes and disk claims with a shared-store identity fixture."""
import concurrent.futures
import json
from pathlib import Path
import subprocess
import sys

import pytest

from secretary_fixtures import SCRIPTS, git, project
from test_secretary_recovery import begin, files, pause, resume, start, write


# A disposable clone supplies a second root and index. Only repository identity
# is shared here. The normal unmodified reader rejects a clone in test_secretary_recovery.
CLIENT = """
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import secretary_observation as observation
import secretary_route as router
import secretary_state as state
observation.facts.git_common_dir = lambda root: Path(sys.argv[2])
request = json.load(sys.stdin)
action = sys.argv[3]
try:
    if action == "route":
        response = router.route(request)
    else:
        response = state.write(action,request)
    print(json.dumps(response))
except state.Refusal as exc:
    print(json.dumps(dict(error=exc.code)))
"""


@pytest.mark.parametrize("scenario", ["transfer", "race", "dirty"])
def test_transfer_and_source_claim(project, tmp_path, scenario):
    source = begin(start())["claim"]
    pause(source, result="recorded", next="edit")
    destination = tmp_path/"destination"
    git("clone","-q",str(project),str(destination))

    def client(path,action,**body):
        args = [sys.executable,"-B","-c",CLIENT,str(SCRIPTS),str(project/".git"),action]
        raw = subprocess.check_output(args,input=json.dumps({"version":1, **body}),text=True,cwd=path,timeout=20)
        return json.loads(raw)

    old = resume(continuation=source["id"])
    fresh = dict(old,host=dict(client="codex",session="destination"),
                 options=dict(transfer=True),authority=dict(transfer="explicit request"))
    claims = []
    for path, req in ((project,old),(destination,fresh)):
        choice = client(path,"route",**req)
        assert choice["outcome"] == "ready", choice["reason"]
        claims.append((path,dict(request=req,token=choice["token"])))
    if scenario == "dirty":
        (project/"tooltip.txt").write_text("unexpected change")
        assert client(destination,"begin",**claims[1][1])["error"] == "conflict"
        assert json.loads(files()[0].read_text())["state"] == "paused"
        return

    def launch(pair):
        path, body = pair
        return path, client(path,"begin",**body)
    if scenario == "race":
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(launch,claims))
    else:
        outcomes = [launch(pair) for pair in reversed(claims)]
        assert outcomes[0][1]["state"] == "active"
    [(winner, active)] = [(p,r) for p,r in outcomes if "claim" in r]
    assert [r.get("error") for p,r in outcomes if p != winner] == ["conflict"]
    assert client(winner,"check",claim=active["claim"])["valid"]
    assert write("pause",dict(claim=source,result="recorded",next="check",receipt="late"),2)["error"] == "conflict"
    saved, = files()
    assert Path(json.loads(saved.read_text())["basis"]["root"][0]) == winner
    if winner == destination:
        assert client(project,"check",claim=active["claim"])["error"] == "conflict"
        assert client(project,"route",**old)["outcome"] != "ready"
        unrelated = start("Different objective",session="another")
        selection = client(project,"route",**unrelated)
        assert selection["outcome"] == "ready"
        other = client(project,"begin",request=unrelated,token=selection["token"])
        assert client(project,"check",claim=other["claim"])["valid"]
