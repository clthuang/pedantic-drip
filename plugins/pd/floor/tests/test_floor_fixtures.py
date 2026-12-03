"""Task 1: the shared fixtures behave as the plan's Terms say."""
import json
import subprocess

from conftest import FLOOR_DIR


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def test_c1_repo(repo):
    assert git(repo.path, "symbolic-ref", "-q", "HEAD") == "refs/heads/workitem/2026-01-01-alpha"
    assert sorted(git(repo.path, "ls-tree", "-r", "--name-only", "main").split("\n")) == [
        ".claude/pd.local.md", ".gitignore", "a.py"]
    config = git(repo.path, "show", "main:.claude/pd.local.md")
    assert "floor_checks: on" in config and "base_branch: main" in config
    beta = repo.worktree("workitem/2026-01-01-beta")
    assert git(beta, "symbolic-ref", "-q", "HEAD") == "refs/heads/workitem/2026-01-01-beta"
    assert not str(beta).startswith(str(repo.path))


def test_c2_make_record_workflow_fields(make_record):
    plain, workflow = make_record(workflow_fields=False), make_record(workflow_fields=True)
    p, w = plain.split("\n"), workflow.split("\n")
    stage = "- implementation: build it (proved by: unit)"
    expected = list(p)
    expected[expected.index(stage):expected.index(stage) + 1] = [
        "- design: shape it (proved by: unit)", "- review: a fresh look (proved by: unit)"]
    closing = expected.index("---", 1)
    expected[closing:closing] = ["phase: implement", "mode: standard", "stage: mvp"]
    assert w == expected


def test_c3_transcript(transcript):
    t = transcript()
    t.usage("workitem/2026-01-02-fresh", 10, 5, 3, 7, "m1", "r1", "2026-01-02T00:00:00Z")
    t.repeat().raw("not json")
    t.usage(None, 1, 1, 1, 1, "m2", "r2", "2026-01-02T00:01:00Z")
    t.partial('{"half"')
    raw = t.path.read_text()
    assert not raw.endswith("\n")
    lines = raw.split("\n")
    assert len(lines) == 5
    first, second = json.loads(lines[0]), json.loads(lines[1])
    assert lines[0] == lines[1]
    assert first["message"]["usage"] == {"input_tokens": 10, "output_tokens": 5,
                                         "cache_creation_input_tokens": 3, "cache_read_input_tokens": 7}
    assert (first["message"]["id"], first["requestId"], first["gitBranch"]) == ("m1", "r1", "workitem/2026-01-02-fresh")
    assert lines[2] == "not json"
    assert "gitBranch" not in json.loads(lines[3])
    agent = t.agent("a1", "workflows/run1")
    assert agent.path == t.path.parent / "s1" / "subagents" / "workflows" / "run1" / "agent-a1.jsonl"


def test_c4_default_registration(hook):
    for event, tool in [("SessionStart", None), ("PreToolUse", "Bash"), ("PostToolUse", "Write")]:
        assert hook.commands(event, tool) == [str(FLOOR_DIR / "floor-guard.sh")]


def test_c5_bash_call(repo, bash_call, tmp_path):
    allow = tmp_path / "allow.sh"
    allow.write_text("#!/bin/sh\nexit 0\n")
    allow.chmod(0o755)
    r = bash_call("echo hi; exit 3", repo, commands=[allow])
    assert (r.ran, r.exit, r.stdout, r.pre_exit) == (True, 3, "hi\n", 0)

    deny = tmp_path / "deny.sh"
    deny.write_text("#!/bin/sh\nprintf no >&2\nexit 2\n")
    deny.chmod(0o755)
    marker = tmp_path / "ran"
    r = bash_call(f"touch {marker}", repo, commands=[deny])
    assert (r.ran, r.pre_exit, r.pre_stderr) == (False, 2, "no")
    assert not marker.exists()
