"""Task 13: the rulings on Verify's second pass. Cases C1 and C3-C14 of the plan.

C2 (the four-event registration) lives in test_floor_installed_pd.py::test_c1 and test_floor_cli.py::test_c4_settings.
"""
import subprocess

import pytest

import facts
import shell

from conftest import ALPHA_BRANCH, ALPHA_ID, FLOOR_DIR, _tool_use_id

PD_FLOOR = str(FLOOR_DIR / "pd-floor")
BETA_BRANCH = "workitem/2026-01-01-beta"
GAMMA_BRANCH = "workitem/2026-01-01-gamma"
TRUE_CHECKS = ["- rev (review): cases 1; command: `true`", "- qa (qa): cases 1; command: `true`",
               "- sec (security): cases 1; command: `true`"]
ALL_TRUE = ["- unit (test): cases 1; command: `true`", *TRUE_CHECKS]
UNIT_REPORT = "- unit (test): cases 1; command: `date +%s%N > report.txt`"
BOUNDARY_CHECK = "- boundary (test): cases 1; command: `git commit --allow-empty -qm boundary`"


def put_alpha(repo, make_record, checks, commit=True):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record(checks=checks))
    if commit:
        repo.git("add", "-A")
        repo.git("commit", "-qm", "alpha record")
    return path


def store(repo, monkeypatch):
    monkeypatch.chdir(repo.path)
    return facts.read()


def done_index(store_now):
    return max(i for i, f in enumerate(store_now) if f["kind"] == "status" and f["to"] == "done")


def edits_after_done(store_now, path=None):
    return [f for f in store_now[done_index(store_now) + 1:]
            if f["kind"] == "edit" and (path is None or f["path"].endswith(path))]


def edits_of(store_now, path):
    return [f for f in store_now if f["kind"] == "edit" and f["path"].endswith(path)]


def call(bash_call, repo, command=None, agent_id="w1"):
    """One Bash call from `agent_id` in alpha's tree (`pd-floor done` by default); it must be allowed to run."""
    r = bash_call(command or f"{PD_FLOOR} done", repo.path, agent_id=agent_id)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    return r


def merge_from_main(repo, bash_call):
    main_tree = repo.worktree("main")
    return main_tree, bash_call(f"git merge -q {ALPHA_BRANCH}", main_tree)


def assert_merges(repo, bash_call, filename=None):
    main_tree, r = merge_from_main(repo, bash_call)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert r.exit == 0, r.stderr
    if filename:
        assert (main_tree / filename).exists()


def assert_merge_refused(repo, bash_call):
    _, r = merge_from_main(repo, bash_call)
    assert r.pre_exit == 2 and "edit since done" in r.pre_stderr and not r.ran


# ---- C1: a failing command's edits are recorded --------------------------------------------------

def test_c1_a_failing_bash_call_still_records_its_edit(repo, home, make_record, hook, bash_call, edit_call,
                                                       monkeypatch):
    path = put_alpha(repo, make_record, "- review (review): cases 1", commit=False)
    command = "echo changed > a.py; false"
    base = {"tool_name": "Bash", "tool_input": {"command": command}, "tool_use_id": _tool_use_id()}
    assert hook("PreToolUse", base, agent_id="w1")[0] == 0
    assert subprocess.run(["bash", "-c", command], cwd=str(repo.path)).returncode == 1
    assert hook("PostToolUseFailure", {**base, "tool_response": {"exit_code": 1}}, agent_id="w1")[0] == 0
    [edit] = edits_of(store(repo, monkeypatch), "a.py")
    assert edit["agent"] == "w1"
    r = edit_call(path, "\n\n## Decision log", "\n- review: pass\n\n## Decision log", repo.path, agent_id="w1")
    assert r.pre_exit == 0, r.pre_stderr
    r = bash_call(f"{PD_FLOOR} done", repo.path)
    assert r.exit == 1 and "review: independence" in r.stderr
    # Codex JR3: a Write that failed wrote nothing, so it records nothing
    write = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path / "b.py"), "content": "x = 1\n"},
             "tool_use_id": _tool_use_id()}
    assert hook("PreToolUse", write, agent_id="rev")[0] == 0
    assert hook("PostToolUseFailure", write, agent_id="rev")[0] == 0
    now = store(repo, monkeypatch)
    assert not edits_of(now, "b.py")
    assert not [f for f in now if f["kind"] == "edit" and f["agent"] == "rev"]


# ---- C3-C6, C12-C14: committing after done, and what still counts as an edit ---------------------

@pytest.mark.parametrize("one_call", [False, True], ids=["next call", "same call"])
def test_c3_committing_after_done_leaves_the_task_mergeable(repo, home, make_record, bash_call, monkeypatch, one_call):
    put_alpha(repo, make_record, [UNIT_REPORT, *TRUE_CHECKS])
    commit = "git add -A && git commit -qm done"
    if one_call:
        call(bash_call, repo, command=f"{PD_FLOOR} done && {commit}")
    else:
        call(bash_call, repo)
        call(bash_call, repo, command=commit)
    assert "status: done" in repo.record_path(ALPHA_ID).read_text()
    now = store(repo, monkeypatch)
    assert not edits_after_done(now)
    assert_merges(repo, bash_call, "report.txt")


def test_c4_work_committed_after_done_merges(repo, home, make_record, bash_call, monkeypatch):
    put_alpha(repo, make_record, ALL_TRUE)
    call(bash_call, repo, command="echo x > a.py")
    call(bash_call, repo)
    call(bash_call, repo, command="git add -A && git commit -qm work")
    assert not edits_after_done(store(repo, monkeypatch))
    assert_merges(repo, bash_call)


def test_c5_a_partial_commit_still_charges_what_done_never_checked(repo, home, make_record, bash_call, monkeypatch):
    put_alpha(repo, make_record, ALL_TRUE)
    call(bash_call, repo, command="echo v1 > a.py && git add a.py")
    call(bash_call, repo, command="echo v2 > a.py")
    call(bash_call, repo)
    call(bash_call, repo, command="git commit -qm part")
    assert edits_after_done(store(repo, monkeypatch), "a.py")
    assert_merge_refused(repo, bash_call)


def test_c6_a_head_move_that_rewrites_a_clean_file_is_an_edit(repo, home, make_record, bash_call, monkeypatch,
                                                              tmp_path):
    (repo.path / "b.py").write_text("b = 0\n")
    put_alpha(repo, make_record, ALL_TRUE)
    call(bash_call, repo)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "done")
    side = tmp_path / "side"
    repo.git("worktree", "add", "-q", str(side), "-b", "side")
    (side / "b.py").write_text("b = 1\n")
    repo.git("add", "-A", cwd=side)
    repo.git("commit", "-qm", "side", cwd=side)
    call(bash_call, repo, command="git merge -q --ff-only side")
    [edit] = edits_after_done(store(repo, monkeypatch), "b.py")
    assert edit["agent"] == "w1"
    assert_merge_refused(repo, bash_call)


def test_c12_an_edit_committed_before_the_check_in_the_same_call_is_charged(repo, home, make_record, bash_call,
                                                                           monkeypatch):
    put_alpha(repo, make_record, ["- unit (test): cases 1; command: `echo '# checked' >> a.py`", *TRUE_CHECKS])
    call(bash_call, repo, agent_id="rev",
         command=f"printf 'value = 123\\n' > a.py && git add a.py && git commit -qm edit && {PD_FLOOR} done"
                 " && git add -A && git commit -qm done")
    [edit, *_] = edits_of(store(repo, monkeypatch), "a.py")
    assert edit["agent"] == "rev"


def test_c13_a_file_mode_commit_before_the_check_is_charged(repo, home, make_record, bash_call, monkeypatch):
    repo.git("config", "core.filemode", "true")
    put_alpha(repo, make_record, ["- unit (test): cases 1; command: `echo '# checked' >> a.py`", *TRUE_CHECKS])
    call(bash_call, repo, agent_id="rev",
         command=f"chmod +x a.py && git add a.py && git commit -qm mode && {PD_FLOOR} done"
                 " && git add -A && git commit -qm done")
    mode_change = repo.git("diff", "--raw", "HEAD~2", "HEAD~1", "--", "a.py").split()
    assert mode_change[:2] == [":100644", "100755"] and mode_change[2] == mode_change[3]
    now = store(repo, monkeypatch)
    [edit] = edits_after_done(now, "a.py")
    assert edit["agent"] == "rev"
    assert_merge_refused(repo, bash_call)


@pytest.mark.parametrize("boundary_in_check", [False, True], ids=["empty commit in the call", "empty commit in a check"])
def test_c14_any_head_move_before_the_checks_ends_the_exemption(repo, home, make_record, bash_call, monkeypatch,
                                                                boundary_in_check):
    checks = [UNIT_REPORT, *TRUE_CHECKS]
    start = repo.git("rev-parse", "HEAD").strip()
    if boundary_in_check:
        put_alpha(repo, make_record, [BOUNDARY_CHECK, *checks])
        start = repo.git("rev-parse", "HEAD").strip()
        command = f"{PD_FLOOR} done && git add -A && git commit -qm done"
    else:
        put_alpha(repo, make_record, checks)
        start = repo.git("rev-parse", "HEAD").strip()
        command = f"git commit --allow-empty -qm boundary && {PD_FLOOR} done && git add -A && git commit -qm done"
    call(bash_call, repo, command=command)
    boundary_commit = repo.git("rev-parse", "HEAD~1").strip()
    assert boundary_commit != start
    assert repo.git("rev-parse", f"{start}^{{tree}}").strip() == repo.git("rev-parse", f"{boundary_commit}^{{tree}}").strip()
    now = store(repo, monkeypatch)
    if boundary_in_check:
        first_run = next(f for f in now if f["kind"] == "run")
        assert first_run["wrote"] == {} and first_run["heads"] == [start, boundary_commit]
    assert edits_after_done(now, "report.txt")
    assert_merge_refused(repo, bash_call)


# ---- C7-C10: cd and the unreadable call -----------------------------------------------------------

def test_c7_a_cd_that_stays_in_the_call_or_leaves_every_git_tree_runs(repo, home, make_record, bash_call, tmp_path):
    put_alpha(repo, make_record, ALL_TRUE)
    (repo.path / "sub").mkdir()
    for command, written in ((f"cd {repo.path} && echo x > f", repo.path / "f"),
                             ("cd sub && echo y > g", repo.path / "sub" / "g"),
                             (f"cd {tmp_path} && echo q > out.txt", tmp_path / "out.txt")):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 0 and r.ran, r.pre_stderr
        assert written.exists(), command


@pytest.mark.parametrize("command", [
    "cd {beta} && echo x > f",
    "cd sub && cd {beta} && echo x > f",
    "cd - && echo x > f",
    "cd && echo x > f",
    'cd "$D" && echo x > f',
    "popd && echo x > f",
    "mkdir -p d2 && cd d2 && echo x > f",
    "git worktree add -q wt -b side && cd wt && echo x > f",
    "git worktree add -q {tmp}/new-gamma " + GAMMA_BRANCH + " && cd {tmp}/new-gamma && echo x > f",
])
def test_c8_a_cd_that_may_land_in_another_task_is_refused(repo, home, make_record, bash_call, tmp_path, command):
    put_alpha(repo, make_record, ALL_TRUE)
    (repo.path / "sub").mkdir()
    (repo.path / "wt").mkdir()
    beta = repo.worktree(BETA_BRANCH)
    repo.git("branch", GAMMA_BRANCH)
    r = bash_call(command.format(beta=beta, tmp=tmp_path), repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (repo.path / "f").exists() and not (beta / "f").exists()
    assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
    assert not (tmp_path / "new-gamma").exists()
    assert "side" not in repo.git("branch", "--list", "side")


def test_c9_a_restoring_checkout_is_not_a_task_change(repo, home, make_record, bash_call):
    assert shell.changes_task("git checkout HEAD -- a.py") is False
    assert shell.changes_task("git checkout -- a.py") is False
    assert shell.changes_task("git checkout main") is True
    put_alpha(repo, make_record, ALL_TRUE)
    r = bash_call("git checkout HEAD -- a.py && echo x > g", repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert (repo.path / "g").exists()


def test_c10_an_unreadable_call_is_refused_only_for_a_branch_change(repo, home, make_record, bash_call):
    put_alpha(repo, make_record, ALL_TRUE)
    repo.git("branch", BETA_BRANCH)
    r = bash_call(f"cd {repo.path} && B=$(git rev-parse HEAD); echo $B > f", repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert (repo.path / "f").read_text().strip() == repo.git("rev-parse", "HEAD").strip()
    (repo.path / "f").unlink()
    for command in (f'git switch {BETA_BRANCH} && echo "$(pwd)" > f', f'git checkout {BETA_BRANCH}; echo "$(date)" > f'):
        r = bash_call(command, repo.path)
        assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
        assert repo.git("symbolic-ref", "--short", "HEAD").strip() == ALPHA_BRANCH
        assert not (repo.path / "f").exists()


# ---- C11: line continuations in a nested merge ---------------------------------------------------

def test_c11_a_split_merge_inside_a_script_is_unreadable(repo):
    repo.git("branch", BETA_BRANCH)
    repo.git("switch", "-q", "main")
    for command in (f'bash -c "git \\\nmerge -q {BETA_BRANCH}"', f'bash -c "gh pr \\\nmerge {BETA_BRANCH}"'):
        assert shell.merges(command, repo.path, "main") == shell.Refused("merge: unreadable form")


# ---- C7 extended: the same cd rule inside bash -c and eval --------------------------------------

@pytest.mark.parametrize("wrapper", ["bash -c '{}'", "eval '{}'"])
def test_c7b_a_cd_inside_a_script_that_stays_in_the_call_runs(repo, home, make_record, bash_call, wrapper):
    put_alpha(repo, make_record, ALL_TRUE)
    (repo.path / "sub").mkdir()
    for script, written in (("cd . && echo x > f", repo.path / "f"), ("cd sub && echo y > g", repo.path / "sub" / "g")):
        r = bash_call(wrapper.format(script), repo.path)
        assert r.pre_exit == 0 and r.ran, r.pre_stderr
        assert written.exists(), script


@pytest.mark.parametrize("wrapper", ["bash -c '{}'", "eval '{}'"])
def test_c8b_a_cd_inside_a_script_into_another_task_is_refused(repo, home, make_record, bash_call, wrapper):
    put_alpha(repo, make_record, ALL_TRUE)
    beta = repo.worktree(BETA_BRANCH)
    r = bash_call(wrapper.format(f"cd {beta} && echo x > f"), repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (beta / "f").exists()


def _order_fixture(repo, make_record):
    """Alpha active, beta checked out beside it, and alpha's tree holding a plain directory of beta's name."""
    put_alpha(repo, make_record, ALL_TRUE)
    beta = repo.worktree(BETA_BRANCH)
    for name in (beta.name, "docs", "sub"):
        (repo.path / name).mkdir(exist_ok=True)
    return beta


@pytest.mark.parametrize("command", [
    "eval 'cd ..' && cd {beta} && echo x > f",  # eval's cd runs before the outer one, in the same shell
    "bash -c 'cd docs'; bash -c 'cd ../{beta} && echo x > f'",  # each bash -c starts from the call's directory
])
def test_q6_a_script_cd_is_resolved_in_running_order(repo, home, make_record, bash_call, command):
    beta = _order_fixture(repo, make_record)
    r = bash_call(command.format(beta=beta.name), repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (beta / "f").exists()


@pytest.mark.parametrize("command, written", [
    ("eval 'cd sub' && cd ../docs && echo x > f", "docs/f"),
    ("bash -c 'cd sub && echo x > g' && cd docs && echo y > f", "docs/f"),  # bash -c's cd stays in its process
])
def test_q6_script_cds_that_stay_in_the_call_run(repo, home, make_record, bash_call, command, written):
    _order_fixture(repo, make_record)
    r = bash_call(command, repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert (repo.path / written).exists()



# ---- Task 14: the static physical walk (Q14-Q16) -------------------------------------------------

@pytest.mark.parametrize("command, out", [
    ("echo '&&'", "&&\n"),
    ("echo 'x|y' | grep -F '|'", "x|y\n"),
    ("echo x > f; echo '||'", "||\n"),
])
def test_q14_quoted_punctuation_arguments_do_not_crash_the_guard(repo, home, make_record, bash_call, command, out):
    put_alpha(repo, make_record, ALL_TRUE)
    r = bash_call(command, repo.path)
    assert r.pre_exit == 0 and r.ran and r.stdout == out, r.pre_stderr
    assert "guard failed" not in r.pre_stderr and "guard-failed" not in r.pre_stderr


@pytest.mark.parametrize("command", ["echo '&&'", "echo 'x|y' | grep -F '|'"])
def test_q14_read_only_cases_run_without_a_task(repo, home, bash_call, command):
    r = bash_call(command, repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert "guard failed" not in r.pre_stderr and "guard-failed" not in r.pre_stderr


def test_q14_the_writing_case_without_a_record_is_refused_by_the_start_check(repo, home, bash_call):
    r = bash_call("echo x > f; echo '||'", repo.path)
    assert r.pre_exit == 2 and not r.ran
    assert "guard failed" not in r.pre_stderr and "guard-failed" not in r.pre_stderr


@pytest.mark.parametrize("separator", ["&&", ";"])
def test_q15_a_chain_of_cds_resolves_each_from_the_last(repo, home, make_record, bash_call, monkeypatch, separator):
    put_alpha(repo, make_record, ALL_TRUE)
    (repo.path / "docs" / "dev_artifacts" / "workitems").mkdir(parents=True, exist_ok=True)
    r = bash_call(f"cd docs {separator} cd dev_artifacts {separator} cd workitems {separator} echo x > f",
                  repo.path, agent_id="w1")
    assert r.pre_exit == 0 and r.ran and r.exit == 0, r.pre_stderr
    destination = repo.path / "docs" / "dev_artifacts" / "workitems" / "f"
    assert destination.read_text() == "x\n"
    monkeypatch.chdir(repo.path)
    assert any(f["kind"] == "edit" and f["task"] == ALPHA_ID and f["agent"] == "w1"
               and f["path"].endswith("docs/dev_artifacts/workitems/f") for f in facts.read()), "no edit fact"


def _physical_fixture(repo, make_record):
    """Alpha with a decoy directory named for beta, and `link` (in alpha) to a directory beside beta."""
    put_alpha(repo, make_record, ALL_TRUE)
    beta = repo.worktree(BETA_BRANCH)
    (repo.path / beta.name).mkdir()
    (beta.parent / "inner").mkdir(exist_ok=True)
    (repo.path / "link").symlink_to(beta.parent / "inner")
    return beta


@pytest.mark.parametrize("setting", ["set -P", "set -o physical"])
def test_q16_physical_mode_dot_dot_through_a_symlink_is_refused(repo, home, make_record, bash_call, setting):
    beta = _physical_fixture(repo, make_record)
    r = bash_call(f"{setting}; cd link/../{beta.name} && echo x > f", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (beta / "f").exists() and not (repo.path / beta.name / "f").exists()


def test_q16_logical_mode_is_refused_too_a_deliberate_conservative_result(repo, home, make_record, bash_call):
    beta = _physical_fixture(repo, make_record)
    r = bash_call(f"cd link/../{beta.name} && echo x > f", repo.path)
    assert r.pre_exit == 2 and "one task per call" in r.pre_stderr and not r.ran
    assert not (beta / "f").exists() and not (repo.path / beta.name / "f").exists()


def test_q16_a_literal_directory_whose_targets_agree_runs(repo, home, make_record, bash_call):
    _physical_fixture(repo, make_record)
    (repo.path / "plain").mkdir()
    r = bash_call("cd plain && echo x > f", repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert (repo.path / "plain" / "f").read_text() == "x\n"


def test_r4_quoted_punctuation_before_a_filename_is_one_argument(repo, home, bash_call):
    assert shell.simple_commands("grep -F '|' f.py") == [["grep", "-F", "|", "f.py"]]
    assert shell.read_only("grep -F '|' f.py") and not shell.read_only("echo x '|' > f.py")
    r = bash_call("grep -F '|' plugins/pd/floor/shell.py", repo.path)  # no task: allowed only as read-only
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
