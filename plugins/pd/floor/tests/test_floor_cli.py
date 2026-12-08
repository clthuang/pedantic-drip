"""Task 8: the CLI (pd-floor). Cases C1-C4 of the plan."""
import json
import re
import stat
from datetime import datetime, timedelta, timezone

import facts
import tokens

from conftest import ALPHA_ID, FLOOR_DIR

FRESH = "2026-01-02-fresh"
FRESH_BRANCH = f"workitem/{FRESH}"
WITH_REV = "- unit (test): cases 1; command: `true`\n- rev (review): cases 1"
TOTAL_LINE = ("- total: 21 tokens (input + output + cache creation); cache reads: 8; "
              "from 2026-01-02T10:00:00Z to 2026-01-02T10:05:00Z")


def write_alpha(repo, text):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def store_facts(repo, monkeypatch, kind):
    monkeypatch.chdir(repo.path)
    return [f for f in facts.read() if f["kind"] == kind]


def section(text, heading="Token use"):
    lines = text.split("\n")
    i = lines.index(f"## {heading}")
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
    return [line for line in lines[i + 1:j] if line.strip()]


def test_c1_done(repo, home, make_record, floor_cli, monkeypatch):
    path = write_alpha(repo, make_record())
    code, out, err = floor_cli("done", cwd=repo.path)
    assert code == 0, err
    assert "status: done" in path.read_text()
    statuses = store_facts(repo, monkeypatch, "status")
    assert [(s["task"], s["to"], s["by"]) for s in statuses] == [(ALPHA_ID, "done", "done-check")]


def test_c1_done_refused_names_the_failed_check(repo, home, make_record, floor_cli):
    path = write_alpha(repo, make_record(checks="- unit (test): cases 1; command: `exit 4`"))
    before = path.read_text()
    code, out, err = floor_cli("done", cwd=repo.path)
    assert code == 1
    assert "unit: exit 4" in err
    assert path.read_text() == before and "status: open" in before


def test_c1_done_from_a_subdirectory_and_by_id(repo, home, make_record, floor_cli):
    write_alpha(repo, make_record())
    sub = repo.path / "sub"
    sub.mkdir()
    code, out, err = floor_cli("done", ALPHA_ID, cwd=sub)
    assert code == 0, err
    assert "status: done" in repo.record_path(ALPHA_ID).read_text()


def test_c1_done_for_another_task_is_refused(repo, home, make_record, floor_cli):
    path = write_alpha(repo, make_record())
    before = path.read_text()
    code, out, err = floor_cli("done", FRESH, cwd=repo.path)
    assert code == 1
    assert "not this tree's task" in err
    assert path.read_text() == before


def test_c2_result_refused_under_claudecode(repo, home, make_record, floor_cli):
    path = write_alpha(repo, make_record(checks=WITH_REV))
    before = path.read_text()
    code, out, err = floor_cli("result", ALPHA_ID, "rev", "pass", claudecode=True, cwd=repo.path)
    assert code == 1
    assert "CLAUDECODE" in err
    assert path.read_text() == before


def test_c2_result_by_the_owner(repo, home, make_record, floor_cli, monkeypatch):
    path = write_alpha(repo, make_record(checks=WITH_REV))
    code, out, err = floor_cli("result", ALPHA_ID, "rev", "pass", cwd=repo.path)
    assert code == 0, err
    assert section(path.read_text(), "Results") == ["- rev: pass"]
    [fact] = [f for f in store_facts(repo, monkeypatch, "write") if f["what"] == "result"]
    assert (fact["writer"], fact["check"], fact["verdict"], fact["counts"]) == ("owner", "rev", "pass", True)


def test_c2_result_note(repo, home, make_record, floor_cli):
    path = write_alpha(repo, make_record(checks=WITH_REV))
    code, out, err = floor_cli("result", ALPHA_ID, "rev", "fail", "flaky", cwd=repo.path)
    assert code == 0, err
    assert section(path.read_text(), "Results") == ["- rev: fail - flaky"]


def test_c2_cap_then_assessment_lifts_it(repo, home, make_record, add_facts, floor_cli, monkeypatch):
    path = write_alpha(repo, make_record(checks=WITH_REV))
    add_facts(repo, *[{"kind": "write", "verdict": "fail"}] * 3)
    before = path.read_text()
    code, out, err = floor_cli("result", ALPHA_ID, "rev", "pass", cwd=repo.path)
    assert code == 1
    assert "cap" in err
    assert path.read_text() == before

    code, out, err = floor_cli("log", ALPHA_ID, "assessment", "re-scoped", cwd=repo.path)
    assert code == 0, err
    [entry] = section(path.read_text(), "Decision log")
    match = re.fullmatch(r"- (\d{4}-\d\d-\d\d \d\d:\d\d)([+-]\d\d:\d\d) assessment: re-scoped", entry)
    assert match, entry
    sign, hh, mm = (1 if match[2][0] == "+" else -1), int(match[2][1:3]), int(match[2][4:6])
    stamp = datetime.strptime(match[1], "%Y-%m-%d %H:%M").replace(
        tzinfo=timezone(sign * timedelta(hours=hh, minutes=mm)))
    assert abs(datetime.now(timezone.utc) - stamp) < timedelta(minutes=2)
    [fact] = [f for f in store_facts(repo, monkeypatch, "write") if f["what"] == "entry"]
    assert (fact["writer"], fact["entry_kind"]) == ("owner", "assessment")

    code, out, err = floor_cli("result", ALPHA_ID, "rev", "pass", cwd=repo.path)
    assert code == 0, err


def test_c2_log_with_a_bad_kind_is_refused(repo, home, make_record, floor_cli):
    path = write_alpha(repo, make_record())
    before = path.read_text()
    code, out, err = floor_cli("log", ALPHA_ID, "verdict", "x", cwd=repo.path)
    assert code == 1
    assert "decision log line" in err
    assert path.read_text() == before


def fresh_with_usage(repo, make_record, transcript, monkeypatch):
    tr = transcript()
    monkeypatch.chdir(repo.path)
    tokens.register({"session_id": "s1", "transcript_path": str(tr.path)})
    tree = repo.worktree(FRESH_BRANCH)
    path = repo.record_path(FRESH, tree)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    tr.usage(FRESH_BRANCH, 10, 5, 3, 7, "m1", "r1", "2026-01-02T10:00:00Z").repeat()
    tr.usage(FRESH_BRANCH, 1, 1, 1, 1, "m2", "r2", "2026-01-02T10:05:00Z")
    return tree, path


def test_c3_tokens(repo, home, make_record, transcript, floor_cli, monkeypatch):
    tree, path = fresh_with_usage(repo, make_record, transcript, monkeypatch)
    code, out, err = floor_cli("tokens", FRESH, cwd=tree)
    assert code == 0, err
    expected = [TOTAL_LINE, "- complete"]
    assert out.strip().split("\n") == expected
    assert section(path.read_text()) == expected


def test_c3_tokens_store_unreadable(repo, home, make_record, transcript, floor_cli, monkeypatch):
    tree, path = fresh_with_usage(repo, make_record, transcript, monkeypatch)
    home.store_down()
    code, out, err = floor_cli("tokens", FRESH, cwd=tree)
    assert code == 1
    printed = out.strip().split("\n")
    assert printed[0] == "- total: unknown"
    assert re.fullmatch(r"- gap: \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ to now: facts store unreadable", printed[1])
    assert section(path.read_text()) == printed
    gaps = [json.loads(line) for line in home.gaps_path.read_text().splitlines()]
    assert any(g.get("task") == FRESH for g in gaps)


def test_c3_tokens_record_unreadable(repo, home, make_record, transcript, floor_cli, monkeypatch):
    tree, path = fresh_with_usage(repo, make_record, transcript, monkeypatch)
    path.chmod(0)
    try:
        code, out, err = floor_cli("tokens", FRESH, cwd=tree)
    finally:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    assert code == 1
    assert "record" in err
    assert out.strip().split("\n") == [TOTAL_LINE, "- complete"]


def test_c4_settings(floor_cli):
    code, out, err = floor_cli("settings", FLOOR_DIR)
    assert code == 0, err
    hooks = json.loads(out)["hooks"]
    assert set(hooks) == {"SessionStart", "PreToolUse", "PostToolUse", "PostToolUseFailure"}
    tools = "Write|Edit|NotebookEdit|Bash"
    matchers = {"SessionStart": "startup|resume|clear|compact", "PreToolUse": tools, "PostToolUse": tools,
                "PostToolUseFailure": tools}
    for event, matcher in matchers.items():
        [entry] = hooks[event]
        assert entry["matcher"] == matcher
        assert [h["command"] for h in entry["hooks"]] == [f"{FLOOR_DIR}/floor-guard.sh"]
        assert [h.get("onFailure") for h in entry["hooks"]] == (["block"] if event == "PreToolUse" else [None])
