"""Choose the validation scope and partition one whole-plugin pytest collection."""
import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from ci_evidence import Execution, digest
from ci_floor import PARTS, nested_results, parallel_floor, part_for


GUIDES = {
    b"README.md", b"README_FOR_DEV.md",
    b"docs/user-guide/installation.md", b"docs/user-guide/overview.md", b"docs/user-guide/usage.md",
    b"docs/dev-guide/architecture-overview.md", b"docs/dev-guide/commands-reference.md",
    b"docs/dev-guide/component-authoring.md", b"docs/dev-guide/contributing.md",
    b"docs/dev-guide/getting-started.md", b"docs/dev-guide/hook-development.md",
    b"docs/technical/api-reference.md", b"docs/technical/architecture.md",
    b"docs/technical/workflow-artifacts.md",
}
WORKERS = ("core", "floor", "probes", "history")
GUIDE_TESTS = {
    "scripts/test_explorer_codegraph.py", "scripts/test_registration_docs.py",
    "scripts/test_pd_proof_run.py", "scripts/test_worktree_callers.py",
    "scripts/test_yolo_prose.py", "scripts/test_workflow_principles.py",
}


def ordinary_pr(event, branch):
    return event == "pull_request" and bool(branch) and not branch.startswith("release/")


def scope(event, branch, base, root=Path(".")):
    """Use the checked-out PR merge and its exact first parent. Default to full."""
    if not ordinary_pr(event, branch) or not base:
        return "full"
    parent = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD^1"], cwd=root,
                            stdout=subprocess.PIPE, text=True)
    if parent.returncode or parent.stdout.strip() != base:
        return "full"
    # Without rename detection both sides of a move are visible. NUL also protects
    # paths containing newlines. Only edits to existing regular files qualify.
    raw = subprocess.check_output(["git", "diff", "--raw", "--no-renames", "-z", base, "HEAD", "--"], cwd=root)
    fields = raw.removesuffix(b"\0").split(b"\0")
    if not raw or len(fields) % 2:
        return "full"
    for metadata, path in zip(fields[::2], fields[1::2]):
        if path not in GUIDES or not metadata.startswith(b":100644 100644 ") or not metadata.endswith(b" M"):
            return "full"
    return "guides"


def accept(event, branch, mode, checks, tests):
    if checks != "success":
        return False
    if mode == "full":
        return tests == "success"
    return mode == "guides" and ordinary_pr(event, branch) and tests == "skipped"


def group(nodeid):
    module, _, name = nodeid.partition("::")
    if module in GUIDE_TESTS or (module == "floor/tests/test_floor_installed_pd.py"
                                 and name == "test_c1_hooks_json_registers_what_settings_prints"):
        return "checks"
    if module.startswith("floor/"):
        return "floor"
    if module == "scripts/test_method_probe_harness.py":
        # This case owns its entire history. The other cases share module fixtures.
        if name == "test_prospective_admission_preserves_history_and_surfaces_a_fresh_failure":
            return "history"
        return "probes"
    return "core"


def partition(ids):
    groups = {name: [] for name in ("checks", *WORKERS)}
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate test ID in collection")
    for nodeid in sorted(ids):
        groups[group(nodeid)].append(nodeid)
    for name, selected in groups.items():
        if not selected:
            raise ValueError(f"empty test group: {name}")
    return groups


class Selection(Execution):
    def __init__(self, name, floor_part=None):
        super().__init__()
        self.name = name
        self.groups = None
        self.floor_part = floor_part

    def pytest_collection_modifyitems(self, config, items):
        import pytest

        try:
            groups = partition([item.nodeid for item in items])
        except ValueError as error:
            raise pytest.UsageError(str(error)) from error
        self.groups = groups
        signature = digest(groups)
        expected = os.environ.get("EXPECTED_PARTITION")
        if expected is not None and expected != signature:
            raise pytest.UsageError("test partition differs from the common checks")
        if self.name == "checks" and os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                print(f"partition={signature}", file=output)
        selected = groups[self.name]
        if self.floor_part:
            selected = [node for node in selected if part_for(node) == self.floor_part]
        print(f"CI selection {self.name} {len(selected)} {digest(selected)} partition={signature}")
        keep = set(selected)
        config.hook.pytest_deselected(items=[item for item in items if item.nodeid not in keep])
        items[:] = [item for item in items if item.nodeid in keep]


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("plan")
    commands.add_parser("gate")
    run = commands.add_parser("test")
    run.add_argument("group", choices=("checks", *WORKERS))
    run.add_argument("--collect-only", action="store_true")
    run.add_argument("--floor-part", choices=PARTS, help=argparse.SUPPRESS)
    args = parser.parse_args()
    event = os.getenv("GITHUB_EVENT_NAME", "")
    branch = os.getenv("GITHUB_HEAD_REF", "")
    if args.command == "plan":
        print("scope=" + scope(event, branch, os.getenv("BASE_SHA")))
        print("workers=" + json.dumps(WORKERS))
    elif args.command == "gate":
        if not accept(event, branch, os.getenv("SCOPE"), os.getenv("CHECKS"), os.getenv("TESTS")):
            raise SystemExit("Required CI jobs did not complete successfully")
        if os.getenv("GITHUB_OUTPUT") and os.getenv("SCOPE") == "full":
            import time
            # Start before the publisher queues. A rerun cannot mint a fresh deadline.
            if os.getenv("GITHUB_RUN_ATTEMPT") == "1":
                with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                    print(f"eligible={time.time()}", file=output)
    else:
        import pytest

        options = ["-q", "plugins/pd", "--durations=15"]
        if args.collect_only:
            options.append("--collect-only")
        selection = Selection(args.group, args.floor_part)
        lane = os.getenv("CI_LANE")
        history = {}
        nested = {}
        with ExitStack() as stack:
            if lane and args.group == "history" and not args.collect_only:
                from ci_history import direct_git, trace_history
                if lane == "trial":
                    stack.enter_context(direct_git())
                stack.enter_context(trace_history(history))
            if args.floor_part:
                if args.group != "floor" or lane != "trial" or args.collect_only:
                    parser.error("Floor parts require a full trial worker")
                status = pytest.main(options, plugins=[selection])
                if not status:
                    path = Path(os.environ["PD_FLOOR_REPORTS"], args.floor_part + ".json")
                    with path.open("x") as output:
                        json.dump({"groups": selection.groups, "ids": selection.groups["floor"],
                                   "results": selection.outcomes, "exit": int(status)}, output)
                return status
            if lane and args.group == "floor" and not args.collect_only:
                directory = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="floor-evidence-")))
                if lane == "trial":
                    status = parallel_floor(directory, selection)
                else:
                    stack.enter_context(patch.dict(os.environ, PD_FLOOR_REPORTS=str(directory)))
                    status = pytest.main(options, plugins=[selection])
                if not status:
                    nested = nested_results(directory, 2 if lane == "trial" else 1)
            else:
                status = pytest.main(options, plugins=[selection])
        if lane and not args.collect_only and selection.groups:
            output_path = os.getenv("GITHUB_OUTPUT")
            if not output_path:
                if os.getenv("GITHUB_ACTIONS") == "true":
                    raise ValueError("GITHUB_OUTPUT is required for CI evidence in Actions")
                return status
            receipt = selection.receipt(selection.groups, args.group, lane, status)
            if history:
                receipt["history"] = history
            if nested:
                receipt["nested"] = nested
            with open(output_path, "a") as output:
                print(f"proof_{args.group}={json.dumps(receipt)}", file=output)
        return status


if __name__ == "__main__":
    raise SystemExit(main())
