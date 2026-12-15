"""Only disposable Git checkouts and private homes for Secretary tests."""
import json
import os
from pathlib import Path
import subprocess

import pytest

SCRIPTS = Path(__file__).resolve().parent
ITEM = "2026-01-01-example"
OTHER = "2026-01-02-other"
TASK = """---
status: open
size: small
stage: mvp
---
## Why
Read both columns. Example input alpha,beta gives two fields.

## DoD
- alpha,beta -> two fields

## Stages
- implementation: keep both fields (proved by: unit)

## Checks
- unit (test): cases 1; command: `touch MUST_NOT_RUN`

## Results

## Decision log

## Token use
"""


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def put(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def commit():
    git("add", ".")
    git("commit", "-qm", "fixture")


def item(name=ITEM, phase="specify", now="Draft acceptance tests.", log="", root="docs/dev_artifacts",
         status="active", branch=None):
    directory = Path(root) / "workitems" / name
    if phase != "specify":
        log = '## 2025-12-31 01:00+08:00 decision\nQ: criteria signed off?\nA (user, verbatim): "Yes"\n' + log
        put(directory/"shape.md","## Requirements\nB1: input -> output\n## Design\nParse the input.\n")
    if phase in ("implement","verify","finish"):
        source = git("hash-object", str(directory/"shape.md"))
        put(directory/"plan.md",f"---\nfrom_shape: {source}\n---\n## Plan\n### Wave 1\n#### Task 1: read input\n- files: f\n- uses: input\n"
            "- command: `true`\n- junit: t.xml\n- test cases:\n  C1 input -> output\n")
    if phase in ("verify","finish"):
        log += f"\n## 2026-01-02 12:00+08:00 run implement-tasks\n- task 1: merged, proof pass, cycles 0, branch pd/{name}/task-1\n"
    if phase == "finish":
        put(".claude/pd.local.md","---\nqa_battery:\n  - check\n---\n")
        put(directory/"log.md",log)
        commit()
        head = git("rev-parse","HEAD")
        log += f"""## 2026-01-03 12:00+08:00 review verify — reviewer
Verdict: approved. Commit: {head}.
Stage: mvp
## 2026-01-03 12:01+08:00 qa
Commit: {head}
Ran: `check` -> pass
## 2026-01-03 12:02+08:00 gate verify — pass
## 2026-01-03 12:03+08:00 phase verify -> finish
"""
    put(directory / "log.md", log)
    put(directory / "README.md", f"""---
id: {name}
type: workitem
title: Example {name}
status: {status}
phase: {phase}
mode: standard
stage: mvp
branch: {branch or 'workitem/' + name}
---
## Now
{now}

## Links
""")
    return directory


def call(command, payload, expected=0, cwd=None):
    result = subprocess.run([str(SCRIPTS / command)], input=json.dumps(payload), text=True,
                            capture_output=True, cwd=cwd, timeout=20)
    assert result.returncode == expected, (result.stdout, result.stderr)
    return json.loads(result.stdout)


def request(**kwargs):
    return dict(dict(version=1, intent="resume", preview=False, stopAfter="inherit",
                     host={"client": "claude", "session": "one", "conductor": True}), **kwargs)


def route(**kwargs):
    return call("pd-route", request(**kwargs))


@pytest.fixture
def project(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for key in list(os.environ):
        if key.startswith("GIT_CONFIG_") and key != "GIT_CONFIG_NOSYSTEM":
            monkeypatch.delenv(key)
    checkout = tmp_path / "repo"
    checkout.mkdir()
    monkeypatch.chdir(checkout)
    git("init", "-q", "-b", "workitem/" + ITEM)
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    put("tooltip.txt", "recieved")
    commit()
    return checkout
