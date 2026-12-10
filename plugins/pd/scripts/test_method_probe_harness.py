"""Exercise the installed campaign CLI against an operator-owned test authority."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4

import pytest


ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = Path("plugins/pd/scripts")
ITEM = Path("docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial")
SCRIPT_FILES = ("pd-method-probes", "method_probe_harness.py", "method_probe_fixtures.py",
                "method_probe_score.py", "pd_common.py")


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def retain(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"path": path.name, "sha256": checksum(data)}


def run_git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")}).strip()


@pytest.fixture
def installation(tmp_path):
    root = tmp_path / "trusted-installation"
    scripts = root / SCRIPTS
    scripts.mkdir(parents=True)
    for name in SCRIPT_FILES:
        if (ROOT / SCRIPTS / name).is_file():
            shutil.copy2(ROOT / SCRIPTS / name, scripts / name)
    shutil.copytree(ROOT / "plugins/pd/floor", root / "plugins/pd/floor",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))
    for name in ("workflow-method.md", "workflow-principles.md"):
        retain(root / "plugins/pd/references" / name, (ROOT / "plugins/pd/references" / name).read_bytes())
    (root / ITEM).mkdir(parents=True)
    run_git(root, "init", "-q")
    run_git(root, "add", ".")
    run_git(root, "-c", "user.name=Operator", "-c", "user.email=operator@example.invalid",
            "commit", "-qm", "Isolated test installation")
    return root, run_git(root, "rev-parse", "HEAD").decode()


def cli(root, command, campaign, argument, *, cwd=None, env=None):
    assert (root / SCRIPTS / "pd-method-probes").is_file(), "public run/report campaign CLI is absent"
    option = "--spec" if command == "run" else "--set"
    if command == "run":
        argument = json.dumps(argument)
    proc = subprocess.run([str(root / SCRIPTS / "pd-method-probes"), command,
                           "--campaign", str(campaign), option, argument], capture_output=True,
                          cwd=cwd or root, env={**os.environ, **(env or {})}, timeout=1200)
    assert proc.stdout, (proc.returncode, proc.stderr.decode())
    result = json.loads(proc.stdout)
    assert {"set_id", "mode", "status", "live_gate", "discrepancies", "attempts",
            "qualification", "method_handoff", "cap"} <= result.keys()
    return result


def designate(root, campaign):
    campaign.mkdir()
    journal_id = uuid4().hex
    journal = campaign / "journal.jsonl"
    journal.write_bytes(encoded({"journal_id": journal_id, "type": "genesis", "version": 1}) + b"\n")
    info = journal.stat()
    folder = root / ITEM
    driver = retain(folder / "supervisor", b"#!/bin/sh\nexit 79\n")
    (folder / "supervisor").chmod(0o755)
    profile = retain(folder / "profile.json", encoded({"isolation": "test"}))
    authority = {"campaign": str(campaign.resolve()), "journal_id": journal_id,
                 "device": info.st_dev, "inode": info.st_ino, "provider": "toy-provider",
                 "model": "trial-1", "qualifier": "independent-operator", "driver": driver,
                 "profile": profile, "rehearsal": None}
    pin_authority(root, authority)
    return authority


def pin_authority(root, authority):
    folder = root / ITEM
    record = retain(folder / "authority.json", encoded(authority))
    header = "## 2026-12-11 09:00+08:00 decision Method probe campaign authority\n"
    fields = {"Campaign": authority["campaign"], "Journal": authority["journal_id"],
              "Provider": authority["provider"], "Model": authority["model"], "Qualifier": authority["qualifier"],
              "Authority": record["path"] + "#" + record["sha256"]}
    with (folder / "log.md").open("a") as log:
        log.write(header + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")


def discrepancy(report, phase, code):
    assert report["live_gate"] == "closed"
    assert any(row["phase"] == phase and row["code"] == code and row["evidence"]
               for row in report["discrepancies"]), report


def test_c19_run_and_report_resolve_installed_log_and_exact_existing_journal(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "canonical"
    authority = designate(root, campaign)
    spec = {"source_commit": commit, "mode": "live"}
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    poisoned = {"PD_METHOD_PROBE_AUTHORITY": str(foreign / "pretend.json"), "PWD": str(foreign)}
    accepted = cli(root, "run", campaign, spec, cwd=foreign, env=poisoned)
    assert len(accepted["set_id"]) == 64 and accepted["mode"] == "live"
    discrepancy(accepted, "setup", "provider_qualification_missing")
    restored = cli(root, "report", campaign, accepted["set_id"], cwd=foreign, env=poisoned)
    assert restored == accepted
    alternate = tmp_path / "alternate"
    shutil.copytree(campaign, alternate)
    for operation, argument in (("run", spec), ("report", accepted["set_id"])):
        rejected = cli(root, operation, alternate, argument)
        discrepancy(rejected, "setup", "campaign_path_mismatch")
        assert rejected["set_id"] is None
    journal = campaign / "journal.jsonl"
    journal.rename(campaign / "original-journal")
    missing = cli(root, "report", campaign, accepted["set_id"])
    discrepancy(missing, "setup", "journal_missing")
    assert not journal.exists()
    shutil.copyfile(campaign / "original-journal", journal)
    discrepancy(cli(root, "run", campaign, spec), "setup", "journal_identity_mismatch")
    assert authority["journal_id"] in journal.read_text()


def test_c19_unknown_or_inconsistent_decision_cannot_authorize_a_new_store(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "original"
    missing = cli(root, "run", campaign, {"source_commit": commit, "mode": "live"})
    discrepancy(missing, "setup", "authority_missing")
    assert missing["set_id"] is None and not campaign.exists()
    designate(root, campaign)
    folder = root / ITEM
    log = folder / "log.md"
    original = log.read_text()
    log.write_text(original.replace("Model: trial-1", "Model: changed"))
    discrepancy(cli(root, "run", campaign, {"source_commit": commit, "mode": "live"}),
                "setup", "authority_mismatch")
    log.write_text(original)
    with (folder / "authority.json").open("ab") as out:
        out.write(b" ")
    discrepancy(cli(root, "report", campaign, "0" * 64), "setup", "authority_mismatch")
