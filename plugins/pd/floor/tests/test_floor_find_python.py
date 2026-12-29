"""find-python.sh: pd's hooks skip a python3 that is too old, such as the one a missing pyenv version falls back to."""
import os
import subprocess
import sys

import pytest

from conftest import FLOOR_DIR

SHOW_CHOICE = f'source "{FLOOR_DIR}/find-python.sh"; printf "%s|" "$PD_PYTHON"; cat'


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


OLD = "#!/bin/sh\ncat >/dev/null\nexit 1\n"  # fails the version check, and would swallow the hook's input
NEW = f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'


def choose(*directories):
    path = os.pathsep.join([*map(str, directories), "/usr/bin", "/bin"])
    return subprocess.run(["bash", "-c", SHOW_CHOICE], input="hook input", capture_output=True, text=True,
                          env={**os.environ, "PATH": path}).stdout


def test_an_old_python_is_skipped_and_the_hook_input_survives(python_dir):
    old, new = python_dir("old", OLD), python_dir("new", NEW)
    assert choose(old, new) == f"{new}/python3|hook input"


def test_the_first_suitable_python_wins(python_dir):
    first, second = python_dir("first", NEW), python_dir("second", NEW)
    assert choose(first, second) == f"{first}/python3|hook input"


def test_an_old_python_first_on_path_no_longer_blocks_a_write(repo, home, hook, python_dir, monkeypatch):
    old, new = python_dir("old", OLD), python_dir("new", NEW)
    guard = [FLOOR_DIR / "floor-guard.sh"]
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path.parent / "outside.txt")},
               "tool_use_id": "toolu_old_python"}
    monkeypatch.setenv("PATH", f"{old}:{new}:/usr/bin:/bin")
    assert hook("PreToolUse", payload, guard)[0] == 0


def test_a_refusal_names_the_python_that_ran(repo, home, hook, python_dir, monkeypatch):
    broken = python_dir("broken", '#!/bin/sh\n[ "$1" = --version ] && echo "Python 3.9.6" && exit 0\nexit 1\n')
    payload = {"tool_name": "Write", "tool_input": {"file_path": str(repo.path / "a.txt")}, "tool_use_id": "toolu_broken"}
    monkeypatch.setenv("PATH", f"{broken}:/usr/bin:/bin")
    code, message = hook("PreToolUse", payload, [FLOOR_DIR / "floor-guard.sh"])
    assert code == 2 and "under Python 3.9.6; pd needs Python 3.14 or newer" in message
