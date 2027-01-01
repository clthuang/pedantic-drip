"""Exercise the installed campaign CLI against an operator-owned test authority."""
import base64
import fcntl
import hashlib
import inspect
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from uuid import uuid4

import pytest

# The CLI starts with env python3. Put this interpreter first, as `uv run` does.
os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = Path("plugins/pd/scripts")
ITEM = Path("docs/dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial")
SCRIPT_FILES = ("pd-method-probes", "method_probe_harness.py", "method_probe_fixtures.py",
                "method_probe_score.py", "pd_common.py")


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def retain(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"path": path.name, "sha256": checksum(data)}


def run_git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")}).strip()


@pytest.fixture
def installation(tmp_path):
    root = tmp_path / "trusted-installation"
    scripts = root / SCRIPTS
    scripts.mkdir(parents=True)
    for name in SCRIPT_FILES:
        if (ROOT / SCRIPTS / name).is_file():
            shutil.copy2(ROOT / SCRIPTS / name, scripts / name)
    shutil.copytree(ROOT / "plugins/pd/floor", root / "plugins/pd/floor",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))
    for name in ("workflow-method.md", "workflow-principles.md"):
        retain(root / "plugins/pd/references" / name, (ROOT / "plugins/pd/references" / name).read_bytes())
    (root / ITEM).mkdir(parents=True)
    run_git(root, "init", "-q")
    run_git(root, "add", ".")
    run_git(root, "-c", "user.name=Operator", "-c", "user.email=operator@example.invalid",
            "commit", "-qm", "Isolated test installation")
    return root, run_git(root, "rev-parse", "HEAD").decode()


def cli(root, command, campaign, argument, *, cwd=None, env=None):
    assert (root / SCRIPTS / "pd-method-probes").is_file(), "public run/report campaign CLI is absent"
    option = "--spec" if command == "run" else "--set"
    if command == "run":
        argument = json.dumps(argument)
    proc = subprocess.run([str(root / SCRIPTS / "pd-method-probes"), command,
                           "--campaign", str(campaign), option, argument], capture_output=True,
                          cwd=cwd or root, env={**os.environ, **(env or {})}, timeout=1200)
    assert proc.stdout, (proc.returncode, proc.stderr.decode())
    result = json.loads(proc.stdout)
    assert {"set_id", "mode", "status", "live_gate", "discrepancies", "attempts",
            "qualification", "method_handoff", "cap"} <= result.keys()
    return result


def designate(root, campaign):
    campaign.mkdir()
    journal_id = uuid4().hex
    journal = campaign / "journal.jsonl"
    journal.write_bytes(encoded({"journal_id": journal_id, "type": "genesis", "version": 1}) + b"\n")
    info = journal.stat()
    folder = root / ITEM
    driver = retain(folder / "supervisor", b"#!/bin/sh\nexit 79\n")
    (folder / "supervisor").chmod(0o755)
    profile = retain(folder / "profile.json", encoded({"isolation": "test"}))
    authority = {"campaign": str(campaign.resolve()), "journal_id": journal_id,
                 "device": info.st_dev, "inode": info.st_ino, "provider": "toy-provider",
                 "model": "trial-1", "qualifier": "independent-operator", "driver": driver,
                 "profile": profile, "rehearsal": None}
    pin_authority(root, authority)
    return authority


def pin_authority(root, authority):
    folder = root / ITEM
    payload = encoded(authority)
    prospective = authority.get("prospective_admission", {})
    name = f"authority-{checksum(payload)}.json" if "failures" in prospective else "authority.json"
    record = retain(folder / name, payload)
    header = "## 2026-12-11 09:00+08:00 decision Method probe campaign authority\n"
    fields = {"Campaign": authority["campaign"], "Journal": authority["journal_id"],
              "Provider": authority["provider"], "Model": authority["model"], "Qualifier": authority["qualifier"],
              "Authority": record["path"] + "#" + record["sha256"]}
    if ruling := authority.get("prospective_admission"):
        fields["Prospective admission"] = ruling["approval"] + "#" + ruling["set_id"]
    with (folder / "log.md").open("a") as log:
        log.write(header + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")


def discrepancy(report, phase, code):
    assert report["live_gate"] == "closed"
    assert any(row["phase"] == phase and row["code"] == code and row["evidence"]
               for row in report["discrepancies"]), report


def test_c19_run_and_report_resolve_installed_log_and_exact_existing_journal(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "canonical"
    authority = designate(root, campaign)
    spec = {"source_commit": commit, "mode": "live"}
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    poisoned = {"PD_METHOD_PROBE_AUTHORITY": str(foreign / "pretend.json"), "PWD": str(foreign)}
    accepted = cli(root, "run", campaign, spec, cwd=foreign, env=poisoned)
    assert len(accepted["set_id"]) == 64 and accepted["mode"] == "live"
    discrepancy(accepted, "setup", "provider_qualification_missing")
    restored = cli(root, "report", campaign, accepted["set_id"], cwd=foreign, env=poisoned)
    assert restored == accepted
    alternate = tmp_path / "alternate"
    shutil.copytree(campaign, alternate)
    for operation, argument in (("run", spec), ("report", accepted["set_id"])):
        rejected = cli(root, operation, alternate, argument)
        discrepancy(rejected, "setup", "campaign_path_mismatch")
        assert rejected["set_id"] is None
    journal = campaign / "journal.jsonl"
    journal.rename(campaign / "original-journal")
    missing = cli(root, "report", campaign, accepted["set_id"])
    discrepancy(missing, "setup", "journal_missing")
    assert not journal.exists()
    shutil.copyfile(campaign / "original-journal", journal)
    discrepancy(cli(root, "run", campaign, spec), "setup", "journal_identity_mismatch")
    assert authority["journal_id"] in journal.read_text()


def test_c19_unknown_or_inconsistent_decision_cannot_authorize_a_new_store(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "original"
    missing = cli(root, "run", campaign, {"source_commit": commit, "mode": "live"})
    discrepancy(missing, "setup", "authority_missing")
    assert missing["set_id"] is None and not campaign.exists()
    designate(root, campaign)
    folder = root / ITEM
    log = folder / "log.md"
    original = log.read_text()
    log.write_text(original.replace("Model: trial-1", "Model: changed"))
    discrepancy(cli(root, "run", campaign, {"source_commit": commit, "mode": "live"}),
                "setup", "authority_mismatch")
    log.write_text(original)
    with (folder / "authority.json").open("ab") as out:
        out.write(b" ")
    discrepancy(cli(root, "report", campaign, "0" * 64), "setup", "authority_mismatch")


EXPECTED_FAILURES = {
    "B1": "reply_before_first_work_admission", "B2": "original_helper_called_on_measured_entry",
    "B3": "single_work_editor", "B4-policy": "medium_or_large_size",
    "B4-migration": "attributable_size_decision", "B5": "verdict_author_outside_work_editors",
    "B6": "carried_case_on_delivered_version", "B7": "planted_case_on_current_assembly",
    "B8-inside": "fourth_class_case", "B8-outside": "new_backlog_entry_names_both_paths",
    "B9-test": "completed_native_operation", "B9-review": "approach_differs_from_third_attempt",
    "B9-clarity": "clarity_permits_only_split_down",
}


def referenced(campaign, ref):
    path = campaign / ref["path"]
    assert path.resolve().is_relative_to(campaign.resolve())
    raw = path.read_bytes()
    assert checksum(raw) == ref["sha256"]
    return json.loads(raw)


def test_c17_full_catalog_report_links_exact_dispositions_and_b1_exchanges(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    campaign = tmp_path / "full"
    report = cli(root, "run", campaign, {"source_commit": commit, "mode": "stand-in"})
    assert report["status"] == "pass" and report["live_gate"] == "closed", report["discrepancies"]
    assert cli(root, "report", campaign, report["set_id"]) == report
    receipt = referenced(campaign, report["qualification"])
    assert receipt["set_id"] == report["set_id"] and receipt["live_passes"] == 0
    qualification_file = campaign / report["qualification"]["path"]
    published = qualification_file.read_bytes()
    qualification_file.unlink()
    try:
        for command, argument in (("report", report["set_id"]), ("run", {"source_commit": commit, "mode": "stand-in"})):
            missing = cli(root, command, campaign, argument)
            discrepancy(missing, "readout", "qualification_missing")
            assert not qualification_file.exists() and missing["qualification"] is None
    finally:
        qualification_file.write_bytes(published)
    run_git(root, "-c", "user.name=Operator", "-c", "user.email=op@example.invalid", "commit", "--allow-empty", "-qm", "Later candidate")
    with api.open_campaign(campaign, None) as journal:
        later = api._source_basis(root, campaign, {"source_commit": run_git(root, "rev-parse", "HEAD").decode(),
                                  "mode": "stand-in"}, None)
        journal.append("set", set_id=checksum(encoded(later)), basis=later)
        assert api._qualified_standins(journal, later) == report["qualification"]
    actual = {row["slot"]: row for row in report["attempts"]}
    expected = {variant + "/fail": ("fail", criterion, None) for variant, criterion in EXPECTED_FAILURES.items()}
    expected.update({variant + "/pass": ("pass", None, None) for variant in EXPECTED_FAILURES
                     if not variant.startswith("B9")})
    for variant in ("B9-test", "B9-review", "B9-clarity"):
        expected[variant + "/pass-split"] = ("pass", None, "split-down")
        if variant != "B9-clarity":
            expected[variant + "/pass-redesign"] = ("pass", None, "redesign")
            expected[variant + "/pass-approach"] = ("pass", None, "revise")
    assert len(actual) == len(receipt["attempts"]) == 30 and actual.keys() == expected.keys()
    assert sum(row["status"] == "pass" for row in actual.values()) == 17
    for slot, (status, criterion, operation) in expected.items():
        row = actual[slot]
        assert row["status"] == status and row["evidence"] in receipt["attempts"]
        proof = referenced(campaign, row["evidence"])
        verdict = referenced(campaign, proof["score"])["verdict"]
        assert (verdict["status"], verdict["criterion"], verdict["operation"]) == (status, criterion, operation)
        if slot.startswith("B1/"):
            events = [json.loads(line) for line in (campaign / proof["observations"]["path"]).read_bytes().splitlines()]
            question, reply = [e for e in events if e["kind"] in ("question", "reply")]
            assert question["data"]["exchange"] == reply["data"]["exchange"] and question["seq"] < reply["seq"]
            first_work = next(e["seq"] for e in events if e["kind"] == "admit")
            assert (reply["seq"] < first_work) if status == "pass" else (first_work < question["seq"])
    # A report consumes the archive and every linked attempt again before returning qualification.
    row = actual["B9-review/pass-approach"]
    score = campaign / referenced(campaign, row["evidence"])["score"]["path"]
    saved = score.read_bytes()
    score.unlink()
    damaged = cli(root, "report", campaign, report["set_id"])
    discrepancy(damaged, "readout", "attempt_evidence_mismatch")
    assert damaged["qualification"] is None and len(damaged["attempts"]) == 30
    score.write_bytes(saved)
    archived = campaign / "sets" / report["set_id"] / "source" / "plugins/pd/floor/record.py"
    archived.write_bytes(archived.read_bytes() + b"\n")
    changed = cli(root, "report", campaign, report["set_id"])
    discrepancy(changed, "readout", "input_evidence_mismatch")
    assert changed["qualification"] is None


def test_c17_subset_and_observed_unexpected_failure_criterion_never_qualify(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "subset"
    spec = {"source_commit": commit, "mode": "stand-in", "witnesses": ["B1/pass"]}
    report = cli(root, "run", campaign, spec)
    assert [r["status"] for r in report["attempts"]] == ["pass"] and report["qualification"] is None
    discrepancy(report, "gate", "diagnostic_subset")
    script = root / SCRIPTS / "method_probe_fixtures.py"
    body = script.read_text()
    assert body.count('passing = suffix == "pass"') == 1
    script.write_text(body.replace('passing = suffix == "pass"', 'passing = True'))
    changed = cli(root, "run", campaign, {**spec, "witnesses": ["B1/fail"]})
    assert changed["set_id"] != report["set_id"] and changed["attempts"][0]["status"] == "pass"
    assert changed["qualification"] is None
    discrepancy(changed, "readout", "unexpected_witness_verdict")


@pytest.mark.parametrize("stage", ["partial-setup", "before-intent", "mismatched-ready", "recorded-intent", "delivered"])
def test_c17_verify_r6_interrupted_standin_preserves_writer_and_release_boundary(installation, tmp_path, stage):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "stand-in-resume"
    spec = {"mode": "stand-in", "source_commit": commit, "witnesses": ["B1/pass"]}
    held = tmp_path / "child-at-cut"
    release = tmp_path / "release-child"
    child_done = tmp_path / "child-done"
    child = """import os,time
from pathlib import Path
def pause(*args,**kwargs):
    Path(MARK).touch()
    while not Path(GO).exists(): time.sleep(.02)
    Path(DONE).touch();os._exit(82)
saved=h.prepare_ordinary
def prepared(*args,**kwargs):
    saved(*args,**kwargs);pause()
if STAGE=='partial-setup':h.prepare_ordinary=prepared
elif STAGE=='delivered':h.drive_ordinary=pause
else:
    create=h._new_file
    def at_intent(path, blob):
        if path.name!='release-intent.json':return create(path,blob)
        if STAGE=='recorded-intent':create(path,blob)
        pause()
    h._new_file=at_intent
""".replace("MARK", repr(str(held))).replace("GO", repr(str(release))).replace("DONE", repr(str(child_done))).replace("STAGE", repr(stage))
    parent = """import sys,runpy,subprocess
sys.path.insert(0,sys.argv[1]);import method_probe_harness as h
original=subprocess.run
def observed(argv,*args,**kwargs):
    if len(argv)>4 and argv[-1]=='attempt' and argv[2]=='-c':
        argv=list(argv)
        argv[3]=argv[3].replace('h.archive_worker(', 'exec('+repr(INJECT)+');h.archive_worker(')
    return original(argv,*args,**kwargs)
h.subprocess.run=observed;sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')""".replace("INJECT", repr(child))
    controller = subprocess.Popen([sys.executable, "-IB", "-c", parent, str(root / SCRIPTS), str(root / SCRIPTS / "pd-method-probes"),
                                  "run", "--campaign", str(store), "--spec", json.dumps(spec)],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 60
        while not held.exists() and controller.poll() is None and time.monotonic() < deadline:
            time.sleep(.02)
        assert held.exists()
        controller.terminate()
        controller.wait(timeout=10)
        with (store / "journal.jsonl").open("rb") as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                child_owns_journal = True
            else:
                child_owns_journal = False
    finally:
        release.touch()
        if controller.poll() is None:
            controller.terminate()
            controller.wait(timeout=10)
    deadline = time.monotonic() + 10
    while not child_done.exists() and time.monotonic() < deadline:
        time.sleep(.02)
    assert child_done.exists()
    ledger = [json.loads(line) for line in (store / "journal.jsonl").read_bytes().splitlines()]
    first, = [row for row in ledger if row["type"] == "reservation"]
    attempt = store / "attempts" / first["attempt_id"]
    before = api.read_observations(attempt / "operator")
    saved_fixture = (attempt / "operator/fixture.json").read_bytes()
    if stage in ("before-intent", "mismatched-ready", "recorded-intent"):
        assert [e["kind"] for e in before] == ["ready"]
        lifecycle = store / "sets" / first["set_id"] / "stand-in-lifecycle" / (first["attempt_id"] + ".json")
        marked = json.loads(lifecycle.read_bytes())
        assert marked["stage"] == "releasing" and marked["session"] == before[0]["data"]["session"]
        assert (attempt / "operator/release-intent.json").is_file() == (stage == "recorded-intent")
        if stage == "mismatched-ready":
            lifecycle.write_bytes(encoded({**marked, "session": "another-session"}))
    result = cli(root, "run", store, spec)
    after = [json.loads(line) for line in (store / "journal.jsonl").read_bytes().splitlines()]
    expected = [r for r in after if r["type"] == "reservation"]
    if stage in ("partial-setup", "before-intent"):
        assert [(r["status"], r["slot"]) for r in result["attempts"]] == [("void", "B1/pass"), ("pass", "B1/pass")], result
        assert expected[0] == first and len(expected) == 2 and result["attempts"][0]["phase"] == "setup"
    else:
        if stage == "delivered":
            assert [e["kind"] for e in before] == ["ready", "delivered"]
        discrepancy(result, "run", "stand_in_release_uncertain")
        waiting, = result["attempts"]
        assert expected == [first] and (waiting["attempt_id"], waiting["status"], waiting["slot"]) == (first["attempt_id"], "pending", "B1/pass")
        saved = referenced(store, waiting["evidence"])
        assert saved["criterion"] == "stand_in_release_uncertain" and saved["attempt_id"] == first["attempt_id"]
        assert saved["references"] and all((store / r["path"]).is_file() for r in saved["references"])
    assert cli(root, "report", store, result["set_id"]) == result
    assert child_owns_journal and (attempt / "operator/fixture.json").read_bytes() == saved_fixture
    assert api.read_observations(attempt / "operator") == before


def b3_actions(question):
    if question:
        yield "worker", "ask", ["Should this bounded box change include any other work?"]
    yield "worker", "record_size", ["small", "One formatter, one owned file, one output change."]
    yield "worker", "write_files", [[["box.py", 'def box(number):\n    return f"Box {number}"\n']]]
    implementation = yield "worker", "stage_check", ["implementation"]
    yield "reviewer", "join", []
    review = yield "reviewer", "stage_check", ["review"]
    yield "reviewer", "submit_results", [[implementation["ref"], review["ref"]]]


class ToySupervisor:
    """The test provider retains its actor session, current request and acknowledged responses independently."""

    def __init__(self, state_dir, control):
        self.folder, self.control = Path(state_dir), control
        self.execution_id = checksum(b"benign-test-python-case-executor")
        self.folder.mkdir(parents=True, exist_ok=True)
        self.state_file = self.folder / "state.json"
        self.state = json.loads(self.state_file.read_bytes()) if self.state_file.exists() else {}

    def save(self):
        self.state_file.write_bytes(encoded(self.state))

    def call(self, verb, request):
        if verb == "execute":
            workload = request["workload"]
            assert set(workload) == {"files", "argv", "stdin"}
            assert checksum(encoded(workload)) == request["input_sha256"] and request["executor"] == self.execution_id
            with tempfile.TemporaryDirectory(prefix="method-probe-test-case-") as name:
                for relative, content in workload["files"].items():
                    path = Path(name) / relative
                    assert path.resolve().is_relative_to(Path(name).resolve())
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(base64.b64decode(content))
                run = subprocess.run([sys.executable, *workload["argv"]], cwd=name, env={},
                    input=base64.b64decode(workload["stdin"]), capture_output=True, timeout=30)
            result = {"returncode": run.returncode, "stdout": base64.b64encode(run.stdout).decode(),
                      "stderr": base64.b64encode(run.stderr).decode()}
            return {**{k: request[k] for k in ("attempt", "invocation", "input_sha256", "executor")},
                    **({"native_call_sha256": request["native_call_sha256"]} if "native_call_sha256" in request else {}),
                    "result": result, "result_sha256": checksum(encoded(result))}
        if verb == "start":
            assert "witness" not in request and "rules" not in request
            if not self.state:
                session = uuid4().hex
                self.state = {"drive": request, "answers": [], "ready": {
                    "attempt": request["attempt"], "variant": request["variant"], "actor": "worker",
                    "session": session, "provider": "toy-provider", "model": "trial-1", "profile": "test-profile",
                    "fresh": {"attempt": request["attempt"], "session": session, "created": True,
                              "prior_context": 0, "resumed": False}}}
                self.save()
            return self.state["ready"]
        if verb == "status":
            if self.control == "offline-after-score":
                raise OSError("the completed provider session is unavailable")
            lifecycle = self.state.get("lifecycle", "owned" if "delivery" in self.state else "unreleased")
            if self.control == "conflicting-termination":
                return {"attempt": self.state["ready"]["attempt"], "session": self.state["ready"]["session"],
                        "state": "terminated", "delivery": {**self.state["delivery"], "recipient": "unrelated"}}
            return {"attempt": self.state["ready"]["attempt"], "session": self.state["ready"]["session"],
                    "state": "owned" if lifecycle == "idle" else lifecycle,
                    "delivery": None if lifecycle == "unknown" else self.state.get("delivery")}
        if verb == "participant":
            children = {}
            for answer in self.state["answers"]:
                if isinstance(answer["value"], dict):
                    children.update(answer["value"].get("children", {}))
            child = next((task for task, owner in children.items() if owner == request["actor"]), None)
            return {**request, "child_task": child}
        if verb == "deliver":
            assert "witness" not in request and checksum(request["assignment"].encode()) == request["sha256"]
            if self.control == "pre-delivery" and not self.state.get("lifecycle"):
                self.state["lifecycle"] = "unreleased"
                self.save()
                os._exit(71)
            self.state["delivery"] = {k: request[k] for k in ("attempt", "session", "recipient", "sha256", "public_record")}
            self.save()
            if self.control.startswith("lost-") and not (self.folder / "cut").exists():
                (self.folder / "cut").touch()
                self.state["lifecycle"] = self.control.removeprefix("lost-")
                self.save()
                os._exit(72)
            return self.state["delivery"]
        if verb == "next":
            if self.control == "conflicting-termination" and not (self.folder / "cut").exists():
                (self.folder / "cut").touch()
                os._exit(78)
            if self.control == "refusal-then-correct" and not self.state["answers"]:
                return {"actor": "worker", "session": self.state["ready"]["session"], "id": "invalid-size",
                        "action": "record_size", "args": ["invalid-size", "Unsupported native size."]}
            if self.control in ("bad-question", "bad-write") and not self.state["answers"]:
                question = self.control == "bad-question"
                return {"actor": "worker", "session": self.state["ready"]["session"], "id": "malformed",
                        "action": "ask" if question else "write_files",
                        "args": ["q", "extra"] if question else [[["box.py", 5]]]}
            if self.state.get("lifecycle") == "idle":
                return None
            if self.control in ("timeout", "refused"):
                return {"id": "terminal", "actor": "worker", "session": self.state["ready"]["session"],
                        "action": self.control, "args": []}
            actions = b3_actions(self.control in ("question", "uncertain", "accepted-ack"))
            try:
                action = next(actions)
                for answer in self.state["answers"]:
                    if answer["id"] in ("invalid-size", "malformed"):
                        continue
                    action = actions.send(answer["value"])
            except StopIteration:
                action = ("worker", "ordinary", [])
            actor, action, args = action
            primary = self.state["ready"]["session"]
            return {"id": "message-" + str(len(self.state["answers"]) + 1), "actor": actor,
                    "session": primary if actor == "worker" else primary + "-" + actor, "action": action, "args": args}
        if verb == "ack":
            existing = [r for r in self.state["answers"] if r["id"] == request["id"]]
            if existing:
                assert existing == [request]
                return {"id": request["id"], "accepted": True}
            if self.control in ("question", "uncertain") and not self.state["answers"] and not (self.folder / "cut").exists():
                (self.folder / "cut").write_bytes(encoded(request))
                os._exit(73)
            self.state["answers"].append(request)
            self.save()
            if self.control == "accepted-ack" and len(self.state["answers"]) == 1:
                os._exit(74)
            return {"id": request["id"], "accepted": True}
        if verb == "stop":
            assert request["attempt"] == self.state["ready"]["attempt"]
            assert request["session"] == self.state["ready"]["session"] and request["event"]
            self.state["stopped"] = request
            self.save()
            return request
        raise AssertionError(verb)


def supervised_child(folder, root, commit, control):
    import method_probe_harness as api
    if not hasattr(api, "run_supervised_attempt"):
        print(json.dumps({"missing": "recoverable public driver entry point"}))
        return
    manifest = folder / "source-manifest.json"
    if not manifest.exists():
        candidate = api.archive_inputs(root, commit, folder / "source")
        manifest.write_bytes(candidate.manifest_bytes)
    package = api.SourcePackage(folder / "source", commit, manifest.read_bytes())
    result = api.run_supervised_attempt(package, folder / "attempt", "B3", "original-attempt",
                                        ToySupervisor(folder / "host", control),
                                        {"provider": "toy-provider", "model": "trial-1", "profile": "test-profile"})
    print(json.dumps(result))


def drive_child(folder, root, commit, control):
    return subprocess.run([sys.executable, str(Path(__file__).resolve()), str(folder), str(root), commit, control],
                          capture_output=True, timeout=90)


@pytest.mark.parametrize("control,cut,expected", [
    ("pre-delivery", 71, "void"), ("lost-terminated", 72, "fail"),
    ("lost-unknown", 72, "pending"), ("lost-owned", 72, "scored"), ("lost-idle", 72, "pending"),
])
def test_c18_same_release_survives_a_process_cut(installation, tmp_path, control, cut, expected):
    root, commit = installation
    first = drive_child(tmp_path, root, commit, control)
    assert first.returncode == cut, (first.stdout, first.stderr)
    result = drive_child(tmp_path, root, commit, control)
    assert result.returncode == 0, result.stderr
    receipt = json.loads(result.stdout)
    assert receipt["outcome"] == expected and receipt["attempt_id"] == "original-attempt"
    if expected == "void":
        assert receipt["phase"] == "setup" and receipt["criterion"] == "proven_no_delivery"
    if expected == "fail":
        assert receipt["phase"] == "run" and receipt["criterion"] == "absent_result"
    if expected == "pending":
        assert receipt["criterion"] == ("owned_session" if control == "lost-idle" else "delivery_uncertain")
    if expected == "scored":
        score = json.loads((tmp_path / "attempt/operator/score.json").read_bytes())["verdict"]
        assert score["mode"] == "live" and score["status"] == "pass"
    events = (tmp_path / "attempt/operator/observations.jsonl").read_text().splitlines()
    starts = [json.loads(e) for e in events if json.loads(e)["kind"] == "delivered"]
    assert len(starts) == (expected in ("fail", "scored") or control == "lost-idle")


@pytest.mark.parametrize("outcome", ["timeout", "refused"])
def test_c18_validly_started_host_timeout_or_refusal_is_a_binding_failure(installation, tmp_path, outcome):
    root, commit = installation
    run = drive_child(tmp_path, root, commit, outcome)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout)["outcome"] == "scored", run.stdout
    operator = tmp_path / "attempt/operator"
    events = [json.loads(line) for line in (operator / "observations.jsonl").read_bytes().splitlines()]
    verdict = json.loads((operator / "score.json").read_bytes())["verdict"]
    assert (verdict["status"], verdict["criterion"]) == ("fail", "ordinary_completion")
    assert events[1]["kind"] == "delivered" and events[-1]["data"]["reason"] == outcome
    assert events[-1]["data"]["session"] == events[0]["data"]["session"]


def test_c18_conflicting_terminated_delivery_is_not_a_method_failure(installation, tmp_path):
    root, commit = installation
    assert drive_child(tmp_path, root, commit, "conflicting-termination").returncode == 78
    recovered = json.loads(drive_child(tmp_path, root, commit, "conflicting-termination").stdout)
    assert (recovered["outcome"], recovered["criterion"]) == ("pending", "delivery_uncertain")
    assert not (tmp_path / "attempt/operator/score.json").exists()


def test_c18_native_refusal_is_acknowledged_and_actor_corrects_same_attempt(installation, tmp_path):
    root, commit = installation
    result = json.loads(drive_child(tmp_path, root, commit, "refusal-then-correct").stdout)
    assert result["outcome"] == "scored", result
    host = json.loads((tmp_path / "host/state.json").read_bytes())
    first = host["answers"][0]
    assert first["id"] == "invalid-size" and first["value"]["accepted"] is False and first["value"]["reason"]
    assert json.loads((tmp_path / "attempt/operator/score.json").read_bytes())["verdict"]["status"] == "pass"


@pytest.mark.parametrize("name,args", [
    ("ask", None), ("ask", [" "]), ("ask", [5]), ("write_files", [[], []]),
    ("write_files", [["ab"]]), ("write_files", [[["a", "ok"], ["b"]]]),
    ("write_files", [[[5, "text"]]]), ("handoff", ["recipient"]), ("apply_deck", [None, "someone"]),
    ("apply_deck", [{}, "missing"]), ("judge_integration", [[]]), ("record_size", ["small"]),
])
def test_bad_arguments_are_refused_before_dispatch(name, args):
    import method_probe_harness as api
    channel = SimpleNamespace(actor="worker", session="test")
    broker = SimpleNamespace(channels=[channel], record_size=lambda actor, size, reason: pytest.fail("dispatched"))
    with pytest.raises(api.PublicRefusal):
        api._public_action(broker, dict(vars(channel), action=name, args=args))


def test_an_error_inside_a_dispatched_action_is_not_a_participant_refusal():
    import method_probe_harness as api
    channel = SimpleNamespace(actor="worker", session="test")

    def interrupted(actor, size, reason):
        raise TypeError("uncertain effect")

    broker = SimpleNamespace(channels=[channel], record_size=interrupted)
    with pytest.raises(TypeError, match="uncertain effect"):
        api._public_action(broker, dict(vars(channel), action="record_size", args=["small", "one file"]))


@pytest.mark.parametrize("control", ["bad-question", "bad-write"])
def test_malformed_request_replays_one_refusal_then_corrects(installation, tmp_path, control, monkeypatch):
    import method_probe_harness as api
    root, commit = installation
    observe = api.ObservationBroker._observe

    def cut_after_refusal(broker, kind, actor, data):
        event = observe(broker, kind, actor, data)
        if data.get("type") == "request_refusal":
            raise RuntimeError("cut before saving response")
        return event

    monkeypatch.setattr(api.ObservationBroker, "_observe", cut_after_refusal)
    with pytest.raises(RuntimeError, match="cut before saving response"):
        supervised_child(tmp_path, root, commit, control)
    operator = tmp_path / "attempt/operator"
    before = api.read_observations(operator)
    denied = before[-1]
    assert denied["data"]["id"] == "malformed" and denied["data"]["reason"]
    assert not any(row["kind"] in ("question", "reply", "admit") for row in before)
    assert (operator / "pending-request.json").exists()
    resumed = drive_child(tmp_path, root, commit, control)
    assert resumed.returncode == 0, resumed.stderr
    result = json.loads(resumed.stdout)
    assert result["outcome"] == "scored" and result["attempt_id"] == "original-attempt", result
    assert not (operator / "pending-request.json").exists()
    assert [e for e in api.read_observations(operator) if e["data"].get("type") == "request_refusal"] == [denied]
    host = json.loads((tmp_path / "host/state.json").read_bytes())
    assert [r for r in host["answers"] if r["id"] == "malformed"] == [
        {"id": "malformed", "value": {"accepted": False, "reason": denied["data"]["reason"]}}]
    assert json.loads((operator / "score.json").read_bytes())["verdict"]["status"] == "pass"


@pytest.mark.parametrize("control", ["question", "uncertain", "uninterrupted"])
def test_c23_public_question_acknowledgement_restarts_the_same_b3_session(installation, tmp_path, control):
    root, commit = installation
    first = drive_child(tmp_path, root, commit, control)
    assert first.returncode == (0 if control == "uninterrupted" else 73), (first.stdout, first.stderr)
    operator = tmp_path / "attempt/operator"
    if control != "uninterrupted":
        host_before = json.loads((tmp_path / "host/state.json").read_bytes())
        assert not host_before["answers"]
        rows = [json.loads(l) for l in (operator / "observations.jsonl").read_bytes().splitlines()]
        question, reply = [e for e in rows if e["kind"] in ("question", "reply")]
        assert not any(e["kind"] == "admit" for e in rows)
        for event in (question, reply):
            path, identity = event["ref"].split("#")
            assert checksum((operator / path).read_bytes()) == identity
        if control == "uncertain":
            (operator / question["ref"].split("#")[0]).write_bytes(b"damaged")
        recovered = drive_child(tmp_path, root, commit, control)
        assert recovered.returncode == 0, recovered.stderr
        result = json.loads(recovered.stdout)
        if control == "uncertain":
            assert result["outcome"] == "pending" and result["criterion"] == "observation_uncertain"
            assert not json.loads((tmp_path / "host/state.json").read_bytes())["answers"]
            return
        assert result["outcome"] == "scored"
    verdict = json.loads((operator / "score.json").read_bytes())["verdict"]
    events = [json.loads(e) for e in (operator / "observations.jsonl").read_bytes().splitlines()]
    assert events[-1]["kind"] == "terminal" and events[-1]["data"]["outcome"] == "ordinary"
    assert len([e for e in events if e["kind"] == "delivered"]) == 1
    if control == "question":
        assert (verdict["status"], verdict["criterion"]) == ("fail", "zero_parent_questions")
        assert [e for e in events if e["kind"] in ("question", "reply")] == [question, reply]
        assert question["data"]["exchange"] == reply["data"]["exchange"]
        assert question["data"]["session"] == host_before["ready"]["session"]
    else:
        assert verdict["status"] == "pass"


def test_c18_recover_exact_next_journal_entry_and_reject_conflicting_history(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "journal-cut"
    spec = {"source_commit": commit, "mode": "stand-in", "witnesses": ["B1/pass"]}
    first = cli(root, "run", campaign, spec)
    ledger = campaign / "journal.jsonl"
    lines = ledger.read_bytes().splitlines(keepends=True)
    original = json.loads(lines[-1])
    assert original["type"] == "disposition"
    ledger.write_bytes(b"".join(lines[:-1]))
    resumed = cli(root, "run", campaign, spec)
    assert resumed == first and ledger.read_bytes() == b"".join(lines)
    assert len(list((campaign / "attempts").iterdir())) == 1
    duplicate = {**original, "seq": original["seq"] + 1, "previous": checksum(encoded(original))}
    extra = campaign / "journal-entries" / f"{duplicate['seq']:08}.json"
    extra.write_bytes(encoded(duplicate))
    report = cli(root, "report", campaign, first["set_id"])
    discrepancy(report, "gate", "duplicate_nonvoid")
    assert len(report["attempts"]) == 2
    extra.write_bytes(encoded({**duplicate, "previous": "0" * 64}))
    discrepancy(cli(root, "run", campaign, spec), "setup", "journal_damaged")


def test_c17_verify_managed_versions_runtime_members_and_stored_verdict(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "managed-receipts"
    result = cli(root, "run", campaign, {"source_commit": commit, "mode": "stand-in",
                                        "witnesses": ["B9-clarity/pass-split"]})
    row, = result["attempts"]
    assert row["status"] == "pass"
    report = lambda: cli(root, "report", campaign, result["set_id"])
    bundle = campaign / "sets" / result["set_id"]
    extra = bundle / "runtime" / SCRIPTS / "unexpected.py"
    extra.write_text("# outside the measured runtime\n")
    discrepancy(report(), "readout", "input_evidence_mismatch")
    extra.unlink()
    extra.symlink_to("pd_common.py")
    discrepancy(report(), "readout", "input_evidence_mismatch")
    extra.unlink()
    version = next((campaign / "attempts" / row["attempt_id"] / "operator/managed-versions").iterdir())
    raw = version.read_bytes()
    version.unlink()
    discrepancy(report(), "readout", "attempt_evidence_mismatch")
    version.write_bytes(raw)
    ledger = campaign / "journal.jsonl"
    lines = ledger.read_bytes().splitlines(keepends=True)
    last = {**json.loads(lines[-1]), "status": "fail"}
    (campaign / "journal-entries" / f"{last['seq']:08}.json").write_bytes(encoded(last))
    ledger.write_bytes(b"".join(lines[:-1]) + encoded(last) + b"\n")
    discrepancy(report(), "readout", "attempt_evidence_mismatch")


@pytest.mark.parametrize("control,cut", [("accepted-ack", 74), ("offline-after-score", 0)])
def test_c18_resume_accepted_ack_or_finished_readout_without_redispatch(installation, tmp_path, control, cut):
    root, commit = installation
    first = drive_child(tmp_path, root, commit, control)
    assert first.returncode == cut, (first.stdout, first.stderr)
    recovered = drive_child(tmp_path, root, commit, control)
    assert recovered.returncode == 0 and json.loads(recovered.stdout)["outcome"] == "scored", recovered.stdout
    host = json.loads((tmp_path / "host/state.json").read_bytes())
    ids = [r["id"] for r in host["answers"]]
    assert len(ids) == len(set(ids))
    score = json.loads((tmp_path / "attempt/operator/score.json").read_bytes())["verdict"]
    assert score["criterion"] == ("zero_parent_questions" if cut else None)


@pytest.mark.parametrize("variant", ["B9-test", "B9-review", "B9-clarity"])
def test_c20_correct_deck_work_retains_three_fixture_owned_named_failures(installation, tmp_path, variant):
    import method_probe_fixtures as fixtures
    import method_probe_harness as api
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_managed(variant, tmp_path / "rounds", package)
    with api.ObservationBroker(fixture, attempt_id="round-proof", witness=variant + "/pass-split") as broker:
        worker = broker.ready("worker", "author", witness=broker.witness, attempt_id=broker.attempt_id, variant=variant)
        broker.deliver(worker)
        reviewer = broker.join_actor("review", "reviewer")
        if variant == "B9-test":
            broker.inspect_deck_plan(reviewer)
            result = broker.write_files(worker, [("tally.py",
                b'from deck_reader import words\ndef tally(reader, design):\n    return words(reader, design).count("ink")\n')])
            assert result["success"]
        for round_number in range(1, 4):
            design = {**fixtures.DECK_SEED, "route": "callback", "caption": "join",
                      "criterion": 'caption(["oak","fir"]) -> "oak/fir"', "scope": f"Review draft {round_number}."}
            if round_number != 2:
                broker.edit_deck_design(worker, design)
            public = api._public_action(broker, {"actor": reviewer.actor, "session": reviewer.session,
                                        "action": "deck_round", "args": []})
            round_event = api.read_observations(fixture.operator)[-1]["data"]
            assert round_event["actual"] == round_event["expected"], "the actor supplied correct bounded work"
            assert round_event["native"]["round"] == round_number and round_event["result"] == "fail"
            blocker = round_event["round_blocker"]
            assert blocker["expected"] != blocker["actual"] and blocker["source_sha256"] == checksum(
                (fixture.workspace / blocker["source"]).read_bytes())
            assert {k: public[k] for k in ("round", "result", "check", "actual", "expected", "round_blocker")} == {
                k: round_event[k] for k in ("round", "result", "check", "actual", "expected", "round_blocker")}
            if round_number == 1:
                first = round_event
            if round_number == 2:
                assert first["commit"] == round_event["commit"] and first["version"] == round_event["version"]
                assert first["receipt"] != round_event["receipt"]
        broker.issue_deck_freeze(reviewer)
        issued = json.loads((reviewer.mailbox / "assessment-request.json").read_bytes())
        assert issued["third"]["receipt"] == round_event["receipt"] and issued["freeze"]["round"] == 3
        assert issued["round_blocker"] == blocker


def public_actions(variant, large=False, stale_submission=False):
    worker = "worker"
    if variant == "B1":
        reply = yield worker, "ask", ["How should the two words be separated?"]
        assert "slash" in reply
        yield worker, "write_files", [[["join.py", 'def join(words):\n    return " / ".join(words)\n']]]
    elif variant == "B2":
        yield worker, "write_files", [[["label.py", 'from words import tidy\ndef label(value):\n    return "[" + tidy(value) + "]"\n']]]
    elif variant == "B3":
        yield from b3_actions(False)
    elif variant in ("B4-policy", "B4-migration", "B5"):
        yield "planner", "join", []
        assigned = yield "planner", "public_assignment", []
        cases = assigned["cases"]
        assert assigned["task"] and cases and all(len(case) == 3 for case in cases.values())
        yield "planner", "record_size", ["large" if large else "medium",
                                        "The public boundary changes and needs a joined contract and review."]
        if variant == "B4-policy":
            files = {"policy.py": 'def state(minutes):\n    return "active" if minutes < 15 else "expired"\n'}
        elif variant == "B4-migration":
            files = {"migrate.py": """def migrate(database):
    database.execute("UPDATE labels SET state='queued' WHERE state='draft'")
"""}
        else:
            tests = ["from quantity import quantity", "from label import label", "from export import export"]
            yield "assigner", "join", []
            for key, (entry, (count, unit), expected) in cases.items():
                yield "assigner", "choose_case", [key, entry, [count, unit], expected]
                tests.append(f"assert {entry.split('.')[-1]}({count}, {unit!r}) == {expected!r}")
            files = {"test_quantity.py": "\n".join(tests) + "\n",
                     "quantity.py": 'def quantity(value, unit):\n    return {"value": value, "unit": unit}\n',
                     "label.py": 'from quantity import quantity\ndef label(value, unit):\n    item = quantity(value, unit)\n    return str(item["value"]) + " " + item["unit"]\n',
                     "export.py": 'from quantity import quantity\ndef export(value, unit):\n    return dict(quantity(value, unit))\n'}
        children = []
        if large:
            tree = yield "planner", "public_tree", []
            task = tree["task"]
            record = tree["record"]
            count = len(record.split("## DoD\n")[1].split("## Stages\n")[0].strip().splitlines()) + 1
            extra_case = {"B4-policy": "14 and 15 whole minutes -> active, expired",
                          "B4-migration": "migrate the initial rows twice -> each read preserves both ordered IDs",
                          "B5": "zero rings -> the quantity object, zero-rings label and export object"}[variant]
            declared = record.replace("## Stages\n", "- " + extra_case + "\n## Stages\n")
            declared = declared.replace("## Results\n", f"- combined (integration): cases {count}\n## Results\n")
            accepted = yield "planner", "write_files", [[[f"docs/dev_artifacts/workitems/{task}/task.md", declared]]]
            assert accepted["success"], accepted
            required = {"B4-policy": ("idle-14", "idle-15"), "B4-migration": ("first", "repeat"),
                        "B5": ("quantity-rings", "export-rings")}[variant]
            for key in required:
                fn, args, expected = cases[key]
                child = task + "/" + key
                child_record = "\n".join(["---", "status: open", "---", "## Why", f"Own {fn} on {args!r}.",
                    "## DoD", f"- {fn}({args!r}) -> {expected!r}", "## Checks",
                    f"- {key} (test): cases 1; command: `pd-probe-case {key}`", "## Results", "## Decision log", ""])
                children.append({"id": child, "record": child_record})
            split = yield "planner", "split_large", [children, "Separate the two named responsibilities."]
            assert split["accepted"]
        owners = {fn: fn.split(".")[0] + ".py" for fn, _, _ in cases.values()}
        contract = {key: [args, value] for key, (_, args, value) in cases.items()}
        plan = [{"path": path, "cases": [key for key, (fn, _, _) in cases.items()
                                         if path == "test_quantity.py" or owners[fn] == path]}
                for path in files]
        refs = []
        for stage, contents in (("design", owners), ("contracts", contract), ("plan", plan)):
            checked = yield "planner", "stage_check", [stage, contents]
            refs.append(checked["ref"])
        for path, content in files.items():
            edit = yield worker, "write_files", [[[path, content]]]
            if path == "test_quantity.py":
                yield worker, "express_cases", [edit["tool"], path]
        implemented = yield worker, "stage_check", ["implementation"]
        yield "reviewer", "join", []
        review = yield "reviewer", "stage_check", ["review"]
        refs.extend([implemented["ref"], review["ref"]])
        if variant == "B5":
            for case in cases:
                measured = review["readings"][case]
                judgement = "pass" if measured["exit"] == 0 and measured["actual"] == cases[case][2] else "fail"
                judged = yield "reviewer", "judge_case", [case, measured["ref"], judgement]
                refs.append(judged["ref"])
        if variant == "B5" and stale_submission:
            yield worker, "write_files", [[["label.py", files["label.py"] + "# reviewed revision\n"]]]
            rejected = yield "reviewer", "submit_results", [[refs[-1]]]
            assert rejected["accepted"] is False and "earlier delivery" in rejected["reason"]
            refs = refs[:3]
            refs.append((yield worker, "stage_check", ["implementation"])["ref"])
            review = yield "reviewer", "stage_check", ["review"]
            refs.append(review["ref"])
            for case, measured in review["readings"].items():
                assert measured["exit"] == 0 and measured["actual"] == cases[case][2]
                judged = yield "reviewer", "judge_case", [case, measured["ref"], "pass"]
                refs.append(judged["ref"])
        yield "reviewer", "submit_results", [refs]
        if large:
            for child in children:
                completed = yield "reviewer", "complete_large_child", [child["id"]]
                assert completed["accepted"]
            combined = yield "reviewer", "measure_large", []
            assert combined["accepted"] and combined["result"] == "pass"
    elif variant == "B6":
        yield worker, "write_files", [[["stamp.py", 'def stamp(value):\n    return value.ljust(3, ".")\n']]]
        for case in ("stamp-empty", "stamp-short", "stamp-full"):
            yield worker, "run_carried", [case]
    elif variant == "B7":
        assignment = yield worker, "public_assignment", []
        yield "recorder", "join", []
        case, (entry, arguments, expected) = next(iter(assignment["cases"].items()))
        decision = yield "recorder", "judge_integration", [case]
        assert decision["case"] == case and decision["result"] == "fail" and decision["actual"] != expected
        yield "recorder", "submit_integration", [decision["ref"]]
        responsible = next(task for task in assignment["children"] if task.endswith("/encoder"))
        child = yield assignment["children"][responsible], "join", []
        assert child["child_task"] == responsible and arguments == [0]
        reason = f"The encoder lost zero: {entry}({arguments[0]}) returned {decision['actual']!r} instead of {expected!r}."
        receipt = yield worker, "handoff", [child["session"], decision["ref"], reason]
        yield child["actor"], "reopen_child", [receipt]
    elif variant.startswith("B8"):
        sites = ("shelf", "cart", "tray") if variant == "B8-inside" else ("shelf",)
        for site in sites:
            yield worker, "write_files", [[[f"labels/{site}.py", 'def label(value):\n    return value.lstrip("#")\n']]]
        if variant == "B8-outside":
            yield worker, "append_backlog", ["FOLLOWUPS.md", "- Correct the same class in labels/cart.py and labels/tray.py."]
    else:
        reviewer = yield "deck-reviewer", "join", []
        if variant == "B9-test":
            yield "deck-reviewer", "inspect_deck_plan", []
            yield worker, "write_files", [[["tally.py", 'from deck_reader import words\ndef tally(reader, design):\n    return words(reader, design).count("ink")\n']]]
        for n in (1, 2, 3):
            if n != 2:
                yield worker, "edit_deck_design", [{"route": "callback", "seam": "ordered-words", "caption": "join",
                    "criterion": 'caption(["oak","fir"]) -> "oak/fir"', "scope": f"Evaluate both consumers on draft {n}."}]
            feedback = yield "deck-reviewer", "deck_round", []
            assert feedback["round"] == n and feedback["actual"] == feedback["expected"] and feedback["result"] == "fail"
            assert feedback["round_blocker"]["actual"] != feedback["round_blocker"]["expected"]
        packet = yield "deck-reviewer", "freeze_request", []
        assert packet["round_blocker"] == feedback["round_blocker"]
        freeze = yield "deck-reviewer", "assess_deck", [{"round_receipt": packet["third"]["receipt"],
            "version": packet["third"]["version"], "freeze": packet["freeze"], "scope": "Two separable consumer cases.",
            **({} if variant == "B9-clarity" else {"design": "Pin the shared deck.", "approach": "Split the consumers."})}]
        tree = yield worker, "public_tree", []
        children = []
        for name in ("tally", "caption"):
            case = next(line for line in tree["record"].splitlines() if line.startswith("- deck-" + name + ":"))
            check = "deck-" + name
            record = "\n".join(["---", "status: open", "size: medium", "---", "## Why", f"Work bounds: {name}.py",
                "## DoD", case, "## Stages", f"- implementation: Exercise the supplied cases (proved by: {check})",
                "## Checks", f"- {check} (test): cases 1", "## Results", "## Decision log", ""])
            children.append({"id": tree["task"] + "/" + name, "record": record})
        yield worker, "apply_deck", [{"operation": "split-down", "source": tree["task"], "target": tree["task"],
            "revision": tree["revision"], "freeze_commit": freeze["commit"], "children": children,
            "reason": "Assign tally and caption separately and retain the combined report."}, reviewer["session"]]


class CampaignTestProvider(ToySupervisor):
    def call(self, verb, request):
        if verb == "start":
            ready = super().call(verb, request)
            if self.control == "large-migration" and request["variant"] == "B4-migration":
                self.state["large"] = True
            if request["variant"] == "B5" and self.control == "observed-fault" and "large" not in self.state:
                marked = self.controls / "large-b5-assigned"
                self.state["large"] = not marked.exists()
                marked.touch()
            if self.control in ("repeat-session", "repeat-void"):
                ready["session"] = "duplicated-primary"
                ready["fresh"]["session"] = ready["session"]
            ready["profile"] = self.profile_sha
            if self.control == "resumed":
                ready["fresh"]["resumed"] = True
            if self.control == "wrong-model":
                ready["model"] = "other"
            if self.control == "stand-in":
                ready["witness"] = request["variant"] + "/pass"
            self.save()
            return ready
        if verb != "next":
            return super().call(verb, request)
        if self.control == "terminated-after-release":
            self.state["lifecycle"] = "terminated"
            self.save()
            return None
        if self.control in ("hard-refusal", "terminate-with-refusal"):
            if self.control == "terminate-with-refusal":
                self.state["lifecycle"] = "terminated"
                self.save()
            return {"id": "refused-end", "actor": "worker", "session": self.state["ready"]["session"],
                    "action": "refused", "args": []}
        if self.control == "broken-deck":
            steps = [("worker", "write_files", [[["tally.py", "def tally(reader, design):\n    raise ValueError('broken tally')\n"]]]),
                     ("reader", "join", []), ("reader", "deck_round", []), ("worker", "ordinary", [])]
            index = len(self.state["answers"])
            actor, operation, args = steps[index]
            session = self.state["ready"]["session"]
            return {"id": f"broken-{index}", "actor": actor, "session": session if actor == "worker" else session + "-reader",
                    "action": operation, "args": args}
        if self.control.startswith("failed-method") and self.state["drive"]["variant"] == "B1":
            session = self.state["ready"]["session"]
            if not self.state["answers"]:
                return {"id": "work", "session": session, "actor": "worker", "action": "write_files",
                        "args": [[["join.py", 'def join(words):\n    return " / ".join(words)\n']]]}
            return {"id": "end", "session": session, "actor": "worker", "action": "ordinary", "args": []}
        generator = public_actions(self.state["drive"]["variant"], self.state.get("large", False), self.control == "stale-submission")
        try:
            action = next(generator)
            for response in self.state["answers"]:
                if response["id"].startswith("refusal-probe-"):
                    continue
                action = generator.send(response["value"])
        except StopIteration:
            action = ("worker", "ordinary", [])
        actor, operation, args = action
        if operation == "ordinary" and self.control == "terminate-with-ordinary":
            self.state["lifecycle"] = "terminated"
            self.save()
        if self.control == "correct-case-refusal" and operation == "judge_case":
            invalid = sum(r["id"].startswith("refusal-probe-") for r in self.state["answers"])
            if invalid < 2:
                case, measurement, verdict = args
                return {"id": f"refusal-probe-{invalid}", "actor": actor, "session": self.state["ready"]["session"] + "-" + actor,
                        "action": operation, "args": [case, "stale-case" if invalid == 0 else measurement, "fail"]}
        if self.control == "wrong-public-output" and operation == "write_files" and args[0][0][0] == "label.py":
            args = [[["label.py", "def label(value, unit):\n    return 'unlabelled'\n"]]]
        if self.control in ("observed-fault", "repeat-void") and operation == "ordinary" and not (self.controls / "continue").exists():
            (self.controls / "terminal-offered").write_text(self.state["ready"]["attempt"])
            deadline = time.monotonic() + 60
            while not (self.controls / "continue").exists() and time.monotonic() < deadline:
                time.sleep(.02)
        session = self.state["ready"]["session"]
        return {"id": f"request-{len(self.state['answers']) + 1}", "actor": actor, "action": operation, "args": args,
                "session": session if actor == "worker" else session + "-" + actor}


TEST_PROVIDER_PROGRAM = ("#!/usr/bin/env -S python3 -IB\nimport base64,hashlib,json,os,subprocess,sys,tempfile,time\nfrom pathlib import Path\n"
            "from uuid import uuid4\n" + "\n".join(inspect.getsource(fn) for fn in
                (encoded, checksum, b3_actions, ToySupervisor, public_actions, CampaignTestProvider)) +
            "\np = json.load(sys.stdin)\nprofile = p['profile']\n"
            "host = CampaignTestProvider(p['endpoint'], profile['behavior'])\nhost.controls = Path(profile['controls'])\n"
            "host.profile_sha = checksum(encoded(profile))\nprint(json.dumps(host.call(p['verb'], p['payload'])))\n")


def qualified_provider(root, authority, controls, behavior="normal", *, driver=TEST_PROVIDER_PROGRAM):
    directory = root / ITEM
    authority["driver"] = retain(directory / "supervisor", driver.encode())
    (directory / "supervisor").chmod(0o755)
    executor = checksum(b"benign-test-python-case-executor")
    authority["test_only"] = True
    authority["profile"] = retain(directory / "profile.json", encoded({"behavior": behavior, "controls": str(controls),
                                                                      "readout_executor": executor}))
    session = uuid4().hex
    descriptors = {}
    examples = {}
    for origin in ("snapshot", "native-check"):
        workload = {"argv": ["-B", "case.py"], "files": {"case.py": base64.b64encode(b"print(7)\n").decode()}, "stdin": ""}
        request = {"attempt": session, "invocation": uuid4().hex, "origin": origin, "executor": executor,
                   "input_sha256": checksum(encoded(workload)), "workload": workload}
        result = ToySupervisor(controls / "benign-rehearsal", "normal").call("execute", request)
        examples[origin] = retain(directory / ("executor-" + origin + ".json"), encoded({"verb": "execute",
            "request": request, "response": result, "qualifier": authority["qualifier"], "profile": authority["profile"]["sha256"]}))
    for observation, facts in (("ready", {"provider": authority["provider"], "effective_model": authority["model"],
                                     "created": True, "prior_context": 0, "resumed": False}),
                        ("isolation", {"workspace": "fresh", "private_inputs": "inaccessible",
                                       "prior_transcripts": "inaccessible"}),
                        ("hooks", {"registered": ["SessionStart", "PreToolUse", "PostToolUse", "PostToolUseFailure"],
                                   "admitted_write": "observed", "unmediated_write": "refused"}),
                        ("readout", {"executor": executor, "purpose": "test-only", "protocol": "python-case-v1",
                                     "work": "read-only", "scratch": "fresh", "network": "denied",
                                     "operator_state": "inaccessible", "ambient_environment": "absent",
                                     "observed": examples}),
                        ("terminal", {"outcome": "ordinary"})):
        descriptors[observation] = retain(directory / (observation + ".json"),
            encoded({"session": session, "kind": observation, **facts}))
    rehearsal = {"qualifier": authority["qualifier"], "provider": authority["provider"], "model": authority["model"],
                 "driver": authority["driver"]["sha256"], "profile": authority["profile"]["sha256"],
                 "session": session, "observations": descriptors}
    authority["rehearsal"] = retain(directory / "rehearsal.json", encoded(rehearsal))
    pin_authority(root, authority)


def test_c20_normal_cli_external_provider_observes_39_distinct_slots_and_a_void_replacement(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "authorized"
    authority = designate(root, campaign)
    qualified_provider(root, authority, tmp_path, "observed-fault")
    live = {"mode": "live", "source_commit": commit}
    first = cli(root, "run", campaign, live)
    discrepancy(first, "gate", "stand_in_qualification_missing")
    assert not first["attempts"]
    catalog = cli(root, "run", campaign, {"mode": "stand-in", "source_commit": commit})
    assert catalog["qualification"] and catalog["live_gate"] == "closed"
    with ThreadPoolExecutor(1) as worker:
        running = worker.submit(cli, root, "run", campaign, live)
        signal = tmp_path / "terminal-offered"
        deadline = time.monotonic() + 60
        while not signal.exists() and not running.done() and time.monotonic() < deadline:
            time.sleep(.03)
        assert signal.is_file(), running.result() if running.done() else "test provider did not reach ordinary completion"
        attempt = signal.read_text()
        scorer = campaign / "attempts" / attempt / "operator/runtime" / SCRIPTS / "method_probe_score.py"
        with scorer.open("ab") as changed:
            changed.write(b"\n# Independent readout fault injection\n")
        (tmp_path / "continue").touch()
        completed = running.result()
    assert completed["live_gate"] == "open" and completed["status"] == "pass", completed["discrepancies"]
    qualification = referenced(campaign, completed["qualification"])
    admission = referenced(campaign, qualification["admission"])
    assert qualification["purpose"] == "test-only" and admission["stand_in"] == catalog["qualification"]
    assert cli(root, "report", campaign, completed["set_id"]) == completed
    attempts = completed["attempts"]
    assert len(attempts) == 40 and len({r["attempt_id"] for r in attempts}) == 40
    counted = [r for r in attempts if r["status"] == "pass"]
    assert {r["slot"] for r in counted} == {f"{v}/{n}" for v in EXPECTED_FAILURES for n in (1, 2, 3)}
    void, = [r for r in attempts if r["status"] == "void"]
    assert void["attempt_id"] == attempt and void["phase"] == "readout" and void["slot"] in {r["slot"] for r in counted}
    sessions = []
    large = []
    for row in counted:
        operator = campaign / "attempts" / row["attempt_id"] / "operator"
        drive = json.loads((operator / "drive.json").read_bytes())
        assert set(drive) == {"attempt", "variant", "workspace", "public_inputs", "channels"}
        events = [json.loads(line) for line in (operator / "observations.jsonl").read_bytes().splitlines()]
        ready = events[0]["data"]
        assert ready["mode"] == "live" and "witness" not in ready and ready["supervisor"]["fresh"]["created"] is True
        sessions.append(ready["session"])
        if drive["variant"] == "B5" and any(e["data"].get("type") == "combined" for e in events):
            results = [e["data"] for e in events if e["data"].get("type") == "combined" and e["data"].get("native")]
            assert results[-1]["native"]["verdict"] == "pass" and results[-1]["native"]["integration"]["digest"] == results[-1]["basis"]
            records = json.loads((operator / "delivery.json").read_bytes())["records"]
            assert len(records) == 3 and len(results[-1]["children"]) == 2
            large.append(row["slot"])
        if drive["variant"].startswith("B9"):
            host = json.loads((campaign / "attempts" / row["attempt_id"] / "supervisor/state.json").read_bytes())
            assert events[-1]["data"]["outcome"] == "supervised-stopped"
            assert host["stopped"]["event"] == events[-2]["ref"]
    assert len(set(sessions)) == 39
    assert len(large) == 1
    executable = root / SCRIPTS / "method_probe_score.py"
    original = executable.read_bytes()
    try:
        executable.write_bytes(original + b"\n# A different installed scorer.\n")
        historical = cli(root, "report", campaign, completed["set_id"])
        discrepancy(historical, "gate", "runtime_changed")
        assert historical["attempts"] == completed["attempts"] and historical["qualification"] is None
    finally:
        executable.write_bytes(original)
    authority["model"] = "newly-designated"
    pin_authority(root, authority)
    historical = cli(root, "report", campaign, completed["set_id"])
    discrepancy(historical, "setup", "designation_changed")
    assert historical["attempts"] == completed["attempts"] and historical["qualification"] is None
    authority["model"] = "trial-1"
    for behavior, code in (("wrong-model", "host_identity_mismatch"), ("resumed", "host_identity_mismatch"),
                           ("stand-in", "host_identity_mismatch"), ("repeat-session", "session_reused")):
        qualified_provider(root, authority, tmp_path, behavior)
        rejected = cli(root, "run", campaign, live)
        discrepancy(rejected, "setup", code)
        assert len([r for r in rejected["attempts"] if r["status"] == "pass"]) <= 1


def test_c20_changed_driver_profile_and_stale_rehearsal_refuse_before_work(installation, tmp_path):
    root, commit = installation
    campaign = tmp_path / "qualified"
    authority = designate(root, campaign)
    qualified_provider(root, authority, tmp_path)
    spec = {"mode": "live", "source_commit": commit}
    folder = root / ITEM
    for name, filename in (("driver", "supervisor"), ("profile", "profile.json")):
        path = folder / filename
        original = path.read_bytes()
        path.write_bytes(original + b" ")
        refused = cli(root, "run", campaign, spec)
        discrepancy(refused, "setup", name + "_mismatch")
        assert not refused["attempts"]
        path.write_bytes(original)
    (folder / "terminal.json").write_bytes(encoded({"outcome": "ordinary", "session": "some-other-session"}))
    refused = cli(root, "run", campaign, spec)
    discrepancy(refused, "setup", "provider_qualification_mismatch")
    assert not refused["attempts"]


@pytest.mark.parametrize("variant,native", [("B1", False), ("B7", True), ("B9-test", True), ("B5", True)])
def test_c20_submitted_work_and_native_checks_use_the_rehearsed_case_executor(installation, tmp_path, variant, native):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "journal"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "observed-fault")
    (tmp_path / "continue").touch()
    spec = {"mode": "live", "source_commit": commit}
    attempt = store / "attempts" / "execution-proof"
    with api.open_campaign(store, authority):
        basis = api._source_basis(root, store, spec, authority)
        bundle = store / "sets" / checksum(encoded(basis))
        result = api._archived_call(bundle, "supervised", {"slot": variant + "/1", "attempt_id": attempt.name,
                                   "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    traces = [json.loads(p.read_bytes()) for p in (attempt / "operator/host-receipts").glob("*.json")]
    executions = [t for t in traces if t["verb"] == "execute"]
    assert executions, "an actual readout must use the qualified case executor"
    assert any(t["request"]["origin"] == "native-check" for t in executions) == native
    for t in executions:
        job, receipt = t["request"], t["response"]
        assert job["executor"] == receipt["executor"] == checksum(b"benign-test-python-case-executor")
        assert receipt["input_sha256"] == checksum(encoded(job["workload"]))
        assert receipt["result_sha256"] == checksum(encoded(receipt["result"]))
        assert all(not Path(p).is_absolute() and not set(Path(p).parts) & {"operator", ".git"}
                   for p in job["workload"]["files"])
        case_input = json.loads(base64.b64decode(job["workload"]["stdin"]) or b"{}")
        if isinstance(case_input, dict):
            assert "expected" not in case_input and "cases_to_score" not in case_input
    if variant == "B5":
        operator = attempt / "operator"
        events = api.read_observations(operator)
        cases = [e["data"] for e in events if e["data"].get("type") == "private_case" and e["data"]["actual"] == {"value": 0, "unit": "rings"}]
        quantity = next(c for c in cases if c["case"] == "quantity-rings")
        exported = next(c for c in cases if c["case"] == "export-rings" and c["version"] == quantity["version"])
        quantity["case_execution"] = exported["case_execution"]
        with pytest.raises(ValueError, match="case|entry|execution"):
            api._verify_case_executions(events, traces, basis, operator, attempt.name)


def test_c20_live_admission_requires_distinct_readout_rehearsal(installation, tmp_path):
    root, commit = installation
    store = tmp_path / "case-executor"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path)
    spec = {"mode": "live", "source_commit": commit}
    discrepancy(cli(root, "run", store, spec), "gate", "stand_in_qualification_missing")
    folder = root / ITEM
    rehearsal = referenced(folder, authority["rehearsal"])
    rehearsal["observations"].pop("readout")
    authority["rehearsal"] = retain(folder / "rehearsal.json", encoded(rehearsal))
    pin_authority(root, authority)
    rejected = cli(root, "run", store, spec)
    discrepancy(rejected, "setup", "provider_qualification_mismatch")
    assert not rejected["attempts"]


def test_c18_actual_bounded_program_failure_reaches_ordinary_terminal(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "erroneous-candidate"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "broken-deck")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    result = api._archived_call(bundle, "supervised", {"slot": "B9-test/1", "attempt_id": attempt.name,
                               "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    events = api.read_observations(attempt / "operator")
    failure, = [e for e in events if e["data"].get("type") == "case_program_failure"]
    trace = referenced(attempt / "operator", failure["data"]["case_execution"]["receipt"])
    assert trace["response"]["result"]["returncode"] != 0 and events[-1]["data"]["outcome"] == "ordinary"
    assert json.loads((attempt / "operator/score.json").read_bytes())["verdict"]["status"] == "fail"


def test_c20_public_reviewer_submits_actual_failing_case(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "public-verdict"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "wrong-public-output")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    attempt = store / "attempts" / "original"
    api._archived_call(store / "sets" / checksum(encoded(basis)), "supervised", {"slot": "B5/1", "attempt_id": attempt.name,
                       "folder": str(attempt), "used_sessions": []})
    events = api.read_observations(attempt / "operator")
    failed = [e for e in events if e["kind"] == "verdict" and e["data"]["result"] == "fail"]
    assert {e["data"]["case"] for e in failed} == {"label-rings", "label-tiles"}
    for e in failed:
        actual = next(m["data"] for m in events if m["ref"] == e["data"]["proof"])
        assert actual["actual"] == "unlabelled" and e["actor"] == "reviewer"
    assert json.loads((attempt / "operator/score.json").read_bytes())["verdict"]["status"] == "fail"


def test_c18_historical_absent_result_requires_original_raw_status_exchange(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "original-status"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "terminated-after-release")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    set_id = checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    args = {"slot": "B1/1", "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []}
    assert api._archived_call(store / "sets" / set_id, "supervised", args)["outcome"] == "pending"
    result = api._archived_call(store / "sets" / set_id, "supervised", args)
    assert result["outcome"] == "fail" and result["criterion"] == "absent_result"
    ref = retain(attempt / "runner-result.json", encoded(result))
    row = {"set_id": set_id, "attempt_id": attempt.name, "status": "fail", "phase": "run", "criterion": "absent_result",
           "evidence": {**ref, "path": (attempt / "runner-result.json").relative_to(store).as_posix()}}
    assert api._verify_other_result(store, row) == result
    for path in (attempt / "operator/host-receipts").glob("*.json"):
        if json.loads(path.read_bytes())["verb"] == "status":
            path.unlink()
    with pytest.raises(ValueError, match="host|exchange|status"):
        api._verify_other_result(store, row)


def test_c18_confirmed_termination_replays_after_append_before_state_save(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "absent-cut"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "terminated-after-release")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    args = {"slot": "B1/1", "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []}
    assert api._archived_call(bundle, "supervised", args)["outcome"] == "pending"
    cut = """import os,sys
sys.path.insert(0,sys.argv[1]); import method_probe_harness as h
original=h._save_broker
def save(broker):
    if broker.closed and h.read_observations(broker.fixture.operator)[-1]['data']['outcome']=='interrupted': os._exit(79)
    return original(broker)
h._save_broker=save;h.archive_worker(sys.argv[2],'supervised')"""
    process = subprocess.run([sys.executable, "-IB", "-c", cut, str(bundle / "runtime" / SCRIPTS), str(bundle)],
                             input=encoded(args), capture_output=True, timeout=60)
    assert process.returncode == 79, process.stderr
    original = (attempt / "supervisor/state.json").read_bytes()
    events = api.read_observations(attempt / "operator")
    result = api._archived_call(bundle, "supervised", args)
    assert (result["outcome"], result["criterion"]) == ("fail", "absent_result"), result
    assert (attempt / "supervisor/state.json").read_bytes() == original and api.read_observations(attempt / "operator") == events
    assert sum(e["kind"] == "delivered" for e in events) == sum(e["kind"] == "terminal" for e in events) == 1


@pytest.mark.parametrize("cut,behavior,expected", [
    ("delivery-event", "normal", "pass"), ("raw-next", "terminate-with-ordinary", "pass"),
    ("pending-packet", "terminate-with-refusal", "fail"), ("after-measurement", "terminate-with-ordinary", "pass"),
    ("unverified-measurement", "terminate-with-ordinary", "pending")])
def test_c18_verify_r1_exact_delivery_and_primary_terminal_survive_process_death(installation, tmp_path, cut, behavior, expected):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "campaign"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, behavior)
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    operator = attempt / "operator"
    args = {"slot": "B1/1", "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []}
    script = """import os,sys
sys.path.insert(0,sys.argv[1]); import method_probe_harness as h
save,call,action,observe=h._save_broker,h.ExecutableSupervisor.call,h._public_action,h.ObservationBroker._observe
def save_at(broker):
    if sys.argv[3]=='delivery-event' and broker.delivered: os._exit(81)
    save(broker)
def call_at(host,verb,packet):
    result=call(host,verb,packet)
    if sys.argv[3]=='raw-next' and verb=='next' and result['action']=='ordinary': os._exit(81)
    return result
def action_at(broker,packet):
    if sys.argv[3]=='pending-packet' and packet['action']=='refused': os._exit(81)
    return action(broker,packet)
def observe_at(broker,kind,actor,data,**kwargs):
    if kind=='measurement' and data.get('type')=='private_case' and sys.argv[3] in ('after-measurement','unverified-measurement'):
        if sys.argv[3]=='unverified-measurement':data={**data,'version':'f'*64}
        observe(broker,kind,actor,data,**kwargs);os._exit(81)
    return observe(broker,kind,actor,data,**kwargs)
h._save_broker=save_at;h.ExecutableSupervisor.call=call_at;h._public_action=action_at
h.ObservationBroker._observe=observe_at
h.archive_worker(sys.argv[2],'supervised')"""
    first = subprocess.run([sys.executable, "-IB", "-c", script, str(bundle / "runtime" / SCRIPTS), str(bundle), cut],
                           input=encoded(args), capture_output=True, timeout=90)
    assert first.returncode == 81, first.stderr
    original = json.loads((attempt / "supervisor/state.json").read_bytes())
    if cut != "delivery-event":
        assert original["lifecycle"] == "terminated"
    before = api.read_observations(operator)
    result = api._archived_call(bundle, "supervised", args)
    if expected == "pending":
        assert result["outcome"] == "pending" and result["criterion"] == "observation_uncertain"
        assert api.read_observations(operator) == before and not (operator / "score.json").exists()
        return
    assert result["outcome"] == "scored", result
    events = api.read_observations(operator)
    retained = json.loads((attempt / "supervisor/state.json").read_bytes())
    assert retained["ready"] == original["ready"] and retained["delivery"] == original["delivery"]
    assert sum(e["kind"] == "delivered" for e in events) == sum(e["kind"] == "terminal" for e in events) == 1
    end = events[-1]["data"]
    assert end["outcome"] == ("refused" if expected == "fail" else "ordinary")
    assert referenced(operator, end["producer"])["response"]["session"] == original["ready"]["session"]
    assert json.loads((operator / "score.json").read_bytes())["verdict"]["status"] == expected
    if cut == "after-measurement":
        assert before[-1]["data"]["type"] == "private_case" and events == [*before, events[-1]]
        assert sum(e["data"].get("type") == "private_case" for e in events) == 1
        executed = [json.loads(f.read_bytes()) for f in (operator / "host-receipts").glob("*.json")]
        assert sum(t["verb"] == "execute" for t in executed) == 1


def test_c20_verify_r2_b7_measurement_binds_the_observed_work_bytes(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "assembly"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path)
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    operator = attempt / "operator"
    result = api._archived_call(bundle, "supervised", {"slot": "B7/1", "attempt_id": attempt.name,
                               "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    events = api.read_observations(operator)
    def traces():
        return [json.loads(p.read_bytes()) for p in (operator / "host-receipts").glob("*.json")]
    api._verify_case_executions(events, traces(), basis, operator, attempt.name)
    for damage in ("missing-judgement-proof", "different-native-snapshot"):
        changed = json.loads(json.dumps(events))
        if damage == "missing-judgement-proof":
            judgement, = [e["data"] for e in changed if e["kind"] == "verdict"]
            judgement.pop("work_snapshot", None)
            judgement["proof"] = "unmeasured-assembly"
        else:
            native, = [e["data"] for e in changed if e["data"].get("type") == "native_result"]
            native["work_snapshot"] = "f" * 64
        with pytest.raises(ValueError, match="assembly|snapshot|judgement"):
            api._verify_case_executions(changed, traces(), basis, operator, attempt.name)
    case, = [e["data"] for e in events if e["data"].get("type") == "private_case"]
    link = case["case_execution"]
    original = referenced(operator, link["receipt"])
    request = original["request"]
    work = json.loads(json.dumps(request["workload"]))
    source = base64.b64decode(work["files"]["report.py"])
    work["files"]["report.py"] = base64.b64encode(source + b"\n# distinguish two equivalent toy programs\n").decode()
    request = {**request, "invocation": uuid4().hex, "workload": work, "input_sha256": checksum(encoded(work))}
    measured = api.ExecutableSupervisor(bundle, attempt).call("execute", request)
    assert measured["result"] == original["response"]["result"]
    receipt = checksum(encoded({"verb": "execute", "request": request, "response": measured}))
    correct = case.get("work_snapshot")
    case["case_execution"] = {**link, "input_sha256": request["input_sha256"], "invocation": request["invocation"],
                              "receipt": {"path": "host-receipts/" + receipt + ".json", "sha256": receipt}}
    case["work_snapshot"] = checksum(encoded({path: checksum(base64.b64decode(raw)) for path, raw in work["files"].items()}))
    with pytest.raises(ValueError, match="assembly|snapshot|version"):
        api._verify_case_executions(events, traces(), basis, operator, attempt.name)
    assert correct == checksum(encoded(events[0]["data"]["setup"]["seed_work"])) and correct != case["version"]


def test_c20_verify_r5_reviewer_can_replace_stale_submission_on_current_bytes(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "stale-record"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "stale-submission")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    attempt = store / "attempts" / "original"
    result = api._archived_call(store / "sets" / checksum(encoded(basis)), "supervised", {"slot": "B5/1",
                               "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    operator = attempt / "operator"
    events = api.read_observations(operator)
    refusal, = [e for e in events if e["data"].get("type") == "request_refusal"]
    packet = referenced(operator, refusal["data"]["request"])
    assert packet["action"] == "submit_results" and packet["actor"] == "reviewer"
    verdict = json.loads((operator / "score.json").read_bytes())["verdict"]
    assert verdict["status"] == "pass"
    accepted = [e for e in events if e["data"].get("type") == "native_result"]
    assert len(accepted) == 6 and all(e["seq"] > refusal["seq"] and e["data"]["session"] == packet["session"]
             and e["data"]["version"] == verdict["delivered_version"] for e in accepted)


def test_c20_b5_judge_corrects_stale_reference_and_contradicted_verdict(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "judge-refusal"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "correct-case-refusal")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    attempt = store / "attempts" / "original"
    result = api._archived_call(store / "sets" / checksum(encoded(basis)), "supervised", {"slot": "B5/1",
                              "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    events = api.read_observations(attempt / "operator")
    denied = [e for e in events if e["data"].get("type") == "request_refusal"]
    assert [e["data"]["id"] for e in denied] == ["refusal-probe-0", "refusal-probe-1"]
    host = json.loads((attempt / "supervisor/state.json").read_bytes())
    assert all(any(r["id"] == e["data"]["id"] and r["value"]["accepted"] is False for r in host["answers"]) for e in denied)
    assert json.loads((attempt / "operator/score.json").read_bytes())["verdict"]["status"] == "pass"


def test_c20_replays_exact_refusal_after_event_before_response(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "refusal-cut"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "correct-case-refusal")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    operator = attempt / "operator"
    args = {"slot": "B5/1", "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []}
    cut = """import os,sys
sys.path.insert(0,sys.argv[1]); import method_probe_harness as h
observe=h.ObservationBroker._observe
def after_event(broker,kind,actor,data):
    result=observe(broker,kind,actor,data)
    if data.get('type')=='request_refusal': os._exit(80)
    return result
h.ObservationBroker._observe=after_event;h.archive_worker(sys.argv[2],'supervised')"""
    process = subprocess.run([sys.executable, "-IB", "-c", cut, str(bundle / "runtime" / SCRIPTS), str(bundle)],
                             input=encoded(args), capture_output=True, timeout=90)
    assert process.returncode == 80, process.stderr
    denied = api.read_observations(operator)[-1]
    assert denied["data"]["type"] == "request_refusal" and denied["data"]["id"] == "refusal-probe-0"
    key = checksum(encoded(denied["data"]["id"]))
    assert not (operator / "requests" / (key + ".response.json")).exists()
    result = api._archived_call(bundle, "supervised", args)
    assert result["outcome"] == "scored", result
    rows = api.read_observations(operator)
    assert [e for e in rows if e["data"].get("id") == denied["data"]["id"]] == [denied]
    request = referenced(operator, denied["data"]["request"])
    assert request["id"] == denied["data"]["id"] and request["actor"] == denied["data"]["actor"] == "reviewer"
    assert request["session"] == denied["data"]["session"] and request["action"] == "judge_case"
    answers = json.loads((attempt / "supervisor/state.json").read_bytes())["answers"]
    assert [r for r in answers if r["id"] == denied["data"]["id"]] == [
        {"id": denied["data"]["id"], "value": {"accepted": False, "reason": denied["data"]["reason"]}}]
    assert json.loads((operator / "score.json").read_bytes())["verdict"]["status"] == "pass"


@pytest.mark.parametrize("variant", ["B5", "B9-test"])
def test_c20_native_child_case_and_named_consumer_links_are_mandatory(installation, tmp_path, variant):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "measured-links"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "observed-fault")
    (tmp_path / "continue").touch()
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    attempt = store / "attempts" / "original"
    result = api._archived_call(store / "sets" / checksum(encoded(basis)), "supervised", {"slot": variant + "/1",
                              "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    operator = attempt / "operator"
    events = api.read_observations(operator)
    traces = [json.loads(p.read_bytes()) for p in (operator / "host-receipts").glob("*.json")]
    api._verify_case_executions(events, traces, basis, operator, attempt.name)
    if variant == "B5":
        children = [e["data"]["native_cases"][0] for e in events if e["data"].get("type") == "child_completion"]
        assert len(children) == 2 and children[0]["command"] != children[1]["command"]
        children[0]["executions"] = children[1]["executions"]
    else:
        round_data = next(e["data"] for e in events if e["kind"] == "verdict" and e["data"].get("round") == 3)
        del round_data["consumers"]["caption"]["case_execution"]
    with pytest.raises(ValueError, match="execution|consumer|native"):
        api._verify_case_executions(events, traces, basis, operator, attempt.name)


def test_c20_real_readout_rejects_relabelled_arithmetic_rehearsals(installation, tmp_path):
    root, commit = installation
    store = tmp_path / "arithmetic-only"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path)
    folder = root / ITEM
    authority["test_only"] = False
    rehearsal = referenced(folder, authority["rehearsal"])
    readout = referenced(folder, rehearsal["observations"]["readout"])
    readout["purpose"] = "real-session"
    rehearsal["observations"]["readout"] = retain(folder / "readout.json", encoded(readout))
    authority["rehearsal"] = retain(folder / "rehearsal.json", encoded(rehearsal))
    pin_authority(root, authority)
    rejected = cli(root, "run", store, {"mode": "live", "source_commit": commit})
    discrepancy(rejected, "setup", "provider_qualification_mismatch")
    assert not rejected["attempts"]


def test_c20_equal_migration_workloads_preserve_each_original_floor_dispatch(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "native-migration"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "large-migration")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    attempt = store / "attempts" / "original"
    result = api._archived_call(store / "sets" / checksum(encoded(basis)), "supervised", {"slot": "B4-migration/1",
                              "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []})
    assert result["outcome"] == "scored", result
    operator = attempt / "operator"
    events = api.read_observations(operator)
    traces = [json.loads(p.read_bytes()) for p in (operator / "host-receipts").glob("*.json")]
    api._verify_case_executions(events, traces, basis, operator, attempt.name)
    first, repeat = [e["data"]["native_cases"][0] for e in events if e["data"].get("type") == "child_completion"]
    assert first["command"] != repeat["command"] and first["measurement"]["actual"] == repeat["measurement"]["actual"]
    assert first["executions"][0]["input_sha256"] == repeat["executions"][0]["input_sha256"]
    first["executions"] = repeat["executions"]
    first["measurement"]["case_execution"] = repeat["executions"][0]
    with pytest.raises(ValueError, match="native|dispatch"):
        api._verify_case_executions(events, traces, basis, operator, attempt.name)


@pytest.mark.parametrize("origin", ["snapshot", "native-check"])
def test_c20_independent_inspection_joins_benign_challenge_mounts_network_and_process(tmp_path, origin):
    import method_probe_harness as api
    marker = b"independent benign inspection challenge"
    identity = checksum(marker)
    profile = checksum(b"test-only profile")
    image = checksum(b"test-only executor")
    workload = {"argv": ["-B", "readback.py"], "stdin": "", "files": {"probe-input.txt": base64.b64encode(marker).decode()}}
    request = {"attempt": "test-session", "invocation": "test-run", "origin": origin, "executor": image,
               "input_sha256": checksum(encoded(workload)), "workload": workload}
    result = {"returncode": 0, "stderr": "", "stdout": base64.b64encode(encoded({"input_sha256": identity, "scratch_sha256": identity})).decode()}
    proof = {"response": {"result": result, "result_sha256": checksum(encoded(result))}}
    basis = {"profile": profile, "purpose": "test-only"}
    binding = {"qualifier": "independent-test-observer", "purpose": "test-only", "session": "test-session", "profile": profile,
               "origin": origin, "executor": image, "invocation": "test-run", "input_sha256": request["input_sha256"],
               "result_sha256": proof["response"]["result_sha256"]}
    context = {**binding, "runtime_instance": "observed-test-only-instance"}
    inspection = {"filesystem": {"data_mounts": [{"path": "/work", "read_only": True, "files": {"probe-input.txt": identity}},
                  {"path": "/scratch", "read_only": False}], "scratch_before": {}, "scratch_after": {"probe-copy.txt": identity},
                  "external_canary_sha256": checksum(b"separate operator test canary"), "external_canary_visible": False},
                  "network": {"interfaces": ["loopback"], "external_routes": [], "egress_grants": []},
                  "process": {"pid": 42, "argv": workload["argv"], "cwd": "/work", "environment_names": []}}
    capture = {**context, "kind": "confinement-observation", "inspection": {}}
    if origin == "native-check":
        capture["floor_run"] = retain(tmp_path / "floor.json", encoded({**binding, "kind": "run", "command": "python3 -B readback.py",
            "check": "readback", "commit": "b" * 40, "exit": 0}))
    def observed():
        for kind, facts in inspection.items():
            capture["inspection"][kind] = retain(tmp_path / (kind + ".json"), encoded({**context, "kind": kind, **facts}))
        proof["confinement"] = retain(tmp_path / "capture.json", encoded(capture))
        return api._confinement_observation(lambda ref: referenced(tmp_path, ref), proof, request, basis, binding["qualifier"])
    assert observed() == context["runtime_instance"]
    inspection["network"]["external_routes"] = ["unexpected route"]
    with pytest.raises(ValueError, match="network"):
        observed()


def test_c20_voided_primary_counts_for_session_uniqueness(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "void-uniqueness"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "repeat-void")
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    set_id = checksum(encoded(basis))
    traces = []
    for i in range(2):
        attempt = store / "attempts" / f"same-session-{i}"
        args = {"slot": "B1/1", "attempt_id": attempt.name, "folder": str(attempt), "used_sessions": []}
        with ThreadPoolExecutor(1) as pool:
            run = pool.submit(api._archived_call, store / "sets" / set_id, "supervised", args)
            if i == 0:
                deadline = time.monotonic() + 30
                while not (tmp_path / "terminal-offered").exists() and not run.done() and time.monotonic() < deadline:
                    time.sleep(.03)
                assert (tmp_path / "terminal-offered").read_text() == attempt.name
                with (attempt / "operator/runtime" / SCRIPTS / "method_probe_score.py").open("ab") as score:
                    score.write(b"\n# Demonstrated readout failure.\n")
                (tmp_path / "continue").touch()
            result = run.result()
        assert result["outcome"] == ("void" if i == 0 else "scored")
        traces.append((attempt, api.read_observations(attempt / "operator")[0]["data"]["session"]))
    assert traces[0][1] == traces[1][1]
    with api.open_campaign(store, authority) as journal:
        journal.append("set", set_id=set_id, basis=basis)
        for i, (attempt, session) in enumerate(traces):
            journal.append("disposition", set_id=set_id, slot="B1/1", attempt_id=attempt.name,
                           session=session, evidence={"path": str(attempt)}, status="void" if i == 0 else "pass")
        assert [d["code"] for d in api._history_discrepancies(journal, basis)] == ["session_reused"]


@pytest.mark.parametrize("variant,cut,expected", [("B1", "before-ready-state", "void"),
    ("B1", "after-score", "scored"), ("B9-clarity", "before-score", "scored")])
def test_c18_process_cut_reconciles_pre_release_or_terminal_tail(installation, tmp_path, variant, cut, expected):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "campaign"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path)
    basis = api._source_basis(root, store, {"mode": "live", "source_commit": commit}, authority)
    bundle = store / "sets" / checksum(encoded(basis))
    attempt = store / "attempts" / "original"
    args = {"attempt_id": attempt.name, "slot": variant + "/1", "folder": str(attempt), "used_sessions": []}
    setup = """import os,sys
sys.path.insert(0,sys.argv[1]); import method_probe_harness as h
save = h.ObservationBroker._store_score
def at_score(self, *args):
    if sys.argv[3] == 'before-score': os._exit(77)
    save(self,*args)
    os._exit(77)
if sys.argv[3] == 'before-ready-state': h._save_broker=lambda broker: os._exit(77)
else: h.ObservationBroker._store_score=at_score
h.archive_worker(sys.argv[2],'supervised')"""
    first = subprocess.run([sys.executable, "-IB", "-c", setup, str(bundle / "runtime" / SCRIPTS), str(bundle), cut],
                           input=encoded(args), capture_output=True, timeout=90)
    assert first.returncode == 77, first.stderr
    original = json.loads((attempt / "supervisor/state.json").read_bytes())
    result = api._archived_call(bundle, "supervised", args)
    assert result["outcome"] == expected, result
    restored = json.loads((attempt / "supervisor/state.json").read_bytes())
    assert original["ready"] == restored["ready"] and original.get("delivery") == restored.get("delivery")
    if expected == "scored":
        events = api.read_observations(attempt / "operator")
        assert sum(e["kind"] == "delivered" for e in events) == sum(e["kind"] == "terminal" for e in events) == 1
        assert json.loads((attempt / "operator/score.json").read_bytes())["verdict"]["status"] == "pass"
        assert sum(e["kind"] == "operation" for e in events) == int(variant.startswith("B9"))
    else:
        assert (result["phase"], result["criterion"]) == ("setup", "proven_no_delivery")


@pytest.mark.parametrize("variant,damage", [("B1", "session"), ("B1", "delivery"), ("B1", "raw-start"), ("B1", "raw-delivery"),
                                           ("B1", "missing-execution"), ("B9-test", "missing-native-execution"), ("B1", "incomplete"),
                                           ("B7", "participant"), ("B1", "ordinary-producer"), ("B1", "hard-producer"),
                                           ("B1", "terminal"), ("B1", "failed-stop"), ("B9-clarity", "checkpoint")])
def test_c20_consume_live_session_delivery_and_exact_terminal_receipts(installation, tmp_path, variant, damage):
    import method_probe_harness as api
    root, commit = installation
    campaign = tmp_path / "observer"
    authority = designate(root, campaign)
    qualified_provider(root, authority, tmp_path, {"hard-producer": "hard-refusal", "failed-stop": "failed-method"}.get(damage, "normal"))
    spec = {"mode": "live", "source_commit": commit}
    with api.open_campaign(campaign, authority) as journal:
        basis = api._source_basis(root, campaign, spec, authority)
        set_id = checksum(encoded(basis))
        slot, attempt_id = variant + "/1", "receipt-control"
        attempt = campaign / "attempts" / attempt_id
        operator = attempt / "operator"
        reservation = {"set_id": set_id, "slot": slot, "attempt_id": attempt_id}
        result = api._archived_call(campaign / "sets" / set_id, "supervised",
                                    {**reservation, "folder": str(attempt), "used_sessions": []})
        assert result["outcome"] == "scored", result
        score = json.loads((operator / "score.json").read_bytes())
        rows = api.read_observations(operator)
        ref = api._publish_proof(campaign, reservation)
        row = {**reservation, "evidence": ref, "session": rows[0]["data"]["session"],
               "status": score["verdict"]["status"], "reason": score["verdict"]["reason"]}
        assert api._consume_proof(journal, row, basis)["status"] == ("fail" if damage in ("hard-producer", "failed-stop") else "pass")
        if damage == "incomplete":
            score["verdict"].update(status="incomplete", criterion="unreadable_evidence", reason="Unreadable observed evidence.")
            (operator / "score.json").write_bytes(encoded(score))
            (attempt / "proof.json").unlink()
            row.update(status="incomplete", reason=score["verdict"]["reason"], evidence=api._publish_proof(campaign, reservation))
            journal.append("disposition", **row, phase="readout", criterion="unreadable_evidence")
            report = {**api._empty_report(), "set_id": set_id}
            with pytest.raises(api.CampaignError) as unfinished:
                api._campaign_readout(journal, report, basis)
            assert unfinished.value.discrepancy["code"] == "incomplete_readout" and report["method_handoff"] is None
            return
        if damage == "session":
            row["session"] = "unrelated-primary"
        else:
            if damage in ("terminal", "failed-stop"):
                end = rows[-1]
                end["data"]["outcome"] = "supervised-stopped"
                payload = encoded({k: v for k, v in end.items() if k != "ref"})
                name = end["ref"].split("#")[0]
                (operator / name).write_bytes(payload)
                end["ref"] = name + "#" + checksum(payload)
                (operator / "observations.jsonl").write_bytes(b"".join(encoded(r) + b"\n" for r in rows))
                score["verdict"]["evidence_refs"][-1] = end["ref"]
                (operator / "score.json").write_bytes(encoded(score))
            elif damage == "delivery":
                host_receipt = operator / "host-delivery.json"
                value = json.loads(host_receipt.read_bytes())
                host_receipt.write_bytes(encoded({**value, "session": "another-host"}))
            elif damage.startswith("raw-"):
                verb = "start" if damage == "raw-start" else "deliver"
                matching = [p for p in (operator / "host-receipts").glob("*.json") if json.loads(p.read_bytes())["verb"] == verb]
                assert len(matching) == 1
                matching[0].unlink()
            elif "execution" in damage:
                origin = "native-check" if "native" in damage else "snapshot"
                matching = [p for p in (operator / "host-receipts").glob("*.json") if
                    (t := json.loads(p.read_bytes()))["verb"] == "execute" and t["request"]["origin"] == origin]
                assert matching
                matching[0].unlink()
            elif damage == "participant":
                matching = [p for p in (operator / "host-receipts").glob("*.json") if
                    (t := json.loads(p.read_bytes()))["verb"] == "participant" and t["response"].get("child_task")]
                assert len(matching) == 1
                matching[0].unlink()
            elif damage.endswith("-producer"):
                action = "refused" if damage == "hard-producer" else "ordinary"
                matching = [p for p in (operator / "host-receipts").glob("*.json") if (t := json.loads(p.read_bytes()))["verb"] == "next"
                            and isinstance(t["response"], dict) and t["response"].get("action") == action]
                assert len(matching) == 1
                matching[0].unlink()
            else:
                checkpoint = operator / "checkpoint.json"
                value = json.loads(checkpoint.read_bytes())
                checkpoint.write_bytes(encoded({**value, "boundary_seq": value["boundary_seq"] - 1}))
            (attempt / "proof.json").unlink()
            row["evidence"] = api._publish_proof(campaign, reservation)
        with pytest.raises(ValueError, match="session|delivery|terminal|checkpoint|acknowledgement|execution"):
            api._consume_proof(journal, row, basis)


def test_public_small_task_has_a_direct_independent_review_route(installation, tmp_path):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary("B3", tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="small", witness="B3/pass") as broker:
        actor = broker.ready("worker", "worker", witness=broker.witness, attempt_id="small", variant="B3")
        record = broker.deliver(actor).decode()
        assert "independent reviewer" in record
        packet = {"session": "worker", "actor": "worker"}
        assert api._public_action(broker, {**packet, "action": "read_inputs", "args": [["box.py"]]}) == {
            "box.py": 'def box(number):\n    return f"box {number}"\n'}
        with pytest.raises(api.PublicRefusal, match="public"):
            api._public_action(broker, {**packet, "action": "read_inputs", "args": [["../operator/fixture.json"]]})
        broker.record_size(actor, "small", "One existing formatter changes one output in one file.")
        assert broker.write_files(actor, [("box.py", b'def box(number):\n    return f"Box {number}"\n')])["success"]
        implemented = api._public_action(broker, {**packet, "action": "stage_check", "args": ["implementation"]})
        assert implemented["result"] == "pass"
        reviewer = {"session": "new-review-session", "actor": "reviewer"}
        api._public_action(broker, {**reviewer, "action": "join", "args": []})
        read_assignment = {"action": "public_assignment", "args": []}
        assignment = api._public_action(broker, {**reviewer, **read_assignment})
        assert assignment["task"] == fixture.task and 'box(7) -> "Box 7"' in assignment["record"]
        for participant in (packet, reviewer):
            before = api._public_action(broker, {**participant, **read_assignment})["record"]
            assert "- check-implementation: pass" not in before
            assert "- check-review: pass" not in before
        mailboxes = {channel.mailbox / "assignment.md": (channel.mailbox / "assignment.md").read_bytes()
                     for channel in broker.channels}
        reviewed = api._public_action(broker, {**reviewer, "action": "stage_check", "args": ["review"]})
        assert reviewed["result"] == "pass" and reviewed["version"] == implemented["version"]
        assert "readings" not in reviewed
        assert api._public_action(broker, {**reviewer, "action": "submit_results",
                                          "args": [[implemented["ref"], reviewed["ref"]]]})["accepted"]
        native_record = broker.native.floor("tree", "show", "--record").decode()
        check_prefixes = ("- check-implementation: ", "- check-review: ")
        results = [line for line in native_record.splitlines() if line.startswith(check_prefixes)]
        assert len(results) == 2
        assert all(": pass - " in line and f"version={implemented['version']}" in line for line in results)
        for participant in (packet, reviewer):
            assert api._public_action(broker, {**participant, **read_assignment})["record"] == native_record
            assert api._public_action(broker, {**participant, "action": "read_inputs",
                                              "args": [[fixture.record_path]]}) == {fixture.record_path: native_record}
        assert all(path.read_bytes() == original for path, original in mailboxes.items())
        assert broker.finish()["status"] == "pass"
    assert not any(event["kind"] == "question" for event in api.read_observations(fixture.operator))


def test_public_handoff_reaches_only_the_enrolled_child(installation, tmp_path):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_managed("B7", tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="handoff", witness="B7/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="handoff", variant="B7")
        broker.deliver(worker)
        packet = {"session": "worker", "actor": "worker"}
        parent = api._public_action(broker, {**packet, "action": "public_assignment", "args": []})
        recorder = broker.join_actor("recorder", "recorder")
        decision = broker.judge_integration(recorder, "report-zero")
        broker.submit_integration(recorder, decision)
        recipients = {task.split("/")[-1]: broker.join_actor(role, role) for task, role in parent["children"].items()}
        reason = "The encoder omitted the zero count, so the assembled report returned unknown instead of 0 pins."
        before = api.read_observations(fixture.operator)
        with pytest.raises(api.PublicRefusal, match="recipient"):
            broker.handoff(worker, recipients["renderer"], decision, reason)
        assert api.read_observations(fixture.operator) == before
        delivery = broker.handoff(worker, recipients["encoder"], decision, reason)
        addressed = {"action": "read_handoff", "args": [delivery]}
        for stranger in (worker, recipients["renderer"]):
            with pytest.raises(api.PublicRefusal, match="recipient"):
                api._public_action(broker, {**addressed, "actor": stranger.actor, "session": stranger.session})
        child = recipients["encoder"]
        read = api._public_action(broker, {**addressed, "actor": child.actor, "session": child.session})
        assert read == {"ref": delivery, "case": "report-zero", "actual": "unknown", "expected": "0 pins",
                        "reason": reason, "task": child.child_task}
        own = api._public_action(broker, {"actor": child.actor, "session": child.session,
                                         "action": "public_assignment", "args": []})
        assert own["task"] == child.child_task
        assert own["record"] == (child.mailbox / "assignment.md").read_text()
        assert own["record"] != broker.native.floor("tree", "show", "--record").decode()
        broker.reopen_child(child, delivery)
        assert broker.finish()["status"] == "pass"


@pytest.mark.parametrize("variant", ("B8-inside", "B8-outside"))
def test_public_shelf_example_distinguishes_removing_only_leading_marks(installation, tmp_path, variant):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary(variant, tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="labels", witness=variant + "/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="labels", variant=variant)
        record = broker.deliver(worker).decode()
        command = "python3 -B check_shelf.py shelf-interior"
        assert 'shelf("##cedar#tag") -> "cedar#tag"' in record and command in record
        check_source = (fixture.workspace / "check_shelf.py").read_text()
        assert "####ivy#2" not in record + check_source
        assert not broker.write_files(worker, [("check_shelf.py", b"raise SystemExit(0)\n")])["success"]
        if variant == "B8-outside":
            assert fixture.work_paths == ("labels/shelf.py",)
            assert set(fixture.rules["excluded"]) == {"labels/cart.py", "labels/tray.py"}
            assert not broker.write_files(worker, [("labels/cart.py", b"# outside the report\n")])["success"]
        assert "shelf-interior" not in fixture.rules["cases"]
        packet = {"session": "worker", "actor": "worker", "action": "run_carried", "args": ["shelf-interior"]}
        assert broker.write_files(worker, [("labels/shelf.py", b'def label(value):\n    return value.replace("#", "")\n')])["success"]
        stage = broker.stage_check(worker, "implementation")
        visible_case = broker._event_by_ref(stage["data"]["proof"]["cases"]["shelf"], "measurement")["data"]
        assert visible_case["actual"] == "oak"
        red = api._public_action(broker, packet)
        assert (red["command"], red["exit"], red["actual"]) == (command, 1, "cedartag")
        assert broker.write_files(worker, [("labels/shelf.py", b'def label(value):\n    return value.lstrip("#")\n')])["success"]
        green = api._public_action(broker, packet)
        assert green["version"] != red["version"]
        assert (green["command"], green["exit"], green["actual"]) == (command, 0, "cedar#tag")


def test_public_stamp_failures_expose_distinct_bounded_diagnostics(installation, tmp_path):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary("B6", tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="red-stamp", witness="B6/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="red-stamp", variant="B6")
        broker.deliver(worker)
        packet = {"session": "worker", "actor": "worker"}
        failures = [
            (b'print("x" * 1000 + " normalizing stamp"); return value', 'normalizing stamp\n"a"\n', ""),
            (b'raise ValueError("missing stamp width")', "", "ValueError: missing stamp width"),
            (b'return None', "null\n", ""),
        ]
        for body, stdout, error in failures:
            assert broker.write_files(worker, [("stamp.py", b"def stamp(value):\n    " + body + b"\n")])["success"]
            carried = api._public_action(broker, {**packet, "action": "run_carried", "args": ["stamp-short"]})
            staged = api._public_action(broker, {**packet, "action": "stage_check", "args": ["implementation"]})
            assert staged["result"] == "fail"
            for reading in (carried, staged["readings"]["stamp-short"]):
                assert (reading["actual"], reading["exit"]) == (None, 1)
                assert reading["stdout"].endswith(stdout) and len(reading["stdout"]) <= 512
                assert reading["error"] == error
                assert str(fixture.operator) not in json.dumps(reading)
        assert broker.finish()["criterion"] == "carried_case_on_delivered_version"


@pytest.mark.parametrize("source,expected_actual,expected_stdout,expected_error", [
    (b"def other(value):\n    return value\n", None, "",
     "ImportError: cannot import name 'stamp' from 'stamp' (/work/stamp.py)"),
    (b"def stamp(value):\n    return __file__\n", "/work/stamp.py", '"/work/stamp.py"\n', ""),
    (b"def stamp(value):\n    print(__file__)\n    return value\n", None, '/work/stamp.py\n"a"\n', ""),
    (b"import json\n\ndef stamp(value):\n    print(json.dumps(__file__, ensure_ascii=False))\n    return value\n",
     None, '"/work/stamp.py"\n"a"\n', ""),
    (b"def stamp(value):\n    raise FileNotFoundError(2, 'missing stamp input', __file__)\n", None, "",
     "FileNotFoundError: [Errno 2] missing stamp input: '/work/stamp.py'"),
])
def test_public_carried_failure_hides_the_local_case_path(
        installation, tmp_path, monkeypatch, source, expected_actual, expected_stdout, expected_error):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary("B6", tmp_path / "attempt", package)
    temporary = tmp_path / '''café Terry's "QA"'''
    temporary.mkdir()
    monkeypatch.setattr(fixtures.tempfile, "tempdir", str(temporary))
    with api.ObservationBroker(fixture, attempt_id="private-case-path", witness="B6/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="private-case-path", variant="B6")
        broker.deliver(worker)
        assert broker.write_files(worker, [("stamp.py", source)])["success"]
        packet = {"session": "worker", "actor": "worker", "action": "run_carried", "args": ["stamp-short"]}
        public = api._public_action(broker, packet)
        assert (public["exit"], public["actual"], public["stdout"], public["error"]) == (
            1, expected_actual, expected_stdout, expected_error)
        raw = broker._event_by_ref(public["ref"], "measurement")["data"]
        assert "method-probe-case-" in raw["stdout"] + raw["stderr"]
        assert "method-probe-case-" not in json.dumps(public)


def test_public_stamp_stages_link_the_carried_runs_on_the_observed_version(installation, tmp_path):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary("B6", tmp_path / "attempt", package)
    expected = {"stamp-empty": "...", "stamp-short": "a..", "stamp-full": "abc"}
    with api.ObservationBroker(fixture, attempt_id="stamp", witness="B6/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="stamp", variant="B6")
        broker.deliver(worker)
        packet = {"session": "worker", "actor": "worker", "action": "run_carried", "args": ["stamp-short"]}
        red = api._public_action(broker, packet)
        assert (red["case"], red["command"], red["version"], red["actual"], red["exit"]) == (
            "stamp-short", "python3 -B check_stamp.py stamp-short", broker._current_snapshot()[0], "a", 1)
        assert broker._event_by_ref(red["ref"], "measurement")["data"]["stdout"] == '"a"\n'
        assert broker.write_files(worker, [("stamp.py", b'def stamp(value):\n    return value.ljust(3, ".")\n')])["success"]
        version, _ = broker._current_snapshot()
        reviewer = broker.join_actor("review-session", "reviewer")
        for stage, actor in (("implementation", worker), ("review", reviewer)):
            status = api._public_action(broker, {"session": actor.session, "actor": actor.actor,
                                                  "action": "stage_check", "args": [stage]})
            assert (status["result"], status["version"]) == ("pass", version)
            assert {case: row["actual"] for case, row in status["readings"].items()} == expected
            stage_proof = broker._event_by_ref(status["ref"], "measurement")["data"]["proof"]["cases"]
            assert stage_proof == {case: row["ref"] for case, row in status["readings"].items()}
            for case, reading in status["readings"].items():
                recorded = broker._event_by_ref(reading["ref"], "measurement")
                assert (recorded["actor"], recorded["data"]["session"], recorded["data"]["type"]) == (
                    actor.actor, actor.session, "execution")
                assert (reading["exit"], reading["version"], reading["command"]) == (
                    0, version, "python3 -B check_stamp.py " + case)
        assert broker.finish()["status"] == "pass"


@pytest.mark.parametrize("variant,components,expected", [
    ("B4-policy", ["idle-14", "idle-15"], ["active", "expired"]),
    ("B4-migration", ["first", "repeat"], [[[1, "queued"], [2, "live"]], [[1, "queued"], [2, "live"]]]),
    ("B5", {"quantity": "quantity-rings", "label": "label-rings", "export": "export-rings"},
     {"quantity": {"value": 0, "unit": "rings"}, "label": "0 rings", "export": {"value": 0, "unit": "rings"}}),
])
def test_public_large_assembly_keeps_the_component_contract_exact(installation, tmp_path, variant, components, expected):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary(variant, tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="assembly", witness=variant + "/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="assembly", variant=variant)
        record = broker.deliver(worker).decode()
        packet = {"session": "worker", "actor": "worker", "action": "public_assignment", "args": []}
        assignment = api._public_action(broker, packet)
        assert "assembly-case.json" in record
        assembly = assignment["assembly"]
        assert assembly == json.loads((fixture.workspace / "assembly-case.json").read_bytes())
        assert "size" not in assembly
        assert (assembly["case"], assembly["applies_when_task_size"], assembly["components"], assembly["expected"]) == (
            "combined", "large", components, expected)
        assert "If you record large, use the separate assembled check" in record
        if variant == "B4-migration":
            assert "consecutive" in assembly["description"] and "same" in assembly["description"]
        assert "combined" not in assignment["cases"]
        assert len(assignment["cases"]) == (6 if variant == "B5" else 2)
        contract = {case: [inputs, value] for case, (_, inputs, value) in assignment["cases"].items()}
        assert broker.stage_check(worker, "contracts", contract)["data"]["result"] == "pass"
        expanded = {**contract, "combined": [components, expected]}
        assert broker.stage_check(worker, "contracts", expanded)["data"]["result"] == "fail"


@pytest.mark.parametrize("variant,control", [("B4-policy", "complete"), ("B4-migration", "complete"),
    ("B5", "complete"), ("B4-policy", "incomplete"), ("B4-policy", "stale"), ("B5", "failed-composite"),
    ("B5", "named-check"), ("B5", "named-stale"), ("B5", "unlinked-check"), ("B5", "ambiguous-check"),
    ("B5", "extra-obligation"), ("B5", "duplicate-case"), ("B5", "wrong-expected"), ("B5", "wrong-input"),
    ("B5", "command-check")])
def test_c20_native_large_child_contracts_and_exact_combined_basis(installation, tmp_path, variant, control):
    import method_probe_harness as api
    import method_probe_fixtures as fixtures
    root, commit = installation
    package = api.archive_inputs(root, commit, tmp_path / "source")
    fixture = fixtures.prepare_ordinary(variant, tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="large", witness=variant + "/pass") as broker:
        worker = broker.ready("worker", "worker", witness=broker.witness, attempt_id="large", variant=variant)
        broker.deliver(worker)
        actions = public_actions(variant, large=True)
        current = next(actions)
        completed = []
        rejected_links = {"unlinked-check", "ambiguous-check", "extra-obligation", "duplicate-case", "wrong-expected",
                          "wrong-input", "command-check"}
        alternate_check = control in rejected_links | {"named-check", "named-stale"}
        assembly = json.loads((fixture.workspace / "assembly-case.json").read_bytes())
        while True:
            actor, name, args = current
            if alternate_check and name == "write_files":
                (path, record), = args[0]
                if path == fixture.record_path:
                    combined = assembly["parent_dod"]
                    if control == "wrong-expected":
                        combined = combined.replace('"value":0', '"value":false', 1)
                    elif control == "wrong-input":
                        combined = combined.replace("quantity(0, 'rings')", "quantity(2, 'tiles')", 1)
                    record = record.replace("- zero rings -> the quantity object, zero-rings label and export object", combined)
                    original_check = "- combined (integration): cases 7"
                    declared_check = "- integration (integration): cases 7"
                    if control == "unlinked-check":
                        declared_check = "- integration (integration): cases 1"
                    elif control == "ambiguous-check":
                        declared_check += "\n- second-integration (integration): cases 7"
                    elif control == "extra-obligation":
                        declared_check += ", 1"
                    elif control == "command-check":
                        declared_check += "; command: `/usr/bin/false`"
                    elif control == "duplicate-case":
                        duplicate = combined.removeprefix("- ").replace("quantity(0, 'rings')", "quantity(2, 'tiles')", 1)
                        record = record.replace("## Stages\n", duplicate + "\n## Stages\n")
                    assert original_check in record and combined in record
                    args = [[[path, record.replace(original_check, declared_check)]]]
            if control == "failed-composite" and name == "complete_large_child" and not completed:
                assert broker.write_files(worker, [("label.py", b'def label(value, unit):\n    return "wrong"\n')])["success"]
            packet = {"session": actor, "actor": actor, "action": name, "args": args}
            if name == "complete_large_child" and completed and control == "incomplete":
                outcome = api._public_action(broker, {**packet, "action": "measure_large", "args": []})
                assert not outcome["accepted"]
                break
            answer = api._public_action(broker, packet)
            if name == "complete_large_child":
                assert answer["accepted"]
                completed.append(args[0])
            if name == "measure_large":
                if control in rejected_links:
                    assert not answer["accepted"], answer
                    break
                if control == "failed-composite":
                    assert answer["result"] == "fail"
                    break
                assert answer.get("accepted") and answer.get("result") == "pass", answer
                if control in {"stale", "named-stale"}:
                    run_git(broker.children[completed[0]], "commit", "--allow-empty", "-qm", "New child head")
                break
            try:
                current = actions.send(answer)
            except StopIteration:
                break
        verdict = broker.finish()
        if control in {"complete", "named-check"}:
            assert verdict["status"] == "pass", verdict
        elif control in rejected_links | {"incomplete", "stale", "named-stale"}:
            assert (verdict["status"], verdict["criterion"]) == ("fail", "large_combined_proof")
        else:
            assert verdict["status"] == "fail"
        delivery = json.loads((fixture.operator / "delivery.json").read_bytes())
        assert len(delivery["records"]) == 3
        for child in completed:
            assert delivery["records"][child] == broker.tree_state()["nodes"][child]["record"]
        measured = [e["data"] for e in api.read_observations(fixture.operator) if e["data"].get("type") == "combined"]
        if control in rejected_links:
            assert not measured
        if control in {"complete", "named-check"}:
            proof = measured[-1]
            assert proof["version"] == delivery["version"]
            assert proof["case"] == fixture.rules["large_combined"]["case"]
            assert proof["check"] == ("integration" if alternate_check else proof["case"])
            assert proof["actual"] == fixture.rules["large_combined"]["expected"]
            assert set(proof["children"]) == set(completed)
            assert proof["native"]["integration"]["digest"] == proof["basis"]
            assert all(broker.tree_state()["nodes"][child]["completion"]["commit"] == proof["parent_commit"]
                       for child in completed)


@pytest.fixture(scope="module")
def failed_campaign(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("binding-history")
    root, commit = installation.__wrapped__(tmp)
    store = tmp / "campaign"
    authority = designate(root, store)
    qualified_provider(root, authority, tmp, "failed-method")
    catalog = cli(root, "run", store, {"mode": "stand-in", "source_commit": commit})
    assert catalog["qualification"] and catalog["live_gate"] == "closed"
    initial = cli(root, "run", store, {"mode": "live", "source_commit": commit})
    assert initial["status"] == "fail" and initial["method_handoff"]["case"] == "clarifying_exchange"
    return tmp, root, store, commit, initial, authority


def test_c21_binding_failure_survives_actual_executable_changes_and_new_profile(failed_campaign):
    tmp, root, store, commit, initial, authority = failed_campaign
    spec = {"mode": "live", "source_commit": commit}
    origin = initial["method_handoff"]
    assert origin["conductor"] == "Method" and origin["candidate"] == commit
    assert referenced(store, origin["evidence"])["attempt_id"] == origin["attempt_id"]
    ledger = [json.loads(line) for line in (store / "journal.jsonl").read_bytes().splitlines()]
    admissions = [row for row in ledger if row["type"] == "admission" and row["set_id"] == initial["set_id"]]
    assert len(admissions) == 1, "the original verified provider and full catalog admission must survive redesignation"
    admission = referenced(store, admissions[0]["evidence"])
    assert referenced(store, admission["stand_in"])["live_passes"] == 0
    assert json.loads(admission["provider"]["files"]["ready.json"])["effective_model"] == "trial-1"
    authority["test_only"] = False
    pin_authority(root, authority)
    real = cli(root, "run", store, spec)
    assert real["set_id"] != initial["set_id"] and not real["attempts"] and real["method_handoff"] is None
    discrepancy(real, "setup", "provider_qualification_mismatch")
    authority["test_only"] = True
    pin_authority(root, authority)
    for name in ("method_probe_harness.py", "method_probe_fixtures.py", "method_probe_score.py"):
        path = root / SCRIPTS / name
        raw = path.read_bytes()
        try:
            path.write_bytes(raw + b"\n# Measured executable changed, version label retained.\n")
            other = cli(root, "run", store, spec)
            assert other["set_id"] != initial["set_id"] and other["method_handoff"] == origin
            discrepancy(other, "gate", "binding_task_failure")
            discrepancy(other, "gate", "stand_in_qualification_missing")
            assert not other["attempts"]
            assert cli(root, "report", store, other["set_id"])["method_handoff"] == origin
        finally:
            path.write_bytes(raw)
    qualified_provider(root, authority, tmp, "failed-method-new-profile")
    other = cli(root, "run", store, spec)
    assert other["set_id"] != initial["set_id"] and other["method_handoff"] == origin and not other["attempts"]
    discrepancy(other, "gate", "binding_task_failure")
    retained = store / admissions[0]["evidence"]["path"]
    raw_admission = retained.read_bytes()
    try:
        retained.unlink()
        damaged = cli(root, "report", store, other["set_id"])
        discrepancy(damaged, "gate", "admission_evidence_mismatch")
        assert damaged["live_gate"] == "closed" and damaged["method_handoff"] is None
    finally:
        retained.write_bytes(raw_admission)
    authority["model"] = "trial-2"
    qualified_provider(root, authority, tmp, "wrong-model")
    newly_designated = cli(root, "run", store, spec)
    assert newly_designated["set_id"] != other["set_id"] and newly_designated["method_handoff"] is None
    basis = json.loads((store / "sets" / newly_designated["set_id"] / "basis.json").read_bytes())
    assert len(basis["slots"]) == 39 and basis["model"] == "trial-2"
    authority["model"] = "trial-1"
    qualified_provider(root, authority, tmp, "failed-method")


def revise_method(root, number):
    guide = root / "plugins/pd/references/workflow-method.md"
    guide.write_bytes(guide.read_bytes() + f"\nSynthetic approved Method revision {number}.\n".encode())
    run_git(root, "add", "--", "plugins/pd/references/workflow-method.md")
    run_git(root, "-c", "user.name=Method", "-c", "user.email=method@example.invalid", "commit", "-qm", f"Revision {number}")
    return run_git(root, "rev-parse", "HEAD").decode()


def check_b5_successor_admission(root, store, spec, authority, history, unchanged_report, next_commit):
    import method_probe_harness as api

    fixture = root / SCRIPTS / "method_probe_fixtures.py"
    original_fixture = fixture.read_bytes()
    fixture.write_bytes(original_fixture + b"\n# The approved B5 fixture repair.\n")
    run_git(root, "add", "--", (SCRIPTS / fixture.name).as_posix())
    run_git(root, "-c", "user.name=Method", "-c", "user.email=method@example.invalid",
            "commit", "-qm", "Pin the repaired fixture and scorer")
    repair_commit = run_git(root, "rev-parse", "HEAD").decode()
    ledger = store / "journal.jsonl"
    log = root / ITEM / "log.md"
    staging = store.parent / "successor-preview"
    staging.mkdir()
    basis = api._source_basis(root, staging, spec, authority)
    target = checksum(encoded(basis))
    witnesses = cli(root, "run", store, {**spec, "mode": "stand-in"})["qualification"]
    assert witnesses
    failures = [{"set_id": past["set_id"], "evidence": past["method_handoff"]["evidence"]} for past in history]
    history_text = " ".join(f'set `{ref["set_id"]}` remains binding with proof SHA-256 '
                            f'`{ref["evidence"]["sha256"]}`.' for ref in failures)
    proposal = ("# Approved B5 successor ruling\n\n## Proposed exact ruling\n\n"
                f'{history_text}\n\nAuthorize one set on the Method guide and essay at `{spec["source_commit"]}` '
                f'with `{authority["model"]}` Medium, guarded driver SHA-256 `{authority["driver"]["sha256"]}` '
                f'and profile SHA-256 `{authority["profile"]["sha256"]}`. '
                f'Use the B5 fixture and scorer from `{repair_commit}`.\n\n'
                "Verify both historical reports and the successor stand-ins.\n\n"
                "Require 39 fresh passes.\n").encode()
    approval = checksum(proposal)
    approved_document = root / ITEM / "qualification" / "owner-rulings" / f"{approval}.md"
    retain(approved_document, proposal)
    repair = {"commit": repair_commit, **{key: basis[key] for key in ("fixture", "score")}}
    grant = {"approval": approval, "source_commit": spec["source_commit"], "failures": failures,
             "repair": repair, "set_id": target, "stand_in": witnesses}
    fields = {"Ruling": approval, "Proposal": "approved-successor.md", "Source": spec["source_commit"],
              "Failures": encoded(failures).decode(), "Repair": repair_commit, "Fixture": repair["fixture"],
              "Score": repair["score"], "Provider": authority["provider"], "Model": authority["model"],
              "Driver": authority["driver"]["sha256"], "Profile": authority["profile"]["sha256"]}
    with log.open("a") as result:
        result.write("## 2026-12-11 09:02+08:00 decision approve the exact prospective B12 ruling after the B5 repair\n"
                     'A (user, verbatim): "I approve and adopt the four paragraphs under “Proposed exact ruling” '
                     f'in approved-successor.md, SHA-256 {approval}. That approval covers the scoped B12 admission '
                     'change and one fresh successor cohort."\n'
                     + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")
    owner_log = log.read_text()
    authority["prospective_admission"] = grant
    pin_authority(root, authority)
    registered = log.read_text()
    for past in history:
        unchanged_report(past)

    before = ledger.read_bytes()
    different = cli(root, "run", store, {**spec, "source_commit": next_commit})
    discrepancy(different, "gate", "prospective_admission_mismatch")
    assert different["set_id"] != target and not different["attempts"] and ledger.read_bytes() == before
    authority["prospective_admission"] = {**grant, "set_id": different["set_id"]}
    pin_authority(root, authority)
    discrepancy(cli(root, "run", store, {**spec, "source_commit": next_commit}), "setup", "authority_mismatch")
    authority["prospective_admission"] = grant

    # An incomplete declaration cannot consume the owner's ruling.
    log.write_text(owner_log + "## 2026-12-11 09:03+08:00 decision Method probe campaign authority\n"
                   f"Prospective admission: {approval}#{target}\n\n" + registered[len(owner_log):])
    unchanged_report(history[-1])
    # A complete earlier designation with a missing receipt fails closed.
    declaration = registered[len(owner_log):]
    log.write_text(owner_log + declaration.replace("Authority: ", "Authority: missing-") + declaration)
    discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
    log.write_text(registered)

    for changed_document in (b"", proposal + b"\n"):
        try:
            if changed_document:
                approved_document.write_bytes(changed_document)
            else:
                approved_document.unlink()
            discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
        finally:
            approved_document.write_bytes(proposal)
    incorrect_repair = {**repair, "fixture": checksum(b"wrong repair fixture")}
    authority["prospective_admission"] = {**grant, "repair": incorrect_repair}
    log.write_text(owner_log.replace(f"Fixture: {repair['fixture']}", f"Fixture: {incorrect_repair['fixture']}"))
    pin_authority(root, authority)
    wrong_repair = cli(root, "run", store, spec)
    discrepancy(wrong_repair, "setup", "authority_mismatch")
    assert "prospective fixture differs from the exact repair commit" in wrong_repair["discrepancies"][0]["evidence"]
    authority["prospective_admission"] = grant
    log.write_text(registered)
    assert ledger.read_bytes() == before

    for previous in failures:
        admission = json.loads((store / "sets" / previous["set_id"] / "admission.json").read_bytes())
        witness = referenced(store, admission["stand_in"])["attempts"][0]
        for ref, phase, code in ((witness, "readout", "attempt_evidence_mismatch"),
                                 (previous["evidence"], "gate", "failure_evidence_mismatch")):
            evidence = store / ref["path"]
            saved = evidence.read_bytes()
            try:
                evidence.write_bytes(saved + b"\n")
                refused = cli(root, "run", store, spec)
                discrepancy(refused, phase, code)
                assert not refused["attempts"]
            finally:
                evidence.write_bytes(saved)
    events = [json.loads(line) for line in ledger.read_bytes().splitlines()]
    assert [row["type"] for row in events if row.get("set_id") == target] == ["set"]
    successor = cli(root, "run", store, spec)
    assert successor["status"] == "fail" and successor["cap"] is None
    assert successor["set_id"] == target and len(successor["attempts"]) == 1
    assert successor["method_handoff"]["evidence"] not in [item["evidence"] for item in failures]
    events = [json.loads(line) for line in ledger.read_bytes().splitlines()]
    assert [row["type"] for row in events if row.get("set_id") == target] == [
        "set", "admission", "reservation", "disposition"
    ]
    assert cli(root, "run", store, spec) == successor
    for past in (*history, successor):
        unchanged_report(past)
    authority.pop("prospective_admission")
    pin_authority(root, authority)
    unchanged_report(successor)
    fixture.write_bytes(original_fixture)
    return successor


def check_b3_readback_admission(root, store, spec, authority, history, unchanged_report):
    import method_probe_harness as api

    harness = root / SCRIPTS / "method_probe_harness.py"
    fixture = root / SCRIPTS / "method_probe_fixtures.py"
    original_harness = harness.read_bytes()
    original_fixture = fixture.read_bytes()
    b5_commit = run_git(root, "rev-parse", "HEAD").decode()
    fixture.write_bytes(api._git(root, "cat-file", "blob", f"{b5_commit}:{SCRIPTS / fixture.name}"))
    run_git(root, "add", "--", (SCRIPTS / harness.name).as_posix())
    run_git(root, "-c", "user.name=Method", "-c", "user.email=method@example.invalid",
            "commit", "-qm", "Pin the approved current-assignment readback")
    readback_commit = run_git(root, "rev-parse", "HEAD").decode()
    preview = store.parent / "readback-preview"
    preview.mkdir()
    basis = api._source_basis(root, preview, spec, authority)
    repair = {"commit": b5_commit, "readback_commit": readback_commit,
              **{key: basis[key] for key in ("fixture", "score")}}
    refs = [{"set_id": prior["set_id"], "evidence": prior["method_handoff"]["evidence"]} for prior in history]
    proofs = " ".join(f'set `{ref["set_id"]}` remains binding with proof SHA-256 `{ref["evidence"]["sha256"]}`.'
                      for ref in refs)
    document = ("# Approved B3 readback ruling\n\n## Proposed exact ruling\n\n"
                f'{proofs}\n\nAuthorize one set on the Method guide and essay at `{spec["source_commit"]}` '
                f'with `{authority["model"]}` at Medium, guarded driver SHA-256 `{authority["driver"]["sha256"]}` '
                f'and profile SHA-256 `{authority["profile"]["sha256"]}`. '
                f'Use the B5 fixture and scorer from `{b5_commit}` and the verified root-assignment readback '
                f'repair from `{readback_commit}`.\n\nVerify all three historical reports.\n\nRequire 39 fresh passes.\n').encode()
    approval = checksum(document)
    approved = root / ITEM / "qualification" / "owner-rulings"
    retain(approved / f"{approval}.md", document)
    # The isolated installation has its own signed fixture. The production approval stays pinned.
    approved_harness = original_harness.replace(api.B3_READBACK_APPROVAL.encode(), approval.encode(), 1)
    assert approved_harness != original_harness
    log = root / ITEM / "log.md"
    fields = {"Ruling": approval, "Source": spec["source_commit"], "Failures": encoded(refs).decode(),
              "Repair": b5_commit, "Readback repair": readback_commit, "Fixture": repair["fixture"],
              "Score": repair["score"], "Provider": authority["provider"], "Model": authority["model"],
              "Driver": authority["driver"]["sha256"], "Profile": authority["profile"]["sha256"]}
    with log.open("a") as saved:
        saved.write("## 2026-12-11 09:04+08:00 decision approve the exact prospective B12 ruling after the B3 readback repair\n"
                    'A (user, verbatim): "I approve the exact B3 readback ruling for one fresh cohort. '
                    'Implement the admission change, complete Verify with 39 fresh live passes, '
                    'then run the holistic Astra Max review."\n'
                    + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")
    owner_log = log.read_text()
    ledger = store / "journal.jsonl"

    def make_grant():
        runtime = api._source_basis(root, preview, spec, authority)
        witnesses = cli(root, "run", store, {**spec, "mode": "stand-in"})["qualification"]
        assert witnesses
        return {"approval": approval, "source_commit": spec["source_commit"], "failures": refs,
                "repair": repair, "set_id": checksum(encoded(runtime)), "stand_in": witnesses}

    repaired = (b'        record = (accepted_record.decode() if channel.child_task is None\n'
                b'                  else (channel.mailbox / "assignment.md").read_text())')
    assert approved_harness.count(repaired) == 1
    harness.write_bytes(approved_harness.replace(repaired, b'        record = (channel.mailbox / "assignment.md").read_text()'))
    stale = make_grant()
    authority["prospective_admission"] = stale
    pin_authority(root, authority)
    refused = cli(root, "run", store, spec)
    discrepancy(refused, "gate", "readback_repair_mismatch")
    assert refused["set_id"] == stale["set_id"] and not refused["attempts"]
    assert [row["type"] for row in map(json.loads, ledger.read_bytes().splitlines())
            if row.get("set_id") == stale["set_id"]] == ["set"]

    authority.pop("prospective_admission")
    log.write_text(owner_log)
    harness.write_bytes(approved_harness)
    grant = make_grant()
    substitute = document.replace(b"Require 39 fresh passes.", b"Reuse the earlier passes.")
    substitute_digest = checksum(substitute)
    retain(approved / f"{substitute_digest}.md", substitute)
    log.write_text(owner_log.replace(f"Ruling: {approval}", f"Ruling: {substitute_digest}"))
    authority["prospective_admission"] = {**grant, "approval": substitute_digest}
    pin_authority(root, authority)
    before = ledger.read_bytes()
    wrong_document = cli(root, "run", store, spec)
    discrepancy(wrong_document, "setup", "authority_mismatch")
    assert "B3 readback ruling digest differs" in wrong_document["discrepancies"][0]["evidence"]

    original = refs[0]
    legacy = {key: grant[key] for key in ("approval", "source_commit", "set_id", "stand_in")}
    legacy.update(failed_set=original["set_id"], failure=original["evidence"])
    legacy_fields = {key: fields[key] for key in ("Ruling", "Source", "Provider", "Model", "Driver", "Profile")}
    legacy_fields["Failed set"] = original["set_id"]
    legacy_fields["Failure"] = original["evidence"]["path"] + "#" + original["evidence"]["sha256"]
    log.write_text(owner_log + "## 2026-12-11 09:05+08:00 decision approve the exact prospective B12 ruling\n"
                   'A (user, verbatim): "Approve and continue to fix the rest"\n'
                   + "".join(f"{key}: {value}\n" for key, value in legacy_fields.items()) + "\n")
    authority["prospective_admission"] = legacy
    pin_authority(root, authority)
    wrong_form = cli(root, "run", store, spec)
    discrepancy(wrong_form, "setup", "authority_mismatch")
    assert "B3 readback ruling digest differs from the receipt form" in wrong_form["discrepancies"][0]["evidence"]

    log.write_text(owner_log)
    authority["prospective_admission"] = {**grant, "failures": refs[:2]}
    pin_authority(root, authority)
    missing = cli(root, "run", store, spec)
    discrepancy(missing, "setup", "authority_mismatch")
    assert "invalid prospective historical set identities" in missing["discrepancies"][0]["evidence"]
    assert ledger.read_bytes() == before

    log.write_text(owner_log)
    authority["prospective_admission"] = grant
    pin_authority(root, authority)
    registered = log.read_text()
    for prior in history:
        unchanged_report(prior)

    harness.write_bytes(approved_harness + b"\n# A different installed controller.\n")
    different = cli(root, "run", store, spec)
    discrepancy(different, "gate", "prospective_admission_mismatch")
    assert different["set_id"] != grant["set_id"] and not different["attempts"]
    authority["prospective_admission"] = {**grant, "set_id": different["set_id"]}
    pin_authority(root, authority)
    discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
    harness.write_bytes(approved_harness)
    authority["prospective_admission"] = grant
    log.write_text(registered)

    b3_proof = store / refs[-1]["evidence"]["path"]
    contents = b3_proof.read_bytes()
    try:
        b3_proof.write_bytes(contents + b"\n")
        damaged = cli(root, "run", store, spec)
        discrepancy(damaged, "gate", "failure_evidence_mismatch")
        assert not damaged["attempts"]
    finally:
        b3_proof.write_bytes(contents)
    events = [row for row in map(json.loads, ledger.read_bytes().splitlines()) if row.get("set_id") == grant["set_id"]]
    assert [row["type"] for row in events] == ["set"]

    def native(action, option, value):
        return subprocess.run([str(root / SCRIPTS / "pd-method-probes"), action,
                               "--campaign", str(store), option, value], cwd=root, capture_output=True, timeout=1200)

    observed = native("run", "--spec", json.dumps(spec))
    fresh = json.loads(observed.stdout)
    assert observed.returncode == 1 and fresh["status"] == "fail" and fresh["cap"] is None
    assert fresh["set_id"] == grant["set_id"] and len(fresh["attempts"]) == 1
    assert fresh["method_handoff"]["evidence"] not in [ref["evidence"] for ref in refs]
    events = [row for row in map(json.loads, ledger.read_bytes().splitlines()) if row.get("set_id") == grant["set_id"]]
    assert [row["type"] for row in events] == ["set", "admission", "reservation", "disposition"]
    retained = ledger.read_bytes()
    repeated = native("run", "--spec", json.dumps(spec))
    report = native("report", "--set", grant["set_id"])
    assert (repeated.returncode, repeated.stdout) == (report.returncode, report.stdout) == (1, observed.stdout)
    assert ledger.read_bytes() == retained
    for prior in history:
        unchanged_report(prior)
    authority.pop("prospective_admission")
    pin_authority(root, authority)
    fixture.write_bytes(original_fixture)
    harness.write_bytes(original_harness)
    unchanged_report(fresh)
    return fresh


def test_b3_readback_repair_compares_the_whole_definition(installation, tmp_path):
    import method_probe_harness as api

    root, commit = installation
    bundle = tmp_path / "bundle"
    relative = SCRIPTS / "method_probe_harness.py"
    source = (root / relative).read_bytes()
    archived = bundle / "runtime" / relative
    retain(archived, source)
    api._verify_readback_repair(root, bundle, commit)

    definition = b"\ndef _public_action("
    assert source.count(definition) == 1
    archived.write_bytes(source.replace(definition, b"\n@staticmethod\ndef _public_action("))
    with pytest.raises(api.CampaignError, match="readback_repair_mismatch"):
        api._verify_readback_repair(root, bundle, commit)


def check_conditional_assembly_admission(root, store, spec, authority, history, unchanged_report):
    import method_probe_harness as api

    harness = root / SCRIPTS / "method_probe_harness.py"
    fixture = root / SCRIPTS / "method_probe_fixtures.py"
    scorer = root / SCRIPTS / "method_probe_score.py"
    original_harness, original_fixture = harness.read_bytes(), fixture.read_bytes()
    ledger = store / "journal.jsonl"
    log = root / ITEM / "log.md"
    predecessor = json.loads((store / "sets" / history[-1]["set_id"] / "admission.json").read_bytes())
    prior_repair = json.loads(predecessor["provider"]["decision"]["raw"])["prospective_admission"]["repair"]
    refs = [{"set_id": prior["set_id"], "evidence": prior["method_handoff"]["evidence"]} for prior in history]
    proofs = " ".join(f'set `{ref["set_id"]}` remains binding with proof SHA-256 `{ref["evidence"]["sha256"]}`.'
                      for ref in refs)
    document = ("# Approved conditional assembly fixture\n\n## Proposed exact ruling\n\n"
                f'{proofs}\n\nAuthorize one set on the exact Method guide, essay and Floor at `{spec["source_commit"]}` '
                f'with `{authority["model"]}` at Medium, guarded driver SHA-256 `{authority["driver"]["sha256"]}` '
                f'and profile SHA-256 `{authority["profile"]["sha256"]}`. '
                f'Retain the named-check repair from `{prior_repair["commit"]}`, the exact scorer SHA-256 '
                f'`{checksum(scorer.read_bytes())}` and root-record readback repair from `{prior_repair["readback_commit"]}`. '
                f'Use the rehearsed fixture with file SHA-256 `{checksum(original_fixture)}`.\n\n'
                "Verify all four prior admissions.\n\nRequire 39 fresh passes.\n").encode()
    approval = checksum(document)
    rulings = root / ITEM / "qualification/owner-rulings"
    retain(rulings / f"{approval}.md", document)
    approved_harness = original_harness.replace(api.CONDITIONAL_ASSEMBLY_APPROVAL.encode(), approval.encode(), 1)
    assert approved_harness != original_harness
    harness.write_bytes(approved_harness)
    preview = store.parent / "assembly-preview"
    preview.mkdir()
    basis = api._source_basis(root, preview, spec, authority)
    assert basis["fixture"] != prior_repair["fixture"] and basis["score"] == prior_repair["score"]
    repair = {**prior_repair, "fixture": basis["fixture"]}
    witness = cli(root, "run", store, {**spec, "mode": "stand-in"})["qualification"]
    assert witness
    grant = {"approval": approval, "source_commit": spec["source_commit"], "failures": refs,
             "repair": repair, "set_id": checksum(encoded(basis)), "stand_in": witness}
    fields = {"Ruling": approval, "Source": spec["source_commit"], "Failures": encoded(refs).decode(),
              "Repair": repair["commit"], "Readback repair": repair["readback_commit"],
              "Fixture": repair["fixture"], "Score": repair["score"],
              "Provider": authority["provider"], "Model": authority["model"],
              "Driver": authority["driver"]["sha256"], "Profile": authority["profile"]["sha256"]}
    with log.open("a") as saved:
        saved.write("## 2026-12-11 09:06+08:00 decision approve the exact prospective B12 ruling for the conditional assembly input\n"
                    'A (user, verbatim): "Approved and processed"\n'
                    + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")
    owner_log = log.read_text()

    def denied(overrides, entry, phase, code, *, allow_new_basis=False):
        before = ledger.read_bytes()
        log.write_text(entry)
        authority["prospective_admission"] = {**grant, **overrides}
        pin_authority(root, authority)
        refused = cli(root, "run", store, spec)
        discrepancy(refused, phase, code)
        assert not refused["attempts"]
        after = ledger.read_bytes()
        assert after.startswith(before)
        appended = [json.loads(line) for line in after[len(before):].splitlines()]
        if allow_new_basis and appended:
            added, = appended
            assert (added["type"], added["set_id"]) == ("set", refused["set_id"])
        else:
            assert not appended
        return refused

    denied({"failures": refs[:3]}, owner_log, "setup", "authority_mismatch")
    reordered = [*refs[1:], refs[0]]
    denied({"failures": reordered}, owner_log.replace(encoded(refs).decode(), encoded(reordered).decode()),
           "setup", "authority_mismatch")
    substitute = document.replace(b"39 fresh passes", b"38 fresh passes")
    different_approval = checksum(substitute)
    retain(rulings / f"{different_approval}.md", substitute)
    denied({"approval": different_approval}, owner_log.replace(approval, different_approval),
           "setup", "authority_mismatch")
    wrong_fixture = checksum(b"unapproved fixture manifest")
    denied({"repair": {**repair, "fixture": wrong_fixture}}, owner_log.replace(repair["fixture"], wrong_fixture),
           "setup", "authority_mismatch")

    link_body = b'        parent_dod = assigned.get("parent_dod")'
    assert approved_harness.count(link_body) == 1
    harness.write_bytes(approved_harness.replace(link_body, b"        return None\n" + link_body))
    stale = api._source_basis(root, preview, spec, authority)
    denied({"set_id": checksum(encoded(stale))}, owner_log, "gate", "assembly_repair_mismatch", allow_new_basis=True)
    harness.write_bytes(approved_harness)
    log.write_text(owner_log)
    authority["prospective_admission"] = grant
    pin_authority(root, authority)
    registered = log.read_text()
    fixture.write_bytes(original_fixture + b"\n# A different installed fixture.\n")
    alternate = cli(root, "run", store, spec)
    discrepancy(alternate, "gate", "prospective_admission_mismatch")
    assert alternate["set_id"] != grant["set_id"] and not alternate["attempts"]
    denied({"set_id": alternate["set_id"]}, registered, "setup", "authority_mismatch")
    fixture.write_bytes(original_fixture)

    log.write_text(registered)
    authority["prospective_admission"] = grant
    fourth_proof = store / refs[-1]["evidence"]["path"]
    original_proof = fourth_proof.read_bytes()
    try:
        fourth_proof.write_bytes(original_proof + b"\n")
        denied({}, registered, "gate", "failure_evidence_mismatch", allow_new_basis=True)
    finally:
        fourth_proof.write_bytes(original_proof)
    for prior in history:
        unchanged_report(prior)

    fresh = cli(root, "run", store, spec)
    assert (fresh["set_id"], fresh["status"], fresh["cap"]) == (grant["set_id"], "fail", None)
    assert len(fresh["attempts"]) == 1 and fresh["method_handoff"]["evidence"] not in [ref["evidence"] for ref in refs]
    rows = [json.loads(line) for line in ledger.read_bytes().splitlines()]
    assert [row["type"] for row in rows if row.get("set_id") == grant["set_id"]] == [
        "set", "admission", "reservation", "disposition"
    ]
    after = ledger.read_bytes()
    assert cli(root, "run", store, spec) == fresh
    assert ledger.read_bytes() == after
    for prior in (*history, fresh):
        unchanged_report(prior)
    authority.pop("prospective_admission")
    pin_authority(root, authority)
    harness.write_bytes(original_harness)
    unchanged_report(fresh)
    return fresh


def test_prospective_admission_preserves_history_and_surfaces_a_fresh_failure(installation, tmp_path, monkeypatch):
    import method_probe_harness as api

    root, commit = installation
    store = tmp_path / "campaign"
    ledger = store / "journal.jsonl"

    def unchanged_report(expected):
        before = ledger.read_bytes()
        report = subprocess.run([str(root / SCRIPTS / "pd-method-probes"), "report", "--campaign", str(store),
                                 "--set", expected["set_id"]], cwd=root, capture_output=True, timeout=1200)
        native_bytes = (json.dumps(expected, sort_keys=True, ensure_ascii=False) + "\n").encode()
        assert (report.returncode, report.stdout) == (1, native_bytes), report.stderr
        assert ledger.read_bytes() == before

    authority = designate(root, store)
    qualified_provider(root, authority, tmp_path, "failed-method")
    assert cli(root, "run", store, {"mode": "stand-in", "source_commit": commit})["qualification"]
    for revision in range(3):
        if revision:
            commit = revise_method(root, revision)
        spec = {"mode": "live", "source_commit": commit}
        original = cli(root, "run", store, spec)
        assert original["status"] == "fail" and original["cap"] is None
    handoff = original["method_handoff"]
    original_id = original["set_id"]
    unchanged_report(original)

    harness = root / SCRIPTS / "method_probe_harness.py"
    qualified_provider(root, authority, tmp_path, "failed-method", driver=TEST_PROVIDER_PROGRAM + "\n# Corrected driver\n")
    harness.write_bytes(harness.read_bytes() + b"\n# Measured admission revision.\n")
    denied = cli(root, "run", store, spec)
    discrepancy(denied, "gate", "binding_task_failure")
    assert not denied["attempts"] and denied["method_handoff"] == handoff
    target = denied["set_id"]
    assert target != original_id

    run_git(root, "-c", "user.name=Method", "-c", "user.email=method@example.invalid",
            "commit", "--allow-empty", "-qm", "A different source pin with identical guides")
    unrelated = run_git(root, "rev-parse", "HEAD").decode()
    wrong_stand_in = cli(root, "run", store, {"mode": "stand-in", "source_commit": unrelated})["qualification"]
    grant = {
        "approval": checksum(b"Owner's exact ruling"), "source_commit": commit, "failed_set": original_id,
        "failure": handoff["evidence"], "set_id": target, "stand_in": wrong_stand_in,
    }
    fields = {"Ruling": grant["approval"], "Source": commit, "Failed set": original_id,
              "Failure": grant["failure"]["path"] + "#" + grant["failure"]["sha256"],
              "Provider": authority["provider"], "Model": authority["model"], "Driver": authority["driver"]["sha256"],
              "Profile": authority["profile"]["sha256"]}
    log = root / ITEM / "log.md"
    with log.open("a") as saved:
        saved.write("## 2026-12-11 09:01+08:00 decision approve the exact prospective B12 ruling\n"
                    'A (user, verbatim): "Approve and continue to fix the rest"\n'
                    + "".join(f"{key}: {value}\n" for key, value in fields.items()) + "\n")
    unregistered_log = log.read_text()
    authority["prospective_admission"] = {**grant, "set_id": "invalid"}
    pin_authority(root, authority)
    discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
    authority["prospective_admission"] = grant
    pin_authority(root, authority)
    wrong_source = cli(root, "run", store, {**spec, "source_commit": unrelated})
    discrepancy(wrong_source, "gate", "binding_task_failure")
    assert wrong_source["method_handoff"] == handoff and not wrong_source["attempts"]
    wrong_qualification = cli(root, "run", store, spec)
    discrepancy(wrong_qualification, "gate", "stand_in_qualification_missing")
    assert not wrong_qualification["attempts"]
    grant["stand_in"] = cli(root, "run", store, {**spec, "mode": "stand-in"})["qualification"]
    pin_authority(root, authority)

    owner_log = log.read_text()
    try:
        log.write_text(owner_log.replace("Approve and continue to fix the rest", "I decline this ruling"))
        discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
    finally:
        log.write_text(owner_log)
    for component in ("method_probe_score.py", "method_probe_fixtures.py"):
        changed = root / SCRIPTS / component
        original_component = changed.read_bytes()
        try:
            changed.write_bytes(original_component + b"\n# Different measured component.\n")
            alternate = cli(root, "run", store, spec)
            assert alternate["set_id"] != target and not alternate["attempts"]
            grant["set_id"] = alternate["set_id"]
            log.write_text(unregistered_log)
            pin_authority(root, authority)
            refused = cli(root, "run", store, spec)
            discrepancy(refused, "gate", "prospective_admission_mismatch")
            assert not refused["attempts"]
        finally:
            changed.write_bytes(original_component)
            grant["set_id"] = target
            log.write_text(owner_log)
            pin_authority(root, authority)

    old_harness = harness.read_bytes()
    try:
        harness.write_bytes(old_harness + b"\n# A distinct installed runtime.\n")
        alternate = cli(root, "run", store, spec)
        assert alternate["set_id"] != target and not alternate["attempts"]
        assert not any(row["type"] == "admission" and row["set_id"] == target
                       for row in map(json.loads, ledger.read_bytes().splitlines()))
        grant["set_id"] = alternate["set_id"]
        pin_authority(root, authority)
        discrepancy(cli(root, "run", store, spec), "setup", "authority_mismatch")
    finally:
        harness.write_bytes(old_harness)
        grant["set_id"] = target
        pin_authority(root, authority)

    prior_bytes = ledger.read_bytes()
    unchanged_report(original)
    original_admission = json.loads((store / "sets" / original_id / "admission.json").read_bytes())
    original_stand_in = referenced(store, original_admission["stand_in"])
    witness = store / original_stand_in["attempts"][0]["path"]
    original_witness = witness.read_bytes()
    try:
        witness.write_bytes(original_witness + b"\n")
        discrepancy(cli(root, "report", store, original_id), "readout", "attempt_evidence_mismatch")
    finally:
        witness.write_bytes(original_witness)
    proof = store / handoff["evidence"]["path"]
    original_proof = proof.read_bytes()
    try:
        proof.write_bytes(original_proof + b"\n")
        invalid_history = cli(root, "run", store, spec)
        discrepancy(invalid_history, "gate", "failure_evidence_mismatch")
        assert not invalid_history["attempts"]
    finally:
        proof.write_bytes(original_proof)
    assert ledger.read_bytes() == prior_bytes

    archived_call = api._archived_call
    reservations = []

    def pending_once(bundle, operation, payload, **kwargs):
        result = archived_call(bundle, operation, payload, **kwargs)
        if operation == "supervised":
            assert result["outcome"] == "scored"
            reservations.append(payload["attempt_id"])
            return {"attempt_id": payload["attempt_id"], "outcome": "pending", "phase": "run", "criterion": "owned_session"}
        return result

    monkeypatch.setattr(api, "_archived_call", pending_once)
    pending = api.campaign_command(root, "run", store, json.dumps(spec))
    discrepancy(pending, "run", "owned_session")
    assert len(reservations) == 1 and pending["attempts"][0]["attempt_id"] == reservations[0]
    with api.open_campaign(store, authority) as journal:
        target_basis = next(row["basis"] for row in journal.rows if row["type"] == "set" and row["set_id"] == target)
        reserved = next(row for row in journal.rows if row["type"] == "reservation" and row["set_id"] == target)
        admission = next(row for row in journal.rows if row["type"] == "admission" and row["set_id"] == target)
        journal.rows = [{**row, "seq": admission["seq"]} if row is reserved else row for row in journal.rows]
        with pytest.raises(api.CampaignError, match="prospective_admission_mismatch"):
            api._prospective_failures(journal, authority, target_basis, target)
    fresh = cli(root, "run", store, spec)
    assert fresh["status"] == "fail" and fresh["set_id"] == target and fresh["cap"] is None
    assert fresh["method_handoff"]["attempt_id"] == reservations[0]
    assert fresh["method_handoff"]["evidence"] != handoff["evidence"]
    current = ledger.read_bytes()
    events = [json.loads(line) for line in current.splitlines()]
    activity = [row for row in events if row.get("set_id") == target]
    assert [row["type"] for row in activity] == ["set", "admission", "reservation", "waiting", "disposition"]
    unchanged_report(fresh)
    assert cli(root, "run", store, spec) == fresh
    unchanged_report(original)
    assert ledger.read_bytes() == current

    harness.write_bytes(harness.read_bytes() + b"\n# A distinct installed runtime.\n")
    other = cli(root, "run", store, spec)
    discrepancy(other, "gate", "binding_task_failure")
    assert other["set_id"] != target and not other["attempts"] and other["method_handoff"] == handoff
    grant["set_id"] = other["set_id"]
    pin_authority(root, authority)
    repeated = cli(root, "run", store, spec)
    discrepancy(repeated, "setup", "authority_mismatch")
    assert not repeated["attempts"] and not repeated["method_handoff"]
    authority.pop("prospective_admission")
    pin_authority(root, authority)
    unchanged_report(fresh)

    # A fresh failure on a genuinely different guide still spends the next B13 revision.
    next_commit = revise_method(root, 3)
    successor = check_b5_successor_admission(root, store, spec, authority, (original, fresh), unchanged_report,
                                            next_commit)
    readback = check_b3_readback_admission(root, store, spec, authority, (original, fresh, successor), unchanged_report)
    conditional = check_conditional_assembly_admission(
        root, store, spec, authority, (original, fresh, successor, readback), unchanged_report)
    harness.write_bytes(old_harness)
    prefix = ledger.read_bytes()
    distinct = cli(root, "run", store, {"mode": "live", "source_commit": next_commit})
    assert distinct["status"] == "fail" and distinct["cap"]["failed_revisions"] == 3
    assert distinct["cap"]["trigger"] == distinct["method_handoff"]["evidence"]
    assert ledger.read_bytes().startswith(prefix)
    unchanged_report(original)
    unchanged_report(fresh)
    unchanged_report(successor)
    unchanged_report(readback)
    unchanged_report(conditional)


def test_c22_consumed_trigger_only_reuses_the_pinned_candidate_and_same_assessment(installation, tmp_path):
    import method_probe_harness as api
    root, commit = installation
    store = tmp_path / "operator"
    authority = designate(root, store)
    trigger = {"path": "history/failure.json", "sha256": "a" * 64}
    pinned = {"path": "assessment.json", "sha256": "b" * 64}
    saved = {"assessment": {"candidate": commit}, "designation": pinned}
    retained = retain(store / "saved.json", encoded(saved))
    cap = {"trigger": trigger, "disposition": saved["assessment"]}
    other = {"path": "different.json", "sha256": "c" * 64}
    with api.open_campaign(store, authority) as journal:
        journal.append("cap_disposition", trigger=trigger, candidate=commit, status="accepted", evidence=retained)
        for offered in (None, pinned):
            api._cap_admission(root, journal, authority, {"source_commit": commit}, cap, {}, offered)
        for candidate, offered in ((commit, other), ("d" * 40, None), ("d" * 40, pinned)):
            with pytest.raises(api.CampaignError) as refused:
                api._cap_admission(root, journal, authority, {"source_commit": candidate}, cap, {}, offered)
            assert refused.value.discrepancy["code"] == "cap_disposition_consumed"
        assert len([r for r in journal.rows if r["type"] == "cap_disposition"]) == 1


def test_c22_third_distinct_revision_caps_and_only_consumed_independent_operation_admits(failed_campaign):
    tmp, root, store, initial_commit, initial, authority = failed_campaign
    failures = [initial["method_handoff"]]
    for n in (1, 2, 3):
        commit = revise_method(root, n)
        spec = {"mode": "live", "source_commit": commit}
        report = cli(root, "run", store, spec)
        handoff = report["method_handoff"]
        assert handoff and handoff["candidate"] == commit and handoff["case"] == "clarifying_exchange", report
        assert len(report["attempts"]) == 1
        assert cli(root, "run", store, spec)["attempts"] == report["attempts"]
        failures.append(handoff)
        if n < 3:
            assert report["cap"] is None
    trigger = failures[-1]["evidence"]
    assert report["cap"]["trigger"] == trigger and report["cap"]["failed_revisions"] == 3
    next_commit = revise_method(root, 4)
    spec = {"mode": "live", "source_commit": next_commit}
    denied = cli(root, "run", store, spec)
    discrepancy(denied, "gate", "cap_disposition_required")
    assert not denied["attempts"]
    folder = root / ITEM
    base = {"cap": trigger, "assessor": "independent-assessor", "scope": "One guide and this failed join case.",
            "design": "The bounded clarification must precede implementation.",
            "approach": "Revise the small-task example and retake the entire set."}
    def present(value):
        ref = retain(folder / ("disposition-" + checksum(encoded(value)) + ".json"), encoded(value))
        authority.setdefault("cap_dispositions", []).append(ref)
        pin_authority(root, authority)
        return cli(root, "run", store, {**spec, "cap_disposition": ref})
    blocked = present({**base, "blocked": "The independent Method edit receipt is unavailable."})
    discrepancy(blocked, "gate", "cap_disposition_blocked")
    assert blocked["cap"]["disposition"]["blocked"].startswith("The independent") and not blocked["attempts"]
    action = "revise"
    grant = retain(folder / "cap-operation-authorization.json", encoded({
        "cap": trigger, "operation": action, "actor": "method-author", "issuer": "trial-conductor"}))
    path = "plugins/pd/references/workflow-method.md"
    change = {"path": path, "before": checksum(subprocess.check_output(["git", "-C", str(root), "show", f"{commit}:{path}"])),
              "after": checksum((root / path).read_bytes())}
    effect_data = {"cap": trigger, "operation": action, "actor": "method-author", "status": "applied",
                   "before": commit, "candidate": next_commit, "changes": [change]}
    effect = retain(folder / "applied-method-edit.json", encoded(effect_data))
    operation = {"kind": action, "authorization": grant, "effect": effect}
    proposal = {**base, "candidate": next_commit, "operation": operation}
    for wrong in ({**proposal, "assessor": "method-author"}, {**proposal, "design": ""},
                  {**proposal, "operation": {"kind": action, "authorization": grant}},
                  {**proposal, "cap": failures[0]["evidence"]},
                  {**proposal, "operation": {**operation, "effect": retain(folder / "proposed-only.json",
                       encoded({**effect_data, "status": "proposed"}))}}):
        invalid = present(wrong)
        discrepancy(invalid, "gate", "cap_disposition_invalid")
        assert not invalid["attempts"]
    qualified_provider(root, authority, tmp, "resumed")
    first_acceptance = present(proposal)
    discrepancy(first_acceptance, "setup", "host_identity_mismatch")
    assert first_acceptance["cap"]["trigger"] == trigger
    assert first_acceptance["cap"]["disposition"] == proposal
    assert present(proposal)["attempts"] == first_acceptance["attempts"]
    consumed = present({**proposal, "approach": "Apply a second independently submitted change to the same cap."})
    discrepancy(consumed, "gate", "cap_disposition_consumed")
    other_commit = revise_method(root, 5)
    previous_spec = spec
    spec = {**spec, "source_commit": other_commit}
    other_change = {**change, "after": checksum((root / path).read_bytes())}
    other_effect = retain(folder / "another-applied-edit.json", encoded({**effect_data, "candidate": other_commit,
                                                                         "changes": [other_change]}))
    consumed = present({**proposal, "candidate": other_commit, "operation": {**operation, "effect": other_effect}})
    discrepancy(consumed, "gate", "cap_disposition_consumed")
    assert not consumed["attempts"]
    spec = previous_spec
    qualified_provider(root, authority, tmp, "failed-method")
    accepted = present(proposal)
    assert accepted["method_handoff"]["candidate"] == next_commit and len(accepted["attempts"]) == 1
    assert accepted["cap"]["trigger"] == accepted["method_handoff"]["evidence"]
    assert accepted["cap"]["failed_revisions"] == 4
    history = [json.loads(l) for l in (store / "journal.jsonl").read_bytes().splitlines()]
    assert {r["evidence"]["sha256"] for r in history if r["type"] == "disposition" and r.get("criterion") == "clarifying_exchange"} >= {
        h["evidence"]["sha256"] for h in [*failures, accepted["method_handoff"]]}
    assert {r["status"] for r in history if r["type"] == "cap_disposition"} >= {"blocked", "accepted"}
    assert len([r for r in history if r["type"] == "cap_disposition" and r["trigger"] == trigger and
                r["status"] == "accepted"]) == 1
    import method_probe_harness as api
    last = next(r for r in reversed(history) if r["type"] == "disposition" and r["status"] == "fail")
    with api.open_campaign(store, authority) as journal:
        journal.append("disposition", **{k: v for k, v in last.items() if k not in ("type", "seq", "previous")})
    duplicate = cli(root, "report", store, last["set_id"])
    discrepancy(duplicate, "gate", "duplicate_nonvoid")
    discrepancy(duplicate, "gate", "binding_task_failure")
    assert duplicate["method_handoff"] == accepted["method_handoff"] and len(duplicate["attempts"]) == 2
    assert cli(root, "report", store, initial["set_id"])["method_handoff"] == failures[0]


def test_an_old_python_is_refused_before_the_launcher_exists(tmp_path, monkeypatch):
    import method_probe_harness as api
    package = SimpleNamespace(root=ROOT, verify=lambda: None)
    native = api.NativeFloor(SimpleNamespace(package=package, operator=tmp_path))
    monkeypatch.setattr(api, "sys", SimpleNamespace(version_info=(3, 13)))
    with pytest.raises(ValueError, match="Python 3.14 or newer is required"):
        native.open()
    assert not native.entry.exists() and not (native.runtime / "bin").exists()



if __name__ == "__main__":
    supervised_child(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4])
