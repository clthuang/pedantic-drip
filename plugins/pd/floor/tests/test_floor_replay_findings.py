"""Task 12: the replay and dogfood findings. Cases C1-C11 of the plan."""
import json

import checks
import facts
import shell
import tokens

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR

FRESH = "2026-01-02-fresh"
FRESH_BRANCH = f"workitem/{FRESH}"
MAIN = "main"


def at(hhmm):
    return f"2026-01-02T{hhmm}:00Z"


def register(repo, monkeypatch, *transcripts):
    """SessionStart for each transcript (session s1, s2, ...), run from the repository."""
    monkeypatch.chdir(repo.path)
    for n, tr in enumerate(transcripts, 1):
        tokens.register({"session_id": f"s{n}", "transcript_path": str(tr.path)})
    repo.worktree(FRESH_BRANCH)


def figures(use):
    return use["total"], use["cache_read"], use["from"], use["to"]


# ---- C1-C4, C10, C11: a response's usage is counted once, at its largest figures ----------------

def test_c1_a_response_counts_its_final_figures(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    tr.usage(FRESH_BRANCH, 2, 6, 30, 17, "m1", "r1", at("10:00"))
    tr.usage(FRESH_BRANCH, 2, 533, 30, 17, "m1", "r1", at("10:00"))
    tr.usage(FRESH_BRANCH, 1, 1, 1, 1, "m2", "r2", at("10:05"))
    use = tokens.token_use(FRESH)
    assert figures(use) == (568, 18, at("10:00"), at("10:05"))
    assert use["gaps"] == []


def test_c2_a_grown_response_counts_its_raise_across_readouts(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    tr.usage(FRESH_BRANCH, 1, 5, 0, 0, "m1", "r1", at("10:00"))
    assert tokens.token_use(FRESH)["total"] == 6
    tr.usage(FRESH_BRANCH, 1, 9, 0, 0, "m1", "r1", at("10:00"))
    assert tokens.token_use(FRESH)["total"] == 10
    tr.repeat()
    assert tokens.token_use(FRESH)["total"] == 10


def test_c3_a_forks_replay_counts_once(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    tr.usage(FRESH_BRANCH, 10, 5, 3, 7, "m1", "r1", at("10:00"))
    tr.agent("p").usage(FRESH_BRANCH, 4, 4, 0, 0, "m2", "r2", at("10:01"))
    fork = tr.agent("f")
    fork.usage(FRESH_BRANCH, 4, 4, 0, 0, "m2", "r2", at("10:01"))
    fork.usage(FRESH_BRANCH, 1, 0, 0, 0, "m3", "r3", at("10:02"))
    assert tokens.token_use(FRESH)["total"] == 27
    assert tokens.token_use(FRESH)["total"] == 27


def test_c4_a_response_replayed_in_another_session_counts_once(repo, home, transcript, monkeypatch):
    first, second = transcript("s1"), transcript("s2")
    register(repo, monkeypatch, first, second)
    first.usage(FRESH_BRANCH, 3, 0, 0, 0, "m1", "r1", at("10:00"))
    second.usage(FRESH_BRANCH, 3, 0, 0, 0, "m1", "r1", at("10:00"))
    second.usage(FRESH_BRANCH, 1, 0, 0, 0, "m2", "r2", at("10:01"))
    assert tokens.token_use(FRESH)["total"] == 4


def test_c10_each_counter_counts_at_its_largest(repo, home, transcript, monkeypatch):
    tr = transcript()
    register(repo, monkeypatch, tr)
    tr.usage(FRESH_BRANCH, 10, 5, 3, 7, "m1", "r1", at("10:00"))
    tr.agent("a1").usage(FRESH_BRANCH, 2, 9, 1, 1, "m1", "r1", at("10:00"))
    use = tokens.token_use(FRESH)
    assert (use["total"], use["cache_read"]) == (22, 7)


def test_c11_a_replaying_session_keeps_its_gaps_with_the_task(repo, home, transcript, monkeypatch):
    first, second = transcript("s1"), transcript("s2")
    register(repo, monkeypatch, first, second)
    first.usage(FRESH_BRANCH, 1, 0, 0, 0, "m1", "r1", at("10:00"))
    second.usage(FRESH_BRANCH, 1, 0, 0, 0, "m1", "r1", at("10:00"))
    agent = second.agent("a1")
    agent.usage(FRESH_BRANCH, 2, 0, 0, 0, "m2", "r2", at("10:01"))
    agent.path.chmod(0o000)
    use = tokens.token_use(FRESH)
    assert use["total"] == 1
    assert use["gaps"] == [{"from": "unknown", "to": None, "reason": "unreadable"}]
    agent.path.chmod(0o600)
    use = tokens.token_use(FRESH)
    assert (use["total"], use["gaps"]) == (3, [])


# ---- C5, C6: reading merge forms ----------------------------------------------------------------

def test_c5_merge_subcommands_are_not_merges(repo):
    repo.git("switch", "-q", MAIN)
    for command in [
        "git merge-base HEAD main",
        "git fetch -q 2>/dev/null; git merge-base --is-ancestor HEAD main && echo ok",
        "B=$(git merge-base HEAD main); git diff $B",
        "git -C . merge-base HEAD main",
        "git merge-tree main HEAD",
        "git merge-file a b c",
        "git merge-index cat -a",
    ]:
        assert shell.merges(command, repo.path, MAIN) == [], command
    assert shell.read_only("git merge-base HEAD main") is True
    for command in [f'bash -c "git merge {ALPHA_BRANCH}"', f'bash -c "gh pr merge {ALPHA_BRANCH}"']:
        assert shell.merges(command, repo.path, MAIN) == shell.Refused("merge: unreadable form"), command


def test_c6_pr_merge_must_be_gh_first_two_words(repo):
    unreadable = shell.Refused("merge: unreadable form")
    assert shell.merges("gh pr comment 5 --body pr merge", repo.path, MAIN) == unreadable
    assert shell.merges_only(f"gh pr merge {ALPHA_BRANCH} && gh pr comment 5 --body pr merge") is False
    command = f"gh pr merge {ALPHA_BRANCH} --squash"
    assert shell.merges(command, repo.path, MAIN) == [ALPHA_BRANCH]
    assert shell.merges_only(command) is True


# ---- C7: the branch's committed record -----------------------------------------------------------

def test_c7_merge_reads_the_branchs_committed_record(repo, home, make_record, add_facts, monkeypatch):
    monkeypatch.chdir(repo.path)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(status="done", checks="\n".join(f"- {k} ({k}): cases 1"
                                                                  for k in ("review", "qa", "security"))))
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "alpha record")
    add_facts(repo, {"kind": "edit", "path": "a.py"},
              {"kind": "status", "to": "done", "by": "done-check"})
    repo.git("switch", "-q", MAIN)
    repo.git("tag", ALPHA_BRANCH)  # a tag named like the branch, on main, which holds no record
    assert checks.merge(ALPHA_BRANCH).ok
    repo.git("branch", "workitem/2026-01-04-bare", MAIN)
    verdict = checks.merge("workitem/2026-01-04-bare")
    assert not verdict.ok
    assert "unreadable: record: workitem/2026-01-04-bare has no task.md" in verdict.message


# ---- C8, C9: the CLI ------------------------------------------------------------------------------

def test_c8_result_verdict_must_be_pass_or_fail(repo, home, make_record, floor_cli, monkeypatch):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(checks="- rev (review): cases 1"))
    before = path.read_bytes()
    code, out, err = floor_cli("result", ALPHA_ID, "rev", "maybe", cwd=repo.path)
    assert code == 1
    assert "pass|fail" in err
    assert path.read_bytes() == before
    monkeypatch.chdir(repo.path)
    assert [f for f in facts.read() if f["kind"] == "write"] == []


def test_c9_settings_defaults_to_the_floor_dir(floor_cli):
    code, out, err = floor_cli("settings")
    assert code == 0
    assert floor_cli("settings", str(FLOOR_DIR)) == (0, out, err)
    assert str(FLOOR_DIR / "floor-guard.sh") in json.loads(out)["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
