"""B8: the floor directory, copied alone, passes its own suite through `pd-floor settings`."""
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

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
    run = subprocess.run(
        [sys.executable, "-m", "pytest", f"{copy}/tests", "-q", "-p", "no:cacheprovider",
         *_ignores(copy), f"--junitxml={report}"],
        cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-1000:]
    suite = ET.parse(report).getroot()
    suite = suite if suite.tag == "testsuite" else suite[0]
    assert suite.get("errors") == "0" and suite.get("skipped") == "0"

    collect = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
         f"{FLOOR_DIR}/tests", *_ignores(FLOOR_DIR)],
        cwd=tmp_path, env=base_env, capture_output=True, text=True)
    in_place = len(re.findall(r"^\S+::\S+", collect.stdout, re.M))
    assert in_place > 0
    assert int(suite.get("tests")) == in_place
