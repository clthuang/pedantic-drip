"""B19–B24. Each call except fault injection is a new process."""
import concurrent.futures
import json
from pathlib import Path
import subprocess

import pytest

from secretary_fixtures import SCRIPTS, call, commit, git, project, put, request, route


def start(goal="Fix the tooltip", session="first", **extras):
    return request(intent="new", stopAfter="delivery", host={"client":"codex","session":session},
                   evidence=dict(kind="local", goal=goal, success="received appears", check="tooltip test",
                                 scope=["tooltip.txt"], limits="No commit", **extras))


def write(action, body, expect=0):
    proc = subprocess.run([SCRIPTS/"pd-continuation",action], input=json.dumps(dict(version=1, **body)),
                          text=True, capture_output=True, timeout=30)
    assert proc.returncode == expect, (proc.stdout, proc.stderr)
    return json.loads(proc.stdout)


def begin(data, expect=0):
    decision = route(**data)
    return write("begin",dict(request=data, token=decision.get("token")),expect)


def resume(**kwargs):
    return request(host={"client":"codex","session":"second"}, **kwargs)


def pause(claim, **changes):
    return write("pause", dict(dict(claim=claim, result="edited", receipt="tooltip.txt", next="check"), **changes))


def files():
    return list((Path.home()/".claude/pd/secretary/v1").glob("*/*.json"))


def test_cold_start_and_close(project):
    first = begin(start(transcript="omitted", unused="PRIVATE_SENTINEL"))
    claim = first["claim"]
    assert write("check",dict(claim=claim))["valid"]
    assert route(**resume())["outcome"] == "blocked"
    put("tooltip.txt","received")
    assert write("check",dict(claim=claim),2)["error"] == "conflict"
    paused = pause(claim)
    saved, = files()
    assert saved.stat().st_mode & 0o777 == 0o600 and saved.parent.stat().st_mode & 0o777 == 0o700
    original = saved.read_text()
    assert "PRIVATE_SENTINEL" not in original
    decision = route(**resume())
    assert decision["step"] == "check" and decision["outcome"] == "ready"
    assert decision["continuation"]["intent"]["limits"] == "No commit"
    assert decision["boundary"]["completed"][0]["result"] == "edited"
    assert route(**resume(stopAfter="status"))["outcome"] == "answer"
    assert saved.read_text() == original
    second = begin(resume())["claim"]
    assert second["id"] == paused["claim"]["id"] and second["operation"] != claim["operation"]
    write("close",dict(claim=second,result="passed",receipt="tooltip test"))
    assert "tooltip" not in saved.read_text()
    assert "closed" in route(**resume(continuation=claim["id"]))["reason"]
    assert write("pause",dict(claim=claim),2)["error"] == "conflict"


def test_ambiguity_and_unresolved_operation(project):
    a = begin(start())["claim"]
    assert begin(start(session="race"),2)["error"] == "conflict"
    pause(a)
    b = begin(start("Another goal"))["claim"]
    pause(b)
    before = [f.read_bytes() for f in files()]
    answer = route(**resume())
    assert {x["id"] for x in answer["alternatives"]} == {a["id"],b["id"]}
    assert answer["receiver"] is None and answer["outcome"] == "clarify"
    assert route(**resume(continuation="absent"))["outcome"] == "blocked"
    assert before == [f.read_bytes() for f in files()]
    assert route(**resume(continuation=b["id"]))["outcome"] == "ready"
    git("checkout","-qb","different")
    assert route(**resume(continuation=b["id"]))["outcome"] == "handoff"


@pytest.mark.parametrize("race", ["create","same","different"])
def test_competing_starts(project, race):
    requests = [start(session="one"), start(session="two")]
    if race != "create":
        first = begin(start())["claim"]
        pause(first)
        other = first
        if race == "different":
            other = begin(start("Another goal"))["claim"]
            pause(other)
        requests = [resume(continuation=c["id"]) for c in (first,other)]
    inputs = [json.dumps(dict(version=1,request=r,token=route(**r)["token"])) for r in requests]
    def launch(data):
        return subprocess.run([SCRIPTS/"pd-continuation","begin"], input=data, text=True, capture_output=True)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        results = list(pool.map(launch,inputs))
    assert sorted(r.returncode for r in results) == [0,2]
    refused = next(json.loads(r.stdout) for r in results if r.returncode)
    assert refused["error"] == "conflict"
    assert sum(json.loads(p.read_text())["state"] == "active" for p in files()) == 1


@pytest.mark.parametrize("damage", ["malformed","version","redirected","unreadable"])
def test_change_after_observation(project, damage):
    paused = pause(begin(start())["claim"])["claim"]
    data = resume(continuation=paused["id"])
    new = start("Another goal")
    claims = [dict(request=r,token=route(**r)["token"]) for r in [data,new]]
    path, = files()
    if damage == "malformed":
        path.write_text("{")
    if damage == "version":
        path.write_text(json.dumps(dict(json.loads(path.read_text()),version=2)))
    if damage == "redirected":
        other = path.with_suffix(".backup")
        path.rename(other)
        path.symlink_to(other)
    original = path.read_bytes()
    if damage == "unreadable":
        path.chmod(0)
    for body in claims:
        assert write("begin",body,2)["error"] in ("invalid_record","unavailable")
    assert route(**data)["outcome"] == "blocked" and files() == [path]
    if damage == "unreadable":
        path.chmod(0o600)
    if damage == "redirected":
        assert path.is_symlink()
    assert path.read_bytes() == original


@pytest.mark.parametrize("after_edit", [False, True])
def test_crash_needs_explicit_settlement(project, after_edit):
    claim = begin(start())["claim"]
    if after_edit:
        put("tooltip.txt","received")
    assert claim["operation"] in route(**resume())["reason"]
    receipt = dict(session=claim["session"], operation=claim["operation"], source="conductor confirms run stopped",
                   stopped=True, settled=False)
    body = dict(claim=claim, result="edited" if after_edit else "unsent", next="check" if after_edit else "edit",
                receipt="editor exit and actual contents", reconcile=receipt)
    assert write("pause", body, 2)["error"] == "conflict"
    assert route(**resume())["outcome"] == "blocked"
    receipt["settled"] = True
    write("pause", body)
    assert route(**resume())["step"] == body["next"]
    assert write("pause",body,2)["error"] == "conflict"


def test_visible_input_changes_prevent_entry(project):
    data = start()
    token = route(**data)["token"]
    put("tooltip.txt","someone else")
    assert write("begin",dict(request=data,token=token),2)["error"] == "conflict"
    assert not files()
    original = begin(data)["claim"]
    after = write("checkpoint",dict(claim=original, result="recorded", receipt="preflight", next="check"))
    assert after["claim"]["operation"] != original["operation"]
    assert write("check",dict(claim=original),2)["error"] == "conflict"
    assert "pending" in route(**resume())["reason"]
    pause(after["claim"])
    put("tooltip.txt","new content")
    assert "changed" in route(**resume())["reason"]


def test_loss_and_new_clone_do_not_create_a_scope(project, tmp_path):
    claim = begin(start())["claim"]
    pause(claim)
    copy = tmp_path / "copy"
    git("clone","-q",str(project),str(copy))
    assert call("pd-route",resume(continuation=claim["id"]),cwd=copy)["outcome"] == "blocked"
    saved, = files()
    saved.unlink()
    put("tooltip.txt","dirty")
    assert route(**resume())["outcome"] == "clarify"
    assert not files()


@pytest.mark.parametrize("when", ["before","after"])
def test_publication_failure(project, monkeypatch, when):
    import secretary_state as state
    directory = Path.home()
    record = dict(id="a"*32, revision=1)
    state.publish(directory,record)
    path = directory / (record["id"] + ".json")
    def fail(*args):
        raise OSError("injected failure")
    with monkeypatch.context() as patch:
        if when == "before":
            patch.setattr(state.os,"replace",fail)
        else:
            sync = state.os.fsync
            calls = []
            def flush(fd):
                calls.append(fd)
                return sync(fd) if len(calls) == 1 else fail()
            patch.setattr(state.os,"fsync",flush)
        with pytest.raises(OSError if when == "before" else state.Refusal):
            state.publish(directory,dict(record,revision=2))
    assert json.loads(path.read_text())["revision"] == (1 if when == "before" else 2)
    assert list(directory.iterdir()) == [path]
