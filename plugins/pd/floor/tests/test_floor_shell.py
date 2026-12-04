"""Task 3: reading Bash command lines."""
import subprocess

import pytest

import shell

READ_ONLY_YES = [
    "ls -la", "git status --porcelain", "git log --oneline -3", "cat a | grep x",
    "git diff HEAD > /dev/null", "find . -name x", "pd-floor tokens", "/abs/dir/pd-floor done",
    "git switch workitem/x", "git checkout -b workitem/x", "git worktree add ../w -b workitem/x",
    "cd sub && ls",
]
READ_ONLY_NO = [
    "sort -o out in", "sed -n 'w out' in", "git diff --output=out HEAD",
    "echo x > f", "echo x >> f", "echo x >| f", "echo x 2>| f", "echo x >>| f", "echo x &>| f", "echo x >&| f",
    "echo x;>f", "echo x |> f", "find . -delete", "find . -exec rm {} \\;", "rg --pre cat x",
    "git branch -D x", "python3 x.py", "touch f",
    "cat $(echo f)", "ls `pwd`", "diff <(ls) f", 'echo "x',
    "bash -c 'ls'",
]
CHANGES_YES = [
    "cd ../b", "git switch x", "git checkout x", "git symbolic-ref HEAD refs/heads/x",
    "git branch -m pd/2026-01-01-alpha/task-1", "bash -c 'git switch x'", 'sh -c "cd /tmp"',
    "zsh -c 'popd'", "eval 'pushd /tmp'",
]
CHANGES_NO = ["git symbolic-ref HEAD", "git status", "ls"]
ALPHA = "workitem/2026-01-01-alpha"


@pytest.mark.parametrize("command", READ_ONLY_YES)
def test_c1_read_only_true(command):
    assert shell.read_only(command) is True


@pytest.mark.parametrize("command", READ_ONLY_NO)
def test_c2_read_only_false(command):
    assert shell.read_only(command) is False


def test_c3_nested_scripts_are_read():
    found = shell.simple_commands("bash -c 'git switch b && python3 e.py'")
    assert ["git", "switch", "b"] in found and ["python3", "e.py"] in found
    assert ["touch", "f"] in shell.simple_commands("eval 'touch f'")


@pytest.mark.parametrize("command", CHANGES_YES)
def test_c4_changes_task_true(command):
    assert shell.changes_task(command) is True


@pytest.mark.parametrize("command", CHANGES_NO)
def test_c4_changes_task_false(command):
    assert shell.changes_task(command) is False


def test_clobber_redirection_is_a_write():
    assert shell._parse("echo x >| a.py") == [(["echo", "x"], ["a.py"])]
    assert shell.merges_only("gh pr merge workitem/2026-01-01-alpha >| a.py") is False


@pytest.mark.parametrize("operator", [">>|", "&>|", ">&|"])
def test_zsh_clobber_redirections_are_writes(operator):
    assert shell._parse(f"echo x {operator} a.py") == [(["echo", "x"], ["a.py"])]
    assert shell.merges_only(f"gh pr merge workitem/2026-01-01-alpha {operator} a.py") is False


def test_a_separator_joined_to_a_redirection_is_split():
    assert shell._parse("echo x;>a.py") == [(["echo", "x"], []), ([":"], ["a.py"])]
    assert shell._parse("echo x |> a.py") == [(["echo", "x"], []), ([":"], ["a.py"])]


def test_c4_branch_rename_read_only():
    assert shell.read_only("git branch -m pd/2026-01-01-alpha/task-1") is True
    assert shell.read_only("git branch -m a b") is False


@pytest.mark.parametrize("command", [f"gh pr merge {ALPHA} --squash", "gh pr merge"])
def test_c5_gh_names_branch(repo, command):
    assert shell.merges(command, repo.path, "main") == [ALPHA]


@pytest.mark.parametrize("command,part", [
    ("gh pr merge 42", "merge: name the branch: gh pr merge <branch>"),
    ("gh pr merge https://github.com/o/r/pull/42", "merge: name the branch: gh pr merge <branch>"),
    ("gh -R o/r pr merge b", "merge: another repository"),
    ("gh pr merge b --repo o/r", "merge: another repository"),
    ('bash -c "gh pr merge x"', "merge: unreadable form"),
    ('echo "git merge x"', "merge: unreadable form"),
])
def test_c5_refused(repo, command, part):
    assert shell.merges(command, repo.path, "main") == shell.Refused(part)


def test_c5_nothing_to_read(repo):
    assert shell.merges("ls", repo.path, "main") == []


def test_c6_git_merge_into_base(repo):
    subprocess.run(["git", "switch", "main"], cwd=repo.path, check=True, capture_output=True)
    assert shell.merges("git merge workitem/x", repo.path, "main") == ["workitem/x"]
    assert shell.merges(f"git -C {repo.path} merge origin/main workitem/x", repo.path, "main") == ["workitem/x"]
    subprocess.run(["git", "switch", ALPHA], cwd=repo.path, check=True, capture_output=True)
    assert shell.merges("git merge main", repo.path, "main") == []
