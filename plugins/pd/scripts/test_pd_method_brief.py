"""Exercise the installed command without adding plugin tests to standalone Floor."""
from pathlib import Path
import shutil
import subprocess
import sys


def test_method_handoffs(tmp_path):
    plugin = Path(__file__).resolve().parents[1]
    installed = tmp_path / "pd"
    for folder in ("floor", "hooks", "scripts", "references", "commands"):
        shutil.copytree(plugin / folder, installed / folder, ignore=shutil.ignore_patterns("__pycache__"))
    # Floor's conftest and integration helpers locate the installation from their own paths.
    suite = installed / "floor/tests/test_method_brief.py"
    shutil.copyfile(plugin / "scripts/fixtures/method_brief.py", suite)
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(suite)],
        cwd=installed, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
