"""B8: the floor directory, copied alone, passes its own suite through `pd-floor settings`."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ci_cases import observe, run_suites

FLOOR_DIR = Path(__file__).resolve().parents[1]
EXCLUDED_TESTS = ("test_floor_installed_pd.py", "test_floor_standalone.py")


def _ignores(root):
    return [f"--ignore={root}/tests/{name}" for name in EXCLUDED_TESTS]


def test_c1_copy_passes_alone(tmp_path):
    copy = tmp_path / "floor"
    shutil.copytree(FLOOR_DIR, copy, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    base_env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PLUGIN_ROOT", "PYTHONPATH")}
    env = {**base_env, "FLOOR_REGISTRATION": f"settings:{copy}"}
    report = tmp_path / "r.xml"
    command = [sys.executable, "-m", "pytest", f"{copy}/tests", "-q", "-p", "no:cacheprovider", *_ignores(copy)]
    completed = run_suites("standalone", command, tmp_path, env, report)

    collect = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
         f"{FLOOR_DIR}/tests", *_ignores(FLOOR_DIR)],
        cwd=tmp_path, env=observe(base_env, "standalone-collection"), capture_output=True, text=True)
    assert collect.returncode == 0, collect.stdout[-3000:] + collect.stderr[-1000:]
    in_place = len(re.findall(r"^\S+::\S+", collect.stdout, re.M))
    assert in_place > 0
    assert completed == in_place
