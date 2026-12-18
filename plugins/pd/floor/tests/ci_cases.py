"""Preserve the original nested pytest commands and verify their complete results."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


def split_files(ids, workers):
    """Assign whole modules deterministically, largest collections first."""
    counts = Counter(node.partition("::")[0] for node in ids)
    # Hundreds of fast parametrized shell examples share one module. Alternate
    # whole files so those examples never put almost every other file together.
    modules = sorted(counts, key=lambda name: (-counts[name], name))
    return {module: index % workers for index, module in enumerate(modules)}


def relative(node):
    module, sep, name = node.partition("::")
    return module.rsplit("tests/", 1)[-1] + sep + name


class NestedEvidence:
    def __init__(self, destination, part, workers):
        self.destination = Path(destination)
        self.part = part
        self.workers = workers
        self.inventory = []
        self.outcomes = {}

    def pytest_collection_modifyitems(self, config, items):
        self.inventory = [relative(item.nodeid) for item in items]
        if self.workers > 1:
            assignments = split_files(self.inventory, self.workers)
            selected, others = [], []
            for item, node in zip(items, self.inventory):
                bucket = selected if assignments[node.partition("::")[0]] == self.part else others
                bucket.append(item)
            config.hook.pytest_deselected(items=others)
            items[:] = selected

    def pytest_runtest_logreport(self, report):
        outcome = "xfail" if hasattr(report, "wasxfail") else report.outcome
        self.outcomes.setdefault(relative(report.nodeid), []).append((report.when, outcome))

    def pytest_sessionfinish(self, session, exitstatus):
        with self.destination.open("x") as stream:
            json.dump({"ids": self.inventory, "results": self.outcomes, "exit": int(exitstatus)}, stream)


def observe(env, context, part=0, workers=1):
    folder = env.get("PD_FLOOR_REPORTS")
    if not folder:
        return env
    path = Path(folder, f"{context}-{part}.json")
    return {**env, "PD_FLOOR_JOB": json.dumps([str(path), part, workers])}


def run_suites(context, command, cwd, env, report):
    """Each shard produces its own real JUnit suite, including failures and skips."""
    workers = 2 if env.get("PD_FLOOR_REPORTS") and env.get("CI_LANE") == "trial" else 1

    def run(part):
        output = report if workers == 1 else report.with_name(f"{report.stem}-{part}.xml")
        result = subprocess.run([*command, f"--junitxml={output}"], cwd=cwd,
                                env=observe(env, context, part, workers), capture_output=True, text=True)
        assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-1000:]
        root = ET.parse(output).getroot()
        suites = [root] if root.tag == "testsuite" else list(root)
        assert suites and all(suite.tag == "testsuite" for suite in suites)
        for suite in suites:
            assert all(int(suite.get(name)) == 0 for name in ("errors", "failures", "skipped"))
        return sum(int(suite.get("tests")) for suite in suites)

    if workers == 1:
        return run(0)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return sum(pool.map(run, range(workers)))
