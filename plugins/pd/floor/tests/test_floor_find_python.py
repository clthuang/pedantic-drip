"""find-python.sh: pd's hooks skip a python3 that is too old, such as the one a missing pyenv version falls back to."""
import os
import shutil
import subprocess
import sys

import pytest

from conftest import FLOOR_DIR

FALLBACKS = "/opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3"
OLD = '#!/bin/sh\n[ "$1" = --version ] && echo "Python 3.9.6" && exit 0\n/bin/cat >/dev/null\nexit 1\n'  # would swallow the hook's input
NEW = f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'
BROKEN = """#!/bin/sh
case "$*" in *version_info*) exit 0 ;; --version) echo "Python 3.14.99"; exit 0 ;; esac
exit 1
"""  # new enough, but every program it runs fails


@pytest.fixture
def python_dir(tmp_path):
    def make(name, script):
        directory = tmp_path / name
        directory.mkdir()
        python = directory / "python3"
        python.write_text(script)
        python.chmod(0o755)
        return directory
    return make


@pytest.fixture
def floor_with_fallbacks(tmp_path):
    """A copy of the floor whose install locations are these directories, so the host's Pythons don't matter."""
    def make(*directories):
        copy = tmp_path / "floor"
        shutil.copytree(FLOOR_DIR, copy, ignore=shutil.ignore_patterns("__pycache__", "tests"))
        script = copy / "find-python.sh"
        text = script.read_text()
        assert text.count(FALLBACKS) == 1
        script.write_text(text.replace(FALLBACKS, " ".join(f"{d}/python3" for d in directories)))
        return copy
    return make


def choose(floor, *path):
    """What find-python.sh picks with only these directories on PATH, then what is left of the hook's input."""
    show = f'source "{floor}/find-python.sh"; printf "%s|" "$PD_PYTHON"; /bin/cat'
    return subprocess.run(["/bin/bash", "-c", show], input="hook input", capture_output=True, text=True,
                          env={"PATH": os.pathsep.join(map(str, path))}).stdout


def test_a_suitable_python3_is_used_as_before(python_dir, floor_with_fallbacks):
    first, installed = python_dir("first", NEW), python_dir("installed", NEW)
    assert choose(floor_with_fallbacks(installed), first) == "python3|hook input"


def test_an_old_python3_gives_way_to_an_installed_one_and_the_hook_input_survives(python_dir, floor_with_fallbacks):
    old, also_old, installed = python_dir("old", OLD), python_dir("also_old", OLD), python_dir("installed", NEW)
    assert choose(floor_with_fallbacks(also_old, installed), old) == f"{installed}/python3|hook input"


def test_the_rest_of_path_is_never_searched(python_dir, floor_with_fallbacks):
    old, planted, installed = python_dir("old", OLD), python_dir("planted", NEW), python_dir("installed", NEW)
    assert choose(floor_with_fallbacks(installed), old, planted) == f"{installed}/python3|hook input"


def test_with_none_new_enough_it_is_plain_python3(python_dir, floor_with_fallbacks):
    old = python_dir("old", OLD)
    assert choose(floor_with_fallbacks(old), old) == "python3|hook input"


def test_an_old_python3_no_longer_blocks_a_write(repo, home, hook, python_dir, floor_with_fallbacks, monkeypatch):
    old, installed = python_dir("old", OLD), python_dir("installed", NEW)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path.parent / "outside.txt")},
               "tool_use_id": "toolu_old_python"}
    monkeypatch.setenv("PATH", f"{old}:{os.environ['PATH']}")
    assert hook("PreToolUse", payload, [floor_with_fallbacks(installed) / "floor-guard.sh"])[0] == 0


@pytest.mark.parametrize("script, ending", [
    (OLD, "under Python 3.9.6; pd needs Python 3.14 or newer"),
    (BROKEN, "under Python 3.14.99"),  # new enough, so the version isn't blamed
])
def test_a_refusal_names_the_python_and_blames_only_an_old_one(
        repo, home, hook, python_dir, floor_with_fallbacks, monkeypatch, script, ending):
    failing = python_dir("failing", script)
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path / "a.txt")}, "tool_use_id": "toolu_failing"}
    monkeypatch.setenv("PATH", f"{failing}:{os.environ['PATH']}")
    code, message = hook("PreToolUse", payload, [floor_with_fallbacks(failing) / "floor-guard.sh"])
    assert code == 2 and message.strip().endswith(ending)
