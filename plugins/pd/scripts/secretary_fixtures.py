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
