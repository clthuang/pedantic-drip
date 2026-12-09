"""Task 9: end-to-end scenarios through the hook. Cases C1-C12 of the plan."""
import re
import shlex

import facts

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR, _task

FRESH_ID = "2026-01-02-fresh"
OTHER_ID = "2026-01-03-other"
PD_FLOOR = str(FLOOR_DIR / "pd-floor")
ALL_CHECKS = ["- review (review): cases 1", "- qa (qa): cases 1", "- security (security): cases 1"]
UNIT_CHECK = "- unit (test): cases 1; command: `test -f t.py`"
RUNS_CHECK = "- unit (test): cases 1; command: `echo x >> runs; exit 1`"


def put_alpha(repo, make_record, **parts):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(**parts))
    return path


def store(repo, monkeypatch):
    monkeypatch.chdir(repo.path)
    return facts.read()


def rev_writes(edit_call, repo, path, *lines):
    for line in lines:
        # append as the section's last line, as the plan's "Appending to a section" requires
        r = edit_call(path, "\n\n## Decision log", f"\n{line}\n\n## Decision log", repo.path, agent_id="rev")
        assert r.pre_exit == 0, r.pre_stderr


def rev_passes(edit_call, repo, path):
    rev_writes(edit_call, repo, path, "- review: pass", "- qa: pass", "- security: pass")


def done(bash_call, repo):
    return bash_call(f"{PD_FLOOR} done", repo.path)


def done_ok(bash_call, repo):
    """`pd-floor done` ran through the hook, exited 0 and left the record done."""
    r = done(bash_call, repo)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert r.exit == 0, r.stderr
    assert "status: done" in repo.record_path(ALPHA_ID).read_text()
    return r


def merge(bash_call, repo):
    return bash_call(f"gh pr merge {ALPHA_BRANCH}", repo.path)


def python_rewrite(path, old, new):
    code = f'import pathlib; f = pathlib.Path("{path}"); f.write_text(f.read_text().replace("{old}", "{new}"))'
    return f"python3 -c {shlex.quote(code)}"


def lines_of(text):
    return text.strip("\n").split("\n")


def test_c1_a_full_task_goes_to_done_and_merges(repo, home, make_record, fake_gh, bash_call, edit_call, monkeypatch):
    path = put_alpha(repo, make_record, checks=[UNIT_CHECK, *ALL_CHECKS])
    assert bash_call("echo t > t.py && echo w1 > a.py", repo.path, agent_id="w1").exit == 0
    r = bash_call("mkdir -p .pytest_cache && echo x > .pytest_cache/v && cat t.py", repo.path, agent_id="rev")
    assert r.exit == 0
    rev_passes(edit_call, repo, path)
    done_ok(bash_call, repo)
    facts_now = store(repo, monkeypatch)
    assert not [f for f in facts_now if f["kind"] == "edit" and f["agent"] == "rev"]
    status_at = max(i for i, f in enumerate(facts_now) if f["kind"] == "status" and f["to"] == "done")
    assert not [f for f in facts_now[status_at + 1:] if f["kind"] == "edit"]
    r = merge(bash_call, repo)
    assert r.pre_exit == 0 and r.ran and (home.path / "gh-ran").exists()


def test_c2_the_executor_cannot_review_its_own_work(repo, home, make_record, bash_call, edit_call):
    path = put_alpha(repo, make_record, checks="- review (review): cases 1")
    assert bash_call("echo y > c.py && git add c.py && git commit -qm c", repo.path, agent_id="w1").exit == 0
    assert edit_call(path, "\n\n## Decision log", "\n- review: pass\n\n## Decision log", repo.path, agent_id="w1").pre_exit == 0
    r = done(bash_call, repo)
    assert r.exit == 1 and "review: independence" in r.stderr
    rev_writes(edit_call, repo, path, "- review: pass")
    done_ok(bash_call, repo)


def test_c3_an_edit_after_done_blocks_the_merge(repo, home, make_record, fake_gh, bash_call, edit_call):
    path = put_alpha(repo, make_record, checks=ALL_CHECKS)
    rev_passes(edit_call, repo, path)
    done_ok(bash_call, repo)
    assert bash_call("echo again > a.py", repo.path, agent_id="w1").exit == 0
    r = merge(bash_call, repo)
    assert r.pre_exit == 2 and "edit since done" in r.pre_stderr and not r.ran
    r = done(bash_call, repo)
    assert r.exit == 1 and "review: no result since the last edit" in r.stderr
    rev_passes(edit_call, repo, path)
    done_ok(bash_call, repo)
    assert merge(bash_call, repo).pre_exit == 0


def test_c4_the_fourth_done_run_hits_the_cap_until_the_owner_logs(repo, home, make_record, bash_call, floor_cli):
    put_alpha(repo, make_record, checks=RUNS_CHECK)
    runs = repo.path / "runs"
    for _ in range(3):
        r = done(bash_call, repo)
        assert r.exit == 1 and "unit: exit 1" in r.stderr
    r = done(bash_call, repo)
    assert r.exit == 1 and "cap" in r.stderr
    assert len(runs.read_text().splitlines()) == 3
    code, out, err = floor_cli("log", ALPHA_ID, "assessment", "split the task", cwd=repo.path)
    assert code == 0, err
    done(bash_call, repo)
    assert len(runs.read_text().splitlines()) == 4


def test_c5_an_executors_own_runs_are_not_rounds(repo, home, make_record, bash_call):
    put_alpha(repo, make_record, checks=RUNS_CHECK)
    runs = repo.path / "runs"
    for _ in range(5):
        assert bash_call("echo x >> runs; exit 1", repo.path, agent_id="w1").exit == 1
    before = len(runs.read_text().splitlines())
    r = done(bash_call, repo)
    assert r.exit == 1 and "unit: exit 1" in r.stderr and "cap" not in r.stderr
    assert len(runs.read_text().splitlines()) == before + 1


def test_c6_a_session_that_used_no_tool_still_measures(repo, home, make_record, hook, transcript, floor_cli):
    cfg = repo.path / ".claude" / "pd.local.md"
    text = cfg.read_text()
    cfg.chmod(0)
    try:
        assert hook("SessionStart") == (0, "")
    finally:
        cfg.chmod(0o644)
    assert cfg.read_text() == text
    task = _task(repo, make_record, FRESH_ID)
    t = transcript("s1")
    t.usage(task.branch, 3, 2, 1, 9, ts="2026-01-02T10:00:00Z").usage(task.branch, 4, 0, 0, 0, ts="2026-01-02T10:01:00Z")
    code, out, err = floor_cli("tokens", FRESH_ID, cwd=task.tree)
    assert code == 0, err
    assert lines_of(out) == [
        "- total: 10 tokens (input + output + cache creation); cache reads: 9; "
        "from 2026-01-02T10:00:00Z to 2026-01-02T10:01:00Z", "- complete"]


def test_c7_lines_are_charged_by_their_branch_not_by_the_latest_call(
        repo, home, make_record, hook, transcript, bash_call, floor_cli):
    assert hook("SessionStart") == (0, "")
    fresh = _task(repo, make_record, FRESH_ID)
    other = _task(repo, make_record, OTHER_ID)
    t = transcript("s1")
    t.usage(fresh.branch, 1, 0, 0, 0, ts="2026-01-02T10:00:00Z")
    assert bash_call("ls", fresh.tree).exit == 0
    assert bash_call("ls", other.tree).exit == 0
    t.usage(other.branch, 100, 0, 0, 0, ts="2026-01-02T10:02:00Z")
    t.agent("a1").usage(fresh.branch, 10, 0, 0, 0, ts="2026-01-02T10:01:00Z")
    totals = {}
    for task in (fresh, other):
        code, out, err = floor_cli("tokens", task.id, cwd=task.tree)
        assert code == 0, err
        assert lines_of(out)[-1] == "- complete"
        totals[task.id] = int(re.search(r"total: (\d+) tokens", out).group(1))
    assert totals == {FRESH_ID: 11, OTHER_ID: 100}


def test_c8_a_fallback_gap_does_not_hide_later_lines(repo, home, make_record, hook, transcript, floor_cli):
    assert hook("SessionStart", session_id="s0") == (0, "")
    fresh = _task(repo, make_record, FRESH_ID)
    other = _task(repo, make_record, OTHER_ID)
    home.store_down()
    assert hook("SessionStart") == (0, "")
    assert home.gaps_path.read_text().strip()
    home.store_up()
    t = transcript("s1")
    t.usage(fresh.branch, 1, 0, 0, 0, ts="2026-01-02T10:00:00Z")
    t.usage(other.branch, 2, 0, 0, 0, ts="2026-01-02T10:01:00Z")
    t.usage(fresh.branch, 4, 0, 0, 0, ts="2026-01-02T10:02:00Z")
    for task, total in ((fresh, 5), (other, 2)):
        code, out, err = floor_cli("tokens", task.id, cwd=task.tree)
        assert code == 0, err
        assert f"total: {total} tokens" in out and lines_of(out)[-1] == "- complete", out


def test_c9_a_branch_older_than_the_store_reports_its_gap(repo, home, make_record, hook, transcript, floor_cli, monkeypatch):
    put_alpha(repo, make_record)
    assert hook("SessionStart") == (0, "")
    transcript("s1").usage(ALPHA_BRANCH, 5, 0, 0, 0, ts="2026-01-02T10:00:00Z")
    code, out, err = floor_cli("tokens", ALPHA_ID, cwd=repo.path)
    assert code == 0, err
    installed = [f for f in store(repo, monkeypatch) if f["kind"] == "session"][0]["ts"]
    assert "total: 5 tokens" in out
    assert f"- gap: unknown to {installed}: before installation" in lines_of(out)
    assert "- complete" not in lines_of(out)


def test_c10_reopening_a_done_record_by_hand_does_not_survive(
        repo, home, make_record, fake_gh, bash_call, edit_call):
    path = put_alpha(repo, make_record, checks=ALL_CHECKS)
    rev_passes(edit_call, repo, path)
    done_ok(bash_call, repo)
    assert bash_call(python_rewrite(path, "status: done", "status: open"), repo.path).exit == 0
    r = merge(bash_call, repo)
    assert r.pre_exit == 2 and "done" in r.pre_stderr and not r.ran
    append = python_rewrite(path, "\\n\\n## Decision log", "\\n- review: pass\\n\\n## Decision log")
    assert bash_call(append, repo.path).exit == 0
    r = done(bash_call, repo)
    assert r.exit == 1 and "review: no result since the last edit" in r.stderr
    rev_passes(edit_call, repo, path)
    done_ok(bash_call, repo)


def test_c11_each_refusal_names_its_reason(repo, home, make_record, add_facts, fake_gh, bash_call, edit_call):
    path = put_alpha(repo, make_record, checks="")
    r = done(bash_call, repo)
    assert r.exit == 1 and "checks: none listed" in r.stderr

    path = put_alpha(repo, make_record, checks=["- unit (test): cases 1; command: `true`", "- not a check line"])
    n = path.read_text().split("\n").index("- not a check line") + 1
    r = done(bash_call, repo)
    assert r.exit == 1 and f"checks line {n}" in r.stderr

    path = put_alpha(repo, make_record, checks="- review (review): cases 1")
    rev_writes(edit_call, repo, path, "- review: fail")
    r = done(bash_call, repo)
    assert r.exit == 1 and "review: fail" in r.stderr

    put_alpha(repo, make_record, status="done", checks=["- review (review): cases 1", "- qa (qa): cases 1"])
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    r = merge(bash_call, repo)
    assert r.pre_exit == 2 and "security" in r.pre_stderr and not r.ran
    assert not (home.path / "gh-ran").exists()


def test_c12_a_partial_line_is_a_gap_until_it_is_completed(
        repo, home, make_record, hook, transcript, write_call, bash_call):
    assert hook("SessionStart") == (0, "")
    repo.git("switch", "-q", "-c", f"workitem/{FRESH_ID}")
    record = repo.record_path(FRESH_ID)
    assert write_call(record, make_record(), repo.path).pre_exit == 0
    assert record.read_text() == make_record()
    branch = f"workitem/{FRESH_ID}"
    t = transcript("s1")
    t.usage(branch, 1, 0, 0, 0, ts="2026-01-02T10:00:00Z")
    t.partial(branch, 2, 0, 0, 0, ts="2026-01-02T10:01:00Z")
    first = "- total: 1 tokens (input + output + cache creation); cache reads: 0; " \
            "from 2026-01-02T10:00:00Z to 2026-01-02T10:00:00Z"
    second = "- total: 3 tokens (input + output + cache creation); cache reads: 0; " \
             "from 2026-01-02T10:00:00Z to 2026-01-02T10:01:00Z"

    def readout(expected):
        before = record.read_text()
        r = bash_call(f"{PD_FLOOR} tokens {FRESH_ID}", repo.path)
        assert (r.pre_exit, r.ran, r.exit, r.post_exit) == (0, True, 0, 0), (r.pre_stderr, r.stderr)
        assert lines_of(r.stdout) == expected
        after = record.read_text()
        body = lines_of(after.split("## Token use\n")[1].split("\n## ")[0])
        assert body == expected
        strip = lambda s: re.sub(r"## Token use\n.*?(?=\n## |\Z)", "## Token use\n", s, flags=re.S)
        assert strip(after) == strip(before)

    readout([first, "- gap: 2026-01-02T10:00:00Z to now: unfinished line"])
    t.complete()
    readout([second, "- complete"])
