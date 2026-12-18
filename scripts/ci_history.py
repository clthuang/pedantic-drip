"""Measure the ordered admission case without reusing any of its mutable state."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from ci_evidence import digest


@contextmanager
def direct_git():
    """Resolve the Apple Git launcher once. Expose no other developer tools on PATH."""
    if sys.platform != "darwin" or shutil.which("git") != "/usr/bin/git":
        yield
        return
    target = subprocess.check_output(["/usr/bin/xcrun", "--find", "git"], text=True).strip()
    with tempfile.TemporaryDirectory(prefix="ci-git-") as directory:
        link = Path(directory, "git")
        link.symlink_to(target)
        for options in (["--version", "--build-options"], ["--exec-path"]):
            if subprocess.check_output([link, *options]) != subprocess.check_output(["/usr/bin/git", *options]):
                raise ValueError("resolved Git differs from active Git")
        with patch.dict(os.environ, PATH=directory + os.pathsep + os.environ["PATH"]):
            yield


@contextmanager
def trace_history(receipt):
    """Observe the installed CLI calls, including direct byte-for-byte report checks."""
    original = subprocess.run
    calls = []

    def run(*args, **kwargs):
        argv = args[0] if args else kwargs.get("args")
        if not isinstance(argv, (list, tuple)) or not argv or Path(argv[0]).name != "pd-method-probes":
            return original(*args, **kwargs)
        started = time.monotonic()
        process = original(*args, **kwargs)
        elapsed = time.monotonic() - started
        report = json.loads(process.stdout)
        journal = Path(argv[argv.index("--campaign") + 1]) / "journal.jsonl"
        try:
            rows = [json.loads(line) for line in journal.read_bytes().splitlines()]
        except FileNotFoundError:
            if not any(item["code"] == "journal_missing" for item in report["discrepancies"]):
                raise
            rows = [{"type": "missing"}]
        # Paths, commits, IDs and timestamps are deliberately fresh for each installation.
        transitions = [(row["type"], row.get("slot"), row.get("status"), row.get("criterion")) for row in rows]
        calls.append((argv[1], process.returncode, report["mode"], report["status"], report["live_gate"],
                      [(item["phase"], item["code"]) for item in report["discrepancies"]],
                      len(report["attempts"]), bool(report["qualification"]), bool(report["method_handoff"]),
                      digest(transitions)))
        print(f"History call {len(calls)} {argv[1]} {report['mode']} {report['status']} {elapsed:.3f}s")
        return process

    with patch.object(subprocess, "run", run):
        yield
    receipt.update(calls=len(calls), trace=digest(calls))
