"""Tests for pd-review-prompt and stage-bars.md (shape.md ReviewPromptCLI, StageBars; plan Task 10, cases C1 to C6, C12)."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "pd-review-prompt"
PLUGIN = SCRIPT.parent.parent
SCHEMA_LINE = "Return only a JSON object matching this schema."


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def section(path, heading):
    """The `## heading` section of a markdown file, heading line included, up to the next `## ` heading."""
    text = (PLUGIN / path).read_text()
    m = re.search(rf"^{re.escape(heading)}\n.*?(?=^## |\Z)", text, re.S | re.M)
    assert m, heading
    return m.group(0)


def checklist(skill):
    return section(f"skills/{skill}/SKILL.md", "## Review checklist")


def schema_block():
    body = section("references/workflow-results.md", "## The review call")
    return re.search(r"```json\n(.*?)```", body, re.S).group(1)


def item_dir(pd_repo, stage_line):
    d = pd_repo.root / "docs" / "dev_artifacts" / "workitems" / pd_repo.id
    readme = d / "README.md"
    text = re.sub(r"^stage:.*\n", "", readme.read_text(), flags=re.M)
    if stage_line:
        text = text.replace("\nstatus:", f"\n{stage_line}\nstatus:", 1)
    readme.write_text(text)
    return str(d)


def test_c1_mvp_prompt_in_order(pd_repo):
    r = run("verifying", item_dir(pd_repo, "stage: mvp"))
    assert r.returncode == 0, r.stderr
    parts = ["Stage: mvp\n", checklist("verifying"), section("references/stage-bars.md", "## mvp"),
             SCHEMA_LINE + "\n", schema_block()]
    pos = 0
    for part in parts:
        i = r.stdout.find(part, pos)
        assert i >= 0, part
        pos = i + len(part)
    assert r.stdout.startswith("Stage: mvp\n")


def test_c2_production_prompt(pd_repo):
    r = run("verifying", item_dir(pd_repo, "stage: production"))
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[0] == "Stage: production"
    assert section("references/stage-bars.md", "## production").strip() in r.stdout
    mvp_lines = [ln for ln in section("references/stage-bars.md", "## mvp").splitlines()[1:] if ln.strip()]
    assert mvp_lines and not any(ln in r.stdout for ln in mvp_lines)


def test_c3_no_stage_key_reads_production(pd_repo):
    r = run("verifying", item_dir(pd_repo, None))
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[0] == "Stage: production"


def test_c4_two_skills(pd_repo):
    r = run("designing", "planning", item_dir(pd_repo, "stage: mvp"))
    assert r.returncode == 0, r.stderr
    d, p = checklist("designing"), checklist("planning")
    assert r.stdout.index(d) < r.stdout.index(p)
    assert r.stdout.count("## mvp") == 1 and r.stdout.count("## production") == 0
    assert r.stdout.count(SCHEMA_LINE) == 1 and r.stdout.count(schema_block()) == 1


def test_c5_errors(pd_repo, tmp_path):
    d = item_dir(pd_repo, "stage: mvp")
    for args in (("brainstorming", d), ("verifying", str(tmp_path))):
        r = run(*args)
        assert r.returncode == 1 and r.stdout == "" and r.stderr.startswith("pd-review-prompt:"), args
    assert run().returncode == 2


def test_c6_stage_bars_sections():
    text = (PLUGIN / "references" / "stage-bars.md").read_text()
    assert re.findall(r"^## .*$", text, re.M) == ["## mvp", "## production"]
    mvp = " ".join(section("references/stage-bars.md", "## mvp").split())
    for phrase in ("A blocker only when", "an expectation in shape.md fails on the input it names",
                   "data is lost or exposed", "a security hole opens", "severity warning", "category harden-later",
                   "security review", "risk: security", "R0", "QB<n>", "token budget", "validation at trust boundaries"):
        assert phrase in mvp, phrase
    production = " ".join(section("references/stage-bars.md", "## production").split()).lower()
    assert "each checklist item applies as written" in production


def test_c12_self_test():
    assert run("--self-test").returncode == 0


def test_references_resolve_the_full_review_without_copying_its_contents(pd_repo):
    for stage, skills in (("mvp", ["designing", "planning"]), ("production", ["verifying"])):
        item = item_dir(pd_repo, f"stage: {stage}")
        full = run(*skills, item)
        short = run("--references", *skills, item)
        assert short.returncode == full.returncode == 0, short.stderr
        lines = short.stdout.splitlines()
        assert lines[0] == full.stdout.splitlines()[0] == f"Stage: {stage}"
        assert lines[1].startswith("Review sources: ")
        sources = json.loads(lines[1].removeprefix("Review sources: "))
        expected = [(PLUGIN / "skills" / name / "SKILL.md", "Review checklist") for name in skills]
        expected += [(PLUGIN / "references/stage-bars.md", stage),
                     (PLUGIN / "references/workflow-results.md", "The review call")]
        assert [(Path(r["path"]), r["heading"]) for r in sources] == expected
        for ref in sources:
            assert hashlib.sha256(Path(ref["path"]).read_bytes()).hexdigest() == ref["sha256"]
            body = section(ref["path"], "## " + ref["heading"])
            if ref["heading"] == "The review call":
                body = schema_block()
            assert body in full.stdout and body not in short.stdout
        assert len(short.stdout) < len(full.stdout)


def test_reference_refresh_detects_drift_and_refuses_missing_sections(pd_repo, tmp_path):
    installed = tmp_path / "relocated plugin"
    for folder in ("scripts", "skills", "references"):
        shutil.copytree(PLUGIN / folder, installed / folder, ignore=shutil.ignore_patterns("__pycache__"))
    item = item_dir(pd_repo, None)

    def refresh():
        return subprocess.run([sys.executable, installed / "scripts" / SCRIPT.name, "--references",
                               "verifying", item], capture_output=True, text=True)

    original = refresh()
    assert original.returncode == 0 and original.stdout.startswith("Stage: production\n")
    source = installed / "skills/verifying/SKILL.md"
    assert str(source) in original.stdout
    source.write_text(source.read_text().replace("## Review checklist\n", "## Review checklist\n" + "x" * 50000))
    changed = refresh()
    assert changed.returncode == 0 and changed.stdout != original.stdout
    assert len(original.stdout) == len(changed.stdout)
    source.write_text("## A different section\n")
    missing = refresh()
    assert missing.returncode == 1 and "Review checklist" in missing.stderr and missing.stdout == ""


def test_read_only_reviewer_snapshot_pins_committed_marker_and_diff(pd_repo):
    item = pd_repo.root / "docs/dev_artifacts/workitems" / pd_repo.id
    base = pd_repo.git("rev-parse", "HEAD")
    pd_repo.set_now("run in flight: verify-change session example")
    (item / "log.md").write_text("## 2026-01-10 09:00+08:00 capped verify\nAssumptions:\n- A1: test assumption\n")
    (pd_repo.root / "reader.py").write_text("print('candidate')\n")
    args = ("--snapshot", base, "verifying", item)
    dirty = run(*args)
    assert dirty.returncode == 1 and "clean" in dirty.stderr and not dirty.stdout
    pd_repo.git("add", "-A")
    pd_repo.git("commit", "-qm", "Candidate and run marker")
    head = pd_repo.git("rev-parse", "HEAD")
    pd_repo.git("config", "diff.relative", "true")
    snapshot = run(*args)
    assert snapshot.returncode == 0, snapshot.stderr
    assert f"Commit: {head}" in snapshot.stdout and f"Base: {base}" in snapshot.stdout
    assert f"Checkout: {pd_repo.root}" in snapshot.stdout
    assert run("--references", "verifying", item).stdout in snapshot.stdout
    assert "capped@2026-01-10 09:00+08:00#A1" in snapshot.stdout
    assert "diff --git a/reader.py b/reader.py" in snapshot.stdout and "+print('candidate')" in snapshot.stdout
    pd_repo.git("commit", "--allow-empty", "-qm", "Head moved")
    assert snapshot.stdout != run(*args).stdout
    assert run("--snapshot", "main", "verifying", item).returncode == 1
