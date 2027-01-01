"""Task 7: the hook, floor-guard.sh and guard.py. Cases C1-C18 of the plan."""
import shlex
import subprocess
from pathlib import Path

import pytest

import facts
import guard
import tokens

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR

BETA_ID = "2026-01-01-beta"
FRESH_ID = "2026-01-02-fresh"
ENTRY = "- 2026-01-01 10:00+08:00 verdict: x"
CHECKS = ["- unit (test): cases 1; command: `true`", "- rev (review): cases 1"]
ALL_KINDS = CHECKS + ["- qa (qa): cases 1", "- security (security): cases 1"]


def put_record(repo, make_record, task_id=ALPHA_ID, tree=None, **parts):
    path = repo.record_path(task_id, tree)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(**parts))
    return path


def store(repo, monkeypatch):
    monkeypatch.chdir(repo.path)
    return facts.read()


def edits(repo, monkeypatch, task=ALPHA_ID, agent=None, path=None):
    return [f for f in store(repo, monkeypatch)
            if f["kind"] == "edit" and f["task"] == task
            and (agent is None or f["agent"] == agent) and (path is None or f["path"].endswith(path))]


def python_rewrite(path, old, new):
    code = f'import pathlib; f = pathlib.Path("{path}"); f.write_text(f.read_text().replace("{old}", "{new}"))'
    return f"python3 -c {shlex.quote(code)}"


def test_c1_inactive_project_takes_the_fast_path(repo, home, hook, bash_call):
    (repo.path / ".claude" / "pd.local.md").write_text("---\nbase_branch: main\n---\n")
    assert hook("SessionStart") == (0, "")
    r = bash_call("echo x > f", repo.path)
    assert r.pre_exit == 0 and r.ran and (repo.path / "f").read_text() == "x\n"
    assert not (home.path / ".claude" / "pd" / "floor").exists()


def test_c2_unreadable_config_refuses_but_still_registers(repo, home, hook, bash_call, transcript, monkeypatch):
    transcript("s1").usage(ALPHA_BRANCH, 1, 1, 1, 1)
    cfg = repo.path / ".claude" / "pd.local.md"
    cfg.chmod(0)
    try:
        r = bash_call("echo x > f", repo.path)
        assert r.pre_exit == 2 and "config" in r.pre_stderr and not (repo.path / "f").exists()
        assert hook("SessionStart") == (0, "")
    finally:
        cfg.chmod(0o644)
    assert [f for f in store(repo, monkeypatch) if f["kind"] == "session" and f["session"] == "s1"]


def test_c3_the_remedy_order_on_main(repo, home, make_record, bash_call, write_call, monkeypatch):
    repo.git("switch", "-q", "main")
    r = write_call("x.py", "x\n", repo.path)
    assert r.pre_exit == 2 and "no task" in r.pre_stderr and not (repo.path / "x.py").exists()
    assert bash_call("ls", repo.path).pre_exit == 0
    r = bash_call(f"git switch -c workitem/{FRESH_ID}", repo.path)
    assert r.pre_exit == 0 and r.exit == 0
    record_path = repo.record_path(FRESH_ID)
    assert write_call(record_path, make_record(), repo.path).pre_exit == 0 and record_path.exists()
    assert write_call("x.py", "x\n", repo.path).pre_exit == 0 and (repo.path / "x.py").exists()
    assert edits(repo, monkeypatch, FRESH_ID, "main:s1", "x.py")


def test_c4_start_check_on_write_and_edit(repo, home, make_record, frontmatter, write_call, edit_call, monkeypatch):
    path = put_record(repo, make_record, why=None)
    for call in (lambda: write_call("a.py", "new\n", repo.path),
                 lambda: edit_call("a.py", "print('a')", "print('b')", repo.path)):
        r = call()
        assert r.pre_exit == 2 and "why" in r.pre_stderr
        assert (repo.path / "a.py").read_text() == "print('a')\n"
    path.write_text(make_record(dod=None))
    for call in (lambda: write_call("a.py", "new\n", repo.path),
                 lambda: edit_call("a.py", "print('a')", "print('b')", repo.path)):
        r = call()
        assert r.pre_exit == 2 and "DoD" in r.pre_stderr
        assert (repo.path / "a.py").read_text() == "print('a')\n"
    path.write_text(make_record())
    assert edit_call("a.py", "print('a')", "print('b')", repo.path).pre_exit == 0
    assert (repo.path / "a.py").read_text() == "print('b')\n"
    assert edits(repo, monkeypatch, ALPHA_ID, "main:s1", "a.py")


def test_c5_the_target_trees_config_decides(repo, home, make_record, write_call, tmp_path):
    put_record(repo, make_record, why=None)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    subprocess.run(["git", "init", "-q", str(elsewhere)], check=True)
    r = write_call(repo.path / "a.py", "x\n", elsewhere)
    assert r.pre_exit == 2 and "why" in r.pre_stderr
    assert (repo.path / "a.py").read_text() == "print('a')\n"


def test_c6_another_tasks_record_is_not_this_tasks_record(repo, home, make_record, write_call, monkeypatch):
    beta_record = f"docs/dev_artifacts/workitems/{BETA_ID}/task.md"
    path = put_record(repo, make_record, why=None)
    r = write_call(beta_record, make_record(), repo.path)
    assert r.pre_exit == 2 and "why" in r.pre_stderr and not (repo.path / beta_record).exists()
    path.write_text(make_record())
    assert write_call(beta_record, make_record(), repo.path).pre_exit == 0
    assert edits(repo, monkeypatch, ALPHA_ID, path=beta_record)


def test_c7_writing_options_are_refused_without_a_task(repo, home, bash_call):
    repo.git("switch", "-q", "main")
    (repo.path / "in").write_text("b\na\n")
    for command in ("sort -o out in", "sed -n 'w out' in", "git diff --output=out HEAD"):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "no task" in r.pre_stderr and not r.ran
        assert not (repo.path / "out").exists()


def test_c8_one_task_per_call(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", f"workitem/{BETA_ID}")
    inner = "python3 -c \"open('e','w')\""
    plain = f"git switch workitem/{BETA_ID} && {inner}"
    wrapped = 'bash -c "' + plain.replace('"', '\\"') + '"'
    for command in (plain, wrapped):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr
        assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
        assert not (repo.path / "e").exists()


def test_c9_bash_edits_are_attributed_and_ignored_paths_are_not(repo, home, make_record, bash_call, monkeypatch):
    put_record(repo, make_record)
    assert bash_call("echo x > b.py", repo.path, agent_id="w1").exit == 0
    assert edits(repo, monkeypatch, agent="w1", path="b.py")
    r = bash_call("echo y > c.py && git add c.py && git commit -qm c", repo.path, agent_id="w1")
    assert r.exit == 0
    assert edits(repo, monkeypatch, agent="w1", path="c.py")
    r = bash_call("mkdir -p __pycache__ && echo z > __pycache__/d.pyc && mkdir -p .pytest_cache "
                  "&& echo z > .pytest_cache/v", repo.path, agent_id="rev")
    assert r.exit == 0 and (repo.path / "__pycache__" / "d.pyc").exists()
    assert not edits(repo, monkeypatch, agent="rev")


def test_c10_drift_between_calls_is_unattributed(repo, home, make_record, bash_call, monkeypatch):
    put_record(repo, make_record)
    bash_call("ls", repo.path)
    (repo.path / "a.py").write_text("print('changed')\n")
    bash_call("ls", repo.path, agent_id="rev")
    assert edits(repo, monkeypatch, agent="unattributed", path="a.py")
    assert not edits(repo, monkeypatch, agent="rev")


def test_c11_record_writes_through_edit(repo, home, make_record, add_facts, edit_call, monkeypatch):
    path = put_record(repo, make_record, checks=CHECKS)
    text = path.read_text()
    r = edit_call(path, "## Decision log\n", f"## Decision log\n{ENTRY}\n", repo.path)
    assert r.pre_exit == 2 and "decision log line" in r.pre_stderr and path.read_text() == text
    r = edit_call(path, "status: open", "status: done", repo.path)
    assert r.pre_exit == 2 and "only" in r.pre_stderr and "/pd-floor" in r.pre_stderr
    r = edit_call(path, "## Results\n", "## Results\n- rev: pass\n", repo.path, agent_id="rev")
    assert r.pre_exit == 0
    writes = [f for f in store(repo, monkeypatch) if f["kind"] == "write" and f["what"] == "result"]
    assert [(f["writer"], f["check"], f["verdict"], f["counts"]) for f in writes] == [("rev", "rev", "pass", True)]
    add_facts(repo, *[{"kind": "write", "check": "rev", "verdict": "fail"}] * 3)
    r = edit_call(path, "## Results\n- rev: pass\n", "## Results\n- rev: pass\n- rev: fail\n", repo.path)
    assert r.pre_exit == 2 and "cap" in r.pre_stderr


def test_c12_bash_writes_to_records_are_observed(repo, home, make_record, add_facts, bash_call, monkeypatch):
    path = put_record(repo, make_record, status="done", checks=CHECKS)
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    assert bash_call(python_rewrite(path, "status: done", "status: open"), repo.path).exit == 0
    assert [f for f in store(repo, monkeypatch) if f["kind"] == "status" and f["task"] == ALPHA_ID and f["to"] == "open"]
    r = bash_call(python_rewrite(path, "## Decision log\\n", f"## Decision log\\n{ENTRY}\\n"), repo.path)
    assert r.exit == 0 and r.post_exit == 2 and "decision log line" in r.post_stderr
    r = bash_call(python_rewrite(path, "## Results\\n", "## Results\\n- rev: pass\\n"), repo.path)
    assert r.exit == 0
    writes = [f for f in store(repo, monkeypatch) if f["kind"] == "write" and f["what"] == "result"]
    assert [(f["check"], f["verdict"], f["counts"]) for f in writes] == [("rev", "pass", False)]
    beta = repo.worktree(f"workitem/{BETA_ID}")
    beta_record = put_record(repo, make_record, BETA_ID, beta, status="done")
    assert bash_call("ls", beta).exit == 0
    assert bash_call(python_rewrite(beta_record, "status: done", "status: open"), repo.path).exit == 0
    beta_status = lambda: [f for f in store(repo, monkeypatch) if f["kind"] == "status" and f["task"] == BETA_ID]
    assert not beta_status()
    assert bash_call("ls", beta).exit == 0
    assert [f["to"] for f in beta_status()] == ["open"]


def test_c13_unwritable_store_refuses_by_store_not_by_tokens(repo, home, make_record, hook, write_call):
    put_record(repo, make_record)
    assert hook("SessionStart", session_id="s0") == (0, "")
    home.store_down()
    assert hook("SessionStart") == (0, "")
    assert home.gaps_path.read_text().strip()
    r = write_call("a.py", "x\n", repo.path)
    assert r.pre_exit == 2 and "facts store" in r.pre_stderr
    assert (repo.path / "a.py").read_text() == "print('a')\n"


def test_r1_a_failed_repository_lookup_refuses_but_a_non_repository_does_not(
        repo, home, make_record, hook, write_call, bash_call, tmp_path):
    put_record(repo, make_record)
    (repo.path / ".git" / "HEAD").write_text("garbage\n")  # a repository whose lookup fails: git exits 128
    r = bash_call("touch b.py", repo.path)
    assert r.pre_exit == 2 and not r.ran and not (repo.path / "b.py").exists()
    assert write_call("b.py", "x\n", repo.path).pre_exit == 2
    plain = tmp_path / "plain"
    plain.mkdir()
    assert bash_call("touch b.py", plain).ran and write_call("c.py", "x\n", plain).ran


def test_r2_a_readable_but_unwritable_facts_file_refuses(repo, home, make_record, bash_call, write_call):
    put_record(repo, make_record)
    repo.store_path.parent.mkdir(parents=True, exist_ok=True)
    repo.store_path.write_text("")
    repo.store_path.chmod(0o400)
    r = bash_call("touch b.py", repo.path)
    assert r.pre_exit == 2 and "facts store" in r.pre_stderr and not (repo.path / "b.py").exists()
    assert write_call("b.py", "x\n", repo.path).pre_exit == 2


def test_q32_a_directory_inside_a_healthy_repositorys_git_dir_is_not_a_failed_lookup(
        repo, home, make_record, bash_call, write_call, tmp_path):
    put_record(repo, make_record)
    git_dir = repo.path / ".git"
    assert bash_call("ls", git_dir).pre_exit == 0
    assert bash_call("cd .git && ls", repo.path).pre_exit == 0
    assert write_call(str(git_dir / "info" / "exclude"), "x\n", repo.path).pre_exit == 0
    bare = tmp_path / "unconfigured"
    bare.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=bare, check=True)
    assert bash_call("touch x", bare / ".git").ran


def test_q38_a_git_dir_is_judged_as_its_work_trees_task(repo, home, make_record, bash_call, write_call, tmp_path):
    repo.git("switch", "-q", "main")
    git_dir = repo.path / ".git"
    r = write_call(str(git_dir / "config"), "x\n", repo.path)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr, r.pre_stderr
    r = bash_call("echo x > ../b.py", git_dir)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr and not (repo.path / "b.py").exists()
    assert bash_call("echo x > b.py", git_dir / "objects").pre_exit == 2
    bare = tmp_path / "bare.git"
    subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
    assert bash_call("touch x", bare).ran  # a bare repository has no work tree to judge


def test_q38_a_write_from_a_git_dir_is_charged_to_its_writer(repo, home, make_record, bash_call, write_call,
                                                              monkeypatch):
    put_record(repo, make_record)
    assert bash_call("echo x > ../b.py", repo.path / ".git").pre_exit == 0
    assert write_call("c.py", "x\n", repo.path).pre_exit == 0
    assert edits(repo, monkeypatch, path="b.py") and not edits(repo, monkeypatch, agent="unattributed")


def test_q34_an_unwritable_store_without_a_facts_file_refuses(repo, home, make_record, bash_call, write_call):
    put_record(repo, make_record)
    assert bash_call("ls", repo.path).pre_exit == 0
    assert repo.store_path.exists() and (repo.store_path.parent / "facts.jsonl.lock").exists()  # its session_task fact
    repo.store_path.unlink()
    repo.store_path.parent.chmod(0o500)
    r = bash_call("touch b.py", repo.path)
    assert r.pre_exit == 2 and "facts store" in r.pre_stderr and not (repo.path / "b.py").exists()
    assert write_call("c.py", "x\n", repo.path).pre_exit == 2


def test_c14_merges_name_their_branch_and_need_done(repo, home, make_record, add_facts, fake_gh, bash_call):
    path = put_record(repo, make_record, checks=ALL_KINDS)
    ran = home.path / "gh-ran"
    r = bash_call("gh pr merge 42", repo.path)
    assert r.pre_exit == 2 and "name the branch" in r.pre_stderr
    r = bash_call("gh -R o/r pr merge b", repo.path)
    assert r.pre_exit == 2 and "another repository" in r.pre_stderr
    assert not ran.exists()
    r = bash_call(f"gh pr merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "done" in r.pre_stderr and not ran.exists()
    path.write_text(make_record(status="done", checks=ALL_KINDS))
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    r = bash_call(f"gh pr merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 0 and r.ran
    assert ran.read_text().strip() == f"pr merge {ALPHA_BRANCH}"


def test_c15_read_only_commands_pass_the_start_check(repo, home, make_record, bash_call):
    put_record(repo, make_record, why=None)
    assert bash_call("git status", repo.path).pre_exit == 0
    r = bash_call("touch f", repo.path)
    assert r.pre_exit == 2 and "why" in r.pre_stderr and not (repo.path / "f").exists()


def test_c16_token_use_never_stops_a_task(repo, home, make_record, hook, transcript, write_call, bash_call):
    put_record(repo, make_record)
    main = transcript("s1")
    main.usage(ALPHA_BRANCH, 30_000_000, 0, 0, 0)
    main.usage(ALPHA_BRANCH, 30_000_000, 0, 0, 0)
    unreadable = main.agent("a1").usage(ALPHA_BRANCH, 5, 5, 5, 5).path
    unreadable.chmod(0)
    try:
        assert hook("SessionStart", session_id="s1") == (0, "")
        assert hook("SessionStart", session_id="s2") == (0, "")
        assert write_call("a.py", "x\n", repo.path).pre_exit == 0
        assert (repo.path / "a.py").read_text() == "x\n"
        r = bash_call("echo ok", repo.path)
        assert r.ran and r.stdout == "ok\n"
    finally:
        unreadable.chmod(0o644)


def test_c17_a_task_worktree_renames_its_branch_first(repo, home, make_record, write_call, bash_call, monkeypatch):
    put_record(repo, make_record)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "record")
    worktree = repo.worktree("worktree-wf-1")
    r = write_call(worktree / "b.py", "x\n", worktree)
    assert r.pre_exit == 2 and "no task" in r.pre_stderr and not (worktree / "b.py").exists()
    r = bash_call("git branch -m pd/2026-01-01-alpha/task-1", worktree)
    assert r.pre_exit == 0 and r.exit == 0
    assert write_call(worktree / "b.py", "x\n", worktree).pre_exit == 0
    assert (worktree / "b.py").exists() and edits(repo, monkeypatch, ALPHA_ID, path="b.py")


def test_c18_notebook_edit_and_files_outside_any_repository(repo, home, make_record, hook, write_call, tmp_path):
    path = put_record(repo, make_record, why=None)
    call = {"tool_name": "NotebookEdit", "tool_use_id": "nb1",
            "tool_input": {"notebook_path": str(repo.path / "n.ipynb"), "new_source": "x"}}
    code, stderr = hook("PreToolUse", call)
    assert code == 2 and "why" in stderr
    outside = tmp_path / "outside"
    outside.mkdir()
    assert write_call(outside / "f.txt", "x\n", outside).pre_exit == 0
    assert (outside / "f.txt").read_text() == "x\n"
    path.write_text(make_record())
    assert hook("PreToolUse", call) == (0, "")


def test_c19_a_changed_result_line_is_observed(repo, home, make_record, edit_call, monkeypatch):
    path = put_record(repo, make_record, checks=CHECKS)
    assert edit_call(path, "## Results\n", "## Results\n- rev: pass\n", repo.path, agent_id="rev").pre_exit == 0
    assert edit_call(path, "- rev: pass", "- rev: fail", repo.path, agent_id="rev").pre_exit == 0
    writes = [f["verdict"] for f in store(repo, monkeypatch) if f["kind"] == "write" and f["what"] == "result"]
    assert writes == ["pass", "fail"]


def test_c20_editing_the_checks_of_a_done_record_reopens_it(repo, home, make_record, add_facts, fake_gh, bash_call,
                                                           edit_call):
    path = put_record(repo, make_record, status="done", checks=ALL_KINDS)
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    assert edit_call(path, "- qa (qa): cases 1", "- qa (qa): cases 1\n- extra (test): cases 1", repo.path).pre_exit == 0
    r = bash_call(f"gh pr merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "done" in r.pre_stderr and not r.ran


def test_c21_results_in_one_edit_count_one_by_one(repo, home, make_record, edit_call):
    path = put_record(repo, make_record, checks=CHECKS)
    four = "## Results\n" + "- rev: fail\n" * 4
    r = edit_call(path, "## Results\n", four, repo.path, agent_id="rev")
    assert r.pre_exit == 2 and "cap" in r.pre_stderr


def test_c22_a_redirection_alone_needs_a_task(repo, home, make_record, bash_call):
    put_record(repo, make_record, why=None)
    r = bash_call("> truncated.py", repo.path)
    assert r.pre_exit == 2 and not (repo.path / "truncated.py").exists()
    assert bash_call("> /dev/null", repo.path).pre_exit == 0


def test_c23_an_unreadable_index_refuses_a_bash_call(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    (repo.path / ".git" / "index").write_bytes(b"not an index")
    r = bash_call("echo x > z.txt", repo.path)
    assert r.pre_exit == 2 and not (repo.path / "z.txt").exists()


def test_c24_a_failing_worker_refuses_before_a_call(repo, home, make_record, hook, tmp_path, monkeypatch):
    put_record(repo, make_record)
    stub = tmp_path / "stub"
    stub.mkdir()
    (stub / "python3").write_text('#!/bin/sh\ncase "$*" in *version_info*) exit 0 ;; esac\nexit 1\n')
    (stub / "python3").chmod(0o755)
    monkeypatch.setenv("PATH", f"{stub}:/usr/bin:/bin")
    payload = {"tool_name": "Bash", "tool_input": {"command": "echo x"}, "tool_use_id": "toolu_stub"}
    guard = [FLOOR_DIR / "floor-guard.sh"]  # the stub would also break resolving a registration
    assert hook("PreToolUse", payload, guard)[0] == 2
    assert hook("PostToolUse", {**payload, "tool_response": {}}, guard) == (0, "")


def test_c25_git_merge_on_base_passes_once_the_task_is_done(repo, home, make_record, add_facts, bash_call):
    put_record(repo, make_record, checks=ALL_KINDS)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "record")
    repo.git("switch", "-q", "main")
    tree = repo.worktree(ALPHA_BRANCH)
    repo.record_path(ALPHA_ID, tree).write_text(make_record(status="done", checks=ALL_KINDS))
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    r = bash_call(f"git merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr
    assert bash_call("echo x > z.txt", repo.path).pre_exit == 2


def test_a_wrapper_or_task_change_keeps_its_own_redirection_a_write(repo, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", "workitem/2026-01-01-beta")
    switch = "git switch -q workitem/2026-01-01-beta"
    for command in (f"{switch} && bash -c 'git status' > a.py", f"{switch} > a.py", f"{switch} && echo x >| a.py",
                    f"{switch} && bash -c 'git status' >| a.py", f"{switch} && echo x >>| a.py",
                    f"{switch} && echo x &>| a.py", f"{switch} && echo x >&| a.py"):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr, command


def test_a_write_the_reader_could_misread_is_refused_without_a_task(repo, home, bash_call):
    repo.git("switch", "-q", "main")
    for command in ("echo a # don't\necho x > f # it's", "echo x >& ²", "echo ${v:- #x} > f",
                    "echo ${v:- #}; echo y > f"):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "no task" in r.pre_stderr and not r.ran, command
        assert not (repo.path / "f").exists() and not (repo.path / "²").exists(), command


# ---- Task 17: a failed git lookup is decided by the nearest configuration ------------------------

CONFIG_ON = "---\nfloor_checks: on\nbase_branch: main\n---\n"
LAYOUTS = ["E", "P", "H", "O"]


def make_layout(kind, path, tmp_path, monkeypatch, configured=True, config=CONFIG_ON):
    path.mkdir(parents=True)
    if kind == "E":
        (path / ".git").mkdir()
    elif kind == "P":
        (path / ".git").write_text(f"gitdir: {tmp_path}/missing\n")
    else:
        subprocess.run(["git", "init", "-q", str(path)], check=True)
        if kind == "H":
            (path / ".git" / "HEAD").write_text("junk\n")
        else:
            # The hosted Ubuntu image trusts every directory in /etc/gitconfig.
            # Both cases need a real ownership refusal, even when Floor is off.
            monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
            monkeypatch.setenv("GIT_TEST_ASSUME_DIFFERENT_OWNER", "1")
            monkeypatch.setenv("LC_ALL", "C")
            lookup = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=path,
                                    capture_output=True, text=True)
            assert lookup.returncode != 0 and "dubious ownership" in lookup.stderr, lookup
    if configured:
        (path / ".claude").mkdir()
        (path / ".claude" / "pd.local.md").write_text(config)
    return path


def both_calls(layout, bash_call, write_call):
    return bash_call("ls", layout), write_call(layout / "a.txt", "x\n", layout)


@pytest.mark.parametrize("kind", LAYOUTS)
def test_t17_c1_an_unconfigured_failed_lookup_is_allowed(kind, repo, home, bash_call, write_call, tmp_path,
                                                         monkeypatch):
    layout = make_layout(kind, tmp_path / "layout", tmp_path, monkeypatch, configured=False)
    bash, write = both_calls(layout, bash_call, write_call)
    assert bash.pre_exit == 0 and bash.ran and bash.post_exit == 0
    assert write.pre_exit == 0 and write.ran and write.post_exit == 0
    assert (layout / "a.txt").read_text() == "x\n"


@pytest.mark.parametrize("kind", LAYOUTS)
def test_t17_c2_a_configured_failed_lookup_is_refused(kind, repo, home, bash_call, write_call, tmp_path,
                                                      monkeypatch):
    layout = make_layout(kind, tmp_path / "layout", tmp_path, monkeypatch)
    for r in both_calls(layout, bash_call, write_call):
        assert r.pre_exit == 2 and "repository unreadable" in r.pre_stderr
        assert "guard failed" not in r.pre_stderr and not r.ran
    assert not (layout / "a.txt").exists()


def test_t17_c2_an_unreadable_configuration_is_named(repo, home, bash_call, write_call, tmp_path, monkeypatch):
    layout = make_layout("E", tmp_path / "layout", tmp_path, monkeypatch, config="---\nfloor_checks: maybe\n---\n")
    for r in both_calls(layout, bash_call, write_call):
        assert r.pre_exit == 2 and "config: unreadable" in r.pre_stderr
        assert "guard failed" not in r.pre_stderr and not r.ran
    assert not (layout / "a.txt").exists()


def test_t17_c3_the_nearest_git_directory_decides(repo, home, bash_call, write_call, tmp_path, monkeypatch):
    repo.git("switch", "-q", "main")
    unconfigured = make_layout("P", repo.path / "p", tmp_path, monkeypatch, configured=False)
    bash, write = both_calls(unconfigured, bash_call, write_call)
    assert bash.pre_exit == 0 and bash.ran and write.pre_exit == 0 and write.ran
    configured = make_layout("P", repo.path / "q", tmp_path, monkeypatch)
    for r in both_calls(configured, bash_call, write_call):
        assert r.pre_exit == 2 and "repository unreadable" in r.pre_stderr and not r.ran
    # git skips a corrupt nested .git and finds the outer repository: no failed lookup
    nested = make_layout("H", repo.path / "h", tmp_path, monkeypatch, configured=False)
    r = write_call(nested / "a.txt", "x\n", repo.path)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr and not r.ran


def test_t17_c4_a_separate_git_dir_with_no_dot_git_above_is_allowed(repo, home, write_call, tmp_path):
    work = tmp_path / "wt"
    work.mkdir()
    (work / ".claude").mkdir()
    (work / ".claude" / "pd.local.md").write_text(CONFIG_ON)
    subprocess.run(["git", "init", "-q", "--separate-git-dir", str(tmp_path / "sep"), str(work)], check=True)
    r = write_call(tmp_path / "sep" / "info" / "exclude", "x\n", work)
    assert r.pre_exit == 0 and r.ran and r.post_exit == 0
    assert (tmp_path / "sep" / "info" / "exclude").read_text() == "x\n"


def test_t17_c6_every_rename_spelling_is_one_task_change(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    for command in ("git branch --move workitem/2026-01-01-gamma; echo x > f.txt",
                    "git branch -mf workitem/2026-01-01-gamma && echo x > f.txt"):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
        assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
        assert not (repo.path / "f.txt").exists()


def test_t17_c6_a_lone_move_is_allowed(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    r = bash_call("git branch --move workitem/2026-01-01-gamma", repo.path)
    assert r.pre_exit == 0 and r.ran
    assert repo.git("symbolic-ref", "--short", "HEAD").strip() == "workitem/2026-01-01-gamma"


def test_r1_a_target_under_an_ancestor_that_looks_like_a_git_dir_is_not_a_git_dir(repo, home):
    (repo.path.parent / "objects").mkdir(exist_ok=True)
    (repo.path.parent / "HEAD").write_text("ref: refs/heads/main\n")
    with pytest.raises(ValueError):
        guard._in_git_dir(repo.path.parent / "elsewhere" / "c.py", repo.path)
    assert guard._in_git_dir(repo.path / ".git" / "HEAD", repo.path)


# ---- Task 18: words are counted, not parsed, in git symbolic-ref ---------------------------------

def test_t18_c3_a_symbolic_ref_move_is_one_task_change(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", "workitem/2026-01-01-gamma")
    r = bash_call("git symbolic-ref -m why HEAD refs/heads/workitem/2026-01-01-gamma; echo x > f.txt", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
    assert not (repo.path / "f.txt").exists()


def test_t18_c3_a_lone_symbolic_ref_move_is_allowed(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", "workitem/2026-01-01-gamma")
    r = bash_call("git symbolic-ref -m why HEAD refs/heads/workitem/2026-01-01-gamma", repo.path)
    assert r.pre_exit == 0 and r.ran
    assert repo.git("symbolic-ref", "--short", "HEAD").strip() == "workitem/2026-01-01-gamma"


def test_t18_c4_deleting_a_symbolic_ref_needs_a_task(repo, home, bash_call):
    repo.git("switch", "-q", "main")
    repo.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/heads/main")
    r = bash_call("git symbolic-ref -d refs/remotes/origin/HEAD", repo.path)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr and not r.ran
    assert repo.git("symbolic-ref", "refs/remotes/origin/HEAD").strip() == "refs/heads/main"
    r = bash_call("git symbolic-ref -q refs/remotes/origin/HEAD", repo.path)
    assert r.pre_exit == 0 and r.ran


# ---- Task 19: git's value-taking global options hide neither a task change nor a merge's directory ----

GAMMA_BRANCH = "workitem/2026-01-01-gamma"


def test_t19_c2_a_value_global_does_not_hide_a_task_change(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", GAMMA_BRANCH).strip()
    r = bash_call(f"git -c a.b=c switch -q {GAMMA_BRANCH}; echo x > f.txt", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert repo.git("symbolic-ref", "-q", "HEAD").strip() == f"refs/heads/{ALPHA_BRANCH}"
    assert not (repo.path / "f.txt").exists()


def test_t19_c2_a_lone_switch_with_a_value_global_is_refused(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", GAMMA_BRANCH).strip()
    r = bash_call(f"git -c a.b=c switch -q {GAMMA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert repo.git("symbolic-ref", "-q", "HEAD").strip() == f"refs/heads/{ALPHA_BRANCH}"


def merge_setup(repo, make_record):
    put_record(repo, make_record, checks=ALL_KINDS)
    repo.git("add", "-A").strip()
    repo.git("commit", "-q", "-m", "record").strip()
    repo.git("switch", "-q", "main").strip()
    return repo.worktree(ALPHA_BRANCH)


def test_t19_c3_a_value_global_does_not_hide_a_merge_on_base(repo, home, make_record, bash_call):
    merge_setup(repo, make_record)
    head = repo.git("rev-parse", "HEAD").strip()
    r = bash_call(f"git -c a.b=c merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "done" in r.pre_stderr and not r.ran
    assert repo.git("rev-parse", "HEAD").strip() == head


def test_t19_c3_a_merge_directory_is_read_through_every_dash_c(repo, home, make_record, bash_call):
    tree = merge_setup(repo, make_record)
    head = repo.git("rev-parse", "main").strip()
    main = shlex.quote(str(repo.path))
    for command in (f"git --namespace -C -C {main} merge {ALPHA_BRANCH}",
                    f"git -C {shlex.quote(str(repo.path.parent))} -C {shlex.quote(repo.path.name)} merge {ALPHA_BRANCH}"):
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "done" in r.pre_stderr and not r.ran, command
        assert repo.git("rev-parse", "main").strip() == head, command


def test_t19_c3_a_done_task_merges_with_a_value_global(repo, home, make_record, add_facts, bash_call):
    # Task 20 supersedes this test's closing sentence: a merge behind a value global needs a valid task
    tree = merge_setup(repo, make_record)
    repo.record_path(ALPHA_ID, tree).write_text(make_record(status="done", checks=ALL_KINDS))
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    head = repo.git("rev-parse", "HEAD").strip()
    r = bash_call(f"git -c a.b=c merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr and not r.ran
    assert repo.git("rev-parse", "HEAD").strip() == head


# ---- Task 20: merge text outside plain text is refused; a value global hides neither a task change nor a merge ----

HEREDOC_WRITE = "cat <<EOF > f.txt\nx\nEOF"


def test_t20_c2_an_unreadable_call_holding_a_value_global_task_change_is_refused(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", GAMMA_BRANCH)
    tree = shlex.quote(str(repo.path))
    for change in (f"git -c a.b=c switch -q {GAMMA_BRANCH}",
                   f"git --namespace -C -C {tree} checkout -q {GAMMA_BRANCH}"):
        r = bash_call(f"{change}; {HEREDOC_WRITE}", repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran, change
        assert repo.git("symbolic-ref", "-q", "HEAD").strip() == f"refs/heads/{ALPHA_BRANCH}"
        assert not (repo.path / "f.txt").exists()


def test_t20_c2_an_unreadable_call_holding_a_value_global_reader_is_allowed(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    r = bash_call(f"git -c a.b=c status; {HEREDOC_WRITE}", repo.path)
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr
    assert (repo.path / "f.txt").read_text() == "x\n"


def test_t20_c3_a_merge_shown_by_text_outside_plain_text_is_unreadable(repo, home, make_record, bash_call):
    tree = merge_setup(repo, make_record)
    head = repo.git("rev-parse", "main").strip()
    main = str(repo.path)
    for command in (f'bash -c "git -c a.b=c -C {main} merge {ALPHA_BRANCH}"',
                    f'git > /dev/null merge HEAD; bash -c "git -C {main} merge {ALPHA_BRANCH}"',
                    f'git --no-pager > /dev/null merge HEAD; bash -c "git -C {main} merge {ALPHA_BRANCH}"',
                    f"echo $[ #PATH]; git -C {main} merge {ALPHA_BRANCH}",
                    f"echo $[ #PATH]; git -C {main} \\\nmerge {ALPHA_BRANCH}",
                    f"git > /dev/null merge HEAD; echo $[ #PATH]; git -C {main} \\\nmerge {ALPHA_BRANCH}"):
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
        assert repo.git("rev-parse", "main").strip() == head, command


def test_t20_c3_a_merge_behind_a_value_global_runs_only_with_a_task(repo, home, make_record, add_facts, bash_call, tmp_path):
    tree = merge_setup(repo, make_record)
    repo.record_path(ALPHA_ID, tree).write_text(make_record(status="done", checks=ALL_KINDS))
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    hooks, marker = tmp_path / "hooks", tmp_path / "hook-ran"
    hooks.mkdir()
    (hooks / "post-merge").write_text(f"#!/bin/sh\ntouch {marker}\n")
    (hooks / "post-merge").chmod(0o755)
    head = repo.git("rev-parse", "HEAD").strip()
    r = bash_call(f"git -c core.hooksPath={hooks} merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 2 and "no active task" in r.pre_stderr and not r.ran
    assert repo.git("rev-parse", "HEAD").strip() == head and not marker.exists()
    r = bash_call(f"git merge {ALPHA_BRANCH}", repo.path)
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr


# ---- Task 21: unproven text read failing closed; git and gh by any spelling ----

NEXT_BRANCH = "workitem/2026-01-01-delta"


def _on_alpha(repo):
    return repo.git("symbolic-ref", "-q", "HEAD").strip() == f"refs/heads/{ALPHA_BRANCH}"


def _refused_for_one_task_per_call(repo, bash_call, command):
    r = bash_call(command, repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran, command
    assert _on_alpha(repo), command
    assert not (repo.path / "f.txt").exists(), command


def test_t21_c3_an_unreadable_call_spelling_a_task_change_is_refused(repo, home, make_record, bash_call, tmp_path):
    put_record(repo, make_record)
    repo.git("branch", GAMMA_BRANCH)
    other = tmp_path / "other-repo"
    subprocess.run(["git", "init", "-q", str(other)], check=True)
    renamed = "workitem/2026-01-01-renamed"
    for change in (f"git > /dev/null switch -q {GAMMA_BRANCH}", f"git -c 'x.y=a b' switch -q {GAMMA_BRANCH}",
                   f"git &>> /dev/null switch -q {GAMMA_BRANCH}", f"git branch -m {renamed}",
                   f"git -c a.b=c branch -m {renamed}"):
        _refused_for_one_task_per_call(repo, bash_call, f"{change}; {HEREDOC_WRITE}")
    for command in (f'git sw$"itch" -q {GAMMA_BRANCH}; echo x > f.txt', f'$"git" switch -q {GAMMA_BRANCH}; echo x > f.txt',
                    f'$"cd" {other}; echo x > f.txt', 'cd -; echo $"x" > f.txt', 'popd; echo $"x" > f.txt',
                    'cd $"."; echo x > f.txt', 'pushd $"."; echo x > f.txt',
                    "cd -; $\"bash\" -c 'echo $(true) > f.txt'", "popd; $\"eval\" 'echo $(true) > f.txt'",
                    "cd -; BASH -c 'echo $(true) > f.txt'", "popd; /bin/SH -c 'echo $(true) > f.txt'",
                    f'git "sw$"itch -q {GAMMA_BRANCH}; echo x > f.txt'):
        _refused_for_one_task_per_call(repo, bash_call, command)


def test_t21_c3_an_unreadable_call_with_switch_only_in_a_heredoc_body_is_allowed(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    r = bash_call("git status; cat <<EOF > f.txt\nswitch\nEOF", repo.path)
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr
    assert (repo.path / "f.txt").exists() and _on_alpha(repo)


def test_t21_c4_a_merge_shown_by_unproven_text_is_unreadable(repo, home, make_record, bash_call):
    tree = merge_setup(repo, make_record)
    head = repo.git("rev-parse", "main").strip()
    main = str(repo.path)
    for command in (f'bash -c "git -C {main} > /dev/null merge {ALPHA_BRANCH}"',
                    f"bash -c \"git -c 'x.y=a b' -C {main} merge {ALPHA_BRANCH}\""):
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
        assert repo.git("rev-parse", "main").strip() == head, command
    r = bash_call(f"git -C {main} log -1 --format=%h # merge", tree)
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr
    assert repo.git("rev-parse", "main").strip() == head


def test_t21_c6_a_task_change_spelled_by_path_or_case_is_one_task_per_call(repo, home, make_record, bash_call):
    import shutil
    git_path = shutil.which("git")
    put_record(repo, make_record)
    repo.git("branch", GAMMA_BRANCH)
    for command in (f"GIT switch -q {GAMMA_BRANCH}; echo x > f.txt", f"{git_path} switch -q {GAMMA_BRANCH}; echo x > f.txt",
                    f"GIT switch -q {GAMMA_BRANCH}", f"{git_path} checkout -q {GAMMA_BRANCH}",
                    f"git switch -q {GAMMA_BRANCH}; GIT switch -q {NEXT_BRANCH}"):
        _refused_for_one_task_per_call(repo, bash_call, command)


def test_t21_c6_a_merge_spelled_by_case_is_read(repo, home, make_record, bash_call):
    tree = merge_setup(repo, make_record)
    head = repo.git("rev-parse", "main").strip()
    main = shlex.quote(str(repo.path))
    for command, said in ((f"GIT -C {main} merge {ALPHA_BRANCH}", "done"),
                          (f"env GIT -C {main} merge {ALPHA_BRANCH}", "merge: unreadable form")):
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and said in r.pre_stderr and not r.ran, command
        assert repo.git("rev-parse", "main").strip() == head, command


# ---- Task 22: gh api merges and gh's leading flags ----

def test_t22_c4_a_gh_api_merge_is_refused_unreadable(repo, home, make_record, add_facts, fake_gh, bash_call):
    tree = merge_setup(repo, make_record)
    ran = home.path / "gh-ran"
    q_lines = '\nmutation {\n  mergePullRequest(input: {pullRequestId: "x"}) { clientMutationId }\n}'
    for command in ("gh api -X PUT repos/o/r/pulls/5/merge", f"gh api graphql -f query='{q_lines}'",
                    "gh -X PUT api repos/o/r/pulls/5/merge", f"gh pr --squash=true merge {ALPHA_BRANCH}"):
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
        assert not ran.exists(), command
    r = bash_call("gh api repos/o/r/pulls/5 --jq .mergeable", tree)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert len(ran.read_text().splitlines()) == 1
    r = bash_call("gh api -X PUT repos/o/r/pulls/5/merge", repo.path)
    assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran
    assert len(ran.read_text().splitlines()) == 1


# ---- Task 23: the guard's session_task fact ----

UNREADABLE = {"from": "unknown", "to": None, "reason": "unreadable"}


def unreadable_transcript(home, session="s1"):
    tr = home.path / "transcripts" / f"{session}.jsonl"
    tr.parent.mkdir(parents=True, exist_ok=True)
    tr.write_text("")
    tr.chmod(0o000)
    return tr


def gaps(task):
    """The task's gaps but its "before installation" one: the hook's first append installs the store after alpha exists."""
    return [g for g in tokens.token_use(task)["gaps"] if g["reason"] != "before installation"]


def session_tasks():
    return [(f["session"], f["task"]) for f in facts.read() if f["kind"] == "session_task"]


def test_t23_c11_a_read_only_session_leaves_its_task_incomplete(repo, home, make_record, hook, bash_call, monkeypatch):
    put_record(repo, make_record)
    hook("SessionStart")
    tr = unreadable_transcript(home)
    try:
        assert bash_call("git status", repo.path).pre_exit == 0
        assert bash_call("git log -1", repo.path).pre_exit == 0
        monkeypatch.chdir(repo.path)
        assert gaps(ALPHA_ID) == [UNREADABLE]
        assert session_tasks() == [("s1", ALPHA_ID)]
    finally:
        tr.chmod(0o600)


def test_t23_c12_a_refused_merge_files_the_gap_under_the_active_task(repo, home, make_record, hook, bash_call, fake_gh, monkeypatch):
    put_record(repo, make_record, checks=ALL_KINDS)
    repo.git("branch", f"workitem/{BETA_ID}")
    hook("SessionStart")
    tr = unreadable_transcript(home)
    try:
        r = bash_call(f"gh pr merge workitem/{BETA_ID}", repo.path)
        assert r.pre_exit == 2 and BETA_ID in r.pre_stderr and not r.ran
        monkeypatch.chdir(repo.path)
        assert gaps(ALPHA_ID) == [UNREADABLE]
        assert gaps(BETA_ID) == []
    finally:
        tr.chmod(0o600)


def test_t23_c13_a_record_only_edit_leaves_its_task_incomplete(repo, home, make_record, hook, write_call, monkeypatch):
    path = put_record(repo, make_record)
    hook("SessionStart")
    tr = unreadable_transcript(home)
    try:
        r = write_call(path, make_record(why="A new why."), repo.path)
        assert r.pre_exit == 0 and r.ran
        monkeypatch.chdir(repo.path)
        assert gaps(ALPHA_ID) == [UNREADABLE]
    finally:
        tr.chmod(0o600)


def test_t23_c14_a_session_that_never_calls_leaves_no_session_task(repo, home, make_record, hook, monkeypatch):
    put_record(repo, make_record)
    hook("SessionStart")
    monkeypatch.chdir(repo.path)
    assert gaps(ALPHA_ID) == []
    assert tokens.token_use(tokens.UNATTRIBUTED)["gaps"].count(UNREADABLE) == 1
    assert session_tasks() == []



# Task 24: a digit word before a redirection read both ways; a globalled task change stays a companion

def alpha_done_tree(repo, make_record, add_facts):
    put_record(repo, make_record, checks=ALL_KINDS)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "record")
    repo.git("switch", "-q", "main")
    tree = repo.worktree(ALPHA_BRANCH)
    repo.record_path(ALPHA_ID, tree).write_text(make_record(status="done", checks=ALL_KINDS))
    add_facts(repo, {"kind": "status", "to": "done", "by": "done-check"})
    return tree


@pytest.mark.parametrize("command", ["gh pr merge 12 >/dev/null", "gh pr merge 12>/dev/null"])
def test_t24_c7_a_digit_word_before_a_redirection_does_not_hide_a_merge(repo, home, make_record, add_facts, fake_gh,
                                                                        bash_call, command):
    tree = alpha_done_tree(repo, make_record, add_facts)
    r = bash_call(command, tree)
    assert r.pre_exit == 2 and "merge: name the branch" in r.pre_stderr and not r.ran
    assert not (home.path / "gh-ran").exists()


def test_t24_c8_a_hooked_task_change_is_a_companion(repo, home, make_record, bash_call, tmp_path):
    put_record(repo, make_record)
    gamma = repo.worktree(GAMMA_BRANCH)
    repo.git("branch", "side")
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    hook = hooks / "post-checkout"
    hook.write_text("#!/bin/sh\necho x > hook-wrote.txt\n")
    hook.chmod(0o755)
    switch = f"git -c core.hooksPath={hooks} switch -q side"
    for command, tree in ((f"cd {gamma}; {switch}", gamma), (switch, repo.path)):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran, command
        assert not (tree / "hook-wrote.txt").exists(), command


def test_t24_c9_read_safe_globals_leave_a_lone_switch_running(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    repo.git("branch", "side")
    r = bash_call("git -C . switch -q side", repo.path)
    assert r.pre_exit == 0 and r.ran
    repo.git("switch", "-q", ALPHA_BRANCH)
    r = bash_call("git --no-pager switch -q side", repo.path)
    assert r.pre_exit == 0 and r.ran


@pytest.mark.parametrize("command", ["cd 2 >/dev/null; echo x > f.txt", "cd >/dev/null; echo x > f.txt"])
def test_t24_c10_a_cd_before_a_redirection_stays_a_task_change(repo, home, make_record, bash_call, command):
    put_record(repo, make_record)
    (repo.path / "2").mkdir()
    r = bash_call(command, repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (repo.path / "f.txt").exists() and not (repo.path / "2" / "f.txt").exists()


def test_t24_c13_a_branch_rename_before_a_redirection_needs_a_task(repo, home, bash_call):
    repo.git("switch", "-q", "main")
    r = bash_call("git branch -m 1 >/dev/null", repo.path)
    assert r.pre_exit == 2 and "no task" in r.pre_stderr and not r.ran
    assert repo.git("symbolic-ref", "-q", "HEAD").strip() == "refs/heads/main"
    r = bash_call("git status 2>&1>/dev/null", repo.path)
    assert r.pre_exit == 0 and r.ran


@pytest.mark.parametrize("script", ["eval 'cd ..; echo 2 >/dev/null'; cd n; echo x > f.txt",
                                    "eval 'cd ..; echo 12 >/dev/null'; cd n; echo x > f.txt"])
def test_t24_c14_each_reading_of_a_digit_word_is_walked_alone(repo, home, make_record, bash_call, script):
    put_record(repo, make_record)
    (repo.path / "n").mkdir()
    (repo.path / "d" / "e").mkdir(parents=True)
    r = bash_call(script, repo.path / "d" / "e")
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (repo.path / "n" / "f.txt").exists()


def test_t24_c15_the_shells_reading_is_walked_too(repo, home, make_record, bash_call):
    put_record(repo, make_record)
    (repo.path / "sub").mkdir()
    r = bash_call("cd sub 2 >/dev/null; echo x > f.txt", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (repo.path / "sub" / "f.txt").exists()
    r = bash_call("cd sub 2>/dev/null; echo x > f.txt", repo.path)
    assert r.pre_exit == 0 and r.ran


# Task 25: the xargs rule through the hook (command strings from probes/task24_cases.py)
B = "workitem/2026-01-01-beta"
def _escaped(text):
    """text as one more shell reading would need it: $ ' \\ " and blanks escaped."""
    return "".join("\\" + c if c in "$'\\\" " else c for c in text)


def _dq(text):
    """text as one double-quoted shell word."""
    return '"' + "".join("\\" + c if c in '$`"\\' else c for c in text) + '"'


_ANSI = "$'\\x67h' pr X " + B
_EVAL1 = "eval " + _escaped(_ANSI)
C6 = [
    f"echo gh | xargs -I X X pr merge {B}", f"echo pr merge {B} | xargs gh", f"echo merge | xargs -tI X gh pr X {B}",
    f"""echo merge | xargs -I X bash -c 'g""h pr X {B}'""",
    f"(true); echo merge | xargs -I X bash -c {_dq(_ANSI)}", f"echo merge | xargs -I X bash +c {_dq(_EVAL1)}", f"bash -ec 'echo pr merge {B} | xargs gh'"
]
C17 = [f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh", f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh | cat",
       f"(echo pr merge {B}) | echo `xargs gh`; true", f"xargs < <(echo pr merge {B}) gh; true", f"(echo pr merge {B}) | xargs >|out gh"]
C20 = [f"echo pr merge {B} | xargs ${{p:-gh}}", f"echo pr merge {B} | xargs gh#"]

def test_t25_c6_a_merge_xargs_completes_from_data_is_refused_at_the_hook(repo, home, make_record, fake_gh, bash_call):
    tree = merge_setup(repo, make_record)
    for command in C6:
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
    assert not (home.path / "gh-ran").exists()


def test_t25_c17_an_xargs_surrounded_by_syntax_is_refused_at_the_hook(repo, home, make_record, fake_gh, bash_call):
    tree = merge_setup(repo, make_record)
    for command in C17:
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
    assert not (home.path / "gh-ran").exists()


def test_t25_c20_a_glued_name_is_refused_at_the_hook(repo, home, make_record, fake_gh, bash_call):
    tree = merge_setup(repo, make_record)
    for command in C20:
        r = bash_call(command, tree)
        assert r.pre_exit == 2 and "merge: unreadable form" in r.pre_stderr and not r.ran, command
    assert not (home.path / "gh-ran").exists()
