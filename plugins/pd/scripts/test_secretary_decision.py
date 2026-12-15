"""B6–B8. Test paired preview and action, scope limits and stale inputs."""
import pytest

from secretary_fixtures import call, git, item, project, put, request, route


def new(kind="local", **kwargs):
    return request(intent="new", evidence=dict(kind=kind, scope=["tooltip.txt"], check="component"),
                   host={"client": "codex", "session": "one"}, **kwargs)


@pytest.mark.parametrize("kind,workflow,outcome", [
    ("local","native","ready"), ("investigation","dynamic","blocked"),
    ("migration","full","handoff"), ("unknown",None,"clarify"),
    ("systemic","full","handoff"), ("discovery","full","handoff"),
])
def test_decisions(project, kind, workflow, outcome):
    result = route(**new(kind, stopAfter="delivery"))
    assert (result["workflow"], result["outcome"]) == (workflow, outcome)
    if kind == "migration":
        assert result["receiver"]["depth"] == "standard"


@pytest.mark.parametrize("scope", ["status","advice","review","diagnosis","design","plan","delivery"])
def test_scope(project, scope):
    request_data = new(stopAfter=scope)
    decision = route(**request_data)
    request_data["preview"] = True
    assert route(**request_data) == decision
    assert decision["boundary"]["stopAfter"] == scope
    if scope in ("status","advice"):
        assert decision["outcome"] == "answer" and decision["receiver"] is None
    else:
        assert decision["step"] == (scope if scope != "delivery" else "edit")


def test_no_downgrade_or_option_confusion(project):
    assert route(**new("security", preference="native", stopAfter="delivery"))["outcome"] == "blocked"
    assert route(**new("migration", options={"stage":"mvp","depth":"express"}, stopAfter="delivery"))["outcome"] == "blocked"
    for depth in ("small", "standard", "express"):
        assert route(**new(options={"depth":depth},stopAfter="design"))["workflow"] == "full"
    assert route(**new(options={"stage":"mvp"}, stopAfter="delivery"))["workflow"] == "native"
    assert route(**new(options={"yolo":True}, preview=True, stopAfter="delivery"))["workflow"] == "full"
    for option in [dict(preference="invalid"), dict(target={"id":"x"}), dict(preview="false"),
                   dict(options={"depth":"tiny"}), dict(stopAfter="never")]:
        assert "error" in call("pd-route", new(**option), expected=2)


def test_native_basis_and_data(project):
    data = new(stopAfter="delivery")
    data["evidence"]["goal"] = "$(touch never)"
    first = route(**data)
    assert first["receiver"] == {"type":"native"}
    put("tooltip.txt","edit")
    second = route(**data)
    git("add","tooltip.txt")
    third = route(**data)
    put("tooltip.txt","second edit")
    last = route(**data)
    assert len({str(r["basis"]["inputs"]) for r in [first,second,third,last]}) == 4
    assert not (project / "never").exists()
