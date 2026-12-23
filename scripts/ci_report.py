"""Read consecutive CI attempts from GitHub and report both clocks. Never publish."""
import argparse
from datetime import datetime
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import tempfile

from ci import WORKERS
from ci_deployment import REPOSITORY
from ci_evidence import require


# v9.1.0's inventory less the 8 tests of the pre-edit hook removed after it,
# collected from the whole plugin on 2026-12-23. A changed inventory
# needs review even if the same test disappeared from both paths.
REFERENCE_PARTITION = "8c9117124b2c737b44a6c116592618d7c0c89b5e9ce14108542f2540c0e97c5a"
MIN_PAIRS, MIN_RELEASES = 30, 3
LIMIT = 60


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def stats(values):
    samples = sorted(value for value in values if value is not None)
    if not samples:
        return {"samples": 0, "unknown": len(values)}
    return {"samples": len(samples), "unknown": len(values) - len(samples),
            "median": statistics.median(samples), "p95": samples[math.ceil(.95 * len(samples)) - 1],
            "max": samples[-1], "misses": sum(value > LIMIT for value in samples)}


def summarize(rows):
    full = [row for row in rows if row.get("result") != "guides"]
    pushes = [row for row in full if row["event"] == "push"]
    releases = {row["release"] for row in pushes if row.get("release")}
    pairs = sum(row.get("agree", False) for row in full)
    clocks = {name: stats([row.get(name) for row in group])
              for group, names in ((full, ("reference_s", "trial_s", "reference_workflow_s", "trial_workflow_s")),
                                   (pushes, ("deployment_s", "decision_s")))
              for name in names}
    passed = (len(full) == pairs >= MIN_PAIRS and len(releases) >= MIN_RELEASES
              and all(row.get("eligible_pair") for row in full))
    return {"attempts": len(rows), "full_or_incomplete": len(full), "agree": pairs,
            "real_releases": sorted(releases), "clocks": clocks, "sample_and_time_met": passed,
            "automatic_rollout": False}


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True, stderr=subprocess.PIPE, timeout=90)


def api(path):
    return json.loads(gh("api", f"repos/{REPOSITORY}/actions/{path}"))


def inventory(first):
    start = api(f"runs/{first}")
    require(start["path"] == ".github/workflows/ci.yml", "first run must use CI")
    # Use run numbers to catch deleted runs, truncated pages and changed workflow history.
    pages = json.loads(gh("api", "--paginate", "--slurp",
                          f"repos/{REPOSITORY}/actions/workflows/ci.yml/runs?per_page=100"
                          f"&created=%3E%3D{start['created_at']}"))
    runs = sorted([run for page in pages for run in page["workflow_runs"]
                   if run["run_number"] >= start["run_number"]], key=lambda run: run["run_number"])
    require(runs and runs[0]["id"] == first and all(
        run["run_number"] == start["run_number"] + i and run["workflow_id"] == start["workflow_id"]
        for i, run in enumerate(runs)), "gap in CI run history")
    return runs


def receipt(run, attempt):
    with tempfile.TemporaryDirectory() as directory:
        gh("run", "download", str(run), "--repo", REPOSITORY, "--dir", directory,
           "--name", f"ci-comparison-{run}-{attempt}")
        return json.loads(Path(directory, "comparison.json").read_text())


def release_confirmed(record, publish_log):
    before, after = record["before"], record["after"]
    require(before["stage"] == "before" and after["stage"] == "after"
            and before["state"] in ("would-publish", "confirmed") and after["state"] == "confirmed"
            and before["version"] == after["version"] and before["release"] == after["release"]
            and after["release"] == after["tag"] == after["stable"], "unconfirmed publication")
    if before["state"] == "confirmed":
        return None
    require(after["release"] == record["source"] and
            f"publish: v{after['version']} at {after['release']}" in publish_log, "no confirmed write")
    return after["version"] if before["tag"] is None else None


def elapsed(end, start):
    seconds = end - start
    require(math.isfinite(seconds) and seconds >= 0, "inconsistent times")
    return round(seconds, 3)


def measure(row, record, jobs):
    context = record["context"]
    require(context["GITHUB_REPOSITORY"] == REPOSITORY
            and context["GITHUB_RUN_ID"] == str(row["run"])
            and context["GITHUB_RUN_ATTEMPT"] == str(row["attempt"])
            and context["GITHUB_EVENT_NAME"] == row["event"] and record["source"] == row["source"]
            and context["GITHUB_WORKFLOW_REF"] == f"{REPOSITORY}/.github/workflows/ci.yml@{context['GITHUB_REF']}"
            and context["GITHUB_WORKFLOW_SHA"] == context["GITHUB_SHA"], "wrong run or attempt")
    if row["event"] == "push":
        require(context["GITHUB_SHA"] == row["source"] and context["GITHUB_REF"] == "refs/heads/main",
                "wrong main commit")
    else:
        require(row["event"] == "pull_request" and re.fullmatch("refs/pull/[0-9]+/merge", context["GITHUB_REF"]),
                "unexpected event")
    row["tested"] = context["GITHUB_SHA"]
    row["result"] = record["result"]
    if row["result"] == "guides":
        require(row["event"] == "pull_request" and record["scope"] == "guides", "unverified skip")
        return
    for lane, gate in (("reference", "validate"), ("trial", "trial_gate")):
        job = jobs[gate]
        if job["conclusion"] == "success":
            end = timestamp(job["completed_at"])
            row[lane + "_s"] = elapsed(end, record["commit_time"])
            row[lane + "_workflow_s"] = elapsed(end, row["created"])
    if row["event"] == "push":
        publish = jobs["publish"]
        require(publish["conclusion"] == "success", "publisher failed")
        eligible = float(record["eligible"])
        require(eligible <= timestamp(jobs["validate"]["completed_at"]) + 1, "renewed deadline")
        row["decision_s"] = elapsed(record["before"]["time"], eligible)
        row["deployment_s"] = elapsed(max(timestamp(publish["completed_at"]), record["after"]["time"]), eligible)
        log = gh("run", "view", "--repo", REPOSITORY, "--job", str(publish["id"]), "--log")
        row["release"] = release_confirmed(record, log)
    require(row["result"] == "agree" and record["scope"] == "full", record.get("error", "no full comparison"))
    require(record["evidence"]["partition"] == REFERENCE_PARTITION, "missing or changed test inventory")
    required = ["checks", "validate", "trial_gate", "comparison", "trial (checks)"]
    required.extend(f"{lane} ({group})" for group in WORKERS for lane in ("tests", "trial"))
    require(all(jobs[name]["conclusion"] == "success" for name in required), "missing or failed jobs")
    row["agree"] = True
    row["eligible_pair"] = (row["attempt"] == 1 and row["trial_s"] <= LIMIT
                            and row.get("deployment_s", 0) <= LIMIT and row.get("decision_s", 0) <= 55)


def sample(run, attempt):
    row = {"run": run["id"], "attempt": attempt, "event": run["event"], "source": run["head_sha"],
           "created": timestamp(run["created_at"]), "result": "unknown"}
    try:
        response = api(f"runs/{run['id']}/attempts/{attempt}/jobs?per_page=100")
        jobs = {job["name"]: job for job in response["jobs"]}
        require(len(jobs) == response["total_count"], "duplicate or missing job")
        for key, prefixes in (("reference", ("checks", "tests (", "validate")),
                              ("trial", ("trial (", "trial_gate")), ("other", ("comparison", "publish"))):
            row[key + "_job_s"] = sum(elapsed(timestamp(job["completed_at"]), timestamp(job["started_at"]))
                                       for name, job in jobs.items() if name.startswith(prefixes)
                                       and job["conclusion"] != "skipped" and job["started_at"] and job["completed_at"])
        row["outcomes"] = {name: job["conclusion"] for name, job in jobs.items()}
        measure(row, receipt(run["id"], attempt), jobs)
    except (KeyError, ValueError, TypeError, AttributeError, OSError, subprocess.SubprocessError) as error:
        row["error"] = ("missing GitHub evidence or request failed" if isinstance(error, subprocess.SubprocessError)
                        else str(error)[:180])
        row["result"] = "incomplete"
        row["eligible_pair"] = False
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-run", required=True, type=int)
    args = parser.parse_args()
    rows = [sample(run, attempt) for run in inventory(args.first_run)
            for attempt in range(1, run["run_attempt"] + 1)]
    print(json.dumps({"summary": summarize(rows), "rows": rows}, indent=2))


if __name__ == "__main__":
    main()
