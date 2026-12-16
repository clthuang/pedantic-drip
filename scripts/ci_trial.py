"""Validate the experimental jobs independently and record one comparison per attempt."""
import json
import os
from pathlib import Path
import subprocess
import sys

from ci import WORKERS
from ci_evidence import full_results, identity, require


def verify(lane, context, outputs):
    groups = ("checks", *WORKERS)
    receipts = {group: json.loads(outputs["proof_" + group]) for group in groups}
    return full_results(context, lane, groups, receipts)


def comparison(context, scope, jobs, reference, trial):
    require(scope == trial["scope"], "different scopes")
    for name in ("checks", "validate", "trial"):
        require(jobs[name] == "success", f"{name} ended with {jobs[name]}")
    if scope == "guides":
        require(jobs["tests"] == "skipped" and jobs["trial_gate"] == "success"
                and context["GITHUB_EVENT_NAME"] == "pull_request",
                "invalid guide run")
        return {"result": "guides"}
    require(scope == "full" and jobs["tests"] == "success", "incomplete full suite")
    original = verify("reference", context, reference)
    candidate = verify("trial", context, trial)
    require(original == candidate, "inventory, history, nested results or runtime changed")
    require(jobs["trial_gate"] == "success", "trial gate did not pass")
    return {"result": "agree", "evidence": original}


def record():
    context = identity()
    env = os.environ
    source = env["SOURCE_COMMIT"]
    jobs = {name: env[name.upper() + "_RESULT"] for name in
            ("checks", "tests", "validate", "publish", "trial", "trial_gate")}
    row = {"context": context, "jobs": jobs, "scope": env["SCOPE"], "source": source,
           "eligible": env["ELIGIBLE"], "result": "incomplete"}
    try:
        row["commit_time"] = int(subprocess.check_output(["git", "show", "-s", "--format=%ct", source]))
        for stage in ("before", "after"):
            row[stage] = json.loads(env[stage.upper()] or "null")
        reference = {**json.loads(env["WORKER_PROOFS"]), "proof_checks": env["CHECK_PROOF"]}
        row.update(comparison(context, row["scope"], jobs, reference, json.loads(env["TRIAL"])))
    except (KeyError, ValueError, TypeError, subprocess.CalledProcessError) as error:
        row["error"] = str(error)[:240]
    path = Path(env["RUNNER_TEMP"], "comparison.json")
    path.write_text(json.dumps(row, indent=2, sort_keys=True) + "\n")
    print("CI comparison", row["result"], row.get("error", ""))
    return int(row["result"] == "incomplete")


def main():
    if sys.argv[1:] == ["record"]:
        return record()
    if sys.argv[1:] != ["gate"]:
        raise SystemExit("expected gate or record")
    trial = json.loads(os.environ["TRIAL"])
    require(os.environ["TRIAL_RESULT"] == "success", "trial jobs failed")
    if trial["scope"] == "guides" and os.environ["GITHUB_EVENT_NAME"] == "pull_request":
        return
    require(trial["scope"] == "full", "trial scope missing")
    print(json.dumps(verify("trial", identity(), trial), sort_keys=True))


if __name__ == "__main__":
    raise SystemExit(main())
