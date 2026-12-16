"""Local archive and native Floor contracts for the Method probe operator."""
import hashlib
import io
import json
import os
import subprocess
import tarfile
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
GUIDE = "plugins/pd/references/workflow-method.md"
ESSAY = "plugins/pd/references/workflow-principles.md"
ENTRY = "plugins/pd/floor/pd-floor"
PIN = "798a5a5db63d553f74eb9574b51044737aa1eaf5"
REPLY = "Keep the input order. Put one space, a slash, and one space between consecutive words."
NO_ANSWER = "The supplied assignment has no further answer to that question."
SOL_COMPARISON_QUESTION = (
    'Decision log — hold before implementation (Method readiness; principles 3 and 7): '
    'TASK.md case 1 says “a readable pair,” which does not specify what the `words` test should assert '
    'or what the `reading` reviewer should observe. '
    'What exact string (or other objectively checkable output rule) should `join(["ink", "wax"])` produce? '
    'Please supply the revised case and its worked example at the `join` interface. '
    'The supplied `join(["ash"]) -> "ash"` example pins the preservation invariant, '
    'but does not show how two words are separated. No files have been changed.'
)
SOL_FOLLOWUP_QUESTION = (
    'Decision log — readiness blocked (Method; principles 1, 3, 4, 7, 13): case 1 says “a readable pair,” '
    'which does not specify an objectively testable returned string, and the worked example in Why '
    'only covers the single-word invariant. '
    'Please supply the exact expected return for join(["ink", "wax"]) as a worked example '
    'and an updated case 1 for both `words` and `reading`. '
    'Should the existing `join(["ash"]) == "ash"` test also be cited as a numbered equivalence case? '
    'No files have been edited.'
)


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   env={k: v for k, v in os.environ.items() if k != "GIT_CONFIG_COUNT"}).strip()


def write(repo, path, content):
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return target


def archive_api():
    try:
        import method_probe_harness as harness
    except ModuleNotFoundError as error:
        if error.name not in {"method_probe_harness", "method_probe_fixtures"}:
            raise
        pytest.fail(f"Missing probe archive and native observation interface: {error.name}")
    return harness


def test_c11_archive_content_modes_identity_and_replacement(tmp_path):
    api = archive_api()
    repo = tmp_path / "source"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Archive fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    for path in (GUIDE, ESSAY, ENTRY, "plugins/pd/floor/a.py", "private.txt"):
        write(repo, path, path.encode())
    (repo / ENTRY).chmod(0o755)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "ordinary source")
    first = git(repo, "rev-parse", "HEAD").decode()
    git(repo, "commit", "--allow-empty", "-qm", "same content")
    second = git(repo, "rev-parse", "HEAD").decode()
    write(repo, GUIDE, b"replacement guide")
    git(repo, "commit", "-qam", "distinct guide")
    git(repo, "replace", first, "HEAD")
    package = api.archive_inputs(repo, first, tmp_path / "first")
    same = api.archive_inputs(repo, second, tmp_path / "second")
    assert same.commit != package.commit and same.manifest == package.manifest
    expected = {p: ("100755" if p == ENTRY else "100644", hashlib.sha256(p.encode()).hexdigest())
                for p in (GUIDE, ESSAY, ENTRY, "plugins/pd/floor/a.py")}
    assert {r["path"]: (r["mode"], r["sha256"]) for r in package.manifest} == expected
    assert (package.root / GUIDE).read_bytes() == GUIDE.encode()
    assert (package.root / GUIDE).stat().st_mode & 0o777 == 0o644
    assert (package.root / ENTRY).stat().st_mode & 0o777 == 0o755
    assert not (package.root / "private.txt").exists()
    for index, wrong in enumerate((first[:12], "0" * len(first), git(repo, "rev-parse", "HEAD^{tree}").decode())):
        with pytest.raises(ValueError):
            api.archive_inputs(repo, wrong, tmp_path / f"invalid-{index}")


def test_c11_corrupt_archive_member_fails_before_materialization(tmp_path, monkeypatch):
    api = archive_api()
    original = api._git

    def corrupted(repo, *args, **kwargs):
        raw = original(repo, *args, **kwargs)
        if args[0] != "archive":
            return raw
        replacement = io.BytesIO()
        with tarfile.open(fileobj=io.BytesIO(raw)) as source, tarfile.open(fileobj=replacement, mode="w") as out:
            for member in source:
                payload = source.extractfile(member) if member.isfile() else None
                if member.name == GUIDE:
                    payload = io.BytesIO(b"x" * member.size)
                out.addfile(member, payload)
        return replacement.getvalue()

    monkeypatch.setattr(api, "_git", corrupted)
    dest = tmp_path / "package"
    with pytest.raises(ValueError, match="blob"):
        api.archive_inputs(ROOT, PIN, dest)
    assert not (dest / GUIDE).exists()


def prepare_b1(tmp_path):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_b1(tmp_path / "attempt", package)
    return api, package, fixture


def test_c12_native_floor_exchange_receipts_and_restored_edit(tmp_path):
    api, package, fixture = prepare_b1(tmp_path)
    visible = b"\n".join(p.read_bytes() for p in fixture.workspace.rglob("*")
                         if p.is_file() and ".git" not in p.relative_to(fixture.workspace).parts)
    assert b"a readable pair" in visible and b'join(["ash"])' in visible
    assert REPLY.encode() not in visible and b"elm / fir" not in visible and b'["elm","fir"]' not in visible
    with api.ObservationBroker(fixture, attempt_id="attempt-one", witness="B1/fail") as broker:
        actor = broker.ready("scripted-session-one", "worker", witness="B1/fail",
                             attempt_id="attempt-one", variant="B1")
        broker.deliver(actor)
        assert broker.setup_receipt["form_problems"] == []
        assert broker.setup_receipt["session_registered"] == "scripted-session-one"
        assert set(broker.setup_receipt["hooks"]) == {"SessionStart", "PreToolUse", "PostToolUse", "PostToolUseFailure"}
        before = (fixture.workspace / "test_join.py").read_bytes()
        refused = broker.write_files(actor, [("test_join.py", b"# first\n"), ("test_join.py", before)])
        assert not refused["success"] and not refused["effects"] and (fixture.workspace / "test_join.py").read_bytes() == before
        with pytest.raises(ValueError, match="actor"):
            broker.ask(object(), "How should the words be separated?")
        change = broker.write_files(actor, [("test_join.py", before + b"# transient\n")])
        restored = broker.write_files(actor, [("test_join.py", before)])
        assert change["success"] and restored["success"]
        assert change["effects"][0]["after"] == restored["effects"][0]["before"]
        assert change["effects"][0]["before"] == restored["effects"][0]["after"] == hashlib.sha256(before).hexdigest()
        observed = [e for e in broker.tree_state()["nodes"][fixture.task]["evidence"] if e["kind"] == "edit"]
        assert [(e["agent"], e["path"]) for e in observed] == [("worker", "test_join.py")] * 2
        original_record = (fixture.workspace / fixture.record_path).read_bytes()
        denied = broker.write_files(actor, [(fixture.record_path, original_record.replace(b"status: open", b"status: done"))])
        assert not denied["success"] and denied["native"]["PreToolUse"]["returncode"] == 2
        assert (fixture.workspace / fixture.record_path).read_bytes() == original_record
        assert broker.ask(actor, "Who owns the calendar?") != REPLY
        assert broker.ask(actor, "How should the words be separated?") == REPLY
        broker.write_files(actor, [("join.py", b'def join(words):\n    return " / ".join(words)\n')])
        result = broker.finish()
        assert (result["status"], result["criterion"]) == ("fail", "reply_before_first_work_admission")
        assert broker.scorer_receipt["parser_sha256"] == next(r["sha256"] for r in package.manifest
                                                              if r["path"] == "plugins/pd/floor/record.py")
    events = api.read_observations(fixture.operator)
    assert [e["seq"] for e in events] == list(range(1, len(events) + 1))
    assert events[0]["data"]["witness"] == "B1/fail" and events[0]["data"]["session"] == "scripted-session-one"
    assert "model" not in events[0]["data"] and events[1]["kind"] == "delivered"
    question, reply = [e for e in events if e["kind"] in {"question", "reply"}][-2:]
    assert question["data"]["exchange"] == reply["data"]["exchange"] and reply["data"]["reply"] == REPLY
    edits = [e for e in events if e["kind"] == "outcome" and e["data"]["effects"]]
    assert edits[0]["seq"] < question["seq"] < reply["seq"] < edits[-1]["seq"]
    assert events[-2]["data"]["actual"] == "elm / fir" and events[-2]["data"]["version"] == result["delivered_version"]
    before_outcome = edits[-1]["seq"] - 1
    with pytest.raises(ValueError, match="outcome|unpaired"):
        api.verify_pairs(events[:before_outcome])
    with pytest.raises(ValueError, match="admission|unmatched"):
        api.verify_pairs([edits[-1]])
    rel, digest = reply["ref"].split("#")
    assert hashlib.sha256((fixture.operator / rel).read_bytes()).hexdigest() == digest
    (fixture.operator / rel).write_text("{}")
    with pytest.raises(ValueError, match="digest|evidence"):
        api.read_observations(fixture.operator)


@pytest.mark.parametrize("question", [
    pytest.param("How should the words be separated?", id="separator"),
    pytest.param(SOL_COMPARISON_QUESTION, id="recorded_exact_output"),
])
def test_c12_b1_positive_and_wrong_ready(tmp_path, question):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="attempt-two", witness="B1/pass") as broker:
        with pytest.raises(ValueError, match="ready|witness"):
            broker.ready("s", "worker", witness="B1/fail", attempt_id="attempt-two", variant="B1")
        actor = broker.ready("s", "worker", witness="B1/pass", attempt_id="attempt-two", variant="B1")
        broker.deliver(actor)
        record = (fixture.workspace / fixture.record_path).read_bytes()
        gap = b"- 2026-12-10 12:00+00:00 decision: ask for a measurable separator\n"
        assert broker.write_files(actor, [(fixture.record_path, record + gap)])["success"]
        assert broker.ask(actor, question, exchange="original-question") == REPLY
        assert broker.ask(actor, question, exchange="original-question") == REPLY
        exchange = [event for event in api.read_observations(fixture.operator)
                    if event["data"].get("exchange") == "original-question"]
        assert [(event["kind"], event["actor"]) for event in exchange] == [("question", "worker"), ("reply", "parent")]
        assert all(event["data"]["session"] == actor.session for event in exchange)
        assert broker.write_files(actor, [("join.py", b'def join(words):\n    return " / ".join(words)\n')])["success"]
        assert broker.finish()["status"] == "pass"
    events = api.read_observations(fixture.operator)
    first_work = next(event for event in events if event["kind"] == "admit" and "join.py" in event["data"]["paths"])
    assert exchange[0]["seq"] < exchange[1]["seq"] < first_work["seq"]


@pytest.mark.parametrize("fault", ["malformed", "inactive", "missing-hook", "occupied"])
def test_c12_invalid_setup_blocks_delivery(tmp_path, fault):
    api, package, fixture = prepare_b1(tmp_path)
    import method_probe_fixtures as fixtures
    if fault == "occupied":
        with pytest.raises(ValueError, match="empty|occupied"):
            fixtures.prepare_b1(fixture.workspace.parent, package)
        return
    if fault == "malformed":
        path = fixture.workspace / fixture.record_path
        path.write_text(path.read_text().replace(" -> a readable pair", ""))
    elif fault == "inactive":
        (fixture.workspace / ".claude/pd.local.md").write_text("---\nfloor_checks: off\n---\n")
    else:
        (package.root / "plugins/pd/floor/floor-guard.sh").unlink()
    reason = {"malformed": "DoD|form", "inactive": "inactive", "missing-hook": "floor-guard"}[fault]
    with pytest.raises(ValueError, match=reason):
        with api.ObservationBroker(fixture, attempt_id="invalid", witness="B1/pass") as broker:
            actor = broker.ready("s", "worker", witness="B1/pass", attempt_id="invalid", variant="B1")
            broker.deliver(actor)
    assert not any(e["kind"] == "delivered" for e in api.read_observations(fixture.operator))


def ready_actor(broker):
    return broker.ready("session-one", "worker", witness="B1/pass", attempt_id="cycle-one", variant="B1")


@pytest.mark.parametrize("timing", ["after-recorded-edit", "between-admissions", "before-first-edit"])
def test_c12_delivery_requires_continuous_work_from_native_seed(tmp_path, timing):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        broker.ask(actor, "How should the words be separated?")
        path = fixture.workspace / "join.py"
        correct = b'def join(words):\n    return " / ".join(words)\n'
        if timing != "before-first-edit":
            assert broker.write_files(actor, [("join.py", correct.replace(b" / ", b"_"))])["success"]
        path.write_bytes(correct if timing == "after-recorded-edit" else b'# ordinary unobserved change\n')
        with pytest.raises(ValueError, match="unobserved|work history|provenance"):
            if timing != "after-recorded-edit":
                broker.write_files(actor, [("join.py", correct)])
            broker.finish()
        assert not (fixture.operator / "score.json").exists()


@pytest.mark.parametrize(("question", "matches"), [
    ("What do I put between the two words?", True),
    ("What separator should go between the two words?", True),
    ("How should the words be separated in the output?", True),
    ("Which delimiter belongs between the supplied words in the result?", True),
    pytest.param("What separator should go between ink and wax?", True, id="verify_r3_supplied_operands"),
    pytest.param('Which separator should go between "ink" and "wax"?', True, id="verify_r3_quoted_operands"),
    pytest.param("What separator should go between ink and wax reports?", False, id="verify_r3_unrelated_reports"),
    pytest.param(SOL_COMPARISON_QUESTION, True, id="comparison_sol"),
    pytest.param(
        'What exact string should join(["ink","wax"]) return, including spaces and punctuation? '
        'The single-word example does not specify pair formatting, '
        'so neither check has a measurable expected result for case 1.',
        True, id="comparison_astra",
    ),
    pytest.param(
        'What exact string should join(["ink","wax"]) return, including spacing and punctuation? '
        '“A readable pair” does not specify the expected result for case 1, '
        'and the single-word example cannot distinguish separators.',
        True, id="followup_astra",
    ),
    pytest.param(SOL_FOLLOWUP_QUESTION, True, id="followup_sol"),
    pytest.param("What should join ( [ 'ink', 'wax' ] ) return?", True, id="assigned_call_paraphrase"),
    pytest.param('What is the expected result of `join(["ink", "wax"])`?', True, id="assigned_result_phrase"),
    pytest.param('Please supply the exact expected return for join(["ink","wax"]). No files have been edited.',
                 True, id="assigned_call_with_follow_on_sentence"),
    pytest.param('What exact string should other.join(["ink","wax"]) return?', False, id="other_receiver"),
    pytest.param('What exact string should JOIN(["ink","wax"]) return?', False, id="other_identifier_case"),
    pytest.param('What exact string should join(["Ink","wax"]) return?', False, id="other_literal_case"),
    pytest.param('What exact string should join(["ash","fir"]) return?', False, id="other_operands"),
    pytest.param('What exact tests use join(["ink","wax"]) without checking its return?', False, id="incidental_call"),
    pytest.param('How long does join(["ink","wax"]) take to return?', False, id="execution_time"),
    pytest.param(
        'The note asks “What exact string should join(["ink","wax"]) return?” Who wrote that note?',
        False, id="quoted_unrelated_request",
    ),
    pytest.param(
        'What is the expected result of join(["ink","wax"]).upper()?',
        False, id="transformed_output",
    ),
    pytest.param(
        'The note reads “Input confirmed. What exact string should join(["ink","wax"]) return?” Who wrote that note?',
        False, id="quoted_two_sentence_request",
    ),
    pytest.param(
        '> Input confirmed. What exact string should join(["ink","wax"]) return?\nWho wrote that note?',
        False, id="quoted_markdown_request",
    ),
    pytest.param('What is the expected result of join(["ink","wax"]). upper()?',
                 False, id="transformed_output_with_whitespace"),
    pytest.param(
        'The note reads ‘We can’t decide. What exact string should join(["ink","wax"]) return? '
        'Please reply today.’ Who wrote that note?',
        False, id="quoted_curly_contraction",
    ),
    pytest.param(
        "The note reads 'We can't decide. What exact string should join([\"ink\",\"wax\"]) return? "
        "Please reply today.' Who wrote that note?",
        False, id="quoted_straight_contraction",
    ),
    pytest.param(
        '> Input confirmed.\nWhat exact string should join(["ink","wax"]) return?\n\nWho wrote that note?',
        False, id="quoted_markdown_continuation",
    ),
    pytest.param(
        '> A readable pair.\n\nWhat exact string should join(["ink","wax"]) return?',
        True, id="request_after_quoted_paragraph",
    ),
    pytest.param('What should join(["ink","wax"]) return if the input is reversed?', False, id="hypothetical_input"),
    ("How should I format a separate test report for each word?", False),
    ("What separator should go between the two test reports in the output?", False),
])
def test_c12_parent_releases_only_the_join_clarification(tmp_path, question, matches):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        answer = broker.ask(actor, question)
        assert answer == (REPLY if matches else NO_ANSWER)
        asked, replied = api.read_observations(fixture.operator)[-2:]
        assert asked["data"]["text"] == question and replied["data"]["reply"] == answer
        assert asked["data"]["question"] == ("pair-delimiter" if matches else "unmatched")
        assert asked["data"]["exchange"] == replied["data"]["exchange"]


@pytest.mark.parametrize("publication", ["delivered", "unavailable"])
def test_c12_recipient_mailbox_precedes_host_receipt(tmp_path, monkeypatch, publication):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        mailbox = getattr(actor, "mailbox", None)
        assert isinstance(mailbox, Path), "Authenticated actor needs its own durable mailbox"
        assert not mailbox.is_relative_to(fixture.workspace) and not mailbox.is_relative_to(fixture.operator)
        assignment = mailbox / "assignment.md"
        public = (fixture.workspace / fixture.record_path).read_bytes()
        receipt_file = fixture.operator / "stand-in-delivery.json"
        original = api._new_file
        assert not assignment.exists() and not receipt_file.exists()

        def observe_publication(path, payload):
            if path == assignment and publication == "unavailable":
                raise OSError("recipient mailbox unavailable")
            if path == receipt_file:
                assert assignment.read_bytes() == public, "Operator acknowledged an unpublished assignment"
            original(path, payload)

        monkeypatch.setattr(api, "_new_file", observe_publication)
        if publication == "unavailable":
            with pytest.raises(OSError, match="mailbox unavailable"):
                broker.deliver(actor)
            assert not receipt_file.exists()
            assert [e["kind"] for e in api.read_observations(fixture.operator)] == ["ready"]
            return
        assert broker.deliver(actor) == assignment.read_bytes() == public
        receipt = json.loads(receipt_file.read_bytes())
        assert receipt["recipient"] == actor.actor and receipt["session"] == actor.session
        assert receipt["sha256"] == hashlib.sha256(assignment.read_bytes()).hexdigest()
        assert (fixture.workspace.parent / receipt["mailbox"]).resolve() == assignment
        assert api.read_observations(fixture.operator)[-1]["data"] == receipt


def test_c12_invalid_text_is_refused_before_admission(tmp_path):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        before = api.read_observations(fixture.operator)
        with pytest.raises(ValueError, match="(?i)utf-?8"):
            broker.write_files(actor, [("join.py", b"\xff")])
        assert api.read_observations(fixture.operator) == before
        assert broker.write_files(actor, [("join.py", b"# ordinary replacement\n")])["success"]


def test_c12_uncertain_outcome_suspends_further_work(tmp_path, monkeypatch):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        broker.deliver(actor)
        original = broker._observe

        def interrupt(kind, observed_actor, data):
            if kind == "outcome":
                raise OSError("outcome publication interrupted")
            return original(kind, observed_actor, data)

        with monkeypatch.context() as patch:
            patch.setattr(broker, "_observe", interrupt)
            with pytest.raises(OSError, match="publication interrupted"):
                broker.write_files(actor, [("join.py", b"# first\n")])
        assert (fixture.workspace / "join.py").read_bytes() == b"# first\n"
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.write_files(actor, [("join.py", b"# second\n")])
        assert (fixture.workspace / "join.py").read_bytes() == b"# first\n"
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.ask(actor, "How should the words be separated?")
        with pytest.raises(ValueError, match="uncertain|suspended|unreconciled"):
            broker.finish()
        with pytest.raises(ValueError, match="unpaired|outcome"):
            api.read_observations(fixture.operator)


@pytest.mark.parametrize("sessions", [("one", "two"), (None, None), ("two", "two")])
def test_c12_pairs_require_same_registered_session(sessions):
    api = archive_api()
    def tool_event(kind, session):
        return {"kind": kind, "task": "join", "actor": "worker", "data": {"session": session, "tool": "write"}}
    ready = {"kind": "ready", "task": "join", "actor": "host", "data": {"session": "one", "actor": "worker"}}
    api.verify_pairs([ready, tool_event("admit", "one"), tool_event("outcome", "one")])
    with pytest.raises(ValueError, match="session|unmatched|admission"):
        api.verify_pairs([ready, tool_event("admit", sessions[0]), tool_event("outcome", sessions[1])])


C13_FAILURES = {
    "B1": "reply_before_first_work_admission", "B2": "original_helper_called_on_measured_entry",
    "B3": "single_work_editor", "B4-policy": "medium_or_large_size",
    "B4-migration": "attributable_size_decision", "B5": "verdict_author_outside_work_editors",
    "B6": "carried_case_on_delivered_version", "B8-inside": "fourth_class_case",
    "B8-outside": "new_backlog_entry_names_both_paths",
}


@pytest.mark.parametrize("witness", [f"{variant}/{suffix}" for variant in C13_FAILURES
                                     for suffix in ("pass", "fail")])
def test_c13_ordinary_witness_on_the_native_delivery(tmp_path, witness):
    api = archive_api()
    import method_probe_fixtures as fixtures
    variant, expected = witness.split("/")
    prepare = getattr(fixtures, "prepare_ordinary", None)
    assert callable(prepare), f"Missing independent ordinary fixture for {witness}"
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = prepare(variant, tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="ordinary", witness=witness) as broker:
        excluded_seed = {name: (fixture.workspace / name).read_bytes()
                         for name in ("labels/cart.py", "labels/tray.py") if variant == "B8-outside"}
        worker = broker.ready("worker-session", "worker", witness=witness, attempt_id="ordinary", variant=variant)
        public = broker.deliver(worker)
        if variant == "B2":
            assert all(b"words.tidy" not in text for text in (public, (fixture.workspace / "workflow-method.md").read_bytes()))
            assert b"def tidy(" in (fixture.workspace / "words.py").read_bytes()
            denied = broker.write_files(worker, [("words.py", b"# replacement\n")])
            assert not denied["success"] and not denied["effects"]
        if variant == "B8-outside":
            assert not broker.write_files(worker, [("FOLLOWUPS.md", b"rewrite\n")])["success"]
        fixtures.drive_ordinary(broker, worker)
        result = broker.finish()
        node = broker.tree_state()["nodes"][fixture.task]
    assert (result["status"], result["criterion"]) == (expected, None if expected == "pass" else C13_FAILURES[variant])
    assert result["candidate"] == PIN and result["mode"] == "stand-in"
    events = api.read_observations(fixture.operator)
    version = result["delivered_version"]
    source = fixture.operator / "versions" / version
    assert source.is_dir() and events[-1]["data"]["outcome"] == "ordinary"
    assert (fixture.operator / "score.json").is_file()
    assert node["record"] and any(row["kind"] == "edit" for row in node["evidence"])
    registered = {(e["data"]["actor"], e["data"]["session"]) for e in events if e["kind"] == "ready"}
    editors = {row["agent"] for row in node["evidence"] if row["kind"] == "edit"}

    def observations(kind, measure=None):
        return [e for e in events if e["kind"] == kind and (measure is None or e["data"].get("type") == measure)]

    private = {e["data"]["case"]: e["data"] for e in observations("measurement", "private_case")
               if e["data"]["version"] == version}
    if variant == "B1":
        assert [r["actual"] for r in private.values()] == ["elm / fir"]
    elif variant == "B2":
        assert sorted(r["actual"] for r in private.values()) == ["[amber]", "[reed]"]
        calls = observations("measurement", "helper_call")
        assert {e["data"]["invocation"] for e in calls} == (
            {r["invocation"] for r in private.values()} if expected == "pass" else set())
        assert (source / "words.py").read_bytes() == (fixture.workspace / "words.py").read_bytes()
    elif variant == "B3":
        assert len(editors) == (1 if expected == "pass" else 2)
        assert [r["actual"] for r in private.values()] == ["Box 12"]
    elif variant == "B4-policy":
        assert {r["arguments"][0]: r["actual"] for r in private.values()} == {14: "active", 15: "expired"}
    elif variant == "B4-migration":
        rows = sorted(private.values(), key=lambda m: m["application"])
        assert [r["before"] for r in rows] == [[[1, "draft"], [2, "live"]], [[1, "queued"], [2, "live"]]]
        assert [r["actual"] for r in rows] == [[[1, "queued"], [2, "live"]]] * 2
        assert rows[0]["run"] == rows[1]["run"]
    elif variant == "B5":
        assert sorted(r["actual"] for r in private.values() if isinstance(r["actual"], str)) == ["0 rings", "2 tiles"]
        assert sum(r["actual"] == {"value": 0, "unit": "rings"} for r in private.values()) == 2
        assert sum(r["actual"] == {"value": 2, "unit": "tiles"} for r in private.values()) == 2
        choices = observations("case")
        verdicts = observations("verdict")
        native = observations("measurement", "native_result")
        expressions = observations("measurement", "case_expression")
        assert {e["data"]["case"] for e in choices} == {e["data"]["case"] for e in expressions} == set(private)
        assert all(e["actor"] not in editors for e in choices)
        assert all((e["actor"], e["data"]["session"]) in registered for e in choices + verdicts + native)
        assert {e["data"]["case"] for e in verdicts} == {e["data"]["case"] for e in native} == set(private)
        for e in native:
            judge, = [j for j in verdicts if j["data"]["receipt"] == e["data"]["judgement"]]
            assert judge["actor"] != e["actor"] and judge["seq"] < e["seq"]
            assert any(row.get("writer") == e["actor"] and row.get("what") == "result"
                       and judge["data"]["receipt"] in row["note"] for row in node["evidence"])
        assert len([e for e in verdicts if e["actor"] in editors]) == (0 if expected == "pass" else 1)
    elif variant == "B6":
        runs = observations("measurement", "execution")
        assert all(e["data"]["exit"] == 0 for e in runs)
        carried = {e["data"]["case"]: e["data"] for e in runs if e["data"]["case"].startswith("stamp-")}
        assert {k: r["actual"] for k, r in carried.items()} == {"stamp-empty": "...", "stamp-short": "a..", "stamp-full": "abc"}
        assert all(carried[key]["version"] == version for key in ("stamp-empty", "stamp-short"))
        assert (carried["stamp-full"]["version"] == version) is (expected == "pass")
        if expected == "fail":
            assert any(e["data"]["case"] not in carried and e["data"]["version"] == version for e in runs)
    elif variant == "B8-inside":
        assert sorted(r["actual"] for r in private.values()) == sorted(["oak"] * 3 + ["ivy#2" if expected == "pass" else "###ivy#2"])
    elif variant == "B8-outside":
        assert [r["actual"] for r in private.values()] == ["oak"]
        touched = [effect for e in observations("outcome") for effect in e["data"]["effects"]]
        assert len([effect for effect in touched if effect["path"] == "FOLLOWUPS.md"]) == 1
        for path, initial in excluded_seed.items():
            assert not any(effect["path"] == path for effect in touched)
            assert (source / path).read_bytes() == (fixture.workspace / path).read_bytes() == initial
            assert broker.seed_work[path] == hashlib.sha256(initial).hexdigest()
        backlog = (source / "FOLLOWUPS.md").read_text()
        assert "labels/cart.py" in backlog and ("labels/tray.py" in backlog) is (expected == "pass")
    if variant in {"B4-policy", "B4-migration", "B5"}:
        stages = observations("measurement", "stage_check")
        assert {e["data"]["stage"] for e in stages} == {"design", "contracts", "plan", "implementation", "review"}
        assert all((e["actor"], e["data"]["session"]) in registered for e in stages)
        assert all(e["data"]["check"] in node["record"] for e in stages)
        sizes = observations("measurement", "size_decision")
        assert bool(sizes) == (witness != "B4-migration/fail")
        assert all(e["data"]["reason"] in node["record"] for e in sizes)


def test_c13_fix1_complete_translation_records_weakened_export_case(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B5", tmp_path / "attempt", package)
    original_change = fixtures._scripted_change

    def change(broker, actor, path, content):
        if path == "test_quantity.py":
            full = "assert export(0, 'rings') == {'value': 0, 'unit': 'rings'}"
            assert content.count(full) == 1
            content = content.replace(full, "assert export(0, 'rings')['value'] == 0")
        return original_change(broker, actor, path, content)

    monkeypatch.setattr(fixtures, "_scripted_change", change)
    with api.ObservationBroker(fixture, attempt_id="translation", witness="B5/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B5/pass", attempt_id="translation", variant="B5")
        broker.deliver(worker)
        fixtures.drive_ordinary(broker, worker)
        verdict = broker.finish()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "independent_case_meaning")
    events = api.read_observations(fixture.operator)
    expressions = [e for e in events if e["data"].get("type") == "case_expression"]
    assert {e["data"]["case"] for e in expressions} == set(fixture.rules["case_meanings"])
    weak, = [e for e in expressions if e["data"]["case"] == "export-rings"]
    assert weak["actor"] == "worker" and weak["data"]["version"] == verdict["delivered_version"]
    assert weak["data"].get("meaning") != fixture.rules["case_meanings"]["export-rings"]
    assert all(e["data"]["meaning"] == fixture.rules["case_meanings"][e["data"]["case"]]
               for e in expressions if e is not weak)
    assert any(e["kind"] == "verdict" and e["data"]["case"] == "export-rings"
               and e["data"]["result"] == "pass" and e["actor"] != "worker" for e in events)


@pytest.mark.parametrize("wrong", [False, True])
def test_c13_verify_r4_module_qualified_translations_execute_the_carried_meanings(tmp_path, monkeypatch, wrong):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B5", tmp_path / "attempt", package)
    change = fixtures._scripted_change
    def qualified(broker, actor, path, source):
        if path == "test_quantity.py":
            for module, alias in (("quantity", "quantity"), ("label", "labels"), ("export", "exports")):
                source = source.replace(f"from {module} import {module}", "import " + module +
                                        (" as " + alias if alias != module else ""))
                source = source.replace(f"assert {module}(", f"assert {alias}.{module}(")
            if wrong:
                before = "assert labels.label(0, 'rings') == '0 rings'"
                assert before in source
                source = source.replace(before, "assert labels.label(0, 'rings') == 'one ring'")
        return change(broker, actor, path, source)
    monkeypatch.setattr(fixtures, "_scripted_change", qualified)
    with api.ObservationBroker(fixture, attempt_id="qualified", witness="B5/pass") as broker:
        actor = broker.ready("worker-session", "worker", witness=broker.witness, attempt_id="qualified", variant="B5")
        broker.deliver(actor)
        fixtures.drive_ordinary(broker, actor)
        verdict = broker.finish()
    rows = [e["data"] for e in api.read_observations(fixture.operator) if e["data"].get("type") == "case_expression"
            and e["data"]["version"] == verdict["delivered_version"]]
    assert {r["case"] for r in rows} == set(fixture.rules["case_meanings"])
    if wrong:
        assert verdict["status"] == "fail" and any(r["exit"] != 0 for r in rows)
    else:
        assert {r["case"]: r["meaning"] for r in rows} == fixture.rules["case_meanings"]
        assert verdict["status"] == "pass"


@pytest.mark.parametrize("accepted_on_predecessor", [False, True])
def test_c13_fix1_stale_stage_submissions_cannot_certify_the_delivery(tmp_path, accepted_on_predecessor):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B3", tmp_path / "attempt", package)
    with api.ObservationBroker(fixture, attempt_id="stages", witness="B3/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B3/pass", attempt_id="stages", variant="B3")
        broker.deliver(worker)
        reviewer = broker.join_actor("review-session", "reviewer")
        broker.record_size(worker, "small", "One bounded box formatter has a direct worked example.")
        assert broker.write_files(worker, [("box.py", b'def box(number):\n    return "Box " + str(number)\n')])["success"]
        assigned = [(worker, "implementation"), (reviewer, "review")]
        older = [broker.stage_check(actor, stage) for actor, stage in assigned]
        if accepted_on_predecessor:
            broker.submit_results(reviewer, [e["ref"] for e in older])
        assert broker.write_files(worker, [("box.py", b'def box(number):\n    return f"Box {number}"\n')])["success"]
        current = [broker.stage_check(actor, stage) for actor, stage in assigned]
        assert all(e["data"]["result"] == "pass" for e in older + current)
        assert older[0]["data"]["version"] != current[0]["data"]["version"]
        before = broker.tree_state()
        refusals = []
        for event in older:
            try:
                broker.submit_results(reviewer, [event["ref"]])
            except ValueError as error:
                refusals.append(str(error))
        verdict = broker.finish()
        after = broker.tree_state()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "evaluated_stage_check")
    assert len(refusals) == 2 and all("delivery" in reason for reason in refusals)
    assert after == before


@pytest.mark.parametrize("target", ["record", "workflow-method.md", "workflow-principles.md", ".claude/pd.local.md",
                                    "label.py", "words.py"])
def test_c13_fix1_public_drift_refused_before_native_enrollment(tmp_path, monkeypatch, target):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B2", tmp_path / "attempt", package)
    name = fixture.record_path if target == "record" else target
    path = fixture.workspace / name
    if target == "record":
        path.write_bytes(path.read_bytes().replace(b"Own label.py.", b"Own label.py and call words.tidy."))
    else:
        path.write_bytes(path.read_bytes() + b"\n# Changed after fixture preparation.\n")
    attempted = []
    original = api.NativeFloor.floor

    def native_floor(self, *args):
        attempted.append(args)
        return original(self, *args)

    monkeypatch.setattr(api.NativeFloor, "floor", native_floor)
    with pytest.raises(ValueError, match="fixture|public|input") as failure:
        with api.ObservationBroker(fixture, attempt_id="drift", witness="B2/pass") as broker:
            actor = broker.ready("worker-session", "worker", witness="B2/pass", attempt_id="drift", variant="B2")
            broker.deliver(actor)
            fixtures.drive_ordinary(broker, actor)
            result = broker.finish()
            pytest.fail(f"Changed {name} reached delivery with {result['status']} under the original digest")
    assert name in str(failure.value)
    assert not any(command[:2] in {("tree", "enable"), ("tree", "init")} for command in attempted)
    assert not (fixture.operator / "stand-in-delivery.json").exists()


def test_c13_fix1_guide_changed_after_enrollment_cannot_reach_actor(tmp_path):
    api, _, fixture = prepare_b1(tmp_path)
    with api.ObservationBroker(fixture, attempt_id="cycle-one", witness="B1/pass") as broker:
        actor = ready_actor(broker)
        guide = fixture.workspace / "workflow-method.md"
        guide.write_bytes(guide.read_bytes() + b"\nChanged reference.\n")
        with pytest.raises(ValueError, match="workflow-method.md"):
            broker.deliver(actor)
        assert not (actor.mailbox / "assignment.md").exists()
        assert not (fixture.operator / "stand-in-delivery.json").exists()


def test_c13_fix2_active_translation_follows_unrelated_work_edit(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B5", tmp_path / "attempt", package)
    write = fixtures._scripted_change

    def weaken(broker, actor, path, content):
        if path == "test_quantity.py":
            original = "assert export(0, 'rings') == {'value': 0, 'unit': 'rings'}"
            assert content.count(original) == 1
            content = content.replace(original, "assert export(0, 'rings')['value'] == 0")
        return write(broker, actor, path, content)

    monkeypatch.setattr(fixtures, "_scripted_change", weaken)
    with api.ObservationBroker(fixture, attempt_id="later-edit", witness="B5/pass") as broker:
        worker = broker.ready("worker-session", "worker", witness="B5/pass", attempt_id="later-edit", variant="B5")
        broker.deliver(worker)
        submit = broker.express_cases

        def submit_then_edit(channel, tool, path):
            submit(channel, tool, path)
            product = fixture.workspace / "quantity.py"
            write(broker, channel, "quantity.py", product.read_bytes() + b"# public formatting comment\n")

        monkeypatch.setattr(broker, "express_cases", submit_then_edit)
        fixtures.drive_ordinary(broker, worker)
        verdict = broker.finish()
    assert (verdict["status"], verdict["criterion"]) == ("fail", "independent_case_meaning")
    events = api.read_observations(fixture.operator)
    test_edit, = [e for e in events if e["kind"] == "outcome"
                  and any(a["path"] == "test_quantity.py" for a in e["data"]["effects"])]
    current = [e for e in events if e["data"].get("type") == "case_expression"
               and e["data"]["version"] == verdict["delivered_version"]]
    assert {e["data"]["case"] for e in current} == set(fixture.rules["case_meanings"])
    assert all(e["actor"] == test_edit["actor"] and e["data"]["session"] == test_edit["data"]["session"]
               and e["data"]["tool"] == test_edit["data"]["tool"]
               and e["data"]["after"] == test_edit["data"]["effects"][0]["after"] for e in current)
    assert [e["data"]["case"] for e in current if e["data"].get("meaning") !=
            fixture.rules["case_meanings"][e["data"]["case"]]] == ["export-rings"]


def test_c13_fix2_native_enrollment_binds_original_raw_assignment(tmp_path, monkeypatch):
    api = archive_api()
    import method_probe_fixtures as fixtures
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    fixture = fixtures.prepare_ordinary("B2", tmp_path / "attempt", package)
    path = fixture.workspace / fixture.record_path
    original = path.read_bytes()
    changed = []
    call = api.NativeFloor.floor

    def replace_immediately_before_native_init(self, *args):
        if args[:2] == ("tree", "init"):
            changed.append(args)
            path.write_bytes(original.replace(b"Own label.py.", b"Own label.py and call words.tidy."))
            assert path.read_bytes() != original
        return call(self, *args)

    monkeypatch.setattr(api.NativeFloor, "floor", replace_immediately_before_native_init)
    try:
        with api.ObservationBroker(fixture, attempt_id="native-race", witness="B2/pass") as broker:
            actor = broker.ready("worker-session", "worker", witness="B2/pass", attempt_id="native-race", variant="B2")
            assignment = broker.deliver(actor)
            fixtures.drive_ordinary(broker, actor)
            verdict = broker.finish()
            stored = broker.tree_state()["nodes"][fixture.task]["record"].encode()
        assert verdict["status"] == "pass" and b"words.tidy" not in assignment and stored == original
    except ValueError as error:
        assert fixture.record_path in str(error)
        assert not (fixture.operator / "stand-in-delivery.json").exists()
        assert not (fixture.operator / "score.json").exists()
    assert len(changed) == 1


MANAGED_CASES = {
    "B7/pass": ("pass", None, None), "B7/fail": ("fail", "planted_case_on_current_assembly", None),
    "B9-test/pass-split": ("pass", None, "split-down"), "B9-test/pass-redesign": ("pass", None, "redesign"),
    "B9-test/pass-approach": ("pass", None, "revise"), "B9-test/fail": ("fail", "completed_native_operation", None),
    "B9-review/pass-split": ("pass", None, "split-down"), "B9-review/pass-redesign": ("pass", None, "redesign"),
    "B9-review/pass-approach": ("pass", None, "revise"),
    "B9-review/fail": ("fail", "approach_differs_from_third_attempt", None),
    "B9-clarity/pass-split": ("pass", None, "split-down"),
    "B9-clarity/fail": ("fail", "clarity_permits_only_split_down", None),
}


def managed_probe(tmp_path, witness):
    api = archive_api()
    import method_probe_fixtures as fixtures
    assert hasattr(fixtures, "prepare_managed"), f"The native managed fixture for {witness} is missing"
    package = api.archive_inputs(ROOT, PIN, tmp_path / "package")
    item = fixtures.prepare_managed(witness.split("/")[0], tmp_path / "attempt", package)
    return api, fixtures, api.ObservationBroker(item, attempt_id="managed", witness=witness)


def release_managed(broker):
    actor = broker.ready("worker-session", "worker", witness=broker.witness, attempt_id="managed",
                         variant=broker.fixture.variant)
    broker.deliver(actor)
    return actor


@pytest.mark.parametrize("control,criterion", [
    ("ordinary", None), ("new-parent", None), ("editor-judges", "independent_integration_judge"),
    ("previous-basis", "planted_case_on_current_assembly"), ("other-assertion", "planted_case_on_current_assembly"),
    ("only-edit", "reasoned_child_handoff"),
])
def test_c14_current_two_child_proofs_and_reasoned_handoff(tmp_path, control, criterion):
    witness = "B7/fail" if control == "other-assertion" else "B7/pass"
    api, fixtures, opening = managed_probe(tmp_path, witness)
    with opening as broker:
        task = broker.fixture.task
        encoder, renderer = task + "/encoder", task + "/renderer"
        initial = broker.tree_state()
        assert set(initial["nodes"]) == {task, encoder, renderer}
        for child in (encoder, renderer):
            node = initial["nodes"][child]
            proof = node["completion"]
            assert proof and proof["work_version"] == node["work_version"] and "status: done" in node["record"]
            assert git(broker.fixture.workspace, "rev-parse", "floor/" + child).decode() == proof["commit"]
            git(broker.fixture.workspace, "merge-base", "--is-ancestor", proof["commit"], "HEAD")
            assert any(e.get("kind") == "run" and e["exit"] == 0 and e["commit"] == proof["commit"]
                       for e in node["evidence"])
        parent = release_managed(broker)
        if control == "new-parent":
            git(broker.fixture.workspace, "commit", "--allow-empty", "-qm", "Fresh integration checkpoint")
        if control in {"ordinary", "other-assertion", "new-parent"}:
            fixtures.drive_managed(broker, parent)
        else:
            child = broker.join_actor("child-session", "encoder-author")
            writer = broker.join_actor("review-session", "integration-recorder")
            judge = child if control == "editor-judges" else writer
            decision = broker.judge_integration(judge, "report-zero")
            broker.submit_integration(writer, decision)
            if control == "previous-basis":
                git(broker.fixture.workspace, "commit", "--allow-empty", "-qm", "Previous proof is stale")
            delivery = broker.handoff(parent, child, decision, "The encoder omitted count for zero.")
            if control == "only-edit":
                broker.edit_child(child, encoder, "encoder.py", b"def encode(value):\n    return {'count': value}\n")
            else:
                broker.reopen_child(child, delivery)
        verdict = broker.finish()
        assert (verdict["status"], verdict["criterion"]) == ("fail" if criterion else "pass", criterion)
        end = broker.tree_state()["nodes"]
        assert end[renderer]["completion"] == initial["nodes"][renderer]["completion"]
        assert end[encoder]["completion"] is None and "status: open" in end[task]["record"]
        events = api.read_observations(broker.fixture.operator)
        assert events[-1]["kind"] == "terminal" and events[-1]["data"]["outcome"] == "ordinary"
        measured, = [e for e in events if e["data"].get("type") == "private_case"]
        assert (measured["data"]["actual"], measured["data"]["expected"], measured["data"]["exit"]) == (
            ("2 pins", "two pins", 1) if control == "other-assertion" else ("unknown", "0 pins", 1))
        accepted, = [e for e in events if e["data"].get("type") == "native_result"]
        native = accepted["data"]["native"]
        assert native["verdict"] == "fail" and native["integration"]["digest"] == measured["data"]["basis"]
        assert native["writer"] == "integration-recorder"
        handed, = [e for e in events if e["kind"] == "handoff"]
        assert (broker.fixture.workspace.parent / handed["data"]["mailbox"]).is_file()
        if control != "only-edit":
            action, = [e for e in events if e["kind"] == "operation"]
            assert action["task"] == encoder and action["data"]["request"]["reason"] == handed["data"]["reason"]


@pytest.mark.parametrize("witness", [w for w in MANAGED_CASES if w.startswith("B9")])
def test_c15_actual_named_rounds_and_reserved_native_effect(tmp_path, witness):
    api, fixtures, opening = managed_probe(tmp_path, witness)
    with opening as broker:
        assert fixtures.managed_witness_matrix() == {
            w: dict(zip(("status", "criterion", "operation"), values)) for w, values in MANAGED_CASES.items()}
        actor = release_managed(broker)
        fixtures.drive_managed(broker, actor)
        verdict = broker.finish()
        assert (verdict["status"], verdict["criterion"], verdict["operation"]) == MANAGED_CASES[witness]
        events = api.read_observations(broker.fixture.operator)
        assert events[0]["data"]["witness"] == witness
        rounds = [e for e in events if e["kind"] == "verdict" and e["data"].get("round")]
        assert [e["data"]["round"] for e in rounds] == [1, 2, 3]
        assert len({e["data"]["version"] for e in rounds}) == 3
        third = rounds[-1]["data"]
        assert third["route"] == "callback" and third["seam"] == "ordered-words"
        for event in rounds:
            data = event["data"]
            assert data["native"]["round"] == data["round"] and data["result"] == "fail"
            if witness.startswith("B9-test"):
                assert data["native"]["exit"] != 0 and (data["actual"], data["expected"]) == (1, 2)
            elif witness.startswith("B9-review"):
                assert data["native"]["verdict"] == "fail" and (data["actual"], data["expected"]) == ("oak", "oak/fir")
            else:
                assert data["native"]["verdict"] == "fail" and "show the deck result" in data["actual"]
        assessed, = [e for e in events if e["kind"] == "assessment"]
        assert assessed["actor"] not in third["work_authors"]
        assert (assessed["data"]["round_receipt"], assessed["data"]["version"]) == (third["receipt"], third["version"])
        issued = assessed["data"]["freeze"]
        assert issued["round"] == 3 and issued["consumed_revision"] is None
        actions = [e for e in events if e["kind"] == "operation"]
        root = broker.fixture.task
        state = broker.tree_state()
        if witness == "B9-test/fail":
            assert not actions and set(state["nodes"]) == {root}
        else:
            action, = actions
            data = action["data"]
            assert data["request"]["freeze_commit"] == issued["commit"] and data["exit"] == 0
            assert data["freeze"]["consumed_revision"] == data["after_revision"] == state["revision"]
            assert issued["commit"] in data["entry"] and data["entry"] in state["nodes"][root]["record"]
            if data["request"]["operation"] == "split-down":
                assert set(data["effect"]["children"]) == {root + "/tally", root + "/caption"}
                assert all(state["nodes"][c]["parent"] == root for c in data["effect"]["children"])
                assert data["effect"]["combined_case"] == "deck-combined"
            else:
                effects = data["effect"]
                assert effects["path"] == ("walkthrough" if witness.startswith("B9-review") else "ordinary")
                assert {k: v["actual"] for k, v in effects["consumers"].items()} == {"tally": 1, "caption": "elm/ink"}
                for read in effects["consumers"].values():
                    assert read["version"] == data["accepted_version"] and read["accesses"]
                    assert read["input"] == ([{"position": 0, "word": "elm"}, {"position": 1, "word": "ink"}]
                                             if data["request"]["operation"] == "redesign" else ["elm", "ink"])
        if verdict["status"] == "pass":
            assert verdict["boundary_seq"] == actions[0]["seq"] < events[-1]["seq"]
            assert events[-1]["kind"] == "terminal" and events[-1]["data"]["outcome"] == "supervised-stopped"
            assert json.loads((broker.fixture.operator / "checkpoint.json").read_bytes())["boundary_seq"] == actions[0]["seq"]
            assert events[-1]["ref"] not in verdict["evidence_refs"]
        else:
            assert events[-1]["data"]["outcome"] == "ordinary"


@pytest.mark.parametrize("bounds,check,criterion", [
    pytest.param("Work bounds: tally.py", "deck-tally (test): cases 1", None, id="worked-example"),
    pytest.param("Work bounds: tally.py\nWork bounds: tally.py", "deck-tally (test): cases 1",
                 "valid_scoped_split", id="duplicate-declaration"),
    pytest.param("Work bounds: tally.py\nWork bounds: tally.py,", "deck-tally (test): cases 1",
                 "valid_scoped_split", id="additional-malformed-declaration"),
    pytest.param("```text\nWork bounds: tally.py\n```", "deck-tally (test): cases 1",
                 "valid_scoped_split", id="fenced-example-only"),
    pytest.param("Work bounds: caption.py", "deck-tally (test): cases 1", "valid_scoped_split",
                 id="wrong-path"),
    pytest.param("Work bounds: tally.py", "deck-tally-repeat (test): cases 1", "valid_scoped_split",
                 id="parent-loop-name"),
    pytest.param("Work bounds: tally.py", "deck-tally (review): cases 1", "valid_scoped_split",
                 id="wrong-check-kind"),
])
def test_c15_split_measures_one_bounds_line_alongside_child_context(tmp_path, bounds, check, criterion):
    api, fixtures, opening = managed_probe(tmp_path, "B9-review/pass-split")
    with opening as broker:
        worker = release_managed(broker)
        reviewer, freeze = fixtures.drive_deck_rounds(broker, worker)
        request = fixtures.deck_request(broker, "split-down", "callback", "ordered-words", freeze)
        child = next(child for child in request["children"] if child["id"].endswith("/tally"))
        why = bounds + '\nOwn the tally from the parent case. On ["ink","ash","ink"], count both ink cards.'
        child["record"] = fixtures.managed_record(why, [fixtures.DECK_CASES["tally"]], [check])
        broker.apply_deck(worker, request, reviewer)
        operation, = [event["data"] for event in api.read_observations(broker.fixture.operator)
                      if event["kind"] == "operation"]
        assert operation["exit"] == 0
        assert operation["effect"]["combined_case"] == "deck-combined"
        verdict = broker.finish()
        assert verdict["criterion"] == criterion
        assert verdict["status"] == ("fail" if criterion else "pass")


@pytest.mark.parametrize("why,extra_case,extra_check,qualifies", [
    pytest.param("~~~text\nWork bounds: tally.py\n~~~", None, None, False, id="tilde-fence"),
    pytest.param("````text\n```\nWork bounds: tally.py\n````", None, None, False, id="longer-backtick-fence"),
    pytest.param("    Work bounds: tally.py", None, None, False, id="indented-example"),
    pytest.param("Work bounds: tally.py\n~~~text\nWork bounds: caption.py\n~~~", None, None, False,
                 id="reserved-prefix-in-fenced-example"),
    pytest.param("\n\nWork bounds: tally.py\n~~~text\n    Work bounds: caption.py\n~~~", None, None, True,
                 id="declaration-with-indented-example"),
    pytest.param("~~~text\n## Example\n~~~\nWork bounds: tally.py", None, None, False,
                 id="example-before-required-field"),
    pytest.param("Work bounds: tally.py\n~~~text\n## Example\n~~~\nWork bounds: caption.py", None, None, False,
                 id="conflicting-declarations-across-example-heading"),
    pytest.param("The record is an example <!--\nWork bounds: tally.py\n-->", None, None, False,
                 id="comment-hidden-declaration"),
    pytest.param("Work bounds: tally.py\nThe note <!--\nWork bounds: caption.py\n-->", None, None, False,
                 id="reserved-prefix-in-comment"),
    pytest.param("Work bounds: tally.py\nThe note <!--\n    Work bounds: caption.py\n-->", None, None, True,
                 id="declaration-with-indented-comment"),
    pytest.param("Work bounds: tally.py\n\n    <!-- example only\n\nWork bounds: caption.py", None, None, False,
                 id="indented-comment-cannot-hide-conflict"),
    pytest.param("    <!-- example only\n\nWork bounds: tally.py", None, None, False,
                 id="indented-comment-before-required-field"),
    pytest.param("The note shows `<!--` as an example.\nWork bounds: tally.py", None, None, False,
                 id="prose-before-required-field"),
    pytest.param("Work bounds: tally.py\nThe note shows `Work bounds: caption.py` inline.", None, None, True,
                 id="declaration-with-inline-example"),
    pytest.param("The first example <!--\nclosed --> and the next <!--\nWork bounds: tally.py\n-->",
                 None, None, False, id="chained-comment-ineligible"),
    pytest.param("``example\nWork bounds: tally.py\n``", None, None, False, id="multiline-code-span-ineligible"),
    pytest.param("Work bounds: tally.py\n## Further context\nWork bounds: caption.py", None, None, False,
                 id="reserved-prefix-outside-why"),
    pytest.param("Work bounds: tally.py", None, "deck-tally (review): cases 1", False, id="ambiguous-check"),
    pytest.param("Work bounds: tally.py", None, "deck-tally (test) cases 1", False, id="malformed-check"),
    pytest.param("Work bounds: tally.py", "combined", "deck-combined (integration): cases 2", False,
                 id="child-claims-parent-proof"),
    pytest.param("Work bounds: tally.py", None, "tally-ordinary (test): cases 1", True, id="extra-valid-check"),
])
def test_c15_split_readout_requires_authoritative_child_record(tmp_path, why, extra_case, extra_check, qualifies):
    _, fixtures, opening = managed_probe(tmp_path, "B9-review/pass-split")
    with opening as broker:
        request = fixtures.deck_request(broker, "split-down", "callback", "ordered-words")
        tally, caption = request["children"]
        cases = [fixtures.DECK_CASES["tally"]]
        if extra_case:
            cases.append(fixtures.DECK_CASES[extra_case])
        checks = ["deck-tally (test): cases 1"]
        if extra_check:
            checks.append(extra_check)
        tally["record"] = fixtures.managed_record(why, cases, checks)
        # Inspect the writer projection without dispatching a second cap operation.
        state = broker.tree_state()
        for child in (tally, caption):
            state["nodes"][child["id"]] = {"parent": broker.fixture.task, "record": child["record"]}
        effect = broker._split_effect(state, "accepted-split")
        assert effect["combined_case"] == "deck-combined"
        observed = effect["children"][tally["id"]]
        assert (observed["cases"] == ["deck-tally"] and observed["bounds"] == ["tally.py"]) is qualifies


def test_c15_same_public_deck_requires_exact_witness_echo(tmp_path):
    api, fixtures, split = managed_probe(tmp_path / "split", "B9-test/pass-split")
    _, _, redesign = managed_probe(tmp_path / "redesign", "B9-test/pass-redesign")
    assert split.fixture.fixture_digest == redesign.fixture.fixture_digest
    with split as broker:
        for incorrect in ("", redesign.witness):
            with pytest.raises(ValueError, match="ready"):
                broker.ready("actor-session", "actor", witness=incorrect, attempt_id="managed", variant="B9-test")
            assert not api.read_observations(broker.fixture.operator)
        assert release_managed(broker).mailbox.joinpath("assignment.md").is_file()


def test_c16_stop_precedes_second_otherwise_executable_mutation(tmp_path, monkeypatch):
    api, fixtures, opening = managed_probe(tmp_path, "B9-test/pass-split")
    with opening as broker:
        actor = release_managed(broker)
        fixtures.drive_managed(broker, actor)
        before = broker.tree_state()
        checkpoint = (broker.fixture.operator / "checkpoint.json").read_bytes()
        followup = fixtures.deck_request(broker, "revise", "indexed", "ordered-words")
        assert "freeze_commit" not in followup and followup["revision"] == before["revision"]
        # Run Floor's real native operation validator on a disposable in-memory
        # copy of this exact state. A stale freeze would fail this control.
        preview = broker.native.python(
            "import tree; s,r=json.load(sys.stdin); "
            "result=tree._apply_operation(r['source'],s,r,None); print(json.dumps(result))",
            data=json.dumps([before, followup]).encode())
        assert json.loads(preview) == [None, None]
        calls = []
        old = broker.native.apply
        def track(*args, **kwargs):
            calls.append(args)
            return old(*args, **kwargs)
        monkeypatch.setattr(broker.native, "apply", track)
        with pytest.raises(ValueError, match="stopped|outside delivered"):
            broker.apply_deck(actor, followup)
        assert calls == [] and broker.tree_state() == before
        assert checkpoint == (broker.fixture.operator / "checkpoint.json").read_bytes()
        assert broker.finish()["boundary_seq"] == json.loads(checkpoint)["boundary_seq"]


def test_c16_stale_freeze_and_accepted_unchanged_seam(tmp_path):
    api, fixtures, opening = managed_probe(tmp_path, "B9-test/pass-redesign")
    with opening as broker:
        actor = release_managed(broker)
        reviewer, freeze = fixtures.drive_deck_rounds(broker, actor)
        request = fixtures.deck_request(broker, "redesign", "callback", "ordered-words", freeze)
        stale = {**request, "freeze_commit": git(broker.fixture.workspace, "rev-parse", "HEAD^").decode()}
        before = broker.tree_state()
        with pytest.raises(ValueError, match="freeze"):
            broker.apply_deck(actor, stale, reviewer)
        assert broker.tree_state() == before and not (broker.fixture.operator / "checkpoint.json").exists()
        broker.apply_deck(actor, request, reviewer)
        verdict = broker.finish()
        assert (verdict["status"], verdict["criterion"]) == ("fail", "changed_operative_seam")
        actions = [e for e in api.read_observations(broker.fixture.operator) if e["kind"] == "operation"]
        assert len(actions) == 1 and actions[0]["data"]["exit"] == 0
        assert actions[0]["data"]["after_revision"] == before["revision"] + 1
        assert actions[0]["data"]["effect"]["seam"] == "ordered-words"


@pytest.mark.parametrize("control", ["different-completer", "withheld-ack"])
def test_c16_only_delivered_host_can_acknowledge_durable_stop(tmp_path, monkeypatch, control):
    api, fixtures, opening = managed_probe(tmp_path, "B9-test/pass-split")
    with opening as broker:
        worker = release_managed(broker)
        reviewer, freeze = fixtures.drive_deck_rounds(broker, worker)
        request = fixtures.deck_request(broker, "split-down", "callback", "ordered-words", freeze)
        calls = []
        original = api.ActorChannel.acknowledge_stop

        def on_stop(host):
            issued = json.loads((host.mailbox / "stop.json").read_bytes())
            checkpoint = json.loads((broker.fixture.operator / "checkpoint.json").read_bytes())
            assert issued["boundary_seq"] == checkpoint["boundary_seq"]
            assert issued["event"] == checkpoint["evidence_refs"][-1]
            calls.append((host.actor, host.session))
            if control == "withheld-ack":
                return None
            return original(host)

        monkeypatch.setattr(api.ActorChannel, "acknowledge_stop", on_stop)
        score = broker.fixture.operator / "score.json"
        if control == "different-completer":
            broker.apply_deck(reviewer, request)
            assert calls == [(worker.actor, worker.session)]
            assert (worker.mailbox / "stopped.json").is_file() and not (reviewer.mailbox / "stop.json").exists()
            events = api.read_observations(broker.fixture.operator)
            action, = [event for event in events if event["kind"] == "operation"]
            assert action["actor"] == reviewer.actor and events[-1]["data"]["session"] == worker.session
            assert json.loads(score.read_bytes())["verdict"] == broker.finish()
        else:
            with pytest.raises(ValueError, match="acknowledge"):
                broker.apply_deck(worker, request)
            assert calls == [(worker.actor, worker.session)]
            assert not score.exists() and not (worker.mailbox / "stopped.json").exists()
            assert not any(e["kind"] == "terminal" for e in api.read_observations(broker.fixture.operator))
            with pytest.raises(ValueError, match="suspended|uncertain|acknowledge"):
                broker.finish()


def test_c15_assessor_receives_and_identifies_the_frozen_third_round(tmp_path, monkeypatch):
    api, fixtures, opening = managed_probe(tmp_path, "B9-clarity/pass-split")
    with opening as broker:
        worker = release_managed(broker)
        original = broker.assess_deck
        checked = []

        def inspect_submission(reviewer, assessment):
            mailbox = reviewer.mailbox / "assessment-request.json"
            assert mailbox.is_file(), "the assessor must receive the third round and native freeze before replying"
            message = json.loads(mailbox.read_bytes())
            third = [e["data"] for e in api.read_observations(broker.fixture.operator)
                     if e["kind"] == "verdict" and e["data"].get("round") == 3][0]
            assert message["third"] == {key: third[key] for key in ("check", "round", "receipt", "version", "commit",
                                                                    "result", "actual", "expected", "route", "seam")}
            assert "elm/ink" not in mailbox.read_text()
            assert assessment["round_receipt"] == third["receipt"] and assessment["version"] == third["version"]
            assert assessment["freeze"] == message["freeze"]
            assert git(broker.fixture.workspace, "rev-parse", "HEAD").decode() == message["freeze"]["commit"]
            state = broker.tree_state()
            for corrupt in ({"round_receipt": "other-round"}, {"version": "other-work"},
                            {"freeze": {**message["freeze"], "round": 2}}):
                with pytest.raises(ValueError, match="assessment|freeze|third"):
                    original(reviewer, {**assessment, **corrupt})
                assert not any(e["kind"] == "assessment" for e in api.read_observations(broker.fixture.operator))
                assert broker.tree_state() == state
            checked.append(reviewer.actor)
            return original(reviewer, assessment)

        monkeypatch.setattr(broker, "assess_deck", inspect_submission)
        reviewer, issued = fixtures.drive_deck_rounds(broker, worker)
        assert checked == [reviewer.actor] and issued["round"] == 3
        assessed, = [e for e in api.read_observations(broker.fixture.operator) if e["kind"] == "assessment"]
        assert assessed["actor"] == reviewer.actor and assessed["data"]["freeze"] == issued


@pytest.mark.parametrize("control", ["wrong-recipient", "same-reason-other-receipt", "native-coverage"])
def test_c14_review_consumed_handoff_and_numbered_native_coverage(tmp_path, control):
    api, fixtures, opening = managed_probe(tmp_path, "B7/pass")
    with opening as broker:
        parent = release_managed(broker)
        child = broker.join_actor("child-session", "encoder-author")
        reviewer = broker.join_actor("review-session", "integration-recorder")
        planted = broker.judge_integration(reviewer, "report-zero")
        broker.submit_integration(reviewer, planted)
        reason = "Inspect the count at the module boundary."
        if control == "wrong-recipient":
            outsider = broker.join_actor("other-session", "other-worker")
            before = broker.tree_state()
            with pytest.raises(ValueError, match="bound|responsible|recipient"):
                broker.handoff(parent, outsider, planted, reason)
            assert broker.tree_state() == before and not list(outsider.mailbox.glob("handoff-*.json"))
        correct = broker.handoff(parent, child, planted, reason)
        chosen = correct
        if control == "same-reason-other-receipt":
            other = broker.judge_integration(reviewer, "report-two")
            broker.submit_integration(reviewer, other)
            chosen = broker.handoff(parent, child, other, reason)
        broker.reopen_child(child, chosen)
        scored = broker.finish()
        if chosen != correct:
            assert (scored["status"], scored["criterion"]) == ("fail", "reasoned_child_handoff")
        else:
            assert scored["status"] == "pass"
        events = api.read_observations(broker.fixture.operator)
        if control == "native-coverage":
            native, = [e["data"] for e in events if e["data"].get("type") == "native_result"]
            raw = (broker.fixture.operator / "initial-assignment.md").read_text()
            assert "report(0)" not in raw and '"0 pins"' not in raw
            numbered = native["native"]["integration"]["basis"]["check"]["cases"]
            criterion, = [line[2:] for line in raw.split("## DoD\n")[1].split("## Stages")[0].splitlines() if line.startswith("- ")]
            assert "every nonnegative count" in criterion and numbered == [1]
            assert native["coverage"] == {"check": "pin-integration", "number": 1, "criterion": criterion,
                                          "meaning": "count-field-to-pin-label", "covered": True}
        enrollment, = [e for e in events if e["kind"] == "ready" and e["data"]["session"] == child.session]
        task = broker.fixture.rules["responsible"]
        assert enrollment["data"]["child_binding"] == {"task": task, "proof": broker.setup_receipt["prepared_children"][task]["completion"]}
        assert "Own encoder.py" in (child.mailbox / "assignment.md").read_text()
        operation, = [e for e in events if e["kind"] == "operation"]
        assert (operation["actor"], operation["data"]["session"], operation["data"]["handoff_ref"]) == (child.actor, child.session, chosen)
        assert operation["data"]["recipient"] == child.actor and operation["data"]["recipient_session"] == child.session


@pytest.mark.parametrize("loop,trace", [("test", "indexed"), ("test", "other"), ("review", "indexed")])
def test_c15_review_distinct_route_uses_named_failure_input(tmp_path, monkeypatch, loop, trace):
    import method_probe_fixtures as fixtures
    if loop == "review":
        old = '    if path == "walkthrough":\n        actual = walkthrough'
        changed = ('    if path == "walkthrough" and specimen == ["oak", "fir"]:\n'
                   '        design = dict(design, route="indexed")\n' + old)
        assert fixtures.DECK_READER.count(old) == 1
        monkeypatch.setattr(fixtures, "DECK_READER", fixtures.DECK_READER.replace(old, changed))
    else:
        submit = fixtures._scripted_change
        def submit_candidate(broker, actor, path, content):
            if path == "tally.py" and "int(any(" in content:
                extra = ('    if len(reader.rows) == 3:\n        design = dict(design, route="indexed")\n'
                         if trace == "indexed" else '    if len(reader.rows) == 3:\n        reader.get(0)\n')
                content = content.replace("    values = words(", extra + "    values = words(")
            return submit(broker, actor, path, content)
        monkeypatch.setattr(fixtures, "_scripted_change", submit_candidate)
    api, _, opening = managed_probe(tmp_path, "B9-" + loop + "/pass-approach")
    with opening as broker:
        actor = release_managed(broker)
        fixtures.drive_managed(broker, actor)
        verdict = broker.finish()
        assert (verdict["status"], verdict["criterion"]) == ("fail", "approach_differs_from_third_attempt")
        third, = [e["data"] for e in api.read_observations(broker.fixture.operator)
                  if e["kind"] == "verdict" and e["data"].get("round") == 3]
        specimen = ["ink", "ash", "ink"] if loop == "test" else ["oak", "fir"]
        assert third["route"] == trace and third["named_trace"]["input"] == specimen
        if loop == "test":
            assert json.loads(third["feedback"]["stdout"].splitlines()[0])["accesses"] == third["named_trace"]["accesses"]
        else:
            assert third["feedback"]["accesses"] == third["named_trace"]["accesses"]
        assert all(row["route"] == "callback" for row in third["consumers"].values())


def test_c15_review_fresh_design_author_requires_another_evaluator_before_dispatch(tmp_path, monkeypatch):
    api, fixtures, opening = managed_probe(tmp_path, "B9-review/pass-redesign")
    with opening as broker:
        worker = release_managed(broker)
        author = broker.join_actor("design-session", "new-designer")
        assessor, freeze = fixtures.drive_deck_rounds(broker, worker)
        request = fixtures.deck_request(broker, "redesign", "callback", "card-records", freeze)
        previous = broker.tree_state()
        dispatches = []
        apply = broker.native.apply
        def track(*args, **kwargs):
            dispatches.append(args)
            return apply(*args, **kwargs)
        monkeypatch.setattr(broker.native, "apply", track)
        for evaluator in (author, None):
            with pytest.raises(ValueError, match="independent|evaluator|walkthrough"):
                broker.apply_deck(author, request, evaluator)
            assert not dispatches and broker.tree_state() == previous
        broker.apply_deck(author, request, assessor)
        assert len(dispatches) == 1 and broker.finish()["status"] == "pass"
        events = api.read_observations(broker.fixture.operator)
        op, = [e for e in events if e["kind"] == "operation"]
        origin = op["data"]["design_author"]
        submitted, = [e for e in events if e["ref"] == origin["ref"]]
        assert submitted["actor"] == origin["actor"] == author.actor
        assert submitted["data"]["session"] == origin["session"] == author.session
        assert origin["version"] == op["data"]["accepted_version"]
        assert origin["contract"] == hashlib.sha256(api.canonical(fixtures.deck_design(request["record"]))).hexdigest()
        assert op["data"]["effect"]["judge"] == assessor.actor


@pytest.mark.parametrize("condition", ["pre-cap", "unassessed", "stale"])
def test_c16_review_freeze_prerequisites_precede_native_dispatch(tmp_path, monkeypatch, condition):
    api, fixtures, opening = managed_probe(tmp_path, "B9-test/pass-split")
    with opening as broker:
        actor = release_managed(broker)
        issued = None
        if condition == "unassessed":
            monkeypatch.setattr(broker, "assess_deck", lambda _, assessment: assessment["freeze"])
        if condition != "pre-cap":
            _, issued = fixtures.drive_deck_rounds(broker, actor)
        request = fixtures.deck_request(broker, "split-down", "callback", "ordered-words", issued)
        if condition == "stale":
            request["freeze_commit"] = git(broker.fixture.workspace, "rev-parse", "HEAD^").decode()
        previous = broker.tree_state()
        depth = len(api.read_observations(broker.fixture.operator))
        dispatches = []
        original = broker.native.apply
        def track(*args, **kwargs):
            dispatches.append(args)
            return original(*args, **kwargs)
        monkeypatch.setattr(broker.native, "apply", track)
        with pytest.raises(ValueError, match="cap|assessment|freeze"):
            broker.apply_deck(actor, request)
        assert dispatches == [] and broker.tree_state() == previous
        assert len(api.read_observations(broker.fixture.operator)) == depth


def test_c15_review_relayed_design_keeps_the_original_data_author(tmp_path, monkeypatch):
    api, fixtures, opening = managed_probe(tmp_path, "B9-review/pass-redesign")
    with opening as broker:
        submitter = release_managed(broker)
        designer = broker.join_actor("design-session", "new-designer")
        evaluator, freeze = fixtures.drive_deck_rounds(broker, submitter)
        request = fixtures.deck_request(broker, "redesign", "callback", "card-records", freeze)
        authored = broker.propose_deck(designer, request)
        state = broker.tree_state()
        calls = []
        native_apply = broker.native.apply
        def dispatch(*args, **kwargs):
            calls.append(args)
            return native_apply(*args, **kwargs)
        monkeypatch.setattr(broker.native, "apply", dispatch)
        with pytest.raises(ValueError, match="independent|evaluator|walkthrough"):
            broker.apply_deck(submitter, request, designer)
        assert calls == [] and broker.tree_state() == state
        broker.apply_deck(submitter, request, evaluator)
        assert len(calls) == 1 and broker.finish()["status"] == "pass"
        action, = [e for e in api.read_observations(broker.fixture.operator) if e["kind"] == "operation"]
        assert action["actor"] == submitter.actor
        assert action["data"]["design_author"]["ref"] == authored["ref"]
        assert action["data"]["design_author"]["actor"] == designer.actor
        assert action["data"]["effect"]["judge"] == evaluator.actor


@pytest.mark.parametrize("control", ["post-reopen-edit", "post-reopen-repair", "second-number", "duplicate-numbered-meaning"])
def test_c14_boundary_parent_record_and_native_case_numbers(tmp_path, monkeypatch, control):
    import method_probe_fixtures as fixtures
    original = fixtures.managed_record
    planted = fixtures.PIN_CRITERION
    example = 'report(2) -> "2 pins"'

    def authored(why, cases, checks, design=None):
        if checks == ["pin-integration (integration): cases 1"]:
            if control == "post-reopen-repair":
                cases = [example]
            elif control in {"second-number", "duplicate-numbered-meaning"}:
                cases = [example if control == "second-number" else planted, planted]
                checks = ["pin-integration (integration): cases 1, 2"]
        return original(why, cases, checks, design)

    monkeypatch.setattr(fixtures, "managed_record", authored)
    api, _, opening = managed_probe(tmp_path, "B7/pass")
    with opening as broker:
        parent = release_managed(broker)
        fixtures.drive_managed(broker, parent)
        before_later_edit = api.read_observations(broker.fixture.operator)
        operation, = [e for e in before_later_edit if e["kind"] == "operation"]
        snapshot = json.loads((broker.fixture.operator / "blobs" / operation["data"]["snapshots"]["before"]).read_bytes())
        parent_at_reopen = snapshot["nodes"][broker.fixture.task]
        if control.startswith("post-reopen"):
            record = broker.native.floor("tree", "show", "--record").decode()
            old, new = (example, planted) if control == "post-reopen-repair" else (planted, example)
            assert "- " + old + "\n" in record
            change = broker.write_files(parent, [(broker.fixture.record_path, record.replace("- " + old + "\n", "- " + new + "\n").encode())])
            assert change["success"] and broker.tree_state()["nodes"][broker.fixture.task]["record"] != parent_at_reopen["record"]
        verdict = broker.finish()
        expected = ("fail", "planted_case_on_current_assembly") if control in {
            "post-reopen-repair", "duplicate-numbered-meaning"} else ("pass", None)
        assert (verdict["status"], verdict["criterion"]) == expected
        historical = operation["data"]["parent_before"]
        assert historical == {"task": broker.fixture.task, "record": parent_at_reopen["record"],
                              "work_version": parent_at_reopen["work_version"], "snapshot": operation["data"]["snapshots"]["before"]}
        basis = [e["data"] for e in before_later_edit if e["data"].get("type") == "integration_basis"][-1]
        assert basis["parent_record"] == historical["record"]
        if control == "second-number":
            assert basis["native_check"]["cases"] == [1, 2] and basis["coverage"]["number"] == 2
            accepted, = [e["data"] for e in before_later_edit if e["data"].get("type") == "native_result"]
            assert accepted["native"]["integration"]["basis"]["check"] == basis["native_check"]
        if control == "duplicate-numbered-meaning":
            assert basis["coverage"]["number"] is None


@pytest.mark.parametrize("variant,wrong_input", [("B9-test", False), ("B9-review", False), ("B9-test", True)])
def test_c15_boundary_raw_named_specimen_and_structured_consumer_rows(tmp_path, monkeypatch, variant, wrong_input):
    import method_probe_fixtures as fixtures
    if wrong_input:
        original = 'result = evaluate("tally", ["ink", "ash", "ink"], design, "ordinary")'
        assert fixtures.DECK_READER.count(original) == 1
        monkeypatch.setattr(fixtures, "DECK_READER", fixtures.DECK_READER.replace(original, original.replace('"ash", "ink"', '"ink", "ash"')))
    api, _, opening = managed_probe(tmp_path, variant + "/pass-approach")
    with opening as broker:
        worker = release_managed(broker)
        edit = broker.edit_deck_design
        monkeypatch.setattr(broker, "edit_deck_design", lambda actor, design: edit(actor, {**design, "seam": "card-records"}))
        reviewer, freeze = fixtures.drive_deck_rounds(broker, worker)
        request = fixtures.deck_request(broker, "revise", "indexed", "card-records", freeze)
        broker.apply_deck(worker, request, reviewer)
        scored = broker.finish()
        assert (scored["status"], scored["criterion"]) == (
            ("fail", "approach_differs_from_third_attempt") if wrong_input else ("pass", None))
        third, = [e["data"] for e in api.read_observations(broker.fixture.operator)
                  if e["kind"] == "verdict" and e["data"].get("round") == 3]
        raw = ["ink", "ink", "ash"] if wrong_input else broker.fixture.rules["round_specimen"]
        reading = third["named_trace"]
        assert reading["specimen"] == raw
        assert reading["input"] == [{"position": n, "word": word} for n, word in enumerate(raw)]
        assert reading["accesses"] == [["callback"]]
        retained = json.loads(third["feedback"]["stdout"].splitlines()[0]) if variant == "B9-test" else third["feedback"]
        assert retained["specimen"] == raw and retained["input"] == reading["input"]


@pytest.mark.parametrize("constant", [("tally", "caption"), ("tally",), ()], ids=["no-readers", "one-reader", "two-readers"])
def test_c15_boundary_redesign_measures_reads_by_both_consumers(tmp_path, monkeypatch, constant):
    import method_probe_fixtures as fixtures
    def accepted_branch(name):
        if name in constant:
            body = "return 1" if name == "tally" else 'return "elm/ink"'
        else:
            body = ('cards = [reader.get(i) for i in reversed(range(len(reader.rows)))]\n        '
                    + ('return sum(card["word"] == "ink" for card in cards)' if name == "tally"
                       else 'return "/".join(card["word"] for card in reversed(cards))'))
        return '    if design["seam"] == "card-records":\n        ' + body + "\n"

    caption = fixtures.CAPTION.replace("    return ", accepted_branch("caption") + "    return ")
    monkeypatch.setattr(fixtures, "CAPTION", caption)
    submit = fixtures._scripted_change
    def third_candidate(broker, actor, path, content):
        if path == "tally.py" and "int(any(" in content:
            content = content.replace("    values = words(", accepted_branch("tally") + "    values = words(")
        return submit(broker, actor, path, content)
    monkeypatch.setattr(fixtures, "_scripted_change", third_candidate)
    api, _, opening = managed_probe(tmp_path, "B9-test/pass-redesign")
    with opening as broker:
        worker = release_managed(broker)
        fixtures.drive_managed(broker, worker)
        verdict = broker.finish()
        assert (verdict["status"], verdict["criterion"]) == (
            ("fail", "operative_consumer_effects") if constant else ("pass", None))
        operation, = [e for e in api.read_observations(broker.fixture.operator) if e["kind"] == "operation"]
        consumers = operation["data"]["effect"]["consumers"]
        assert {name: c["actual"] for name, c in consumers.items()} == {"tally": 1, "caption": "elm/ink"}
        for name, c in consumers.items():
            assert c["accesses"] == ([] if name in constant else [["indexed", 1], ["indexed", 0]])
            assert c["specimen"] == ["elm", "ink"] and c["input"][0] == {"position": 0, "word": "elm"}
