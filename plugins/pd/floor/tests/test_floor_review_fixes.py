"""Fixes for the review's open blockers R2, R3, R5-R9 (one test per blocker, each red before its fix)."""
import checks
import facts
import record
import shell

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR

ARTIFACTS = "docs/dev_artifacts"


def alpha_ref(repo, monkeypatch, text):
    monkeypatch.chdir(repo.path)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return facts.active_task(repo.path, ARTIFACTS)


# ---- R9 ---------------------------------------------------------------------------------------

def test_r9_done_refuses_a_record_without_a_status_line(repo, home, make_record, monkeypatch):
    text = make_record().replace("status: open\n", "")
    ref = alpha_ref(repo, monkeypatch, text)
    verdict = checks.done(ref)
    assert not verdict.ok and "status" in verdict.message
    assert facts.read() == []
    assert repo.record_path(ALPHA_ID).read_text() == text


# ---- R2 ---------------------------------------------------------------------------------------

def test_r2_an_unreadable_task_changing_call_is_refused(repo, home, make_record, bash_call):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    repo.git("branch", "workitem/2026-01-01-beta")
    for command in ('git switch workitem/2026-01-01-beta && echo "$(pwd)" > f',
                    'cd "$(git rev-parse --show-toplevel)/.." && echo x > f'):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
        assert repo.git("symbolic-ref", "--short", "HEAD").strip() == "workitem/" + ALPHA_ID
        assert not (repo.path / "f").exists()
    assert bash_call('echo "$(pwd)" > f', repo.path).pre_exit == 0


# ---- R3 ---------------------------------------------------------------------------------------

def test_r3_an_unreadable_merge_beside_a_readable_one_is_refused(repo, home):
    alpha, beta = "workitem/2026-01-01-alpha", "workitem/2026-01-01-beta"
    nested = f'gh pr merge {alpha} && bash -c "gh pr merge {beta}"'
    assert shell.merges(nested, repo.path, "main") == shell.Refused("merge: unreadable form")
    assert shell.merges(f"gh pr merge {alpha} && gh pr merge {beta}", repo.path, "main") == [alpha, beta]


# ---- R5 ---------------------------------------------------------------------------------------

def test_r5_malformed_usage_of_a_known_task_keeps_that_task_incomplete(repo, home, transcript, monkeypatch):
    import json
    import tokens
    fresh = "2026-01-02-fresh"
    tr = transcript()
    monkeypatch.chdir(repo.path)
    tokens.register({"session_id": "s1", "transcript_path": str(tr.path)})
    repo.worktree(f"workitem/{fresh}")
    tr.raw(json.dumps({"timestamp": "2026-01-02T10:00:00Z", "gitBranch": f"workitem/{fresh}", "requestId": "r1",
                       "message": {"id": "m1", "usage": {"input_tokens": 5}}}))
    use = tokens.token_use(fresh)
    assert use["total"] == 0
    assert [g["reason"] for g in use["gaps"]] == ["unparsable line"]
    assert tokens.token_use(tokens.UNATTRIBUTED)["gaps"] == []


# ---- R6 ---------------------------------------------------------------------------------------

def test_r6_a_fallback_session_counts_only_in_its_own_repository(repo, home, transcript, monkeypatch, tmp_path):
    import subprocess
    import tokens
    fresh = "2026-01-02-fresh"
    other_path = tmp_path / "repo2"
    other_path.mkdir()
    subprocess.run(["git", "init", "-q", "-b", "main", str(other_path)], check=True)
    tr = transcript()
    tr.usage(f"workitem/{fresh}", 20, 10, 5, 2, "m1", "r1", "2026-01-02T10:00:00Z")
    monkeypatch.chdir(repo.path)
    home.store_down()
    tokens.register({"session_id": "s1", "transcript_path": str(tr.path)})  # lands in the shared fallback file
    assert home.gaps_path.read_text().strip()
    monkeypatch.chdir(other_path)
    assert tokens.token_use(fresh) == {"total": 0, "cache_read": 0, "from": None, "to": None, "gaps": []}
    assert tokens.token_use(tokens.UNATTRIBUTED)["gaps"] == []
    monkeypatch.chdir(repo.path)
    home.store_up()
    assert tokens.token_use(fresh)["total"] == 35


# ---- R8 ---------------------------------------------------------------------------------------

def test_r8_a_caught_up_readout_reads_the_store_once(repo, home, transcript, monkeypatch):
    from unittest import mock
    import tokens
    fresh = "2026-01-02-fresh"
    monkeypatch.chdir(repo.path)
    repo.worktree(f"workitem/{fresh}")
    for n in range(20):
        tr = transcript(session=f"s{n}")
        tr.usage(f"workitem/{fresh}", 1, 0, 0, 0, f"m{n}", f"r{n}", "2026-01-02T10:00:00Z")
        tokens.register({"session_id": f"s{n}", "transcript_path": str(tr.path)})
    assert tokens.token_use(fresh)["total"] == 20
    with mock.patch.object(facts, "read_file", wraps=facts.read_file) as reads:
        assert tokens.token_use(fresh)["total"] == 20
    assert reads.call_count == 1


# ---- R7 ---------------------------------------------------------------------------------------

def test_r7_files_a_check_command_writes_are_not_edits_since_done(repo, home, make_record, bash_call, monkeypatch):
    monkeypatch.chdir(repo.path)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(checks=["- unit (test): cases 1; command: `date +%s%N > report.txt`",
                                        "- rev (review): cases 1; command: `true`",
                                        "- qa (qa): cases 1; command: `true`",
                                        "- security (security): cases 1; command: `true`"]))
    repo.git("add", "-A")
    repo.git("commit", "-qm", "work")
    for _ in range(2):  # a re-run of done writes it again
        done = bash_call(f"{FLOOR_DIR}/pd-floor done", repo.path)
        assert done.exit == 0 and "done" in done.stdout, done.stderr
    assert (repo.path / "report.txt").exists()
    repo.git("add", str(path))
    repo.git("commit", "-qm", "done")
    repo.git("switch", "-q", "main")
    merged = bash_call(f"git merge {ALPHA_BRANCH}", repo.path)
    assert merged.pre_exit == 0, merged.pre_stderr
    # a real edit after done still refuses
    repo.git("switch", "-q", ALPHA_BRANCH)
    assert bash_call("echo x > a.py", repo.path, agent_id="w1").exit == 0
    repo.git("switch", "-q", "main")
    assert "edit since done" in bash_call(f"git merge {ALPHA_BRANCH}", repo.path).pre_stderr


# ---- QA Q9, Q11, Q12 --------------------------------------------------------------------------

import pytest  # noqa: E402


@pytest.mark.parametrize("check_command, call", [
    ("touch a.py", "echo evil >> a.py && {floor}/pd-floor done"),
    ("date +%s%N > gen.txt", "{floor}/pd-floor done && echo evil >> gen.txt"),
])
def test_q9_an_edit_beside_done_in_one_call_is_still_an_edit_since_done(repo, home, make_record, bash_call,
                                                                        monkeypatch, check_command, call):
    monkeypatch.chdir(repo.path)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(checks=[f"- unit (test): cases 1; command: `{check_command}`",
                                        "- rev (review): cases 1; command: `true`",
                                        "- qa (qa): cases 1; command: `true`",
                                        "- security (security): cases 1; command: `true`"]))
    repo.git("add", "-A")
    repo.git("commit", "-qm", "work")
    done = bash_call(call.format(floor=FLOOR_DIR), repo.path, agent_id="w1")
    assert done.exit == 0 and "done" in done.stdout, done.stderr
    repo.git("add", str(path))
    repo.git("commit", "-qm", "done")
    repo.git("switch", "-q", "main")
    assert "edit since done" in bash_call(f"git merge {ALPHA_BRANCH}", repo.path).pre_stderr


def test_q11_a_nested_merge_beside_a_no_pager_merge_is_refused(repo, home):
    beta = "workitem/2026-01-01-beta"
    repo.git("branch", beta)
    base = repo.git("symbolic-ref", "--short", "HEAD").strip()
    nested = f'git -C {repo.path} --no-pager merge -q {ALPHA_BRANCH} && bash -c "git -C {repo.path} merge -q {beta}"'
    assert shell.merges(nested, repo.path, base) == shell.Refused("merge: unreadable form")
    assert shell.merges(f"git -C {repo.path} --no-pager merge -q {beta}", repo.path, base) == [beta]


def test_q12_a_line_continuation_hides_no_task_change_or_merge(repo, home, make_record, bash_call):
    beta = "workitem/2026-01-01-beta"
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    repo.git("branch", beta)
    for command in (f'echo "$(pwd)" > f; git \\\nswitch {beta}; echo x > f',  # unreadable: the text fallback
                    f"git \\\nswitch {beta}; echo x > f"):  # readable: the parsed words
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
        assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
        assert not (repo.path / "f").exists()
    base = repo.git("symbolic-ref", "--short", "HEAD").strip()
    assert shell.merges(f"git \\\nmerge {beta}", repo.path, base) == [beta]
