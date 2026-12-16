"""Observe the existing publisher. This module has no operation that updates a ref."""
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from ci import WORKERS
from ci_evidence import full_results, identity, require


REPOSITORY = "clthuang/pedantic-drip"
MAIN = "refs/heads/main"
STABLE = "refs/heads/stable"
MANIFEST = "plugins/pd/.claude-plugin/plugin.json"
DECISION_SECONDS = 55
CONFIRM_SECONDS = 60


class Deadline:
    def __init__(self, eligible, limit, wall=time.time, monotonic=time.monotonic):
        age = wall() - float(eligible)
        require(math.isfinite(age) and age >= 0, "invalid eligibility timestamp")
        self.monotonic = monotonic
        self.end = monotonic() + limit - age
        self.remaining()

    def remaining(self):
        seconds = self.end - self.monotonic()
        if seconds <= 0:
            raise TimeoutError("deadline expired")
        return seconds


def qualification(context, scope, checks, workers):
    require(context["GITHUB_REPOSITORY"] == REPOSITORY and context["GITHUB_REF"] == MAIN
            and context["GITHUB_WORKFLOW_REF"] == f"{REPOSITORY}/.github/workflows/ci.yml@{MAIN}"
            and context["GITHUB_WORKFLOW_SHA"] == context["GITHUB_SHA"]
            and re.fullmatch("[0-9a-f]{40}", context["GITHUB_SHA"])
            and context["GITHUB_EVENT_NAME"] == "push" and scope == "full"
            and re.fullmatch("[1-9][0-9]*", context["GITHUB_RUN_ID"])
            and context["GITHUB_RUN_ATTEMPT"] == "1", "not a first full main push")
    require(set(workers) == {f"proof_{name}" for name in WORKERS}, "wrong workers")
    receipts = {"checks": json.loads(checks)}
    receipts.update({name: json.loads(workers[f"proof_{name}"]) for name in WORKERS})
    return full_results(context, "reference", ("checks", *WORKERS), receipts)


def observe(head, git, confirming=False):
    require(git("rev-parse", "HEAD") == head, "wrong checkout")

    def version_at(commit):
        return json.loads(git("show", f"{commit}:{MANIFEST}"))["version"]

    version = version_at(head)
    require(re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version), "invalid version")
    release = next((commit for commit in git("rev-list", "--first-parent", head, "--", MANIFEST).splitlines()
                    if version_at(commit + "^") != version), None)
    require(release, "unknown release commit")
    require(any(line.startswith(f"## [{version}]") for line in git("show", release + ":CHANGELOG.md").splitlines()),
            "missing changelog")
    tag = "refs/tags/v" + version

    def read():
        refs = {}
        for line in git("ls-remote", "origin", MAIN, STABLE, tag, tag + "^{}").splitlines():
            commit, ref = line.split()
            require(ref not in refs and re.fullmatch("[0-9a-f]{40}", commit), "bad ref")
            refs[ref] = commit
        require(refs.get(MAIN) == head and STABLE in refs, "stale push or missing stable")
        return refs

    refs = read()
    target = refs.get(tag + "^{}", refs.get(tag))
    require(target is None or target == release, "tag conflict")
    stable = refs[STABLE]
    if target == release and stable == release:
        state = "confirmed"
    elif confirming:
        state = "unknown"
    else:
        require(release == head, "catch-up needs separate proof of original release")
        require(git("merge-base", stable, release) == stable, "stable cannot advance")
        state = "would-publish"
    require(read() == refs, "refs changed during observation")
    return {"state": state, "version": version, "release": release, "stable": stable, "tag": target}


def bounded_read(eligible, confirming, command):
    # The parent can expire a blocked reader, even if it is waiting on a subprocess.
    clock = Deadline(eligible, CONFIRM_SECONDS if confirming else DECISION_SECONDS)
    result = subprocess.run(command, capture_output=True, text=True, timeout=clock.remaining())
    require(result.returncode == 0, result.stderr.strip().splitlines()[-1:] or "observation failed")
    evidence = json.loads(result.stdout)
    clock.remaining()
    return evidence


def main():
    stage = sys.argv[1]
    require(stage in ("before", "after"), "unknown stage")
    if sys.argv[2:] == ["read"]:
        context = identity()
        qualification(context, os.environ["SCOPE"], os.environ["CHECK_PROOF"], json.loads(os.environ["WORKER_PROOFS"]))

        def git(*args):
            return subprocess.check_output(["git", *args], text=True, timeout=5).strip()

        print(json.dumps(observe(context["GITHUB_SHA"], git, stage == "after")))
        return
    fallback = "rejected" if stage == "before" else "unknown"
    try:
        result = bounded_read(os.environ["ELIGIBLE"], stage == "after",
                              [sys.executable, "-B", str(Path(__file__)), stage, "read"])
    except (ValueError, KeyError, TimeoutError, subprocess.TimeoutExpired) as error:
        result = {"state": fallback, "reason": str(error)[:200]}
    observation = json.dumps({"stage": stage, "time": time.time(), **result})
    print("CI deployment " + observation)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print("observation=" + observation, file=output)


if __name__ == "__main__":
    main()
