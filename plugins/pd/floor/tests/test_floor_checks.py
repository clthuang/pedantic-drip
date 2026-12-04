"""Task 6: the judgements (checks.py). Cases C1-C9 of the plan."""
import re

import pytest

import checks
import facts
import record

from conftest import ALPHA_BRANCH, ALPHA_ID

ARTIFACTS = "docs/dev_artifacts"
REV = "- rev (review): cases 1"
UNIT_TOUCH = "- unit (test): cases 1; command: `touch ran; exit 1`"
BAD_ENTRY = "- 2026-01-01 10:00+08:00 verdict: x"
GOOD_ENTRY = "- 2026-01-01 10:00+08:00 decision: chose x"
CAP = "unit: cap: three failed rounds, no independent assessment since"


def alpha_ref(repo):
    return facts.active_task(repo.path, ARTIFACTS)


@pytest.fixture
def alpha(repo, monkeypatch, add_facts):
    """chdir into the repository; write and read alpha's record; add and read facts."""
    monkeypatch.chdir(repo.path)

    class Alpha:
        def write(self, text):
            path = repo.record_path(ALPHA_ID)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            return alpha_ref(repo)

        def read(self):
            return repo.record_path(ALPHA_ID).read_text()

        def facts(self, *fs):
            add_facts(repo, *fs)

        def kinds(self, kind):
            return [f for f in facts.read() if f["kind"] == kind]
    return Alpha()


def res(writer, verdict, check="rev"):
    return {"kind": "write", "writer": writer, "verdict": verdict, "check": check}


def edit(agent):
    return {"kind": "edit", "agent": agent}


def status(to, by="done-check"):
    return {"kind": "status", "to": to, "by": by}


def run_fact(check, exit):
    return {"kind": "run", "check": check, "exit": exit}


def assessment(writer):
    return {"kind": "write", "writer": writer, "what": "entry", "check": None, "verdict": None,
            "entry_kind": "assessment"}


def refused(verdict, *needles, task=ALPHA_ID):
    assert not verdict.ok, verdict
    assert verdict.message.startswith(f"floor: {task}: "), verdict.message
    for needle in needles:
        assert needle in verdict.message, verdict.message


def lineno(text, needle):
    return next(n for n, line in enumerate(text.split("\n"), 1) if line == needle)


# ---- C1 ------------------------------------------------------------------------------------

def test_c1_start(repo, alpha, make_record):
    refused(checks.start(None), "no task", task="no task")
    refused(checks.start(alpha_ref(repo)), "record")  # no record file yet
    refused(checks.start(alpha.write(make_record(why=None))), "why")
    refused(checks.start(alpha.write(make_record(dod=""))), "DoD")
    assert checks.start(alpha.write(make_record())).ok


# ---- C2 ------------------------------------------------------------------------------------

def test_c2_done_refusals_leave_no_trace(repo, alpha, make_record):
    bad_check = "- Unit (test): cases 1"
    good_check = "- unit (test): cases 1; command: `true`"
    cases = [
        (make_record(checks=""), "checks: none listed"),
        (make_record(checks=f"{good_check}\n{bad_check}"), "checks line {}"),
        (make_record(log=BAD_ENTRY), "decision log line {}"),
        (make_record(why=None), "why"),
    ]
    for text, needle in cases:
        ref = alpha.write(text)
        bad_line = bad_check if "checks line" in needle else BAD_ENTRY
        needle = needle.format(lineno(text, bad_line)) if "{}" in needle else needle
        refused(checks.done(ref), needle)
        assert alpha.read() == text
        assert alpha.kinds("status") == []


# ---- C3 ------------------------------------------------------------------------------------

def test_c3_failing_command_is_refused_and_recorded(repo, alpha, make_record):
    ref = alpha.write(make_record(checks="- unit (test): cases 1; command: `exit 3`"))
    refused(checks.done(ref), "unit: exit 3")
    runs = alpha.kinds("run")
    assert [(r["task"], r["check"], r["exit"]) for r in runs] == [(ALPHA_ID, "unit", 3)]
    assert record.parse(alpha.read()).status == "open"


def test_c3_passing_command_sets_done(repo, alpha, make_record):
    ref = alpha.write(make_record(checks="- unit (test): cases 1; command: `test -f marker`"))
    (repo.path / "marker").write_text("")
    assert checks.done(ref).ok
    text = alpha.read()
    assert record.parse(text).status == "done"
    assert re.search(r"## Token use\n- total: ", text)
    assert [(r["check"], r["exit"]) for r in alpha.kinds("run")] == [("unit", 0)]
    assert [(s["task"], s["to"], s["by"]) for s in alpha.kinds("status")] == [(ALPHA_ID, "done", "done-check")]


# ---- C4 ------------------------------------------------------------------------------------

def test_c4_review_result_after_last_edit(repo, alpha, make_record):
    ref = alpha.write(make_record(checks=REV))
    refused(checks.done(ref), "rev: no result since the last edit")
    alpha.facts(res("rev", "pass"), edit("w1"))
    refused(checks.done(ref), "rev: no result since the last edit")
    alpha.facts(res("rev", "fail"))
    refused(checks.done(ref), "rev: fail")
    alpha.facts(res("rev", "pass"))
    assert checks.done(ref).ok


# ---- C5 ------------------------------------------------------------------------------------

def test_c5_reopen_voids_earlier_results(repo, alpha, make_record):
    ref = alpha.write(make_record(checks=REV))
    alpha.facts(status("done"), res("rev", "pass"), status("reopened", "main:s1"))
    refused(checks.done(ref), "rev: no result since the last edit")
    alpha.facts(res("rev", "pass"))
    assert checks.done(ref).ok


# ---- C6 ------------------------------------------------------------------------------------

@pytest.mark.parametrize("facts_in, needle", [
    ([edit("w1"), res("w1", "pass")], "rev: independence"),
    ([edit("w1"), res("owner", "pass")], None),
    ([edit("w1"), res("rev2", "pass")], None),
    ([edit("unattributed"), res("w1", "pass")], None),
])
def test_c6_independence(repo, alpha, make_record, facts_in, needle):
    ref = alpha.write(make_record(checks=REV))
    alpha.facts(*facts_in)
    verdict = checks.done(ref)
    if needle:
        refused(verdict, needle)
    else:
        assert verdict.ok, verdict


def test_c6_record_line_without_write_fact_is_no_result(repo, alpha, make_record):
    ref = alpha.write(make_record(checks=REV, results="- rev: pass"))
    refused(checks.done(ref), "rev: no result since the last edit")


# ---- C7 ------------------------------------------------------------------------------------

def test_c7_cap_holds_until_independent_assessment(repo, alpha, make_record):
    ref = alpha.write(make_record(checks=UNIT_TOUCH))
    alpha.facts(*[run_fact("unit", 1)] * 3)
    refused(checks.done(ref), CAP)
    assert not (repo.path / "ran").exists()
    alpha.facts(edit("w1"), assessment("w1"))
    refused(checks.done(ref), CAP)
    assert not (repo.path / "ran").exists()
    alpha.facts(assessment("owner"))
    refused(checks.done(ref), "unit: exit 1")
    assert (repo.path / "ran").exists()
    assert len(alpha.kinds("run")) == 4


def test_c7_one_assessment_lifts_every_cap(repo, alpha, make_record):
    ref = alpha.write(make_record(checks=f"{UNIT_TOUCH}\n{REV}"))
    before = alpha.read()
    after = before.replace("## Results\n", "## Results\n- rev: fail\n")
    assert after != before
    alpha.facts(*[run_fact("unit", 1)] * 3, *[res("rev", "fail")] * 3)
    refused(checks.record_write(ref, before, after, "main:s1"), "cap")
    alpha.facts(assessment("owner"))
    assert checks.record_write(ref, before, after, "main:s1").ok
    refused(checks.done(ref), "unit: exit 1")
    assert (repo.path / "ran").exists()


# ---- C8 ------------------------------------------------------------------------------------

def test_c8_record_write_refusals(repo, alpha, make_record):
    before = make_record(checks=REV)
    ref = alpha.write(before)
    bad = make_record(checks=REV, log=BAD_ENTRY)
    refused(checks.record_write(ref, before, bad, "main:s1"), f"decision log line {lineno(bad, BAD_ENTRY)}")
    verdict = checks.record_write(ref, before, record.set_status(before, "done"), "main:s1")
    refused(verdict, "only")
    assert re.search(r"/pd-floor\b", verdict.message)
    entry = make_record(checks=REV, log=GOOD_ENTRY)
    assert checks.record_write(ref, before, entry, "main:s1").ok
    alpha.facts(*[res("rev", "fail")] * 3)
    capped = make_record(checks=REV, results="- rev: fail")
    refused(checks.record_write(ref, before, capped, "main:s1"), "cap")
    assert checks.record_write(ref, before, entry, "main:s1").ok


def test_c8_new_result_on_uncapped_check_is_ok(repo, alpha, make_record):
    before = make_record(checks=REV)
    ref = alpha.write(before)
    after = make_record(checks=REV, results="- rev: pass")
    assert checks.record_write(ref, before, after, "main:s1").ok


# ---- C9 ------------------------------------------------------------------------------------

def all_kinds(make_record, status="done", kinds=("review", "qa", "security")):
    return make_record(status=status, checks="\n".join(f"- {k} ({k}): cases 1" for k in kinds))


def test_c9_merge_needs_done(repo, alpha, make_record):
    refused(checks.merge("feature/x"), "no task", task="no task")
    alpha.write(make_record(checks=REV))
    refused(checks.merge(ALPHA_BRANCH), "done")
    alpha.write(all_kinds(make_record))  # the record says done, but no status fact by the done check
    refused(checks.merge(ALPHA_BRANCH), "done")


def test_c9_merge_names_the_missing_check_kind(repo, alpha, make_record):
    alpha.write(all_kinds(make_record, kinds=("review", "qa")))
    alpha.facts(status("done"))
    verdict = checks.merge(ALPHA_BRANCH)
    refused(verdict, "security")
    assert verdict.part == "security"


def test_c9_merge_refuses_an_edit_after_done(repo, alpha, make_record):
    alpha.write(all_kinds(make_record))
    alpha.facts(status("done"), edit("w1"))
    refused(checks.merge(ALPHA_BRANCH), "edit since done")


def test_c9_merge_ok(repo, alpha, make_record):
    alpha.write(all_kinds(make_record))
    alpha.facts(edit("w1"), status("done"))
    assert checks.merge(ALPHA_BRANCH).ok


def test_c9_merge_refuses_when_the_worktree_inventory_fails(repo, alpha, make_record, monkeypatch):
    done = all_kinds(make_record)
    alpha.write(done)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "done record")
    alpha.write(make_record(checks=REV))  # the checked-out record is open again; the committed one says done
    alpha.facts(edit("w1"), status("done"))
    real_run = checks.subprocess.run

    def run(cmd, *a, **kw):
        if cmd[:3] == ["git", "worktree", "list"]:
            return real_run(["sh", "-c", "exit 128"], *a, **kw)
        return real_run(cmd, *a, **kw)
    monkeypatch.setattr(checks.subprocess, "run", run)
    verdict = checks.merge(ALPHA_BRANCH)
    refused(verdict, "unreadable", "worktree")
