"""B1, B2. Exercise the installed entry, including symlink discovery."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

PLUGIN = Path(__file__).resolve().parents[1]
SKILL = Path("codex/skills/secretary")


@pytest.mark.parametrize("directory", ["plugin", "copy with spaces"])
def test_relocated_entry(tmp_path, directory):
    plugin = tmp_path / directory
    for name in [SKILL / "SKILL.md", Path("scripts/pd-route"),
                 Path("references/secretary-routing.md"), Path(".claude-plugin/plugin.json")]:
        (plugin / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PLUGIN / name, plugin / name)
    link = tmp_path / ".agents/skills/secretary"
    link.parent.mkdir(parents=True)
    link.symlink_to(plugin / SKILL, target_is_directory=True)
    entry = link / "SKILL.md"
    assert entry.read_text().startswith("---\nname: secretary\ndescription: ")
    args = [str(plugin / "scripts/pd-route"), "--installation", str(entry)]
    result = subprocess.run(args, cwd=tmp_path, capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) == {"version": 1, "plugin": str(plugin.resolve())}
    assert subprocess.run([*args[:-1], PLUGIN / SKILL / "SKILL.md"], cwd=tmp_path).returncode == 2
    (plugin / "references/secretary-routing.md").unlink()
    assert subprocess.run(args, cwd=tmp_path).returncode == 2
    assert not (tmp_path / ".claude").exists()
