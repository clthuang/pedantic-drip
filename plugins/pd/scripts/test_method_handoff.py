"""Exercise the Method pilot through its JSON interface in disposable projects."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from pd_common import make_repo

SCRIPTS = Path(__file__).resolve().parent
TOOL = SCRIPTS / "method_handoff.py"
FLOOR = SCRIPTS.parent / "floor/pd-floor"
TASK = """---
status: open
size: small
---
## Why
An operator needs a daily total. Reports API example: read report -> total 2
## DoD
- read report -> total 2
- read empty report -> total 0
## Stages
- design: What crosses the report boundary? (proved by: totals)
- contracts: What does empty mean? (proved by: totals)
- plan: Can one query answer both cases? (proved by: totals)
- implementation: Are totals correct? (proved by: totals)
- review: Was the report checked independently? (proved by: inspect)
## Checks
- totals (test): cases 1, 2; command: `touch must-not-run`
- inspect (review): cases 1, 2
## Decision log
- 2026-01-02 09:00+08:00 decision: small because the report query is local.
"""
STAMP = "2026-01-02 12:00+08:00"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(root, *args):
    return subprocess.run(args, cwd=root, capture_output=True, check=True).stdout


def head(root):
    return run(root, "git", "rev-parse", "HEAD").decode().strip()


def commit(root, message="Record fixture"):
    run(root, "git", "add", "-A")
    run(root, "git", "commit", "-qm", message)
    return head(root)


def request(item, live=False, draft=None):
    return dict(item=item.name, task=item.name, at=head(item), live=live, draft=draft)


def invoke(root, op, data, code=0, *, script=TOOL):
    raw = data if isinstance(data, str) else json.dumps(data)
    result = subprocess.run([sys.executable, "-B", script, op], input=raw, text=True, cwd=root,
                            capture_output=True)
    assert result.returncode == code, (result.stderr, result.stdout)
    assert not result.stderr
    report = json.loads(result.stdout)
    assert set(report) == {"published", "observed", "issues", "proofDue", "next", "proposal"}
    if code or op != "prepare":
        assert report["proposal"] is None
    if code:
        assert report["issues"] and all(set(i) == {"kind", "where", "owner", "action"} for i in report["issues"])
    else:
        assert not report["issues"]
    return report


def kinds(report):
    return {issue["kind"] for issue in report["issues"]}


@pytest.fixture
def project(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("PYTHONDONTWRITEBYTECODE", "1")
    monkeypatch.setenv("PD_GOAL_RUN", "1")
    root = make_repo(tmp_path / "project")
    (root / ".claude").mkdir()
    (root / ".claude/pd.local.md").write_text(
        "---\nsop: 1\nartifacts_root: notes\nfloor_checks: on\nbase_branch: main\n---\n")
    run(root, SCRIPTS / "pd-new", "workitem", "Daily report")
    item, = (root / "notes/workitems").iterdir()
    run(root, "git", "switch", "-qc", "workitem/" + item.name)
    (item / "task.md").write_text(TASK)
    commit(root)
    return root, item


def clone(root):
    copy = root.parent / "clean clone"
    run(root, "git", "clone", "--no-local", "-q", root, copy)
    return copy


def managed(root, item, depth=2):
    seed = root.parent / "seed.md"
    (item / "task.md").rename(seed)
    commit(root)
    run(root, FLOOR, "tree", "enable")
    run(root, FLOOR, "tree", "init", "--max-depth", str(depth), "--record", seed)


class TestRead:
    def test_pinned_clone_and_dirty_live(self, project):
        root, item = project
        task, readme = item / "task.md", item / "README.md"
        task.write_bytes(task.read_bytes().replace(b"\n", b"\r\n"))
        commit(root)
        req = request(item)
        saved = invoke(clone(root), "read", req)
        assert saved["observed"] is None and "writer" in saved["next"]
        assert saved["published"]["basis"]["record"] == digest(task.read_bytes())
        assert saved["published"]["event"] is None and "handoff" in str(saved["proofDue"])
        readme.write_text(readme.read_text().replace("phase: specify", "phase: verify"))
        task.write_bytes(task.read_bytes() + b"\r\n")
        assert invoke(root, "read", req) == saved
        before = run(root, "git", "status", "--porcelain")
        live = invoke(root, "read", dict(req, live=True), 1)
        assert "stale" in kinds(live)
        assert live["published"] == saved["published"] and live["observed"]["phase"] == "verify"
        assert live["observed"]["basis"]["record"] == digest(task.read_bytes())
        assert run(root, "git", "status", "--porcelain") == before
        assert head(root) == req["at"] and not (root / "must-not-run").exists()
        assert not (root.parent / "home/.claude/pd/floor").exists()

    def test_closed_assignment_is_not_project_completion(self, project):
        root, item = project
        path = item / "README.md"
        path.write_text(path.read_text().replace("phase: specify", "phase: verify"))
        (item / "task.md").write_text(TASK.replace("status: open", "status: done"))
        commit(root)
        report = invoke(root, "read", request(item, True))
        for view in ("published", "observed"):
            assert report[view]["taskState"] == "done"
            assert report[view]["project"] == "active" and report[view]["phase"] == "verify"

    @pytest.mark.parametrize("missing", ["README.md", "task.md", "log.md"])
    def test_partial(self, project, missing):
        root, item = project
        (item / missing).unlink()
        commit(root)
        report = invoke(root, "read", request(item), 1)
        assert "missing" in kinds(report) and missing in str(report["issues"])
        assert report["published"]["taskState"] == (None if missing == "task.md" else "open")

    def test_managed_projection(self, project):
        root, item = project
        managed(root, item)
        before = run(root, FLOOR, "tree", "show")
        report = invoke(root, "read", request(item, True))
        basis = report["observed"]["basis"]
        assert basis["managed"]["revision"] == json.loads(before)["revision"]
        assert basis["record"] == digest(run(root, FLOOR, "tree", "show", "--record"))
        assert run(root, FLOOR, "tree", "show") == before
        assert not run(root, "git", "status", "--porcelain")
        assert not (root / "must-not-run").exists()

    def test_offline_registry_names_the_recovery_owner(self, project, tmp_path, monkeypatch):
        root, item = project
        managed(root, item)
        before = run(root, FLOOR, "tree", "show")
        with monkeypatch.context() as absent:
            absent.setenv("HOME", str(tmp_path / "missing-home"))
            report = invoke(root, "read", request(item, True), 1)
            issue, = report["issues"]
            assert issue["owner"] == "parent" and issue["kind"] == "missing"
            assert report["observed"]["basis"] is None and report["next"] == issue["action"]
            assert "registry" in issue["action"] and "restore" in issue["action"]
            assert "Do not switch writers" in issue["action"]
        assert run(root, FLOOR, "tree", "show") == before

    def test_headings_and_committed_config(self, project):
        root, item = project
        path = item / "README.md"
        path.write_text(path.read_text() + "\n~~~text\n## Now\n~~~\n")
        pin = commit(root)
        old = request(item)
        path.write_text(path.read_text() + "\n## Now\n")
        commit(root)
        assert "ambiguous" in kinds(invoke(root, "read", request(item), 1))
        (root / ".claude/pd.local.md").write_text("---\nartifacts_root: elsewhere\n---\n")
        assert invoke(root, "read", old)["published"]["basis"]["head"] == pin

    def test_missing_object_invalid_shape_and_duplicate_json(self, project):
        root, item = project
        req = request(item)
        assert "missing" in kinds(invoke(root, "read", dict(req, at="f" * 40), 1))
        for bad in ("{", '{"item":"x","item":1}', dict(req, live=1), dict(req, task="../foo"),
                    dict(req, at="HEAD"), dict(req, extra=True), dict(req, draft={})):
            assert kinds(invoke(root, "read", bad, 2)) == {"invalid"}

    def test_reject_symlink(self, project):
        root, item = project
        (item / "task.md").unlink()
        (item / "task.md").symlink_to("README.md")
        commit(root)
        assert "ambiguous" in kinds(invoke(root, "read", request(item), 1))


CRITERIA = "## Requirements\nB1: read report -> total 2\nB2: read empty report -> total 0\n"
ORIGIN = "## Request\nOperators need totals before closing the shift. Exclude exports.\n"


def reference(root, path, select, selected, at=None):
    data = selected if isinstance(selected, bytes) else selected.encode()
    return dict(at=at or head(root), path=path.relative_to(root).as_posix(), select=select, sha256=digest(data))


def draft_for(root, item, *, answer="Yes", disposition="approved", delegated=False, rule=None,
              route="direct", exception=False, legacy=False, source_text=CRITERIA, basis=None):
    """Supply known fixture bytes independently of the selector under test."""
    origin = item / (route + ".md")
    origin.write_text(ORIGIN)
    source = item / "criteria.md"
    source.write_bytes(source_text.encode())
    policy = item / "authority.md"
    text = "## Authority\n" + (rule or ("Delegate: run-1 until 2099-01-01T00:00:00+00:00\n" if delegated
                                       else "Owner: user\n"))
    policy.write_text(text)
    commit(root)
    origin_ref = reference(root, origin, "heading:## Request", ORIGIN)
    source_ref = reference(root, source, "heading:## Requirements", source_text)
    authority = reference(root, policy, "heading:## Authority", text)
    ruling = None
    if not exception:
        log = item / "log.md"
        body = f"## {STAMP} decision\nQ: criteria signed off?\n"
        if delegated:
            body += (f"A (conductor, on the user's behalf): {answer}\nSession: run-1\nStage: production\n"
                     "Pros/cons: use local data or delay\nTrade-off: timing\nImplications: local only\n"
                     "Premortem: verify inputs after a refresh\n")
        else:
            body += f'A (user, verbatim): "{answer}"\n'
        decision = dict(source=source_ref, disposition=disposition, actor="conductor" if delegated else "user",
                        authority=authority)
        if not legacy:
            body += "Acceptance: " + json.dumps(decision) + "\n"
        log.write_text(log.read_text() + "\n" + body)
        commit(root)
        ruling = reference(root, log, "entry:decision@" + STAMP, body)
    if not basis:
        basis = dict(task=item.name, branch="workitem/" + item.name, head=head(root),
                     record=digest((item / "task.md").read_bytes()), managed=None)
    binding = dict(origin=origin_ref, source=source_ref, ruling=ruling, exception=authority if exception else None,
                   cases=[dict(id="B1", n=1), dict(id="B2", n=2)],
                   example=dict(n=1, boundary="Reports API", location="why"))
    return dict(id="assign-report", previous=None, binding=binding, basis=basis, reason="assignment",
                evidence=[], summary="Local report totals for shift operators.", open=["Review both totals"],
                owner="builder", next="Implement the two report cases.")


def append_checkpoint(item, event):
    with (item / "log.md").open("a") as log:
        log.write(f"## {STAMP} handoff\nNext: {event['next']}\nMethod: {json.dumps(event)}\n")


class TestBind:
    @pytest.mark.parametrize("route", ["direct", "brainstorm", "rca", "roadmap"])
    def test_routes_and_resume(self, project, route):
        root, item = project
        draft = draft_for(root, item, route=route, source_text=CRITERIA.replace("\n", "\r\n"))
        req = request(item, draft=draft)
        invoke(root, "bind", req)
        assert head(root) == req["at"] and not run(root, "git", "status", "--porcelain")
        append_checkpoint(item, draft)
        commit(root)
        report = invoke(clone(root), "bind", request(item))
        assert report["published"]["event"] == draft
        assert "Review both totals" in report["proofDue"]
        run(root, SCRIPTS / "pd-lint", item)
        assert item.name.encode() in run(root, SCRIPTS / "pd-status")

    @pytest.mark.parametrize("case", [
        {"answer": "No"}, {"answer": "Yes, except B2"}, {"disposition": "pending"},
        {"answer": "Yes, ship B1 if QA agrees."}, {"answer": "Yes, ship B1."},
        {"answer": "Approved, ship B1 to B3."}, {"answer": "Yes, ship B1 and B2, but wait."},
        {"disposition": "declined"}, {"legacy": True}, {"delegated": True, "rule": "Reserved: user\n"},
        {"delegated": True, "rule": "Delegate: run-1 until 2000-01-01T00:00:00+00:00\n"},
        {"exception": True}, {"rule": "Owner: someone-else\n"}])
    def test_refuse_non_approval(self, project, case):
        root, item = project
        draft = draft_for(root, item, **case)
        assert "authority" in kinds(invoke(root, "bind", request(item, draft=draft), 1))

    @pytest.mark.parametrize("answer,delegated", [("Yes, ship B1 and B2.", False),
                                                   ("Approved, ship B1 to B2!", True),
                                                   ("Yes, ship B1 to B4.", False)])
    def test_explicit_scope(self, project, answer, delegated):
        root, item = project
        full = answer.endswith("B4.")
        extra = "B3: read blank -> blank\nB4: read null -> null\n" if full else ""
        draft = draft_for(root, item, answer=answer, delegated=delegated, source_text=CRITERIA + extra)
        if full:
            draft["binding"]["cases"].extend([dict(n=3, id="B3"), dict(n=4, id="B4")])
        log = (item / "log.md").read_bytes()
        assert answer.encode() in log
        append_checkpoint(item, draft)
        commit(root)
        report = invoke(root, "bind", request(item))
        assert report["published"]["event"] == draft and (item / "log.md").read_bytes().startswith(log)

    def test_fenced_authority_is_only_an_example(self, project):
        root, item = project
        draft = draft_for(root, item, rule="~~~text\nOwner: user\n~~~\n")
        assert "authority" in kinds(invoke(root, "bind", request(item, draft=draft), 1))

    def test_exception_and_delegation(self, project):
        root, item = project
        draft = draft_for(root, item, exception=True, rule="Sign-off: exempt\nExample: read report -> total 2\n")
        invoke(root, "bind", request(item, draft=draft))
        draft = draft_for(root, item, delegated=True)
        invoke(root, "bind", request(item, draft=draft))

    @pytest.mark.parametrize("change,kind", [
        ("duplicate", "ambiguous"), ("supersede", "authority"), ("wrong section", "missing"),
        ("edit", "stale"), ("traverse", "invalid"), ("hash", "stale"), ("duplicate case", "coverage")])
    def test_break_one_binding(self, project, change, kind):
        root, item = project
        draft = draft_for(root, item)
        binding = draft["binding"]
        if change in ("duplicate", "supersede"):
            with (item / "log.md").open("a") as log:
                when = STAMP if change == "duplicate" else STAMP.replace("12:", "13:")
                log.write(f'## {when} decision\nQ: criteria signed off?\nA (user, verbatim): "No"\n')
        elif change == "edit":
            (item / "criteria.md").write_text(CRITERIA.replace("2", "3", 1))
        elif change == "wrong section":
            binding["origin"]["select"] = "heading:## Deleted"
        elif change == "traverse":
            binding["origin"]["path"] = "../origin.md"
        elif change == "hash":
            binding["source"]["sha256"] = "0" * 64
        else:
            binding["cases"][1]["n"] = 1
        if run(root, "git", "status", "--porcelain"):
            commit(root)
        report = invoke(root, "bind", request(item, draft=draft), 2 if kind == "invalid" else 1)
        assert kind in kinds(report)

    def test_backlog_source_survives_real_promotion(self, project):
        root, item = project
        backlog = root / "notes/backlog.md"
        line = "- [ ] 2026-01-02-daily — Totals for shifts (from: R7)\n"
        backlog.write_text("# Backlog\n" + line)
        commit(root)
        origin = reference(root, backlog, "line:2", line)
        run(root, SCRIPTS / "pd-new", "workitem", "Promoted", "--from", "backlog#2026-01-02-daily")
        promoted, = [p for p in item.parent.iterdir() if p != item]
        (promoted / "task.md").write_text(TASK)
        draft = draft_for(root, promoted)
        draft["binding"]["origin"] = origin
        assert "R7" not in backlog.read_text()
        invoke(root, "bind", request(promoted, draft=draft))
        origin["at"] = head(root)
        assert "stale" in kinds(invoke(root, "bind", request(promoted, draft=draft), 1))

    def test_advice_does_not_assign(self, project):
        root, item = project
        report = invoke(root, "bind", request(item), 1)
        assert "missing" in kinds(report) and report["published"]["event"] is None
        assert not run(root, "git", "status", "--porcelain")

    def test_managed_checkpoint_never_falls_back(self, project):
        root, item = project
        draft = draft_for(root, item)
        managed(root, item)
        draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
        append_checkpoint(item, draft)
        (item / "task.md").write_text(TASK)
        commit(root)
        copy = clone(root)
        offline = invoke(copy, "read", request(item))
        assert offline["published"]["basis"] == draft["basis"]
        result = invoke(copy, "read", request(item, True), 1)
        assert "writer" in result["next"] and not result["observed"]["basis"]

    def test_open_blocker_survives_ordinary_and_method_entries(self, project):
        root, item = project
        with (item / "log.md").open("a") as log:
            log.write("## 2026-01-02 11:00+08:00 review scope — test\n"
                      "Verdict: changes requested.\n- R1 blocker report.py:3 — Scope missing\n")
        draft = draft_for(root, item)
        before = run(root, SCRIPTS / "pd-status")
        append_checkpoint(item, draft)
        commit(root)
        after = run(root, SCRIPTS / "pd-status")
        for status in (before, after):
            assert b"review@2026-01-02 11:00+08:00#R1" in status
        invoke(root, "bind", request(item))

    def test_unpublished_refusal_beats_scheduled_delegation(self, project):
        root, item = project
        draft = draft_for(root, item, delegated=True)
        (item / "authority.md").write_text("## Authority\nReserved: user\n")
        report = invoke(root, "bind", request(item, True, draft), 1)
        assert {"stale", "authority"} <= kinds(report)


def linked_example(root, item, draft, line="Reports API example: read report -> total 2",
                   heading="## Worked", link="example.md#worked"):
    example = item / "example.md"
    passage = heading + "\n" + line + "\n"
    example.write_text(passage)
    task = item / "task.md"
    task.write_text(TASK.replace("Reports API example: read report -> total 2", f"[Example]({link})"))
    commit(root)
    draft["binding"]["example"]["location"] = reference(root, example, "heading:## Worked", passage)
    draft["basis"].update(head=head(root), record=digest(task.read_bytes()))


def change_task(root, item, draft, text):
    (item / "task.md").write_text(text)
    draft["basis"].update(head=commit(root), record=digest(text.encode()))


class TestCheck:
    @pytest.mark.parametrize("linked", [False, True])
    def test_example_and_open_proof(self, project, linked):
        root, item = project
        draft = draft_for(root, item)
        if linked:
            linked_example(root, item, draft)
        report = invoke(root, "check", request(item, True, draft))
        assert any("inspect" in due and "independent" in due for due in report["proofDue"])
        assert any("totals" in due for due in report["proofDue"])
        append_checkpoint(item, draft)
        commit(root)
        assert invoke(root, "check", request(item, True))["published"]["event"] == draft

    @pytest.mark.parametrize("fence", ["```", "~~~"])
    def test_fenced_worked_passage(self, project, fence):
        root, item = project
        draft = draft_for(root, item)
        example = "Reports API example: read report -> total 2"
        linked_example(root, item, draft, f"{fence}text\n## Worked\n{example}\n{fence}")
        report = invoke(root, "check", request(item, True, draft))
        assert any("inspect" in due for due in report["proofDue"])
        linked_example(root, item, draft, f"{fence}text\n{example}0\n{fence}")
        assert "example" in kinds(invoke(root, "check", request(item, True, draft), 1))

    @pytest.mark.parametrize("fault", ["absent", "no example", "file", "heading", "wrong link", "input",
                                       "outcome", "interface", "source", "reordered", "foreign", "duplicate"])
    def test_example_faults(self, project, fault):
        root, item = project
        draft = draft_for(root, item)
        text = "Reports API example: read report -> total 2"
        if fault == "absent":
            draft["binding"]["example"] = None
        elif fault == "no example":
            change_task(root, item, draft, TASK.replace(text, ""))
        elif fault == "reordered":
            change_task(root, item, draft, TASK.replace("- read report -> total 2\n- read empty report -> total 0",
                                                        "- read empty report -> total 0\n- read report -> total 2"))
        else:
            line = {"input": text.replace("read", "delete"), "outcome": text.replace("2", "3"),
                    "interface": text.replace("API", "UI"), "foreign": text.replace("report", "invoice"),
                    "duplicate": text + "\n" + text}.get(fault, text)
            linked_example(root, item, draft, line, "## Moved" if fault == "heading" else "## Worked",
                           "example.md#different" if fault == "wrong link" else "example.md#worked")
            if fault == "file":
                (item / "example.md").unlink()
                draft["basis"]["head"] = commit(root)
            if fault == "source":
                (item / "example.md").write_text("## Worked\n" + text + "\nRevised\n")
                draft["basis"]["head"] = commit(root)
        assert json.loads(run(root, SCRIPTS / "pd-method-brief"))["role"] == "builder"
        before = (item / "task.md").read_bytes()
        req = request(item, True, draft)
        report = invoke(root, "check", req, 1)
        assert any(i["kind"] == "example" and i["owner"] == "parent" and "case" in i["where"]
                   for i in report["issues"]), report
        assert head(root) == req["at"] and (item / "task.md").read_bytes() == before
        assert not run(root, "git", "status", "--porcelain") and not (root / "must-not-run").exists()

    @pytest.mark.parametrize("before,after,expected", [
        ("cases 1, 2", "cases 1", "case 2"),
        ("(proved by: totals)", "(proved by: gone)", "gone"),
        ("- design:", "- bypass:", "design"),
        ("- inspect (review)", "- inspect (test)", "independent"),
        ("- read empty report -> total 0", "- read empty report -> total 1", "B2"),
        ("## Decision log", "## Results\n- inspect: pass - reviewer=builder executor=builder\n## Decision log",
         "independent")])
    def test_missing_or_misleading_coverage(self, project, before, after, expected):
        root, item = project
        draft = draft_for(root, item)
        change_task(root, item, draft, TASK.replace(before, after))
        report = invoke(root, "check", request(item, True, draft), 1)
        assert "coverage" in kinds(report) and expected in str(report["issues"])

    def test_checkpoint_mismatch_names_both_records(self, project):
        root, item = project
        draft = draft_for(root, item)
        append_checkpoint(item, draft)
        commit(root)
        (item / "task.md").write_text(TASK.replace("What crosses", "Who maintains"))
        commit(root)
        report = invoke(root, "check", request(item, True), 1)
        old = report["published"]["event"]["basis"]["record"]
        new = report["published"]["basis"]["record"]
        assert old != new and new == report["observed"]["basis"]["record"]
        stale, = [issue for issue in report["issues"] if issue["kind"] == "stale"]
        assert draft["id"] in stale["where"] and old in stale["action"] and new in stale["action"]

    def test_stage_change_without_record_refresh(self, project):
        root, item = project
        draft = draft_for(root, item)
        (item / "task.md").write_text(TASK.replace("What crosses", "Who maintains"))
        draft["basis"]["head"] = commit(root)
        assert "stale" in kinds(invoke(root, "check", request(item, True, draft), 1))

    def test_skip_has_one_evidence_home(self, project):
        root, item = project
        draft = draft_for(root, item)
        evidence = item / "boundary.md"
        content = "## Existing boundary\nReports API keeps the same inputs and outputs.\n"
        evidence.write_text(content)
        text = TASK.replace("- design: What crosses the report boundary? (proved by: totals)\n", "")
        text += "- 2026-01-02 09:15+08:00 decision: skip design: unchanged report boundary (evidence: boundary.md#existing-boundary)\n"
        change_task(root, item, draft, text)
        draft["evidence"] = [reference(root, evidence, "heading:## Existing boundary", content)]
        invoke(root, "check", request(item, True, draft))
        change_task(root, item, draft, text.replace("size: small", "size: large"))
        assert "coverage" in kinds(invoke(root, "check", request(item, True, draft), 1))

    def test_offline_check_cannot_authorize(self, project):
        root, item = project
        draft = draft_for(root, item)
        assert "missing" in kinds(invoke(root, "check", request(item, draft=draft), 1))

    def test_managed_review_evidence_expires_on_commit(self, project):
        root, item = project
        draft = draft_for(root, item)
        managed(root, item)
        run(root, FLOOR, "result", item.name, "inspect", "pass", "independent fixture review")
        draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
        report = invoke(root, "check", request(item, True, draft))
        assert not any("inspect" in d for d in report["proofDue"]), report["proofDue"]
        (root / "report.txt").write_text("A different report\n")
        commit(root)
        draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
        report = invoke(root, "check", request(item, True, draft))
        assert any("inspect" in d for d in report["proofDue"])

    @pytest.mark.parametrize("changed", ["review", "implementation"])
    def test_refreshed_objective_at_same_head(self, project, changed):
        root, item = project
        draft = draft_for(root, item)
        (item / "task.md").write_text(TASK.replace("touch must-not-run", "true"))
        managed(root, item)
        run(root, FLOOR, "result", item.name, "inspect", "pass", "Original independent review")
        if changed == "implementation":
            run(root, FLOOR, "done")

        def observe():
            draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
            return invoke(root, "check", request(item, True, draft))["proofDue"]

        original = observe()
        assert not any("inspect" in due for due in original)
        if changed == "implementation":
            assert not any("totals" in gap for gap in original)
        before = draft["basis"]
        run(root, sys.executable, "-B", "-c", """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
import tree, facts
ref = facts.active_task(Path.cwd(), "notes")
stage = "- " + sys.argv[2] + ": "
tree.owner_record_write(ref, lambda text: text.replace(stage, stage + "Check the cutoff too. "))
""", FLOOR.parent, changed)
        due = observe()
        after = draft["basis"]
        assert before["head"] == after["head"] and before["record"] != after["record"]
        assert before["managed"]["work_version"] == after["managed"]["work_version"]
        assert any("inspect" in gap and "objective" in gap for gap in due) == (changed == "review")
        if changed == "review":
            run(root, FLOOR, "result", item.name, "inspect", "pass", "Reviewed including the new cutoff")
            assert not any("inspect" in gap for gap in observe())
        else:
            assert not any("inspect" in gap for gap in due)
            assert any("totals" in gap and "objective" in gap for gap in due)

    def test_wrong_boundary_suffix_is_not_a_match(self, project):
        root, item = project
        draft = draft_for(root, item)
        linked_example(root, item, draft, "Old Reports API example: read report -> total 2")
        assert "example" in kinds(invoke(root, "check", request(item, True, draft), 1))


def publish(root, item, proposal):
    assert proposal["base"] == head(root)
    readme, log = item / "README.md", item / "log.md"
    assert proposal["readmeBefore"] == digest(readme.read_bytes())
    assert proposal["logBefore"] == digest(log.read_bytes())
    readme.write_bytes(proposal["readme"].encode())
    log.write_bytes(log.read_bytes() + proposal["append"].encode())
    return commit(root, "Publish project handoff")


class TestPublish:
    @pytest.mark.parametrize("newline", ["\n", "\r\n"])
    def test_pasted_separators_do_not_move_handoff_sections(self, project, newline):
        root, item = project
        readme = item / "README.md"
        pasted = "one\u2028two\u0085three\ffour\rfive"
        marker = "run in flight: verify-change session s1"
        text = readme.read_text().replace("## Now", pasted + "\n\n## Now")
        text = text.replace("Created by pd-new.", "Old\u2028note\n" + marker)
        text = (text + "\n" + pasted + "\n").replace("\n", newline)
        readme.write_bytes(text.encode())
        draft = draft_for(root, item)
        draft["open"].extend(invoke(root, "check", request(item, True, draft))["proofDue"])
        proposal = invoke(root, "prepare", request(item, True, draft))["proposal"]
        updated = proposal["readme"]
        assert updated.partition("## Now")[:2] == text.partition("## Now")[:2]
        assert updated.count("## Now") == updated.count("## Links") == 1
        assert newline + marker + newline + draft["next"] + newline in updated
        assert updated.count(pasted) == 2 and "Old\u2028note" not in updated
        assert "[log](log.md)" in updated
        publish(root, item, proposal)
        assert invoke(root, "prepare", request(item, True, draft))["proposal"] is None

    def test_outstanding_proof_survives_a_clean_clone(self, project):
        root, item = project
        draft = draft_for(root, item)
        draft["open"] = []
        refusal = invoke(root, "prepare", request(item, True, draft), 1)
        due = ["totals: command result for cases [1, 2]", "inspect: independent result for cases [1, 2]"]
        assert "coverage" in kinds(refusal) and refusal["proofDue"] == due
        draft["open"] = [due[0]]
        partial = invoke(root, "prepare", request(item, True, draft), 1)
        assert any("inspect" in issue["where"] for issue in partial["issues"])
        draft["open"] = ["Project QA", *due]
        proposal = invoke(root, "prepare", request(item, True, draft))["proposal"]
        publish(root, item, proposal)
        report = invoke(clone(root), "read", request(item))
        assert report["proofDue"] == ["Project QA", *due]
        assert report["published"]["event"] == draft
        assert invoke(root, "prepare", request(item, True, draft))["proposal"] is None

    def test_unsupported_pass_stays_unpublished(self, project):
        root, item = project
        draft = draft_for(root, item)
        draft.update(summary="Both checks passed.", open=[])
        report = invoke(root, "prepare", request(item, True, draft), 1)
        assert any(issue["where"] == "summary" for issue in report["issues"])
        draft["open"] = report["proofDue"]
        draft["evidence"] = [draft["binding"]["origin"]]
        refusal = invoke(root, "prepare", request(item, True, draft), 1)
        assert any(issue["where"] == "summary" for issue in refusal["issues"])
        assert not run(root, "git", "status", "--porcelain")

    def test_descriptive_pass_is_not_a_result(self, project):
        root, item = project
        draft = draft_for(root, item)
        draft["summary"] = "Design and planning share a pass with separate objectives."
        draft["open"].extend(invoke(root, "check", request(item, True, draft))["proofDue"])
        proposal = invoke(root, "prepare", request(item, True, draft))["proposal"]
        assert draft["summary"] in proposal["append"]
        draft["summary"] = "inspect: pass"
        assert "coverage" in kinds(invoke(root, "prepare", request(item, True, draft), 1))

    def test_live_review_needs_portable_evidence(self, project):
        root, item = project
        draft = draft_for(root, item)
        managed(root, item)
        run(root, FLOOR, "result", item.name, "inspect", "pass", "Checked both totals")
        draft["basis"] = invoke(root, "read", request(item, True))["observed"]["basis"]
        draft["open"] = invoke(root, "check", request(item, True, draft))["proofDue"]
        assert not any("inspect" in gap for gap in draft["open"])
        refusal = invoke(root, "prepare", request(item, True, draft), 1)
        gap = "inspect: publish proof for cases [1, 2]"
        assert gap in refusal["proofDue"] and any(issue["where"] == gap for issue in refusal["issues"])
        draft["open"].append(gap)
        proposal = invoke(root, "prepare", request(item, True, draft))["proposal"]
        assert gap in proposal["append"]

    def test_proposal_is_read_only_and_round_trips(self, project):
        root, item = project
        readme = item / "README.md"
        markers = f"goal: {item.name} target finish session s1\nrun in flight: verify-change session s1"
        readme.write_text(readme.read_text().replace("Created by pd-new.", markers + "\nPrior"))
        draft = draft_for(root, item, route="roadmap")
        draft["open"].extend(invoke(root, "check", request(item, True, draft))["proofDue"])
        first = request(item, True, draft)
        proposal = invoke(root, "prepare", first)["proposal"]
        assert not run(root, "git", "status", "--porcelain")
        assert markers in proposal["readme"]
        assert "roadmap.md" in proposal["readme"] and draft["next"] in proposal["readme"]
        assert "[log](log.md)" in proposal["readme"] and "Prior" not in proposal["readme"]
        assert proposal["readme"].split("## Now")[0] == readme.read_text().split("## Now")[0]
        publish(root, item, proposal)
        run(root, SCRIPTS / "pd-lint", item)
        assert invoke(clone(root), "read", request(item))["published"]["event"] == draft
        assert invoke(root, "prepare", request(item, True, draft))["proposal"] is None
        assert (item / "log.md").read_text().count("Method: ") == 1
        draft["next"] = "Another action"
        assert "conflict" in kinds(invoke(root, "prepare", request(item, True, draft), 1))

    @pytest.mark.parametrize("interrupt", ["dirty", "log only", "readme only", "concurrent"])
    def test_interrupt_and_retry(self, project, interrupt):
        root, item = project
        draft = draft_for(root, item)
        draft["open"].extend(invoke(root, "check", request(item, True, draft))["proofDue"])
        req = request(item, True, draft)
        proposal = invoke(root, "prepare", req)["proposal"]
        if interrupt == "log only":
            with (item / "log.md").open("a") as log:
                log.write(proposal["append"])
            commit(root)
        else:
            (item / "README.md").write_text(proposal["readme"] if interrupt != "concurrent" else "Other edit")
            if interrupt == "readme only":
                commit(root)
        saved = (item / "README.md").read_bytes(), (item / "log.md").read_bytes()
        report = invoke(root, "prepare", request(item, True, draft), 1)
        assert "conflict" in kinds(report)
        assert saved == ((item / "README.md").read_bytes(), (item / "log.md").read_bytes())

    def test_only_verified_integration_can_publish_historical_result(self, project):
        root, item = project
        draft = draft_for(root, item)
        reviewed = head(root)
        draft.update(reason="delivery", id="receipt")
        assert "authority" in kinds(invoke(root, "prepare", request(item, False, draft), 1))
        run(root, "git", "switch", "-q", "main")
        run(root, "git", "merge", "-q", "--no-ff", reviewed, "-m", "Approved fixture integration")
        merged = head(root)
        receipt = item / "receipt.md"
        proof = (f"## Delivery\nCommit: {reviewed}\nRecord: {draft['basis']['record']}\n"
                 f"Integration: {merged}\nAuthorized by: user\nReviewer: independent\n"
                 "Checks: totals, inspect\nCases: 1, 2\nVerdict: approved\n")
        receipt.write_text(proof)
        commit(root)
        draft["evidence"] = [reference(root, receipt, "heading:## Delivery", proof)]
        proposal = invoke(root, "prepare", request(item, False, draft))["proposal"]
        publish(root, item, proposal)
        result = invoke(clone(root), "read", request(item))
        assert result["published"]["event"]["basis"]["head"] == reviewed and result["observed"] is None
        draft.update(id="invented")
        draft["basis"]["head"] = merged
        assert "authority" in kinds(invoke(root, "prepare", request(item, False, draft), 1))

    def test_relocated_managed_writer_and_guards(self, tmp_path):
        import xml.etree.ElementTree as ET

        # The registered shell guard expands its plugin directory without quoting.
        plugin = tmp_path / "installed-plugin"
        for folder in ("floor", "hooks", "scripts", "references", "commands"):
            shutil.copytree(SCRIPTS.parent / folder, plugin / folder, ignore=shutil.ignore_patterns("__pycache__"))
        suite = plugin / "floor/tests/test_pilot_publication.py"
        shutil.copyfile(plugin / "scripts/fixtures/handoff_publication.py", suite)
        result = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "-p",
                                 "no:cacheprovider", str(suite), "--junitxml=inner.xml"],
                                cwd=plugin, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
        cases = list(ET.parse(plugin / "inner.xml").iter("testcase"))
        assert {c.get("name").split("[")[0] for c in cases} == {
            "test_freeze_and_release", "test_refused_split", "test_child_change", "test_done_head"}
        assert all(not list(c) for c in cases)
