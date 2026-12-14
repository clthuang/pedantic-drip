"""Task 10: pd registers the floor. Cases C1-C4 of the plan."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

import test_floor_tree_integration as integration
from conftest import ALPHA_ID, FLOOR_DIR, run
from test_floor_tree_integration import task_tree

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
    unreleased = (REPO_ROOT / "CHANGELOG.md").read_text().split("## [Unreleased]")[1].split("\n## [")[0]
    assert any("floor-guard" in line and "PostToolUseFailure" in line for line in unreleased.splitlines())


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


# The Method entry point ships with the plugin. The standalone Floor has no command briefs.
def _brief(repo, *args, plugin=PD_ROOT, refused=None):
    result = run(sys.executable, "-B", plugin / "scripts/pd-method-brief", *args, cwd=repo.path, check=False)
    if refused is not None:
        assert result.returncode == 1 and not result.stdout and refused in result.stderr, result
        return
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _assign(repo, text):
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_method_brief_preserves_contract_and_uses_relocated_review_schema(repo, make_record, tmp_path):
    installed = tmp_path / "installed plugin"
    for folder in ("floor", "scripts", "references", "commands"):
        shutil.copytree(PD_ROOT / folder, installed / folder, ignore=shutil.ignore_patterns("tests", "__pycache__"))
    text = make_record(why="An operator needs both rows.", stages="- design: avoid loss (proved by: compare)",
                       checks=["- compare (test): cases 1; command: `touch should-not-run`",
                               "- inspect (review): cases 1"],
                       log=["- 2026-01-01 10:00+08:00 decision: keep both rows", "  Order matters on replay."])
    path = _assign(repo, text)
    head = repo.git("rev-parse", "HEAD").strip()
    before = repo.git("status", "--porcelain")
    initial = _brief(repo, plugin=installed)
    review = _brief(repo, "--review", head, plugin=installed)
    assert initial["record"] == review["record"]
    assert (repo.path / initial["record"]["path"]).read_text() == text
    assert initial["record"]["sha256"] == hashlib.sha256(text.encode()).hexdigest()
    assert "Order matters" not in json.dumps(review)
    assert initial["task"] == ALPHA_ID and initial["writer"] == "direct"
    assert initial["head"] == head and initial["role"] == "builder"
    assert review["role"] == "reviewer" and "schema" not in initial
    schema = review["schema"]
    assert schema == {"path": "references/workflow-results.md", "heading": "The review call"}
    source = (installed / schema["path"]).read_text().split(f"## {schema['heading']}\n")[1]
    assert "approved" in json.loads(source.split("```json\n")[1].split("```")[0])["required"]
    assert "properties" not in json.dumps(review)
    assert path.read_text() == text and not (repo.path / "should-not-run").exists()
    assert repo.git("status", "--porcelain") == before
    path.write_text(text.replace("both rows", "all rows" * 5000))
    changed = _brief(repo, "--review", head)
    assert changed["record"] != review["record"]
    assert len(json.dumps(changed)) == len(json.dumps(review))
    (repo.path / "a.py").write_text("changed\n")
    _brief(repo, "--review", head, refused="dirty")
    repo.git("commit", "-qam", "advance")
    _brief(repo, "--review", head, refused="HEAD")


def test_method_brief_rejects_inactive_and_invalid_assignments(repo, make_record):
    config = repo.path / ".claude/pd.local.md"
    previous = config.read_text()
    config.write_text("---\nfloor_checks: off\n---\n")
    _brief(repo, refused="floor_checks")
    config.write_text(previous)
    _brief(repo, refused="task.md")
    _assign(repo, make_record(status="done"))
    _brief(repo, refused="open")
    _assign(repo, make_record(dod="- no observable outcome"))
    _brief(repo, refused="DoD")
    _assign(repo, make_record(checks="- misplaced (test): cases 8"))
    _brief(repo, refused="checks")
    repo.git("switch", "-q", "main")
    _brief(repo, refused="no active task")


def test_method_brief_stops_at_a_cap_without_running_another_round(repo, make_record, floor_cli, home):
    _assign(repo, make_record(checks="- failing (test): cases 1; command: `exit 17`"))
    for _ in range(3):
        code, _, error = floor_cli("done", cwd=repo.path)
        assert code == 1 and "exit 17" in error
    history = home._store_dir() / "facts.jsonl"
    before = history.read_bytes()
    _brief(repo, refused="failing")
    assert history.read_bytes() == before


def test_method_brief_uses_writer_record_and_current_child_basis(repo, floor_cli, task_tree, write_call, hook):
    left, right = task_tree([integration.REVIEW_CHECK])
    parent = repo.path
    head = integration._assemble(repo, left, right)
    first = _brief(repo, "--review", head)
    proof = integration._basis(floor_cli, parent)
    assert first["writer"] == "managed" and first["integration"]["integrate"] == proof["digest"]
    assert "path" not in first["record"] and first["record"]["read"] == ["tree", "show", "--record"]
    accepted = integration._call(floor_cli, parent, *first["record"]["read"])
    assert first["record"]["sha256"] == hashlib.sha256(accepted.encode()).hexdigest()
    assert {"left-executor", "right-executor"} <= set(first["executors"])
    repo.git("commit", "--allow-empty", "-qm", "child ref only", cwd=left)
    assert integration._head(repo, parent) == head
    _brief(repo, "--review", head, refused="integrate")
    integration._finish_child(repo, floor_cli, write_call, left, integration.LEFT, "left.txt", "revised\n", "left-executor")
    updated = integration._assemble(repo, left)
    current = integration._basis(floor_cli, parent)
    assert _brief(repo, "--review", updated)["integration"]["integrate"] == current["digest"]
    assert current != proof
    integration._review(repo, floor_cli, write_call, hook, proof, "independent", refusal="basis")
    integration._review(repo, floor_cli, write_call, hook, current, "left-executor", refusal="independence")
    integration._review(repo, floor_cli, write_call, hook, current, "independent")
    integration._call(floor_cli, parent, "done", ALPHA_ID)
    _brief(repo, refused="open")
