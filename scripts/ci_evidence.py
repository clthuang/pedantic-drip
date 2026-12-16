"""Compact positive evidence for one full CI attempt. No release privileges."""
import hashlib
import json
import os
import platform
import re


CONTEXT = ("GITHUB_REPOSITORY", "GITHUB_WORKFLOW_REF", "GITHUB_WORKFLOW_SHA",
           "GITHUB_EVENT_NAME", "GITHUB_REF", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")
PHASES = [("setup", "passed"), ("call", "passed"), ("teardown", "passed")]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def identity():
    return {key: os.environ[key] for key in CONTEXT}


def expected(ids):
    return {"count": len(ids), "results": digest({key: PHASES for key in ids})}


class Execution:
    """Keep phase order per node. Never collapse duplicates or turn skips into passes."""

    def __init__(self):
        self.outcomes = {}

    def pytest_runtest_logreport(self, report):
        outcome = "xfail" if hasattr(report, "wasxfail") else report.outcome
        self.outcomes.setdefault(report.nodeid, []).append((report.when, outcome))

    def receipt(self, groups, group, lane, status):
        proof = {"context": identity(), "lane": lane, "group": group,
                 "partition": digest(groups), "python": platform.python_version(),
                 "exit": int(status), "count": len(self.outcomes), "results": digest(self.outcomes)}
        if group == "checks":
            proof["expected"] = {name: expected(ids) for name, ids in groups.items()}
        return proof


def require(condition, message):
    if not condition:
        raise ValueError(message)


def full_results(context, lane, groups, receipts):
    require(set(receipts) == set(groups), "missing or extra groups")
    common = receipts["checks"]
    require(set(common["expected"]) == set(groups), "wrong inventory")
    require(re.fullmatch(r"[0-9a-f]{64}", common["partition"]), "bad partition")
    require(re.fullmatch(r"3\.14\.\d+", common["python"]), "unexpected runtime")
    for group, receipt in receipts.items():
        require(receipt["context"] == context and receipt["lane"] == lane and receipt["group"] == group,
                f"wrong source for {group}")
        require(receipt["partition"] == common["partition"], f"changed partition in {group}")
        require(receipt["python"] == common["python"],
                f"{lane} {group} used Python {receipt['python']}, checks used {common['python']}")
        require(receipt["exit"] == 0 and receipt["count"] > 0, f"incomplete worker {group}")
        require(common["expected"][group] == {key: receipt[key] for key in ("count", "results")},
                f"missing, failed or repeated test phase in {group}")
    history = receipts["history"]["history"]
    require(history["calls"] > 0 and re.fullmatch(r"[0-9a-f]{64}", history["trace"]), "missing history")
    nested = receipts["floor"]["nested"]
    require(set(nested) == {"installed", "standalone", "installed-tree", "standalone-tree"}
            and nested["installed-tree"] == nested["standalone-tree"]
            and all(value["count"] > 0 and re.fullmatch(r"[0-9a-f]{64}", value["results"])
                    for value in nested.values()), "missing nested test evidence")
    return {"history": history, "nested": nested,
            **{key: common[key] for key in ("partition", "expected", "python")}}
