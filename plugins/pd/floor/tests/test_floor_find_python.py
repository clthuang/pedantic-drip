"""find-python.sh: pd's hooks skip a python3 that is too old, such as the one a missing pyenv version falls back to."""
import os
import subprocess
import sys

import pytest

from conftest import FLOOR_DIR

SHOW_CHOICE = f'source "{FLOOR_DIR}/find-python.sh"; printf "%s|" "$PD_PYTHON"; /bin/cat'
OLD = "#!/bin/sh\n/bin/cat >/dev/null\nexit 1\n"  # fails the version check, and would swallow the hook's input
NEW = f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'
BROKEN = """#!/bin/sh
case "$*" in *version_info*) exit 0 ;; --version) echo "Python 3.14.99"; exit 0 ;; esac
exit 1
"""  # new enough, but every program it runs fails


@pytest.fixture
def python_dir(tmp_path):
    def make(name, script):
        directory = tmp_path / name
        directory.mkdir(parents=True)
        python = directory / "python3"
        python.write_text(script)
        python.chmod(0o755)
        return directory
    return make


def choose(*path, cwd, project=None):
    """What find-python.sh picks with only these directories on PATH, then what is left of the hook's input."""
    env = {"PATH": os.pathsep.join(map(str, path)), **({"CLAUDE_PROJECT_DIR": str(project)} if project else {})}
    return subprocess.run(["/bin/bash", "-c", SHOW_CHOICE], input="hook input", capture_output=True, text=True,
                          env=env, cwd=cwd).stdout


@pytest.fixture
def project(tmp_path):
    directory = tmp_path / "project"
    directory.mkdir()
    return directory


def test_an_old_python_is_skipped_and_the_hook_input_survives(python_dir, project):
    old, new = python_dir("old", OLD), python_dir("new", NEW)
    assert choose(old, new, cwd=project) == f"{new}/python3|hook input"


def test_the_first_suitable_python_wins(python_dir, project):
    first, second = python_dir("first", NEW), python_dir("second", NEW)
    assert choose(first, second, cwd=project) == f"{first}/python3|hook input"


def test_with_none_new_enough_it_is_plain_python3(python_dir, project):
    assert choose(python_dir("old", OLD), cwd=project) == "python3|hook input"


def test_a_python_inside_the_project_is_never_searched_for(python_dir, project):
    old, planted, new = python_dir("old", OLD), python_dir("project/tools", NEW), python_dir("new", NEW)
    assert choose(old, planted, new, cwd=project) == f"{new}/python3|hook input"
    assert choose(old, "tools", new, cwd=project) == f"{new}/python3|hook input"  # a relative PATH entry
    assert choose(old, planted, new, cwd=old, project=project) == f"{new}/python3|hook input"


def test_an_old_python_first_on_path_no_longer_blocks_a_write(repo, home, hook, python_dir, monkeypatch):
    old, new = python_dir("old", OLD), python_dir("new", NEW)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path.parent / "outside.txt")},
               "tool_use_id": "toolu_old_python"}
    monkeypatch.setenv("PATH", f"{old}:{new}:{os.environ['PATH']}")
    assert hook("PreToolUse", payload, [FLOOR_DIR / "floor-guard.sh"])[0] == 0


def test_a_refusal_names_the_python_that_ran(repo, home, hook, python_dir, monkeypatch):
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path / "a.txt")}, "tool_use_id": "toolu_broken"}
    monkeypatch.setenv("PATH", f"{python_dir('broken', BROKEN)}:{os.environ['PATH']}")
    code, message = hook("PreToolUse", payload, [FLOOR_DIR / "floor-guard.sh"])
    assert code == 2 and "under Python 3.14.99; pd needs Python 3.14 or newer" in message
