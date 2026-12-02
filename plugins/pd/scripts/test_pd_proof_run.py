"""Tests for `pd-proof run`, the proving step (shape.md ## Design, ProvingStepCLI; plan.md Task 1, cases C1-C20)."""
import ast
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent
PROOF = str(SCRIPTS / "pd-proof")
PY = shlex.quote(sys.executable)
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
A_DEFAULT = "def test_one(): pass\ndef test_two(): pass\n"
B_DEFAULT = "def test_three(): pass\n"
A_BOTH_FAIL = "def test_one(): assert False\ndef test_two(): assert False\n"
A_ONE_FAILS = "def test_one(): assert False\ndef test_two(): pass\n"
A_ONLY_ONE = "def test_one(): pass\n"
CMD_A = f"{PY} -m pytest a.py --junitxml=out/r.xml"
CMD_AB = f"{PY} -m pytest a.py b.py --junitxml=out/r.xml"
CMD_C1 = f'F="a.py b.py"; {PY} -m pytest $F --junitxml=out/r.xml'


class Fx:
    def __init__(self, repo):
        self.repo, self.root, self.id = repo, repo.root, repo.id
        self.item_dir = f"docs/dev_artifacts/workitems/{self.id}"
        self.plan_rel = f"{self.item_dir}/plan.md"

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, env=ENV, capture_output=True, text=True,
                              check=True).stdout.strip()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self, name, *paths):
        self.git("add", "-f", "--", *paths)
        self.git("commit", "-q", "-m", name)
        return self.git("rev-parse", "HEAD")

    def short(self, rev):
        return self.git("rev-parse", "--short=7", rev)

    def item(self, command=CMD_A, junit="out/r.xml", a=A_DEFAULT, b=B_DEFAULT, raw=None):
        """Commit 1: plan.md, a.py and b.py; returns its hash."""
        value = raw if raw is not None else f"`{command}`"
        junit_line = f"- junit: {junit}" if junit else "- junit:"
        self.write(self.plan_rel, f"# Plan\n\n#### Task 1: case\n- command: {value}\n{junit_line}\n")
        self.write("a.py", a)
        self.write("b.py", b)
        return self.commit("commit 1", self.plan_rel, "a.py", "b.py")

    def passing_report(self, path, files=("a.py",), to=None):
        """A report written beforehand from a real pytest run in the repo root (never the plan's command)."""
        subprocess.run([sys.executable, "-m", "pytest", *files, "-q", "-p", "no:cacheprovider",
                        f"--junitxml={path}"], cwd=self.root, env=ENV, capture_output=True)
        if to:
            (self.root / to).parent.mkdir(parents=True, exist_ok=True)
            (self.root / to).write_bytes((self.root / path).read_bytes())

    def step(self, mode="head", commit="HEAD", copy="c.xml", first=None, task="1", wid=None, argv=None,
             env=None, shell="/bin/bash"):
        args = ([a.replace("<id>", self.id) for a in argv] if argv is not None else
                [mode, wid or self.id, task, commit, copy] + (["--first", first] if first else []))
        line = " ".join(shlex.quote(x) for x in [sys.executable, PROOF, "run", *args])
        p = subprocess.run([shell, "-c", line], cwd=self.root, env=dict(ENV, **(env or {})),
                           capture_output=True, text=True)
        p.result = json.loads(p.stdout) if p.stdout.strip() else None
        return p

    def snapshot(self):
        files = {}
        for sub in ("out", "agent_sandbox/junit"):
            folder = self.root / sub
            for f in sorted(folder.glob("**/*")) if folder.is_dir() else []:
                if f.is_file():
                    files[str(f)] = f.read_bytes()
        return files, self.git("status", "--porcelain", "--untracked-files=no")


def refused(p, argument):
    first_line = (p.stderr.splitlines() or [""])[0]
    assert p.returncode == 2 and p.stdout == "", (p.returncode, p.stdout, p.stderr)
    assert first_line.startswith(f"pd-proof run: {argument}:"), first_line


@pytest.mark.parametrize("shell", ["/bin/zsh", "/bin/bash"])
def test_c1_result_is_the_same_under_zsh_and_bash(pd_repo, shell):
    fx = Fx(pd_repo)
    fx.item(command=CMD_C1)
    p = fx.step(shell=shell, env={"SHELL": shell})
    assert p.returncode == 0, p.stderr
    assert (p.result["ok"], p.result["tests"], p.result["exit"]) == (True, 3, 0)


def test_c2_missing_file_shows_no_tests_and_exit_4(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command=f"{PY} -m pytest missing.py --junitxml=out/r.xml")
    p = fx.step()
    assert p.returncode == 1
    assert p.result["ok"] is False and "no tests in the report" in p.result["reason"] and p.result["exit"] == 4


def test_c3_stale_reports_are_not_judged(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command="true")
    fx.passing_report("out/r.xml", files=("a.py", "b.py"), to="agent_sandbox/junit/c.xml")
    assert (fx.root / "agent_sandbox/junit/c.xml").is_file()
    p = fx.step()
    assert p.returncode == 1
    assert p.result["ok"] is False and "unreadable report" in p.result["reason"] and p.result["exit"] == 0
    assert not (fx.root / "out/r.xml").exists() and not (fx.root / "agent_sandbox/junit/c.xml").exists()


def test_c4_first_mode_at_an_older_commit_passes_on_failing_tests(pd_repo):
    fx = Fx(pd_repo)
    first = fx.item(a=A_BOTH_FAIL)
    fx.write("a.py", A_DEFAULT)
    fx.commit("commit 2", "a.py")
    before = fx.git("worktree", "list", "--porcelain")
    p = fx.step(mode="first", commit=fx.short(first))
    assert p.returncode == 0, p.stderr
    assert (p.result["ok"], p.result["tests"], p.result["failures"], p.result["exit"]) == (True, 2, 2, 1)
    assert fx.git("worktree", "list", "--porcelain") == before


def test_c19_head_compares_to_the_first_copy_and_leaves_it_alone(pd_repo):
    fx = Fx(pd_repo)
    first = fx.item(a=A_BOTH_FAIL)
    assert fx.step(mode="first", commit=fx.short(first), copy="f.xml").returncode == 0
    fx.write("a.py", A_ONLY_ONE)
    fx.commit("commit 2", "a.py")
    f_bytes = (fx.root / "agent_sandbox/junit/f.xml").read_bytes()
    p = fx.step(copy="h.xml", first="f.xml")
    assert p.returncode == 1
    assert p.result["ok"] is False and p.result["missing"] == ["a::test_two"] and "missing" in p.result["reason"]
    assert (fx.root / "agent_sandbox/junit/f.xml").read_bytes() == f_bytes
    assert fx.step(copy="h2.xml").result["ok"] is True


def test_c20_head_fails_on_a_failing_test_first_does_not(pd_repo):
    fx = Fx(pd_repo)
    fx.item(a=A_ONE_FAILS)
    p = fx.step()
    assert p.returncode == 1
    assert p.result["ok"] is False and p.result["failures"] == 1 and "failed" in p.result["reason"]
    assert p.result["exit"] == 1
    assert fx.step(mode="first", copy="f.xml").result["ok"] is True


def test_c5_quoting_reaches_pytest(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command=f'{PY} -m pytest a.py b.py -k "one or two" --junitxml=out/r.xml')
    p = fx.step()
    assert p.result["ok"] is True and p.result["tests"] == 2


def test_c6_runs_at_a_named_older_commit_and_leaves_this_checkout_alone(pd_repo):
    fx = Fx(pd_repo)
    older = fx.item(command=CMD_AB)
    fx.git("rm", "-q", "b.py")
    fx.git("commit", "-q", "-m", "delete b")
    state = (fx.git("rev-parse", "HEAD"), fx.git("status", "--porcelain", "--untracked-files=no"),
             fx.git("worktree", "list", "--porcelain"))
    p = fx.step(commit=fx.short(older))
    assert p.returncode == 0, p.stderr
    assert (p.result["ok"], p.result["tests"], p.result["commit"]) == (True, 3, older)
    assert (fx.git("rev-parse", "HEAD"), fx.git("status", "--porcelain", "--untracked-files=no"),
            fx.git("worktree", "list", "--porcelain")) == state


def test_c7_a_command_bash_rejects_is_not_judged_by_an_old_report(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command='echo "unclosed')
    fx.passing_report("out/r.xml")
    p = fx.step()
    assert p.returncode == 1
    assert p.result["ok"] is False and "unreadable report" in p.result["reason"] and p.result["exit"] == 2


@pytest.mark.parametrize("express", [False, True], ids=["standard", "express"])
def test_c8_command_is_the_task_block_byte_for_byte(pd_repo, express):
    fx = Fx(pd_repo)
    if not express:
        fx.item(command=CMD_C1)
        p = fx.step()
        assert p.returncode == 0, p.stderr
        assert p.result["ok"] is True and p.result["command"] == CMD_C1
        return
    readme = f"{fx.item_dir}/README.md"
    (fx.root / readme).write_text((fx.root / readme).read_text().replace("mode: standard", "mode: express"))
    shape = f"{fx.item_dir}/shape.md"
    fx.write(shape, f"# Shape\n\n## Requirements\n\n#### Task 1: case\n- command: `{CMD_A}`\n- junit: out/r.xml\n")
    fx.item(command=f"{PY} -m pytest b.py --junitxml=out/r.xml")
    fx.commit("express", readme, shape)
    p = fx.step()
    assert p.returncode == 0, p.stderr
    assert p.result["ok"] is True and p.result["command"] == CMD_A and p.result["tests"] == 2


@pytest.mark.parametrize("commit", ["", "nosuchref", "main", "deadbeef"])
def test_c9_a_bad_commit_is_refused_before_anything_runs(pd_repo, commit):
    fx = Fx(pd_repo)
    fx.item(command=f"touch ran.marker; {CMD_A}")
    fx.passing_report("out/r.xml", to="agent_sandbox/junit/c.xml")
    before = fx.snapshot()
    refused(fx.step(commit=commit), "commit")
    assert not (fx.root / "ran.marker").exists()
    assert fx.snapshot() == before


def test_c17_a_branch_named_like_the_short_hash_does_not_hijack_the_commit(pd_repo):
    fx = Fx(pd_repo)
    first = fx.item(command=CMD_AB)
    fx.git("rm", "-q", "b.py")
    fx.git("commit", "-q", "-m", "delete b")
    fx.git("branch", fx.short(first), "HEAD")
    p = fx.step(commit=fx.short(first))
    assert p.returncode == 0, p.stderr
    assert (p.result["ok"], p.result["commit"], p.result["tests"]) == (True, first, 3)


def test_c10a_first_copy_named_like_the_copy_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.passing_report("agent_sandbox/junit/task-1.xml")
    before = fx.snapshot()
    refused(fx.step(copy="task-1.xml", first="task-1.xml"), "--first")
    assert fx.snapshot() == before


def test_c10b_first_copy_that_is_the_report_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item(junit="agent_sandbox/junit/base.xml")
    fx.passing_report("agent_sandbox/junit/base.xml")
    before = fx.snapshot()
    refused(fx.step(first="base.xml"), "--first")
    assert fx.snapshot() == before


def test_c10c_a_tracked_report_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.passing_report("out/r.xml")
    fx.commit("report", "out/r.xml")
    before = fx.snapshot()
    refused(fx.step(), "junit")
    assert fx.snapshot() == before


def test_c10d_a_tracked_copy_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.passing_report("agent_sandbox/junit/t.xml")
    fx.commit("copy", "agent_sandbox/junit/t.xml")
    before = fx.snapshot()
    refused(fx.step(copy="t.xml"), "copy")
    assert fx.snapshot() == before


def test_c10e_a_failed_tracked_lookup_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    before = fx.snapshot()
    p = fx.step(env={"GIT_GLOB_PATHSPECS": "1"})
    first_line = (p.stderr.splitlines() or [""])[0]
    assert p.returncode == 2 and p.stdout == ""
    assert first_line.startswith(("pd-proof run: junit:", "pd-proof run: copy:")), first_line
    assert fx.snapshot() == before


def test_c10f_a_glob_in_the_report_path_touches_only_that_literal_file(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command=f"{PY} -m pytest a.py --junitxml='out/r?.xml'", junit="out/r?.xml")
    fx.passing_report("out/r1.xml")
    fx.commit("r1", "out/r1.xml")
    r1 = (fx.root / "out/r1.xml").read_bytes()
    p = fx.step()
    assert p.returncode == 0, p.stderr
    assert p.result["tests"] == 2
    assert (fx.root / "out/r1.xml").read_bytes() == r1


def test_c11_copy_that_is_the_report_does_not_crash(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command=f"{PY} -m pytest a.py --junitxml=agent_sandbox/junit/r.xml", junit="agent_sandbox/junit/r.xml")
    p = fx.step(copy="r.xml")
    assert p.returncode == 0, p.stderr
    assert p.result["ok"] is True and p.result["tests"] == 2


def test_c12_a_selection_of_nothing_fails_with_exit_5(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command=f"{PY} -m pytest a.py -k nothing_matches --junitxml=out/r.xml")
    p = fx.step()
    assert p.returncode == 1
    assert p.result["ok"] is False and "no tests in the report" in p.result["reason"] and p.result["exit"] == 5


def test_r2_a_symlinked_parent_of_the_report_is_refused_and_nothing_is_removed(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.write("data/r.xml", "<testsuites/>")
    fx.commit("data", "data/r.xml")
    (fx.root / "out").symlink_to(fx.root / "data")
    refused(fx.step(), "junit")
    assert (fx.root / "data/r.xml").read_text() == "<testsuites/>"


def test_r2_a_symlinked_parent_of_the_copy_is_refused_and_nothing_is_removed(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.write("data/c.xml", "<testsuites/>")
    fx.commit("data", "data/c.xml")
    (fx.root / "agent_sandbox").mkdir(exist_ok=True)
    (fx.root / "agent_sandbox/junit").symlink_to(fx.root / "data")
    refused(fx.step(), "copy")
    assert (fx.root / "data/c.xml").read_text() == "<testsuites/>"


def test_r3_a_failed_worktree_removal_is_reported_on_stderr(pd_repo):
    fx = Fx(pd_repo)
    fx.item(command="git worktree lock . && " + CMD_A)
    first = fx.git("rev-parse", "HEAD")
    fx.write("a.py", A_DEFAULT + "\n")
    fx.commit("commit 2", "a.py")
    p = fx.step(commit=fx.short(first))
    for line in fx.git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree ") and "proof-" in line:
            fx.git("worktree", "remove", "--force", "--force", line.split(" ", 1)[1])
    assert "pd-proof run: cleanup:" in p.stderr, (p.returncode, p.stderr)


def test_r4_an_unusable_copy_is_refused_before_the_old_report_is_removed(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    fx.write("out/r.xml", "old report")
    (fx.root / "agent_sandbox/junit/c.xml").mkdir(parents=True)
    refused(fx.step(), "copy")
    assert (fx.root / "out/r.xml").read_text() == "old report"


def test_r4_a_directory_as_the_report_is_refused(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    (fx.root / "out/r.xml").mkdir(parents=True)
    fx.write("agent_sandbox/junit/c.xml", "old copy")
    refused(fx.step(), "junit")
    assert (fx.root / "agent_sandbox/junit/c.xml").read_text() == "old copy"


def test_c18_the_two_forms_are_in_the_docstring_and_the_api_reference():
    forms = ["pd-proof run first <workitem id> <task n> <commit> <copy>",
             "pd-proof run head <workitem id> <task n> <commit> <copy> [--first <first copy>]"]
    docstring = " ".join(ast.get_docstring(ast.parse(Path(PROOF).read_text())).split())
    api = (SCRIPTS.parents[2] / "docs/technical/api-reference.md").read_text()
    section = " ".join(re.search(r"^## pd-proof .*?(?=^## )", api, re.M | re.S).group(0).split())
    for form in forms:
        assert form in docstring and form in section, form


REFUSALS = {
    "copy-dotdot": ({}, {"copy": "../task.xml"}, "copy"),
    "copy-subdir": ({}, {"copy": "sub/task.xml"}, "copy"),
    "copy-txt": ({}, {"copy": "task.txt"}, "copy"),
    "no-copy": ({}, {"argv": ["head", "<id>", "1", "HEAD"]}, "usage"),
    "bad-mode": ({}, {"argv": ["middle", "<id>", "1", "HEAD", "c.xml"]}, "usage"),
    "no-item": ({}, {"wid": "no-such-item"}, "workitem"),
    "first-gone": ({}, {"first": "gone.xml"}, "--first"),
    "junit-empty": ({"junit": ""}, {}, "junit"),
    "junit-dotdot": ({"junit": "out/../r.xml"}, {}, "junit"),
    "task-2": ({}, {"task": "2"}, "task"),
    "no-backticks": ({"raw": CMD_A}, {}, "command"),
    "junit-absolute": ({"junit": "/tmp/r.xml"}, {}, "junit"),
}


@pytest.mark.parametrize("name", list(REFUSALS))
def test_c13_usage_errors_are_refused_and_write_nothing(pd_repo, name):
    item_kwargs, step_kwargs, argument = REFUSALS[name]
    fx = Fx(pd_repo)
    fx.item(**item_kwargs)
    refused(fx.step(**step_kwargs), argument)
    assert list((fx.root / "agent_sandbox").glob("**/*.xml")) == []
    assert not (fx.root / "agent_sandbox/task.xml").exists()


def test_c13_a_bare_name_with_two_dots_is_allowed(pd_repo):
    fx = Fx(pd_repo)
    fx.item()
    p = fx.step(copy="task..xml")
    assert p.returncode == 0, p.stderr
    assert (fx.root / "agent_sandbox/junit/task..xml").is_file()
