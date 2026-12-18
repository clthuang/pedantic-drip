"""Run independent Floor modules in separate pytest processes and verify every phase."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from ci_evidence import digest, expected, require


COPIES = ("installed", "standalone")
PARTS = ("direct", *COPIES)


def part_for(node):
    module = node.partition("::")[0]
    if module == "floor/tests/test_floor_installed_pd.py":
        return "installed"
    if module == "floor/tests/test_floor_standalone.py":
        return "standalone"
    return "direct"


def complete(ids, records):
    require(ids and len(set(ids)) == len(ids), "empty or duplicate test inventory")
    combined = {}
    for record in records:
        require(record["exit"] == 0 and record["results"], "empty or failed worker")
        require(sorted(record["ids"]) == sorted(ids), "different unfiltered collection")
        require(combined.keys().isdisjoint(record["results"]), "overlapping test workers")
        combined.update(record["results"])
    require(digest(combined) == expected(ids)["results"], "missing or unsuccessful test phase")
    return combined


def nested_results(directory, workers):
    def read(context, part=0):
        with (directory / f"{context}-{part}.json").open() as stream:
            return json.load(stream)

    summary = {}
    for context in COPIES:
        original = read(context + "-collection")
        require(original["exit"] == 0 and not original["results"], "bad collection")
        cases = complete(original["ids"], [read(context, part) for part in range(workers)])
        summary[context] = {"count": len(cases), "results": digest(cases)}
        replay = read(context + "-tree")
        cases = complete(replay["ids"], [replay])
        summary[context + "-tree"] = {"count": len(cases), "results": digest(cases)}
    require(summary["installed-tree"] == summary["standalone-tree"], "different named replays")
    return summary


def parallel_floor(directory, selection):
    def run(part):
        start = time.monotonic()
        command = [sys.executable, "-B", str(Path(__file__).with_name("ci.py")), "test", "floor",
                   "--floor-part", part]
        result = subprocess.run(command, env={**os.environ, "PD_FLOOR_REPORTS": str(directory)})
        print(f"Floor {part} wall {time.monotonic() - start:.3f}s")
        result.check_returncode()
        return json.loads((directory / f"{part}.json").read_text())

    with ThreadPoolExecutor(max_workers=len(PARTS)) as workers:
        reports = list(workers.map(run, PARTS))
    selection.groups = reports[0]["groups"]
    for report in reports:
        require(report["groups"] == selection.groups, "different full plugin collection")
    selection.outcomes = complete(selection.groups["floor"], reports)
    return 0
