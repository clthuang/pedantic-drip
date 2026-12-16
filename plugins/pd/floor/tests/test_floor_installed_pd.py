"""Task 10: pd registers the floor. Cases C1-C4 of the plan."""
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from conftest import FLOOR_DIR

PD_ROOT = FLOOR_DIR.parent
REPO_ROOT = PD_ROOT.parents[1]
WRAPPER_COMMAND = "${CLAUDE_PLUGIN_ROOT}/hooks/floor-guard.sh"
HOOK_FILES = ["test_floor_guard.py", "test_floor_scenarios.py", "test_floor_verify_rulings.py",
              "test_floor_token_discovery.py"]


def floor_hooks(config, command):
    """{event: [(matcher, onFailure), ...]} for every entry's hook that runs `command`."""
    found = {}
    for event, entries in config["hooks"].items():
        for entry in entries:
            for h in entry["hooks"]:
                if h["command"] == command:
                    found.setdefault(event, []).append((entry.get("matcher"), h.get("onFailure")))
    return found


def test_c1_hooks_json_registers_what_settings_prints(floor_cli):
    pd_config = json.loads((PD_ROOT / "hooks" / "hooks.json").read_text())
    code, out, err = floor_cli("settings", FLOOR_DIR)
    assert code == 0, err
    printed = floor_hooks(json.loads(out), f"{FLOOR_DIR}/floor-guard.sh")
    registered = floor_hooks(pd_config, WRAPPER_COMMAND)
    assert registered == printed
    tools = "Write|Edit|NotebookEdit|Bash"
    assert printed == {"SessionStart": [("startup|resume|clear|compact", None)],
                       "PreToolUse": [(tools, "block")], "PostToolUse": [(tools, None)],
                       "PostToolUseFailure": [(tools, None)]}
    assert "Stop" not in registered and "SubagentStop" not in registered
    for script in (PD_ROOT / "hooks" / "floor-guard.sh", FLOOR_DIR / "floor-guard.sh"):
        assert script.exists() and os.access(script, os.X_OK), script
    readme = (REPO_ROOT / "README_FOR_DEV.md").read_text()
    assert re.search(r"^\| `floor-guard` \|.*PostToolUseFailure", readme, re.M)
    # release-pr.sh moves the same entry from Unreleased to a versioned section.
    changelog = (REPO_ROOT / "CHANGELOG.md").read_text()
    assert any("floor-guard" in line and "PostToolUseFailure" in line for line in changelog.splitlines())


def test_c2_hook_driven_suites_hold_beside_pds_hooks(tmp_path):
    files = [str(FLOOR_DIR / "tests" / name) for name in HOOK_FILES]
    base = [sys.executable, "-m", "pytest", *files, "-q", "-p", "no:cacheprovider"]
    env = {**os.environ, "FLOOR_REGISTRATION": "pd"}
    collected = subprocess.run([*base, "--collect-only"], capture_output=True, text=True, env=env, cwd=REPO_ROOT)
    listed = [line for line in collected.stdout.splitlines() if "::" in line]
    report = tmp_path / "r.xml"
    run = subprocess.run([*base, f"--junitxml={report}"], capture_output=True, text=True, env=env, cwd=REPO_ROOT)
    assert run.returncode == 0, run.stdout[-3000:]
    suite = ET.parse(report).getroot()
    suite = suite if suite.tag == "testsuite" else suite[0]
    assert int(suite.get("errors")) == 0 and int(suite.get("skipped")) == 0
    assert int(suite.get("tests")) == len(listed) > 0


def test_c3_a_record_less_branch_is_refused_then_allowed(repo, home, make_record, monkeypatch, write_call, bash_call):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    task_id = "2026-01-01-old"
    repo.git("switch", "-q", "-c", f"workitem/{task_id}")
    folder = repo.record_path(task_id).parent
    folder.mkdir(parents=True)
    (folder / "README.md").write_text("# old\n")
    (folder / "log.md").write_text("# log\n")
    repo.git("add", "-A")
    repo.git("commit", "-qm", "old item")
    r = write_call("a.py", "x = 1\n", repo.path)
    assert r.pre_exit == 2 and "record" in r.pre_stderr
    assert write_call(repo.record_path(task_id), make_record(), repo.path).pre_exit == 0
    assert write_call("a.py", "x = 1\n", repo.path).pre_exit == 0
    (folder / "log.md").write_text("# log\n\n## not an entry\n")
    r = bash_call(f"{FLOOR_DIR}/pd-floor done", repo.path)
    assert r.pre_exit == 0 and r.ran, r.pre_stderr
    assert r.exit == 0, r.stderr
    assert "status: done" in repo.record_path(task_id).read_text()


def test_c4_pd_selection_is_every_matching_hooks_json_command(repo, home, hook, monkeypatch):
    monkeypatch.setenv("FLOOR_REGISTRATION", "pd")
    config = json.loads((PD_ROOT / "hooks" / "hooks.json").read_text())
    expected = [h["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(PD_ROOT))
                for entry in config["hooks"]["PreToolUse"] if re.fullmatch(entry.get("matcher") or ".*", "Write")
                for h in entry["hooks"]]
    assert hook.commands("PreToolUse", "Write") == expected
    assert any(c.endswith("hooks/floor-guard.sh") for c in expected)


def test_c25_named_task_tree_cases_agree_in_pd_and_standalone(tmp_path):
    selected = {
        "test_floor_tree_bindings": "test_c10_registered_start_and_edits_use_the_target_child",
        "test_floor_tree_done": "test_c13_observed_independent_check_completes_exact_leaf_commit",
        "test_floor_tree_integration": "test_c18_parent_requires_assembly_and_records_matching_command_and_combine",
        "test_floor_tree_merge": "test_c22_local_merge_uses_the_proved_oid_after_root_ref_advance",
        "test_floor_tree_store": "test_c2_missing_or_unreadable_registry_refuses_without_singleton_fallback",
    }
    expected = sorted((module, f"{name}[{fields}]") for module, name in selected.items()
                      for fields in ("plain", "workflow_fields"))
    standalone = tmp_path / "floor"
    shutil.copytree(FLOOR_DIR, standalone, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    assert not (standalone.parent / "hooks").exists()
    base_env = {key: value for key, value in os.environ.items() if key not in ("CLAUDE_PLUGIN_ROOT", "PYTHONPATH")}

    def replay(directory, registration, report):
        cases = [f"{directory}/tests/{module}.py::{name}" for module, name in selected.items()]
        env = {**base_env, "FLOOR_REGISTRATION": registration}
        run = subprocess.run([sys.executable, "-Bm", "pytest", "-q", "-p", "no:cacheprovider", *cases,
                              f"--junitxml={report}"], cwd=tmp_path, env=env, capture_output=True, text=True)
        assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-1000:]
        recorded = ET.parse(report).findall(".//testcase")
        assert all(case.find(outcome) is None for case in recorded for outcome in ("failure", "error", "skipped"))
        return sorted((case.attrib["classname"].rsplit(".", 1)[-1], case.attrib["name"]) for case in recorded)

    installed = replay(FLOOR_DIR, "pd", tmp_path / "installed-tree.xml")
    copied = replay(standalone, f"settings:{standalone}", tmp_path / "standalone-tree.xml")
    assert installed == copied == expected
