"""Task 15: a failed report discovery stays an open gap; ordinary report recovery still closes its gap.
Cases C1-C7 of the plan; C8's proof is the first-commit run."""
import shutil
from contextlib import contextmanager
from pathlib import Path

import pytest

import facts
import tokens

from test_floor_tokens import FRESH, FRESH_BRANCH, at, register

UNREADABLE = ["unreadable"]


@contextmanager
def down(directory):
    directory.chmod(0o000)
    try:
        yield
    finally:
        directory.chmod(0o755)


def reasons(use):
    return [g["reason"] for g in use["gaps"]]


def stored_gaps(source=None):
    return [f for f in facts.read() if f["kind"] == "gap" and (source is None or f.get("source") == source)]


def points_named(directory):
    return [f for f in facts.read() if f["kind"] == "point" and f["file"] == str(directory)]


def session_with_agent(repo, transcript, monkeypatch):
    """Registered before fresh's branch exists; main usage 1 and agent a1 (never read yet) usage 2."""
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    return tr, agent


# ---- C1 ----------------------------------------------------------------------------------

@pytest.mark.parametrize("failed", ["subagents", "session directory", "nested workflow"])
def test_c1_a_failed_discovery_is_a_persistent_discovery_gap(failed, repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    subagents = agent.path.parent
    if failed == "nested workflow":
        run1 = tr.agent("a3", "workflows/run1")  # fails to list
        run1.usage(FRESH_BRANCH, 8, 0, 0, 0, ts=at("10:02"))
        tr.agent("a2", "workflows/run2").usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:03"))  # the readable sibling
        directory, while_down, recovered = run1.path.parent, 1 + 2 + 4, 1 + 2 + 4 + 8
    else:
        directory = subagents if failed == "subagents" else subagents.parent
        while_down, recovered = 1, 3  # the main report counts while the directory is down
    with down(directory):
        use = tokens.token_use(FRESH)
    assert use["total"] == while_down and reasons(use) == UNREADABLE
    (gap,) = stored_gaps("discovery")
    assert gap["from_byte"] is None and gap["from"] == "unknown" and gap["to"] is None
    assert gap["file"] in (str(directory), str(subagents))  # a session directory outage fails the subagents stat
    assert points_named(directory) == [] and points_named(gap["file"]) == []
    use = tokens.token_use(FRESH)
    assert use["total"] == recovered and reasons(use) == UNREADABLE
    assert tokens.token_use(FRESH)["total"] == recovered and len(stored_gaps("discovery")) == 1


# ---- C2 ----------------------------------------------------------------------------------

def test_c2_a_subagent_directory_recovered_twice_keeps_its_gap(repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    for _ in range(2):
        with down(agent.path.parent):
            assert reasons(tokens.token_use(FRESH)) == UNREADABLE
            assert reasons(tokens.token_use(FRESH)) == UNREADABLE  # observed twice while still down
        use = tokens.token_use(FRESH)
        assert use["total"] == 3 and reasons(use) == UNREADABLE
    assert len(stored_gaps("discovery")) == 1
    assert points_named(agent.path.parent) == []


# ---- C3 ----------------------------------------------------------------------------------

def test_c3_a_session_directory_without_subagents_keeps_its_gap_while_later_usage_counts(
        repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    session_dir = Path(tr.path).with_suffix("")
    (session_dir / "tool-results").mkdir(parents=True)
    with down(session_dir):
        assert reasons(tokens.token_use(FRESH)) == UNREADABLE
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and reasons(use) == UNREADABLE
    tr.agent("a1").usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and reasons(use) == UNREADABLE


def test_c3_control_without_an_outage_is_complete(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    (Path(tr.path).with_suffix("") / "tool-results").mkdir(parents=True)
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and use["gaps"] == []


# ---- C4 ----------------------------------------------------------------------------------

@pytest.mark.parametrize("outage", ["subagents", "session directory"])
def test_c4_a_recreated_subagents_directory_does_not_recover_the_gap(outage, repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    subagents = agent.path.parent
    with down(subagents if outage == "subagents" else subagents.parent):
        assert reasons(tokens.token_use(FRESH)) == UNREADABLE
    shutil.rmtree(subagents)  # a1's usage was never read
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and reasons(use) == UNREADABLE
    tr.agent("a2").usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:02"))
    for _ in range(2):
        use = tokens.token_use(FRESH)
        assert use["total"] == 5 and reasons(use) == UNREADABLE


def test_c4_deleting_an_unread_report_but_keeping_its_directory_is_no_recovery(repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    with down(agent.path.parent):
        assert reasons(tokens.token_use(FRESH)) == UNREADABLE
    agent.path.unlink()
    assert agent.path.parent.is_dir()
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and reasons(use) == UNREADABLE
    tr.agent("a2").usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:02"))
    use = tokens.token_use(FRESH)
    assert use["total"] == 5 and reasons(use) == UNREADABLE


# ---- C5 ----------------------------------------------------------------------------------

def test_c5_a_restored_report_closes_its_report_gap(repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    agent.path.chmod(0o000)
    try:
        use = tokens.token_use(FRESH)
    finally:
        agent.path.chmod(0o644)
    assert use["total"] == 1 and reasons(use) == UNREADABLE
    assert [g.get("source") for g in stored_gaps()] == ["report"] and stored_gaps("discovery") == []
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and use["gaps"] == []


def test_c5_a_completed_unfinished_line_counts_once_and_clears_its_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.partial(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    use = tokens.token_use(FRESH)
    assert use["total"] == 1 and reasons(use) == ["unfinished line"]
    assert [g.get("source") for g in stored_gaps()] == ["report"]
    tr.complete()
    for _ in range(2):
        use = tokens.token_use(FRESH)
        assert use["total"] == 3 and use["gaps"] == []


# ---- C6 ----------------------------------------------------------------------------------

def _earlier_gap_then_usage(repo, transcript, monkeypatch, add_facts, gap_extra, file_of, synthetic_point=True):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    agent = tr.agent("a1")
    path = str(file_of(agent))
    supplied = [{"kind": "gap", "session": "s1", "file": path, "task": None, "from": "unknown", "to": None,
                 "reason": "unreadable", **gap_extra},
                {"kind": "point", "session": "s1", "file": path, "from_byte": 0, "to_byte": 1, "seen": {},
                 "tasks": [], "counted": {}}][:2 if synthetic_point else 1]
    add_facts(repo, *supplied)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    return supplied


def _stored(fact):
    return any(all(s.get(k) == v for k, v in fact.items()) for s in facts.read())


@pytest.mark.parametrize("gap_extra", [{"from_byte": 0}, {"from_byte": None, "source": "discovery"},
                                       {"from_byte": None, "source": None}], ids=["no-source", "discovery", "null"])
def test_c6_an_earlier_directory_gap_stays_open_after_a_synthetic_point(
        gap_extra, repo, home, transcript, monkeypatch, add_facts):
    supplied = _earlier_gap_then_usage(repo, transcript, monkeypatch, add_facts, gap_extra,
                                       lambda agent: agent.path.parent)
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and reasons(use) == UNREADABLE
    assert all(_stored(fact) for fact in supplied)


def test_c6_an_older_unsourced_report_gap_stays_open_while_later_reports_count(
        repo, home, transcript, monkeypatch, add_facts):
    supplied = _earlier_gap_then_usage(repo, transcript, monkeypatch, add_facts, {"from_byte": 0},
                                       lambda agent: agent.path, synthetic_point=False)
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and reasons(use) == UNREADABLE
    assert _stored(supplied[0])


# ---- C7 ----------------------------------------------------------------------------------

def _fresh_task_through_the_hook(repo, make_record, transcript, hook):
    tr = transcript()
    assert hook("SessionStart") == (0, "")  # registers s1's transcript, as the registered hook does
    tree = repo.worktree(FRESH_BRANCH)
    record = repo.record_path(FRESH, tree)
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(make_record())
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    return tr, agent, tree, record


@pytest.mark.parametrize("scenario", ["session directory without subagents", "recreated subagents",
                                      "restored report"])
def test_c7_pd_floor_tokens_reports_and_persists_the_outcome(
        scenario, repo, home, make_record, transcript, hook, floor_cli, monkeypatch):
    tr, agent, tree, record = _fresh_task_through_the_hook(repo, make_record, transcript, hook)
    monkeypatch.chdir(tree)
    session_dir = Path(tr.path).with_suffix("")
    if scenario == "session directory without subagents":
        shutil.rmtree(session_dir)
        (session_dir / "tool-results").mkdir(parents=True)
        with down(session_dir):
            tokens.token_use(FRESH)
        total, complete = 1, False
    elif scenario == "recreated subagents":
        with down(agent.path.parent):
            tokens.token_use(FRESH)
        shutil.rmtree(agent.path.parent)
        tr.agent("a2").usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:02"))
        total, complete = 5, False
    else:
        agent.path.chmod(0o000)
        try:
            tokens.token_use(FRESH)
        finally:
            agent.path.chmod(0o644)
        total, complete = 3, True
    code, out, err = floor_cli("tokens", FRESH, cwd=tree)
    assert code == 0, err
    lines = out.strip().split("\n")
    assert lines[0].startswith(f"- total: {total} tokens (input + output + cache creation); cache reads: 0;")
    assert lines[1:] == (["- complete"] if complete else ["- gap: unknown to now: unreadable"])
    persisted = record.read_text().split("## Token use\n", 1)[1].split("\n## ", 1)[0].strip().split("\n")
    assert persisted == lines


def test_c7_done_succeeds_while_a_discovery_gap_stays_open(repo, home, make_record, transcript, hook, floor_cli,
                                                           monkeypatch):
    tr, agent, tree, record = _fresh_task_through_the_hook(repo, make_record, transcript, hook)
    monkeypatch.chdir(tree)
    with down(agent.path.parent):
        tokens.token_use(FRESH)
    code, out, err = floor_cli("done", cwd=tree)
    assert code == 0, err
    assert "status: done" in record.read_text()
    persisted = record.read_text().split("## Token use\n", 1)[1].split("\n## ", 1)[0].strip().split("\n")
    assert persisted[-1] == "- gap: unknown to now: unreadable", persisted  # written by done itself
    assert reasons(tokens.token_use(FRESH)) == UNREADABLE


def test_a_measured_subagent_report_that_disappears_is_an_unreadable_gap(repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    assert tokens.token_use(FRESH)["total"] == 3 and reasons(tokens.token_use(FRESH)) == []
    agent.path.unlink()  # usage appended after the last read is lost with it
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and reasons(use) == UNREADABLE


def test_a_measured_subagent_report_whose_directory_becomes_a_file_is_an_unreadable_gap(
        repo, home, transcript, monkeypatch):
    tr, agent = session_with_agent(repo, transcript, monkeypatch)
    assert tokens.token_use(FRESH)["total"] == 3 and reasons(tokens.token_use(FRESH)) == []
    subagents = agent.path.parent
    shutil.rmtree(subagents)
    subagents.write_text("x")  # the report's path now fails with NotADirectoryError, not FileNotFoundError
    use = tokens.token_use(FRESH)
    assert use["total"] == 3 and reasons(use) == UNREADABLE
