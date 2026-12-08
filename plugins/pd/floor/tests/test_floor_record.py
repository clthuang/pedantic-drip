"""Task 2: record.py (cases C1-C7)."""
import pytest

import record as rec
from record import Check, Unreadable, parse


def line_of(text, needle):
    return next(i for i, l in enumerate(text.split("\n"), 1) if l == needle)


def test_c1_why(make_record):
    for why in (None, "", "  \t"):
        assert "why" in rec.start_problems(parse(make_record(why=why)))
    assert rec.start_problems(parse(make_record())) == []


def test_c2_dod(make_record):
    assert "DoD" in rec.start_problems(parse(make_record(dod="")))
    for bad in ("- a call returns", "- -> a result", "- a call ->   "):
        assert "DoD line 1" in rec.start_problems(parse(make_record(dod=bad)))
    assert rec.start_problems(parse(make_record(dod="- a -> b\n- c ->"))) == ["DoD line 2"]


def test_c3_decision_log(make_record):
    entries = [
        "- 2026-01-01 10:00+08:00 decision: chose x",
        "  more about x",
        "- 2026-01-01 10:01+08:00 split: s",
        "- 2026-01-01 10:02+08:00 escalation: e",
        "- 2026-01-01 10:03+08:00 combine: c",
        "- 2026-01-01 10:04-05:00 assessment: a",
    ]
    text = make_record(log=entries)
    record = parse(text)
    assert rec.log_problems(record) == []
    assert [(e.time, e.kind, e.text) for e in record.log] == [
        ("2026-01-01 10:00+08:00", "decision", "chose x"),
        ("2026-01-01 10:01+08:00", "split", "s"),
        ("2026-01-01 10:02+08:00", "escalation", "e"),
        ("2026-01-01 10:03+08:00", "combine", "c"),
        ("2026-01-01 10:04-05:00", "assessment", "a"),
    ]
    assert [e.line for e in record.log] == [line_of(text, l) for l in entries if not l.startswith(" ")]
    for bad in ("- decision: no time", "- 2026-01-01 10:00 decision: no offset",
                "- 2026-01-01 10:00+08:00 chose x", "- 2026-01-01 10:00+08:00 verdict: x",
                "- 2026-01-01 10:00+08:00 decision:"):
        text = make_record(log=[entries[0], bad])
        assert rec.log_problems(parse(text)) == [f"decision log line {line_of(text, bad)}"]
    text = make_record(log=["  indented first", entries[0]])
    assert rec.log_problems(parse(text)) == [f"decision log line {line_of(text, '  indented first')}"]


def test_c4_checks(make_record):
    text = make_record(checks=["- unit (test): cases 1; command: `pytest -q`", "- rev (review): cases 1"])
    record = parse(text)
    assert record.checks == [Check("unit", "test", [1], "pytest -q"), Check("rev", "review", [1], None)]
    assert rec.check_problems(record) == []
    for bad in ("- Unit (test): cases 1", "- unit (lint): cases 1", "- unit (test): cases",
                "- unit (test): cases 9"):
        text = make_record(checks=bad)
        assert rec.check_problems(parse(text)) == [f"checks line {line_of(text, bad)}"]


def test_c5_results(make_record):
    record = parse(make_record(results=["- unit: pass", "- unit: fail - flaky"]))
    assert [(r.check, r.verdict, r.note) for r in record.results] == [
        ("unit", "pass", ""), ("unit", "fail", "flaky")]
    text = make_record(results="- unit: maybe")
    record = parse(text)
    assert record.results == []
    assert record.malformed == [("results", line_of(text, "- unit: maybe"))]


def test_c6_ignored_parts(make_record):
    assert parse(make_record(workflow_fields=False)) == parse(make_record(workflow_fields=True))
    base = make_record(workflow_fields=False)
    noisy = base.replace("size: small\n", "size: small\nowner: x\n") + "\n## Notes\n- anything\n"
    assert parse(noisy) == parse(base)
    with pytest.raises(Unreadable):
        parse(base.replace("size: small\n", "size: small\noops\n"))


def test_c7_edits_and_status(make_record):
    assert rec.apply_edit("old", "Write", {"content": "x"}) == "x"
    twice = "a b a"
    with pytest.raises(Unreadable):
        rec.apply_edit(twice, "Edit", {"old_string": "a", "new_string": "c"})
    assert rec.apply_edit(twice, "Edit", {"old_string": "a", "new_string": "c", "replace_all": True}) == "c b c"
    with pytest.raises(Unreadable):
        rec.apply_edit(twice, "Edit", {"old_string": "zzz", "new_string": "c"})
    text = make_record()
    assert rec.set_status(text, "done") == text.replace("status: open", "status: done")
