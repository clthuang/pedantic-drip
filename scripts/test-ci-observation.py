"""Negative controls for the read-only CI pilot. Use no network or publishing credentials."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import ci
import ci_deployment as deployment
import ci_evidence as evidence
from ci_floor import complete, part_for
from ci_history import direct_git, trace_history
from ci_trial import comparison
import ci_report


HEAD = "1" * 40
OLD = "2" * 40
PUSH = {"GITHUB_REPOSITORY": deployment.REPOSITORY, "GITHUB_EVENT_NAME": "push",
        "GITHUB_WORKFLOW_REF": f"{deployment.REPOSITORY}/.github/workflows/ci.yml@{deployment.MAIN}",
        "GITHUB_WORKFLOW_SHA": HEAD, "GITHUB_SHA": HEAD, "GITHUB_REF": deployment.MAIN,
        "GITHUB_RUN_ID": "123", "GITHUB_RUN_ATTEMPT": "1"}


def record(execution, node, phases=evidence.PHASES):
    for phase, outcome in phases:
        execution.pytest_runtest_logreport(SimpleNamespace(nodeid=node, when=phase, outcome=outcome))


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.groups = {group: [group + "::test_one"] for group in ("checks", *ci.WORKERS)}
        self.receipts = {}
        with patch.dict(os.environ, PUSH), patch("platform.python_version", return_value="3.14.10"):
            for name, (node,) in self.groups.items():
                execution = evidence.Execution()
                record(execution, node)
                self.receipts[name] = execution.receipt(self.groups, name, "reference", 0)
        self.receipts["history"]["history"] = {"calls": 1, "trace": "f"*64}
        self.receipts["floor"]["nested"] = {name: evidence.expected(["unit"]) for name in
                                              ("installed", "standalone", "installed-tree", "standalone-tree")}

    def qualify(self, context=PUSH, scope="full"):
        workers = {"proof_" + key: json.dumps(value) for key, value in self.receipts.items() if key != "checks"}
        return deployment.qualification(context, scope, json.dumps(self.receipts["checks"]), workers)

    def run_worker(self, environment, status):
        def run_tests(options, plugins):
            plugins[0].groups = self.groups
            record(plugins[0], self.groups["core"][0])
            return status

        with patch.dict(os.environ, environment, clear=True), \
             patch.dict(sys.modules, pytest=SimpleNamespace(main=run_tests)), \
             patch.object(sys, "argv", ["ci.py", "test", "core"]):
            return ci.main()

    def test_local_lanes_preserve_pytest_status_without_actions_metadata(self):
        for lane in ("reference", "trial"):
            for status in (0, 1):
                with self.subTest(lane=lane, status=status):
                    self.assertEqual(self.run_worker({"CI_LANE": lane}, status), status)

    def test_actions_lane_still_requires_and_writes_proof(self):
        hosted = {**PUSH, "GITHUB_ACTIONS": "true", "CI_LANE": "trial"}
        with self.assertRaisesRegex(ValueError, "GITHUB_OUTPUT"):
            self.run_worker(hosted, 0)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "outputs"
            self.assertEqual(self.run_worker({**hosted, "GITHUB_OUTPUT": str(output)}, 0), 0)
            key, proof = output.read_text().split("=", 1)
            self.assertEqual(key, "proof_core")
            self.assertEqual(json.loads(proof)["context"], PUSH)
            self.assertEqual(json.loads(proof)["results"], evidence.expected(self.groups["core"])["results"])

    def test_exact_push_and_context(self):
        self.assertEqual(self.qualify()["partition"], ci.digest(self.groups))
        for key in PUSH:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.qualify({**PUSH, key: "2" if key == "GITHUB_RUN_ATTEMPT" else "changed"})
        with self.assertRaises(ValueError):
            self.qualify(scope="guides")

    def test_runners_share_an_exact_patch_and_mismatch_survives_a_failed_gate(self):
        workflow = Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml"
        source = workflow.read_text()
        self.assertRegex(source, re.compile(r"^  UV_PYTHON: '3\.14\.\d+'$", re.M))
        self.assertEqual(source.count("python-version: ${{ env.UV_PYTHON }}"), source.count("actions/setup-python@"))
        reference = {"proof_" + key: json.dumps(value) for key, value in self.receipts.items()}
        trial = {"proof_" + key: json.dumps({**value, "lane": "trial"}) for key, value in self.receipts.items()}
        trial["scope"] = "full"
        trial["proof_checks"] = json.dumps({**self.receipts["checks"], "lane": "trial", "python": "3.14.11"})
        jobs = dict(checks="success", tests="success", validate="success", trial="success", trial_gate="failure")
        with self.assertRaisesRegex(ValueError, "trial core used Python 3.14.10, checks used 3.14.11"):
            comparison(PUSH, "full", jobs, reference, trial)

    def test_incomplete_or_mixed_workers(self):
        original = self.receipts
        for key, value in (("context", {**PUSH, "GITHUB_RUN_ID": "124"}), ("exit", 1),
                           ("lane", "trial"), ("partition", "e" * 64), ("group", "checks"),
                           ("python", "3.14.9"), ("count", 0)):
            self.receipts = deepcopy(original)
            self.receipts["floor"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.qualify()
        del self.receipts["history"]
        with self.assertRaises(ValueError):
            self.qualify()

    def test_pairing_requires_identical_fresh_complete_results(self):
        jobs = dict.fromkeys(("checks", "tests", "validate", "trial", "trial_gate"), "success")
        reference = {"proof_" + key: json.dumps(value) for key, value in self.receipts.items()}
        trial = {"proof_" + key: json.dumps({**value, "lane": "trial"}) for key, value in self.receipts.items()}
        trial["scope"] = "full"
        self.assertEqual(comparison(PUSH, "full", jobs, reference, trial)["result"], "agree")
        for job in jobs:
            with self.assertRaises(ValueError):
                comparison(PUSH, "full", {**jobs, job: "cancelled"}, reference, trial)
        for group, field in (("floor", "nested"), ("history", "history")):
            proof = json.loads(trial["proof_" + group])
            if group == "floor":
                proof[field]["installed"]["results"] = "3"*64
            else:
                proof[field]["trace"] = "4"*64
            with self.assertRaises(ValueError):
                comparison(PUSH, "full", jobs, reference, {**trial, "proof_" + group: json.dumps(proof)})
        with self.assertRaises(ValueError):
            comparison(PUSH, "full", jobs, reference, {**trial, "scope": "guides"})

    def test_equally_many_cases_can_hide_a_substitution_skip_repeat_or_teardown_failure(self):
        phases = evidence.PHASES
        for node, observed in (("core::test_other", phases), ("core::test_one", phases[:-1]),
                               ("core::test_one", phases + phases), ("core::test_one", phases[::-1]),
                               ("core::test_one", [phases[0], ("call", "skipped"), phases[-1]]),
                               ("core::test_one", phases[:2] + [("teardown", "failed")])):
            execution = evidence.Execution()
            record(execution, node, observed)
            self.receipts["core"]["results"] = ci.digest(execution.outcomes)
            with self.subTest(node=node, observed=observed), self.assertRaises(ValueError):
                self.qualify()


class FloorTests(unittest.TestCase):
    def test_all_floor_ids_have_one_destination(self):
        for module, target in (("installed_pd", "installed"), ("standalone", "standalone"),
                               ("future", "direct")):
            self.assertEqual(part_for(f"floor/tests/test_floor_{module}.py::test_case"), target)

    def test_nested_results_are_an_exact_disjoint_cover(self):
        ids = ["a.py::test_1", "b.py::test_2"]
        first, second = ({"ids": ids, "results": {node: evidence.PHASES}, "exit": 0} for node in ids)
        self.assertEqual(sorted(complete(ids, [first, second])), ids)
        for records in ([first], [first, first], [first, second, second],
                        [first, {**second, "exit": 1}],
                        [first, {**second, "ids": ["other", ids[1]]}],
                        [first, {**second, "results": {"other": evidence.PHASES}}],
                        [first, {**second, "results": {ids[1]: evidence.PHASES[:-1]}}],
                        [first, {**second, "results": {ids[1]: [("call", "skipped")]}}],
                        [first, {**second, "results": {ids[1]: [("call", "failed")]}}]):
            with self.subTest(records=records), self.assertRaises(ValueError):
                complete(ids, records)


class HistoryTests(unittest.TestCase):
    def test_resolution_keeps_git_identity_and_restores_path(self):
        previous = os.environ["PATH"]
        prior_git = shutil.which("git")
        command = ["git", "--version", "--build-options"]
        expected = subprocess.check_output(command)
        with direct_git():
            if sys.platform == "darwin" and prior_git == "/usr/bin/git":
                self.assertNotEqual(shutil.which("git"), prior_git)
            else:
                self.assertEqual(os.environ["PATH"], previous)
            self.assertEqual(subprocess.check_output(command), expected)
        self.assertEqual(os.environ["PATH"], previous)

    def test_mac_launcher_selection_and_identity_checks_on_every_runner(self):
        previous = os.environ["PATH"]
        which = shutil.which
        selected = Path(sys.executable).resolve()
        options = [("--version", "--build-options"), ("--exec-path",)]

        def exercise(mismatch):
            calls = []

            def check_output(command, **kwargs):
                if command == ["/usr/bin/xcrun", "--find", "git"]:
                    return str(selected) + "\n"
                executable, *args = command
                arguments = tuple(args)
                self.assertIn(arguments, options)
                candidate = str(executable) != "/usr/bin/git"
                if candidate:
                    self.assertTrue(Path(executable).is_symlink())
                    self.assertEqual(Path(executable).resolve(), selected)
                calls.append((candidate, arguments))
                return b"different" if candidate and arguments == mismatch else b"same"

            with patch("ci_history.sys", SimpleNamespace(platform="darwin")), \
                    patch("ci_history.shutil.which", return_value="/usr/bin/git"), \
                    patch("ci_history.subprocess.check_output", side_effect=check_output):
                with direct_git():
                    self.assertIsNone(mismatch, "incompatible Git accepted")
                    link = Path(which("git"))
                    self.assertEqual(link.resolve(), selected)
                    self.assertEqual(os.environ["PATH"], str(link.parent) + os.pathsep + previous)
                self.assertFalse(link.is_symlink())
            self.assertCountEqual(calls, [(candidate, args) for args in options for candidate in (True, False)])

        exercise(None)
        for mismatch in options:
            with self.subTest(mismatch=mismatch), self.assertRaisesRegex(ValueError, "differs"):
                exercise(mismatch)
        self.assertEqual(os.environ["PATH"], previous)

    def test_trace_detects_changed_refusal_transition_or_order(self):
        def measure(code="authority_mismatch", slot="B1/pass", commands=("run", "report")):
            receipt = {}
            result = {"mode": "live", "live_gate": "closed", "status": "fail", "attempts": [],
                      "qualification": None, "method_handoff": None,
                      "discrepancies": [{"phase": "setup", "code": code}]}
            response = subprocess.CompletedProcess([], 1, json.dumps(result).encode())
            with tempfile.TemporaryDirectory() as campaign:
                event = {"type": "reservation", "slot": slot}
                if slot:
                    Path(campaign, "journal.jsonl").write_text(json.dumps(event) + "\n")
                with patch("subprocess.run", return_value=response) as call, trace_history(receipt):
                    for command in commands:
                        self.assertIs(subprocess.run(["pd-method-probes", command, "--campaign", campaign]), response)
                    self.assertEqual(call.call_count, len(commands))
            return receipt

        baseline = measure()
        self.assertEqual(baseline, measure())
        self.assertNotEqual(baseline, measure(code="binding_task_failure"))
        self.assertNotEqual(baseline, measure(slot="B2/pass"))
        self.assertNotEqual(baseline, measure(commands=("report", "run")))
        self.assertNotEqual(baseline, measure(code="journal_missing", slot=None))
        with self.assertRaises(FileNotFoundError):
            measure(slot=None)


class DeadlineTests(unittest.TestCase):
    def test_queue_retry_future_timestamp_and_backward_clock(self):
        with self.assertRaises(TimeoutError):
            deployment.Deadline(100, 55, lambda: 155)
        with self.assertRaises(TimeoutError):
            deployment.Deadline(100, 60, lambda: 175)
        for invalid in ("nan", "inf", "101", ""):
            with self.assertRaises(ValueError):
                deployment.Deadline(invalid, 55, lambda: 100)
        ticks = iter([20, 21, 22])
        clock = deployment.Deadline(100, 55, lambda: 153, lambda: next(ticks))
        with self.assertRaises(TimeoutError):
            clock.remaining()

    def test_stalled_worker_is_cut_off_by_parent(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            deployment.bounded_read(time.time() - 54.8, False,
                                    [sys.executable, "-c", "import time; time.sleep(10)"])


class LedgerTests(unittest.TestCase):
    def test_skipped_publisher_never_ran_but_executed_jobs_need_ordered_timestamps(self):
        # A skipped job on PR 61 was created one second after its reported finish.
        job = dict(name="publish", started_at="2026-12-16T20:15:06Z",
                   completed_at="2026-12-16T20:15:05Z", conclusion="skipped")
        run = dict(id=1, event="pull_request", head_sha=HEAD, created_at="2026-12-16T19:44:21Z")
        jobs = dict(total_count=1, jobs=[job])
        with patch.object(ci_report, "api", return_value=jobs), patch.object(ci_report, "receipt", return_value={}):
            result = ci_report.sample(run, 1)
            self.assertEqual(result["other_job_s"], 0)
            self.assertEqual(result["outcomes"]["publish"], "skipped")
            self.assertFalse(result["eligible_pair"])
            job["conclusion"] = "success"
            self.assertEqual(ci_report.sample(run, 1)["error"], "inconsistent times")

    def test_percentiles_count_misses_and_unknowns(self):
        self.assertEqual(ci_report.stats([*range(1, 20), 61, None]),
                         {"samples": 20, "unknown": 1, "median": 10.5, "p95": 19, "max": 61, "misses": 1})

    def test_a_missing_pair_or_repeated_version_cannot_meet_the_threshold(self):
        rows = [dict(event="push", agree=True, eligible_pair=True, result="agree",
                     release=f"1.0.{i}" if i < 3 else None) for i in range(30)]
        self.assertTrue(ci_report.summarize(rows)["sample_and_time_met"])
        for altered in (rows[:-1], rows + [dict(event="push", result="incomplete")],
                        [{**rows[0], "release": rows[1]["release"]}, *rows[1:]],
                        [*rows[:-1], {**rows[-1], "eligible_pair": False}]):
            self.assertFalse(ci_report.summarize(altered)["sample_and_time_met"])

    def test_history_must_be_consecutive(self):
        start = dict(id=1, workflow_id=5, path=".github/workflows/ci.yml", run_number=12, created_at="start")
        page = [{"workflow_runs": [start, {**start, "id": 3, "run_number": 14}]}]
        with patch.object(ci_report, "gh", side_effect=[json.dumps(start), json.dumps(page)]):
            with self.assertRaisesRegex(ValueError, "gap"):
                ci_report.inventory(1)

    def test_confirmation_alone_cannot_count_as_a_new_release(self):
        before = dict(stage="before", state="would-publish", version="9.0.1", release=HEAD, tag=None, stable=OLD)
        after = dict(before, stage="after", state="confirmed", tag=HEAD, stable=HEAD)
        record = dict(before=before, after=after, source=HEAD)
        log = f"publish: v9.0.1 at {HEAD}"
        self.assertEqual(ci_report.release_confirmed(record, log), "9.0.1")
        with self.assertRaises(ValueError):
            ci_report.release_confirmed(record, "")
        with self.assertRaises(ValueError):
            ci_report.release_confirmed(dict(record, after=dict(after, state="unknown")), log)
        self.assertIsNone(ci_report.release_confirmed(dict(record, before=dict(after, stage="before")), log))


class RefTests(unittest.TestCase):
    def read(self, stable=OLD, tag=None, main=HEAD, release=HEAD, changed=False, confirming=False):
        snapshots = iter([main, OLD if changed else main])

        def git(action, *args):
            if action == "rev-parse":
                return HEAD
            if action == "rev-list":
                return release
            if action == "show":
                if args[0].endswith(":CHANGELOG.md"):
                    return "## [9.0.1]"
                return json.dumps({"version": "9.0.0" if "^:" in args[0] else "9.0.1"})
            if action == "merge-base":
                return OLD
            self.assertEqual(action, "ls-remote")
            return (f"{next(snapshots)}\t{deployment.MAIN}\n{stable}\t{deployment.STABLE}"
                    + (f"\n{tag}\trefs/tags/v9.0.1" if tag else ""))

        return deployment.observe(HEAD, git, confirming)["state"]

    def test_ready_recovery_and_lost_reply_never_infer_a_write(self):
        self.assertEqual(self.read(), "would-publish")
        self.assertEqual(self.read(confirming=True), "unknown")
        self.assertEqual(self.read(stable=HEAD, tag=HEAD, confirming=True), "confirmed")
        self.assertEqual(self.read(stable=OLD, tag=OLD, release=OLD), "confirmed")

    def test_ref_conflict_race_and_unqualified_catch_up(self):
        for kwargs in (dict(changed=True), dict(main=OLD), dict(tag=OLD), dict(stable="3"*40), dict(release=OLD)):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.read(**kwargs)


if __name__ == "__main__":
    unittest.main()
