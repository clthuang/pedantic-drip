"""Task 5: token measurement (tokens.py). Cases C1-C14 of the plan."""
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

import facts
import tokens

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR

FRESH = "2026-01-02-fresh"
OTHER = "2026-01-03-other"
FRESH_BRANCH = f"workitem/{FRESH}"
OTHER_BRANCH = f"workitem/{OTHER}"


def at(hhmm):
    return f"2026-01-02T{hhmm}:00Z"


def register(repo, monkeypatch, tr, session="s1"):
    """The first store append, run from the repository, as SessionStart would."""
    monkeypatch.chdir(repo.path)
    tokens.register({"session_id": session, "transcript_path": str(tr.path)})


def new_task(repo, make_record, task_id):
    tree = repo.worktree(f"workitem/{task_id}")
    path = repo.record_path(task_id, tree)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    return facts.active_task(tree, "docs/dev_artifacts")


def gap(frm, to, reason):
    return {"from": frm, "to": to, "reason": reason}


def figures(use):
    return use["total"], use["cache_read"], use["from"], use["to"]


def lines_c1(tr):
    tr.usage(FRESH_BRANCH, 10, 5, 3, 7, "m1", "r1", at("10:00")).repeat()
    tr.usage(FRESH_BRANCH, 1, 1, 1, 1, "m2", "r2", at("10:05"))


def points(file=None):
    return [f for f in facts.read() if f["kind"] == "point" and (file is None or f["file"] == str(file))]


def test_c1_repeats_counted_once(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    lines_c1(tr)
    use = tokens.token_use(FRESH)
    assert figures(use) == (21, 8, at("10:00"), at("10:05"))
    assert use["gaps"] == []
    tr.usage(FRESH_BRANCH, 1, 1, 1, 1, "m2", "r2", at("10:05"))  # repeat of the m2 line across catch-ups
    assert tokens.token_use(FRESH)["total"] == 21


def test_c2_each_line_counts_by_its_own_branch(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.usage("main", 2, 0, 0, 0, ts=at("10:01"))
    tr.usage(OTHER_BRANCH, 4, 0, 0, 0, ts=at("10:02"))
    tr.usage(f"pd/{FRESH}/task-2", 8, 0, 0, 0, ts=at("10:03"))
    fresh = tokens.token_use(FRESH)
    assert (fresh["total"], fresh["from"], fresh["to"]) == (9, at("10:00"), at("10:03"))
    other = tokens.token_use(OTHER)
    assert (other["total"], other["from"], other["to"]) == (4, at("10:02"), at("10:02"))
    un = tokens.token_use("unattributed")
    assert (un["total"], un["from"], un["to"]) == (2, at("10:01"), at("10:01"))
    assert un["gaps"] == []


def test_c3_subagent_lines_count_by_their_own_branch(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.agent("a1").usage(OTHER_BRANCH, 10, 0, 0, 0, ts=at("10:01"))
    tr.agent("a2", "workflows/run1").usage(OTHER_BRANCH, 10, 0, 0, 0, ts=at("10:01"))
    tr.usage(OTHER_BRANCH, 100, 0, 0, 0, ts=at("10:02"))
    assert tokens.token_use(FRESH)["total"] == 1
    assert tokens.token_use(OTHER)["total"] == 120


def test_c4_line_without_branch_is_unattributed_with_a_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.usage(None, 2, 0, 0, 0, ts=at("10:01"))
    wanted = gap(at("10:01"), at("10:01"), "no gitBranch")
    un = tokens.token_use("unattributed")
    assert (un["total"], un["from"], un["to"]) == (2, at("10:01"), at("10:01"))
    assert un["gaps"] == [wanted]
    assert tokens.token_use(FRESH)["gaps"] == [wanted]
    assert tokens.token_use(OTHER)["gaps"] == []


def test_c5_unreadable_agent_file_is_a_gap_until_read(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    agent = tr.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    agent.path.chmod(0o000)
    use = tokens.token_use(FRESH)
    assert use["total"] == 1
    assert use["gaps"] == [gap("unknown", None, "unreadable")]
    agent.path.chmod(0o600)
    use = tokens.token_use(FRESH)
    assert (use["total"], use["to"], use["gaps"]) == (3, at("10:01"), [])


def test_c6_unparsable_line_is_a_gap_that_stays(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00")).raw("not json")
    tr.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:02"))
    wanted = [gap(at("10:00"), at("10:00"), "unparsable line")]
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (3, wanted)
    assert tokens.token_use(FRESH)["gaps"] == wanted


def test_c7_lines_before_installation_count_with_an_open_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    tr.usage(ALPHA_BRANCH, 5, 0, 0, 0, ts="2026-01-02T08:00:00Z")
    register(repo, monkeypatch, tr)
    installed = facts.read()[0]
    assert installed["kind"] == "installed" and ALPHA_ID in installed["tasks"]
    use = tokens.token_use(ALPHA_ID)
    assert (use["total"], use["from"]) == (5, "2026-01-02T08:00:00Z")
    assert use["gaps"] == [gap("unknown", installed["ts"], "before installation")]


def test_c8_store_outage_leaves_a_fallback_gap_that_recovery_closes(repo, home, transcript, monkeypatch):
    register(repo, monkeypatch, transcript("s0"), session="s0")  # the first append, store up
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr = transcript()
    home.store_down()
    register(repo, monkeypatch, tr)
    entries = [json.loads(line) for line in home.gaps_path.read_text().splitlines()]
    assert len(entries) == 1
    assert entries[0]["session"] == "s1" and entries[0]["transcript"] == str(tr.path)
    assert entries[0]["from"] and entries[0]["reason"] == "store unreadable"
    with pytest.raises(tokens.StoreUnreadable):
        tokens.token_use(FRESH)
    home.store_up()
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.usage(OTHER_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    tr.usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:02"))
    fresh = tokens.token_use(FRESH)
    assert figures(fresh) == (5, 0, at("10:00"), at("10:02"))
    assert fresh["gaps"] == []
    assert tokens.token_use(OTHER)["total"] == 2


def test_c9_two_readouts_at_once_count_once(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    for _ in range(500):
        tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    code = (f"import sys; sys.path.insert(0, {str(FLOOR_DIR)!r}); import tokens; "
            f"print(tokens.token_use({FRESH!r})['total'])")
    procs = [subprocess.Popen([sys.executable, "-c", code], cwd=repo.path, stdout=subprocess.PIPE, text=True)
             for _ in range(2)]
    outs = [p.communicate()[0].strip() for p in procs]
    assert outs == ["500", "500"]
    assert tokens.token_use(FRESH)["total"] == 500
    ranges = sorted((p["from_byte"], p["to_byte"]) for p in points(tr.path))
    assert all(a[1] <= b[0] for a, b in zip(ranges, ranges[1:]))


def section_of(text):
    return text.split("## Token use\n", 1)[1]


C1_SECTION = ["- total: 21 tokens (input + output + cache creation); cache reads: 8; "
              f"from {at('10:00')} to {at('10:05')}"]


def test_c10_write_record_rewrites_only_the_section(repo, home, transcript, make_record, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    ref = new_task(repo, make_record, FRESH)
    lines_c1(tr)
    tokens.write_record(ref)
    assert ref.record_path.read_text() == make_record(token_use=C1_SECTION + ["- complete"])
    tr.usage(None, 2, 0, 0, 0, ts=at("10:01"))
    tokens.write_record(ref)
    gap_line = f"- gap: {at('10:01')} to {at('10:01')}: no gitBranch"
    assert ref.record_path.read_text() == make_record(token_use=C1_SECTION + [gap_line])


def test_c11_unfinished_line_is_a_gap_until_completed(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.partial(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    wanted = [gap(at("10:00"), None, "unfinished line")]
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (1, wanted)
    assert tokens.token_use(FRESH)["gaps"] == wanted  # a second read adds no second gap
    tr.complete()
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (3, [])
    assert tokens.token_use(FRESH)["total"] == 3


def test_c11_a_line_never_completed_stays_open(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    tr.partial(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:01"))
    tokens.token_use(FRESH)
    assert tokens.token_use(FRESH)["gaps"] != []


def test_c12_two_sessions_sum(repo, home, transcript, monkeypatch):
    t1, t2 = transcript("s1"), transcript("s2")
    register(repo, monkeypatch, t1, "s1")
    register(repo, monkeypatch, t2, "s2")
    repo.worktree(FRESH_BRANCH)
    t1.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    t1.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:02"))
    t2.usage(FRESH_BRANCH, 4, 0, 0, 0, ts=at("10:01"))
    t2.agent("a1").usage(FRESH_BRANCH, 8, 0, 0, 0, ts=at("10:03"))
    for _ in range(2):
        assert figures(tokens.token_use(FRESH)) == (15, 0, at("10:00"), at("10:03"))


def parse_now(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def test_c13_unreadable_store_is_recorded_and_recovers(repo, home, transcript, make_record, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    ref = new_task(repo, make_record, FRESH)
    lines_c1(tr)
    home.store_down()
    before = datetime.now(timezone.utc).replace(microsecond=0)
    with pytest.raises(tokens.StoreUnreadable):
        tokens.token_use(FRESH)
    tokens.write_record(ref)
    after = datetime.now(timezone.utc) + timedelta(seconds=1)
    section = section_of(ref.record_path.read_text()).strip().split("\n")
    assert section[0] == "- total: unknown"
    m = re.fullmatch(r"- gap: (\S+) to now: facts store unreadable", section[1])
    assert m and len(section) == 2 and before <= parse_now(m.group(1)) <= after
    entries = [json.loads(line) for line in home.gaps_path.read_text().splitlines()]
    assert len(entries) == 1
    assert entries[0]["task"] == FRESH and entries[0]["to"] is None
    assert entries[0]["reason"] == "store unreadable" and entries[0]["from"] == m.group(1)
    home.store_up()
    tokens.write_record(ref)
    assert ref.record_path.read_text() == make_record(token_use=C1_SECTION + ["- complete"])


@pytest.mark.parametrize("extra_line", [False, True], ids=["complete", "gap"])
def test_c14_unreadable_record_carries_the_section(extra_line, repo, home, transcript, make_record, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    ref = new_task(repo, make_record, FRESH)
    lines_c1(tr)
    tail = ["- complete"]
    if extra_line:
        tr.usage(None, 2, 0, 0, 0, ts=at("10:06"))
        tail = [f"- gap: {at('10:06')} to {at('10:06')}: no gitBranch"]
    wanted = C1_SECTION + tail
    ref.record_path.chmod(0o000)
    with pytest.raises(tokens.RecordUnreadable) as err:
        tokens.write_record(ref)
    assert err.value.section.split("\n") == wanted
    assert points(tr.path) != []
    ref.record_path.chmod(0o600)
    tokens.write_record(ref)
    assert ref.record_path.read_text() == make_record(token_use=wanted)


def test_c15_a_missing_transcript_is_a_gap(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    assert not tr.path.exists()
    assert [g["reason"] for g in tokens.token_use(tokens.UNATTRIBUTED)["gaps"]] == ["unreadable"]
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 1, 1, 1, "m1", "r1", at("10:00"))
    assert tokens.token_use(tokens.UNATTRIBUTED)["gaps"] == []


def test_c16_a_usage_line_missing_fields_is_a_gap_not_zeros(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.raw(json.dumps({"timestamp": at("10:00"), "gitBranch": FRESH_BRANCH, "requestId": "r1",
                       "message": {"id": "m1", "usage": {"input_tokens": 5}}}))
    use = tokens.token_use(FRESH)
    assert use["total"] == 0
    assert [g["reason"] for g in use["gaps"]] == ["unparsable line"]  # the line names the task (R5)


def test_c17_a_gap_survives_an_interrupted_measurement(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    tr.raw("not json")
    real = facts.append_to

    def interrupted(path, fact):
        if fact["kind"] == "gap":
            raise OSError("interrupted")
        return real(path, fact)
    monkeypatch.setattr(facts, "append_to", interrupted)
    with pytest.raises(tokens.StoreUnreadable):
        tokens.token_use(tokens.UNATTRIBUTED)
    monkeypatch.setattr(facts, "append_to", real)
    assert [g["reason"] for g in tokens.token_use(tokens.UNATTRIBUTED)["gaps"]] == ["unparsable line"]


@pytest.mark.parametrize("first, second", [((1, 0, 0, 0), (1, 0, 0, 0)), ((0, 0, 0, 0), (0, 0, 0, 0))],
                         ids=["repeat of a counted response", "zero counters"])
def test_c4_a_repeat_or_zero_line_without_branch_still_has_the_gap(repo, home, transcript, monkeypatch, first, second):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.usage(FRESH_BRANCH, *first, "m1", "r1", at("10:00"))
    tr.usage(None, *second, "m1", "r1", at("10:01"))
    assert tokens.token_use("unattributed")["gaps"] == [gap(at("10:01"), at("10:01"), "no gitBranch")]


def test_a_malformed_record_raises_with_the_section_and_is_not_rewritten(repo, home, transcript, make_record, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    ref = new_task(repo, make_record, FRESH)
    lines_c1(tr)
    ref.record_path.write_text(ref.record_path.read_text().replace("---\n", "---\noops\n", 1))
    broken = ref.record_path.read_text()
    with pytest.raises(tokens.RecordUnreadable) as err:
        tokens.write_record(ref)
    assert err.value.section.split("\n") == C1_SECTION + ["- complete"]
    assert ref.record_path.read_text() == broken


# ---- Task 23: a gap its session's lines can't place belongs to each task the session called into ----

UNREADABLE = {"from": "unknown", "to": None, "reason": "unreadable"}


def note(session, task):
    return {"kind": "session_task", "session": session, "task": task}


def test_t23_c1_a_session_task_fact_files_an_unknown_start_gap(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 5, 0, 0, 0, ts=at("10:00"))
    tr.path.chmod(0o000)
    add_facts(repo, note("s1", FRESH), note("s1", FRESH))  # a duplicate, as two first calls at once can write
    try:
        assert tokens.token_use(FRESH)["gaps"] == [UNREADABLE]
        assert tokens.token_use(OTHER)["gaps"] == []
    finally:
        tr.path.chmod(0o600)
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (5, [])


def test_t23_c2_a_gap_a_usage_line_places_keeps_to_it(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("09:00")).raw("not json")
    tr.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("09:02"))
    add_facts(repo, note("s1", FRESH), note("s1", OTHER))
    assert tokens.token_use(FRESH)["gaps"] == [gap(at("09:00"), at("09:00"), "unparsable line")]
    assert tokens.token_use(OTHER)["gaps"] == []


def test_t23_c3_an_unreadable_gap_a_usage_line_places_keeps_to_it(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(FRESH_BRANCH, 1, 0, 0, 0, ts=at("09:00"))
    assert tokens.token_use(FRESH)["total"] == 1
    tr.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("09:05"))
    tr.path.chmod(0o000)
    add_facts(repo, note("s1", OTHER))
    try:
        assert tokens.token_use(FRESH)["gaps"] == [{"from": at("09:00"), "to": None, "reason": "unreadable"}]
        assert tokens.token_use(OTHER)["gaps"] == []
    finally:
        tr.path.chmod(0o600)


def test_t23_c4_an_unparsable_first_line_reaches_the_session_tasks(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.raw("not json")
    tr.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("09:02"))
    add_facts(repo, note("s1", OTHER))
    assert tokens.token_use(FRESH)["gaps"] == [{"from": "unknown", "to": None, "reason": "unparsable line"}]
    assert tokens.token_use(OTHER)["gaps"] == [{"from": "unknown", "to": None, "reason": "unparsable line"}]


def test_t23_c5_a_transcript_read_later_stays_incomplete(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    tr.raw("not json")
    tr.path.chmod(0o000)
    add_facts(repo, note("s1", FRESH))
    try:
        assert tokens.token_use(FRESH)["gaps"] == [UNREADABLE]
    finally:
        tr.path.chmod(0o600)
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (0, [{"from": "unknown", "to": None, "reason": "unparsable line"}])


def test_t23_c6_a_gap_no_usage_line_places_reaches_the_session_tasks(repo, home, transcript, add_facts, monkeypatch):
    for session, first in (("s1", lambda tr: tr.raw(json.dumps({"type": "user", "message": {"content": "hi"}, "timestamp": at("09:00")}))),
                           ("s2", lambda tr: tr.usage("worktree-x", 1, 0, 0, 0, ts=at("09:00")))):
        tr = transcript(session)
        register(repo, monkeypatch, tr, session=session)
        first(tr)
        tr.raw("not json")
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    add_facts(repo, note("s1", FRESH), note("s2", FRESH))
    assert tokens.token_use(FRESH)["gaps"] == [{"from": at("09:00"), "to": at("09:00"), "reason": "unparsable line"}] * 2
    assert tokens.token_use(OTHER)["gaps"] == []


def test_t23_c7_a_gap_on_another_tasks_branch_keeps_to_that_task(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(OTHER_BRANCH, 1, 0, 0, 0, ts=at("09:00"))
    tr.raw("not json")
    add_facts(repo, note("s1", FRESH))
    assert tokens.token_use(FRESH)["gaps"] == []
    assert tokens.token_use(OTHER)["gaps"] == [{"from": at("09:00"), "to": at("09:00"), "reason": "unparsable line"}]


def test_t23_c8_a_register_fallback_gap_keeps_to_its_usage_tasks(repo, home, transcript, add_facts, monkeypatch):
    register(repo, monkeypatch, transcript("s0"), session="s0")  # the first append, store up
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr = transcript()
    home.store_down()
    register(repo, monkeypatch, tr)
    home.store_up()
    tr.usage(FRESH_BRANCH, 5, 0, 0, 0, ts=at("10:00"))
    tr.path.chmod(0o000)
    add_facts(repo, note("s1", FRESH))
    try:
        assert tokens.token_use(FRESH)["gaps"] == [UNREADABLE]
        assert [g["reason"] for g in tokens.token_use(tokens.UNATTRIBUTED)["gaps"]].count("store unreadable") == 1
        assert tokens.token_use(OTHER)["gaps"] == []
    finally:
        tr.path.chmod(0o600)
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (5, [])


def test_t23_c9_an_open_discovery_gap_reaches_the_session_tasks(repo, home, transcript, add_facts, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    repo.worktree(FRESH_BRANCH)
    repo.worktree(OTHER_BRANCH)
    tr.usage(OTHER_BRANCH, 1, 0, 0, 0, ts=at("10:00"))
    subagents = tr.agent("a1").path.parent
    add_facts(repo, note("s1", FRESH))
    subagents.chmod(0o000)
    try:
        assert tokens.token_use(FRESH)["gaps"] == [UNREADABLE]
        assert tokens.token_use(OTHER)["gaps"] == [UNREADABLE]
    finally:
        subagents.chmod(0o755)


def test_t23_c10_a_session_with_no_session_task_stays_unattributed(repo, home, transcript, add_facts, monkeypatch):
    never = transcript("s0")
    register(repo, monkeypatch, never, session="s0")
    never.path.unlink(missing_ok=True)
    silent = transcript("s2")
    register(repo, monkeypatch, silent, session="s2")
    repo.worktree(FRESH_BRANCH)
    silent.usage(FRESH_BRANCH, 7, 0, 0, 0, ts=at("09:30"))
    silent.path.chmod(0o000)
    tr = transcript("s1")
    register(repo, monkeypatch, tr, session="s1")
    tr.usage(FRESH_BRANCH, 2, 0, 0, 0, ts=at("10:00"))
    add_facts(repo, note("s1", FRESH))
    try:
        use = tokens.token_use(FRESH)
        assert (use["total"], use["gaps"]) == (2, [])
        assert tokens.token_use(tokens.UNATTRIBUTED)["gaps"].count(UNREADABLE) == 2
    finally:
        silent.path.chmod(0o600)

