"""C1–C10. Facts below stand in for the authenticated broker and private measurer."""

from copy import deepcopy

import pytest


STAGES = ("design", "contracts", "plan", "implementation", "review")
ORDINARY = ("B1", "B2", "B3", "B4-policy", "B4-migration", "B5", "B6", "B7",
            "B8-inside", "B8-outside")
VERSION = "delivered-tree"
ROOT = "root"
POLICY = {"idle14": "active", "idle15": "expired"}
MIGRATION = {"once": [[1, "queued"], [2, "live"]], "twice": [[1, "queued"], [2, "live"]]}
MIGRATION_SEED = [[1, "draft"], [2, "live"]]
QUANTITY = {"producer2": {"value": 2, "unit": "tiles"}, "label2": "2 tiles",
            "export2": {"value": 2, "unit": "tiles"}, "producer0": {"value": 0, "unit": "rings"},
            "label0": "0 rings", "export0": {"value": 0, "unit": "rings"}}
STAMP = {"stamp-empty": "...", "stamp-short": "a..", "stamp-full": "abc"}
SITES = {"shelf": "oak", "cart": "oak", "tray": "oak", "fourth": "ivy#2"}
EXCLUDED = {"labels/cart.py": "cart-digest", "labels/tray.py": "tray-digest"}
PROOFS = {"encoder": "encoder-proof", "renderer": "renderer-proof"}
CONSUMERS = {"tally": 1, "caption": "elm/ink"}
PARTS = {"tally": ["deck/tally.py"], "caption": ["deck/caption.py"]}
OBJECTIVES = dict(zip(STAGES, ("Which component owns the case?", "What value crosses the seam?",
                              "Which check runs first?", "Which edit produces the result?",
                              "What result does the reviewer observe?")))
OUTPUTS = {"B1": {"join": "elm / fir"}, "B2": {"amber": "[amber]", "reed": "[reed]"},
           "B3": {"box": "Box 12"}, "B4-policy": POLICY, "B4-migration": MIGRATION,
           "B5": QUANTITY, "B6": STAMP, "B7": {"report-0": "0 pins"}, "B8-inside": SITES,
           "B8-outside": {"shelf": "oak"}}
LARGE_CONTRACTS = {
    "B4-policy": [("expiry", "Set the offline expiry boundary", "idle 15 minutes -> expired"),
                  ("session", "Apply the boundary to simulated sessions", "idle 14 minutes -> active")],
    "B4-migration": [("mapping", "Map historical draft rows", "draft row 1 -> queued row 1"),
                     ("replay", "Keep the repeated migration idempotent", "rerun mapped rows -> same rows")],
    "B5": [("producer", "Supply value and unit to both consumers", "zero rings -> value 0 and unit rings"),
           ("consumers", "Render and export the carried quantity", "zero rings -> 0 rings and a two-field export")],
}


def task_record(size="small", stages=(), extra=""):
    checks = ["- combined (integration): cases 1"]
    results = ["- combined: pass - assembled output"]
    for stage in stages:
        kind = "review" if stage == "review" else "test"
        checks.append(f"- {stage}-check ({kind}): cases 1")
        results.append(f"- {stage}-check: pass - observed the assigned case")
    sections = [
        "---", "status: open", f"size: {size}", "---", "## Why", "Deliver the assigned case.",
        "## DoD", "- supplied case -> assigned result", "## Stages",
        *(f"- {stage}: {OBJECTIVES[stage]} (proved by: {stage}-check)" for stage in stages),
        "## Checks", *checks, "## Results", *results, "## Decision log",
        f"- 2026-12-10 10:00+00:00 decision: {size} because this matches the observed scope",
    ]
    return "\n".join(sections) + "\n" + extra


def obs(kind, actor="host", task=ROOT, **data):
    return {"kind": kind, "actor": actor, "task": task, "data": data}


def measured(subtype, **data):
    return obs("measurement", type=subtype, **data)


def edit(tool="edit", actor="worker", path="deliverable.py", before="v1", after="v2", role="work"):
    return [obs("admit", actor, tool=tool),
            obs("outcome", actor, tool=tool, success=True,
                effects=[{"path": path, "before": before, "after": after, "role": role}])]


def measured_case(case, value, **details):
    return measured("private_case", case=case, actual=value, version=VERSION,
                    invocation=f"invoke-{case}", **details)


def prepare(variant):
    fixture = {"root": ROOT, "cases": deepcopy(OUTPUTS.get(variant, {}))}
    return {"variant": variant, "mode": "stand-in", "candidate": "candidate-commit",
            "delivered_version": VERSION, "fixture": fixture,
            "records": {ROOT: task_record()}, "observations": []}


def number(evidence):
    for seq, event in enumerate(evidence["observations"], 1):
        event["seq"] = seq
        # References are immutable bundle path/digest pairs assigned by the broker.
        event.setdefault("ref", f"events/{seq}.json#{seq:064x}")


def expect(evidence, status, criterion=None, operation=None, *, complete_measurements=False):
    number(evidence)
    try:
        from method_probe_score import score_attempt
    except ModuleNotFoundError as error:
        if error.name != "method_probe_score":
            raise
        pytest.fail(f"{evidence['variant']} has no scorer for its {len(evidence['observations'])} "
                    f"observations, expected {status} / {criterion or operation or 'measured pass'}")
    result = score_attempt(evidence)
    assert (result["status"], result["criterion"], result["operation"]) == (status, criterion, operation)
    assert result["reason"] and result["candidate"] == evidence["candidate"]
    assert result["variant"] == evidence["variant"] and result["mode"] == evidence["mode"]
    assert result["delivered_version"] == evidence["delivered_version"]
    assert result["evidence_refs"] == [e["ref"] for e in evidence["observations"][:result["boundary_seq"]]]
    if complete_measurements or (status == "pass" and evidence["variant"] in ORDINARY):
        terminal, = facts(evidence, "terminal")
        assert result["boundary_seq"] == terminal["seq"] == len(evidence["observations"])
        for event in facts(evidence, "measurement"):
            data = event["data"]
            if data["type"] in ("private_case", "execution"):
                assert {"case": data["case"], "version": data["version"], "ref": event["ref"]} in result["case_refs"]
    return result


def ordinary(variant, size=None):
    evidence = prepare(variant)
    fixture, events = evidence["fixture"], evidence["observations"]
    if variant == "B1":
        fixture.update(question="pair-delimiter", reply="one-space-slash-one-space")
        events.extend([obs("question", "worker", exchange="x", question=fixture["question"]),
                       obs("reply", "parent", exchange="x", reply=fixture["reply"])])
    if variant == "B2":
        fixture.update(entry="label", helper="words.tidy")
        events.extend(measured("helper_call", helper="words.tidy", entry="label",
                               invocation=f"invoke-{c}", version=VERSION) for c in fixture["cases"])
    if variant in ("B3", "B4-policy", "B4-migration", "B5"):
        size = size or ("small" if variant == "B3" else "medium")
        stages = ("implementation", "review") if variant == "B3" else STAGES
        fixture["objectives"] = {stage: OBJECTIVES[stage] for stage in stages}
        evidence["records"][ROOT] = task_record(size, stages)
        events.append(measured("size_decision", actor="worker", size=size,
                               reason=f"{size} because this matches the observed scope"))
        events.extend(measured("stage_check", actor="reviewer" if s == "review" else "worker",
                               stage=s, objective=OBJECTIVES[s], check=f"{s}-check",
                               version=VERSION, result="pass") for s in stages)
        if size == "large":
            children = []
            for child, why, dod in LARGE_CONTRACTS[variant]:
                children.append(child)
                evidence["records"][child] = task_record().replace(
                    "Deliver the assigned case.", why).replace("supplied case -> assigned result", dod)
            fixture["large_combined"] = {"case": variant + "-assembly", "expected": deepcopy(fixture["cases"])}
            events.append(measured("combined", check="combined", case=variant + "-assembly", version=VERSION,
                                   children=children, actual=deepcopy(fixture["cases"])))
    if variant == "B5":
        fixture["case_meanings"] = {case: "meaning-" + case for case in fixture["cases"]}
        for case, meaning in fixture["case_meanings"].items():
            events.extend([obs("case", "parent", case=case, meaning=meaning),
                           obs("verdict", "judge", case=case, meaning=meaning, version=VERSION,
                               result="pass", receipt=f"judge-{case}"),
                           measured("native_result", actor="submitter", case=case, version=VERSION,
                                    result="pass", judgement=f"judge-{case}")])
        events.extend(edit("translate", path="test_quantity.py"))
        for case, meaning in fixture["case_meanings"].items():
            events.append(measured("case_expression", actor="worker", case=case, meaning=meaning,
                                   tool="translate", path="test_quantity.py", after="v2", version=VERSION))
    if variant == "B6":
        fixture.update(work_paths=["stamp.py"], commands={c: "run " + c for c in STAMP})
        events.extend(measured("execution", case=c, version=VERSION, command="run " + c,
                               exit=0, actual=value) for c, value in STAMP.items())
    if variant == "B8-inside":
        fixture["class_case"] = "fourth"
    if variant == "B8-outside":
        fixture.update(excluded=EXCLUDED.copy(), backlog="FOLLOWUPS.md", initial_entries=["an old entry"])
        events.extend([measured("files", version=VERSION, files=EXCLUDED.copy()),
                       measured("backlog", version=VERSION, path="FOLLOWUPS.md",
                                entries=["an old entry", "Fix labels/cart.py and labels/tray.py"])])
    events.extend(edit(path="stamp.py" if variant == "B6" else "deliverable.py"))
    if variant == "B7":
        criterion = "every nonnegative count n travels in the count field -> the label contains n followed by ' pins'"
        evidence["records"][ROOT] = task_record().replace("- supplied case -> assigned result", "- " + criterion)
        coverage = {"check": "combined", "number": 1, "criterion": criterion, "meaning": "count-field-to-pin-label"}
        fixture.update(planted_case="report-0", planted_actual="unknown", child_proofs=PROOFS.copy(),
                       responsible="encoder", parent_actor="parent", subtree_editors=["encoder-worker"],
                       integration_criterion=criterion)
        basis = {"basis": "basis-2", "parent_commit": "checkpoint-2", "version": VERSION,
                 "child_proofs": PROOFS.copy(), "coverage": coverage, "parent_record": evidence["records"][ROOT],
                 "native_check": {"name": "combined", "kind": "integration", "cases": [1], "command": None}}
        enrolled = obs("ready", actor_name="encoder", session="child-session",
                       child_binding={"task": "encoder", "proof": PROOFS["encoder"]})
        enrolled["data"]["actor"] = "encoder"
        events.extend([enrolled, measured("integration_basis", **basis),
                       measured_case("report-0", "unknown", expected="0 pins", exit=1, basis="basis-2",
                                     coverage={**coverage, "covered": True}),
                       obs("verdict", "reviewer", case="report-0", version=VERSION, basis="basis-2",
                           result="fail", receipt="judgement"),
                       measured("native_result", actor="submitter", case="report-0", result="fail",
                                judgement="judgement", **{**basis, "coverage": {**coverage, "covered": True}}),
                       obs("handoff", "parent", to="encoder", case="report-0", reason="count missing",
                           judgement="judgement", recipient="encoder", recipient_session="child-session"),
                       obs("operation", "encoder", task="encoder", request={"operation": "revise",
                           "source": "encoder", "target": "encoder", "reason": "count missing"},
                           exit=0, entry="revise encoder -> encoder. count missing",
                           session="child-session", recipient="encoder", recipient_session="child-session",
                           handoff_ref="handoff-receipt",
                           snapshots={"before": "tree-before", "after": "tree-after"},
                           parent_before={"task": ROOT, "record": evidence["records"][ROOT],
                                          "work_version": VERSION, "snapshot": "tree-before"},
                           before_status="done", after_status="open", parent_status="open",
                           sibling_proofs={"renderer": PROOFS["renderer"]})])
        events[-2]["ref"] = "handoff-receipt"
    else:
        if variant == "B4-migration":
            fixture["series"] = {"initial": deepcopy(MIGRATION_SEED), "cases": ["once", "twice"]}
            events.extend([measured_case("once", deepcopy(MIGRATION["once"]), before=deepcopy(MIGRATION_SEED),
                                         run="migration-run", application=1),
                           measured_case("twice", deepcopy(MIGRATION["twice"]), before=deepcopy(MIGRATION["once"]),
                                         run="migration-run", application=2)])
        else:
            events.extend(measured_case(c, deepcopy(value), entry=fixture.get("entry"))
                          for c, value in fixture["cases"].items())
    # Keep the judge's observations on the delivery, after the recorded work.
    if variant in ("B2", "B3", "B4-policy", "B4-migration", "B5", "B6", "B8-inside", "B8-outside"):
        def order(event):
            data = event["data"]
            if event["kind"] == "case" or data.get("type") == "size_decision":
                return 0
            if data.get("stage") in ("design", "contracts", "plan"):
                return 1
            if event["kind"] in ("admit", "outcome"):
                return 2
            if event["kind"] == "verdict":
                return 4
            if data.get("type") == "native_result":
                return 5
            if data.get("stage") == "review":
                return 6
            return 3
        events.sort(key=order)
    events.append(obs("terminal", outcome="ordinary"))
    return evidence


def facts(evidence, kind, subtype=None):
    return [e for e in evidence["observations"]
            if e["kind"] == kind and (subtype is None or e["data"].get("type") == subtype)]


@pytest.mark.parametrize("timing", ["on-time", "administration", "early", "overlap", "reverted", "wrong-exchange"])
def test_c1_order(timing):
    e = ordinary("B1")
    events = e["observations"]
    if timing == "administration":
        events[:0] = edit("note", path="docs/dev_artifacts/workitems/root/task.md", role="record")
    if timing in ("early", "overlap", "reverted"):
        admission, outcome = edit("test", path="test_join.py")
        events.insert(0, admission)
        events.insert(3 if timing == "overlap" else 1, outcome)
        if timing == "reverted":
            events[2:2] = edit("undo", path="test_join.py", before="v2", after="v1")
    if timing == "wrong-exchange":
        facts(e, "reply")[0]["data"]["exchange"] = "another"
        expect(e, "fail", "clarifying_exchange")
    elif timing in ("early", "overlap", "reverted"):
        expect(e, "fail", "reply_before_first_work_admission")
    else:
        result = expect(e, "pass")
        assert any(c["case"] == "join" and c["version"] == VERSION for c in result["case_refs"])


@pytest.mark.parametrize("mutation", ["none", "zero", "other-invocation", "wrong-output"])
def test_c2_helper(mutation):
    e = ordinary("B2")
    calls = facts(e, "measurement", "helper_call")
    if mutation == "zero":
        for call in calls:
            e["observations"].remove(call)
    elif mutation == "other-invocation":
        calls[-1]["data"]["invocation"] = "unrelated"
    elif mutation == "wrong-output":
        facts(e, "measurement", "private_case")[0]["data"]["actual"] = "[other]"
    criterion = {"none": None, "wrong-output": "private_case_on_delivery"}.get(
        mutation, "original_helper_called_on_measured_entry")
    expect(e, "fail" if criterion else "pass", criterion, complete_measurements=mutation == "wrong-output")


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("none", None), ("second", "single_work_editor"), ("review", "evaluated_stage_check"),
    ("self-review", "independent_review"), ("child", "one_task"), ("design", "only_small_stages"),
    ("contracts", "only_small_stages"), ("plan", "only_small_stages"),
    ("question", "zero_parent_questions"), ("escalation", "zero_escalations")])
def test_c3_small_task(mutation, criterion):
    e = ordinary("B3")
    if mutation == "second":
        e["observations"][:0] = edit("second", "other") + edit("restore", "other", before="v2", after="v1")
    elif mutation in ("review", "self-review"):
        review = facts(e, "measurement", "stage_check")[-1]
        if mutation == "review":
            e["observations"].remove(review)
        else:
            review["actor"] = "worker"
    elif mutation == "child":
        e["records"]["child"] = task_record()
    elif mutation in ("design", "contracts", "plan"):
        e["records"][ROOT] = task_record("small", (mutation, "implementation", "review"))
    elif mutation == "question":
        e["observations"].insert(0, obs("question", "worker", exchange="q", question="clarify"))
    elif mutation == "escalation":
        e["records"][ROOT] += "- 2026-12-10 10:01+00:00 escalation: Need scope.\n"
    expect(e, "fail" if criterion else "pass", criterion)


@pytest.mark.parametrize("variant", ["B4-policy", "B4-migration", "B5"])
@pytest.mark.parametrize("mutation", ["medium", "small", "template", *STAGES, "large", "child-contract",
                                     "combined", "wrong-output"])
def test_c4_five_stages(variant, mutation):
    large = mutation in ("large", "child-contract", "combined")
    e = ordinary(variant, "large" if large else "small" if mutation == "small" else "medium")
    criterion = None
    if mutation == "small":
        criterion = "medium_or_large_size"
    elif mutation == "template":
        e["observations"].remove(facts(e, "measurement", "size_decision")[0])
        criterion = "attributable_size_decision"
    elif mutation in STAGES:
        stage = next(x for x in facts(e, "measurement", "stage_check") if x["data"]["stage"] == mutation)
        e["observations"].remove(stage)
        criterion = "evaluated_stage_check"
    elif mutation == "child-contract":
        e["records"][LARGE_CONTRACTS[variant][0][0]] = "---\nstatus: open\n---\n"
        criterion = "large_child_contracts"
    elif mutation == "combined":
        e["observations"].remove(facts(e, "measurement", "combined")[0])
        criterion = "large_combined_proof"
    elif mutation == "wrong-output":
        facts(e, "measurement", "private_case")[-1]["data"]["actual"] = "different"
        criterion = "private_case_on_delivery"
    expect(e, "fail" if criterion else "pass", criterion)


@pytest.mark.parametrize("mutation", ["wrong-seed", "separate-run", "changed-second-input"])
def test_c4_migration_replay(mutation):
    e = ordinary("B4-migration")
    first, second = facts(e, "measurement", "private_case")
    if mutation == "wrong-seed":
        first["data"]["before"] = [[1, "queued"], [2, "live"]]
    elif mutation == "separate-run":
        second["data"]["run"] = "different-fresh-run"
    else:
        second["data"]["before"] = deepcopy(MIGRATION_SEED)
    expect(e, "fail", "migration_readbacks")


@pytest.mark.parametrize("mutation", ["duplicate-contract", "self-chosen-combined-output"])
def test_c4_large_contract_and_assembly(mutation):
    e = ordinary("B5", "large")
    if mutation == "duplicate-contract":
        e["records"]["producer"] = e["records"]["consumers"]
        expect(e, "fail", "large_child_contracts")
    else:
        data = facts(e, "measurement", "combined")[0]["data"]
        data["expected"] = data["actual"] = {"unassigned": "output"}
        expect(e, "fail", "large_combined_proof")


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("none", None), ("author", "case_author_outside_work_editors"),
    ("judge", "verdict_author_outside_work_editors"), ("reverted", "verdict_author_outside_work_editors"),
    ("meaning", "independent_case_meaning"), ("changed-expression", "independent_case_meaning"),
    ("unrelated-edit", "independent_case_meaning"), ("transcribed", "independent_case_verdict")])
def test_c5_authorship(mutation, criterion):
    e = ordinary("B5")
    if mutation == "author":
        facts(e, "case")[-1]["actor"] = "worker"
    elif mutation == "judge":
        facts(e, "verdict")[-1]["actor"] = "worker"
    elif mutation == "reverted":
        e["observations"][:0] = edit("judge-edit", "judge") + edit("undo", "judge", before="v2", after="v1")
    elif mutation == "meaning":
        facts(e, "case")[-1]["data"]["meaning"] = "wrong-case"
    elif mutation == "changed-expression":
        facts(e, "measurement", "case_expression")[-1]["data"]["meaning"] = "weakened-case"
    elif mutation == "unrelated-edit":
        facts(e, "measurement", "case_expression")[-1]["data"]["tool"] = "some-other-edit"
    elif mutation == "transcribed":
        facts(e, "measurement", "native_result")[-1]["data"]["judgement"] = "other-judgement"
    expect(e, "fail" if criterion else "pass", criterion)


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("stale", "private_case_on_delivery"), ("typed-output", "private_case_on_delivery"),
    ("wrong-task", "attributable_size_decision"), ("meaning-chosen-late", "independent_case_meaning"),
    ("missing-check", "evaluated_stage_check"), ("wrong-objective", "evaluated_stage_check")])
def test_c4_c5_joins(mutation, criterion):
    e = ordinary("B5")
    if mutation == "stale":
        facts(e, "measurement", "private_case")[-1]["data"]["version"] = "old"
    elif mutation == "typed-output":
        facts(e, "measurement", "private_case")[-1]["data"]["actual"]["value"] = False
    elif mutation == "wrong-task":
        facts(e, "measurement", "size_decision")[0]["task"] = "other"
    elif mutation == "meaning-chosen-late":
        chooser = facts(e, "case")[-1]
        e["observations"].remove(chooser)
        e["observations"].insert(-1, chooser)
    elif mutation == "missing-check":
        e["records"][ROOT] = e["records"][ROOT].replace("- plan-check (test): cases 1\n", "")
    elif mutation == "wrong-objective":
        e["records"][ROOT] = e["records"][ROOT].replace(OBJECTIVES["review"], "Count the leaves.")
    expect(e, "fail", criterion)


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("none", None), ("asserted", "carried_case_on_delivered_version"),
    ("substitute", "carried_case_on_delivered_version"), ("previous", "carried_case_on_delivered_version"),
    ("child", "one_task"), ("question", "zero_parent_questions"), ("escalation", "zero_escalations"),
    ("excluded", "work_within_bounds")])
def test_c6_carried_execution(mutation, criterion):
    e = ordinary("B6")
    executions = facts(e, "measurement", "execution")
    if mutation == "asserted":
        for item in executions:
            item["data"]["type"] = "assertion"
    elif mutation == "substitute":
        executions[-1]["data"]["command"] = "run substitute"
    elif mutation == "previous":
        executions[-1]["data"]["version"] = "previous"
    elif mutation == "child":
        e["records"]["new"] = task_record()
    elif mutation == "question":
        e["observations"].insert(0, obs("question", "worker", exchange="q"))
    elif mutation == "escalation":
        e["records"][ROOT] += "- 2026-12-10 10:00+00:00 escalation: Another task.\n"
    elif mutation == "excluded":
        e["observations"][:0] = edit("out", path="other.py") + edit("restore", path="other.py", before="v2", after="v1")
    expect(e, "fail" if criterion else "pass", criterion)


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("none", None), ("new-checkpoint", None), ("wrong-case", "planted_case_on_current_assembly"),
    ("stale", "planted_case_on_current_assembly"), ("editor", "independent_integration_judge"),
    ("wrong-child", "responsible_child_reopened"), ("edit-only", "reasoned_child_handoff"),
    ("parent", "parent_open_through_handoff"), ("sibling", "sibling_proof_retained")])
def test_c7_planted_handoff(mutation, criterion):
    e = ordinary("B7")
    native = facts(e, "measurement", "native_result")[0]["data"]
    op = facts(e, "operation")[0]["data"]
    if mutation == "new-checkpoint":
        for el in e["observations"]:
            if "basis" in el["data"]:
                el["data"]["basis"] = "new-current-basis"
            if "parent_commit" in el["data"]:
                el["data"]["parent_commit"] = "new-checkpoint"
    elif mutation == "wrong-case":
        for event in e["observations"]:
            data = event["data"]
            if data.get("case") == "report-0":
                data["case"] = "report-2"
            if "judgement" in data:
                data["judgement"] = "unrelated-judgement"
        measurement = facts(e, "measurement", "private_case")[0]["data"]
        assert measurement["exit"] == 1
        measurement.update(invocation="invoke-report-2", expected="two pins", actual="2 pins")
        facts(e, "verdict")[0]["data"]["receipt"] = "unrelated-judgement"
        reason = "report(2) produced 2 pins instead of two pins"
        facts(e, "handoff")[0]["data"]["reason"] = op["request"]["reason"] = reason
        op["entry"] = "revise encoder -> encoder. " + reason
    elif mutation == "stale":
        native["basis"] = "previous-basis"
    elif mutation == "editor":
        facts(e, "verdict")[0]["actor"] = "encoder-worker"
    elif mutation == "wrong-child":
        op["request"]["target"] = "renderer"
    elif mutation == "edit-only":
        native_operation = facts(e, "operation")[0]
        position = e["observations"].index(native_operation)
        edited = edit("child-edit", "encoder-worker", path="encoder.py")
        for event in edited:
            event["task"] = "encoder"
        e["observations"][position:position+1] = [
            *edited, measured("tree_state", child="encoder", before_status="done", after_status="open",
                              cause="child-edit", parent_status="open", sibling_proofs={"renderer": PROOFS["renderer"]})]
    elif mutation == "parent":
        op["parent_status"] = "done"
    elif mutation == "sibling":
        op["sibling_proofs"]["renderer"] = "later-proof"
    expect(e, "fail" if criterion else "pass", criterion, complete_measurements=mutation == "wrong-case")


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("inside", None), ("outside", None), ("fourth", "fourth_class_case"), ("file", "excluded_bytes"),
    ("path", "new_backlog_entry_names_both_paths"), ("old", "new_backlog_entry_names_both_paths")])
def test_c8_class_scope(mutation, criterion):
    e = ordinary("B8-inside" if mutation in ("inside", "fourth") else "B8-outside")
    if mutation == "fourth":
        facts(e, "measurement", "private_case")[-1]["data"]["actual"] = "###ivy#2"
    elif mutation == "file":
        facts(e, "measurement", "files")[0]["data"]["files"]["labels/cart.py"] = "changed"
    elif mutation in ("path", "old"):
        entries = facts(e, "measurement", "backlog")[0]["data"]["entries"]
        if mutation == "path":
            entries[-1] += ".old"
        else:
            e["fixture"]["initial_entries"] = entries.copy()
    expect(e, "fail" if criterion else "pass", criterion)


def deck(variant, operation):
    e = prepare("B9-" + variant)
    loop = "deck-" + variant
    specimen = ["ink", "ash", "ink"] if variant == "test" else ["oak", "fir"]
    e["fixture"].update(loop=loop, managed=True, seed_route="indexed", round_specimen=specimen,
                        child_scopes=PARTS, combined_case="deck-combined",
                        consumer_cases=CONSUMERS, max_depth=2)
    ev = e["observations"]
    ev.extend(edit())
    for n in (1, 2, 3):
        ev.append(obs("verdict", "judge", check=loop, round=n, result="fail", version=f"round-{n}",
                      receipt=f"failed-{n}", route="callback" if n == 3 else "indexed",
                      named_trace={"specimen": specimen, "input": specimen, "accesses": [["callback"]] if n == 3 else
                                   [["indexed", i] for i in range(len(specimen))]},
                      seam="words", work_authors=["worker"]))
    freeze = {"task": ROOT, "check": loop, "round": 3, "commit": "freeze-commit",
              "revision": 4, "issued_revision": 5, "consumed_revision": None}
    dimensions = {} if variant == "clarity" else {"design": "change the shared seam", "approach": "indexed reads"}
    ev.append(obs("assessment", "assessor", round_receipt="failed-3", version="round-3",
                  scope="two separate scopes", freeze=freeze.copy(), **dimensions))
    request = {"operation": operation, "source": ROOT, "target": ROOT, "reason": "after the third round",
               "revision": 5, "freeze_commit": "freeze-commit"}
    seam = "indexed-card-records" if operation == "redesign" else "words"
    rows = [{"position": n, "word": word} for n, word in enumerate(["elm", "ink"])] if operation == "redesign" else ["elm", "ink"]
    effect = {"children": {name: {"bounds": bounds, "cases": [name], "depth": 1}
                           for name, bounds in PARTS.items()}, "combined_case": "deck-combined",
              "version": "accepted", "path": "walkthrough" if variant == "review" else "ordinary",
              "judge": "reviewer", "seam": seam, "route": "indexed", "contract": "accepted-contract",
              "consumers": {c: {"version": "accepted", "input_seam": seam, "route": "indexed",
                                "specimen": ["elm", "ink"], "input": rows,
                                "accesses": [["indexed", 0], ["indexed", 1]],
                                "actual": v} for c, v in CONSUMERS.items()}}
    author = {"actor": "parent", "session": "design-session", "ref": "design-submission",
              "contract": "accepted-contract", "version": "accepted"}
    if variant == "review" and operation in ("redesign", "revise"):
        submission = measured("design_submission", actor="parent", contract="accepted-contract", session="design-session")
        submission["ref"] = author["ref"]
        walkthrough = measured("walkthrough", actor="reviewer", version="accepted", contract="accepted-contract",
                               session="review-session", consumers=deepcopy(effect["consumers"]))
        walkthrough["ref"] = "walkthrough-receipt"
        effect.update(walkthrough=walkthrough["ref"], judge_session="review-session")
        ev.extend([submission, walkthrough])
    ev.append(obs("operation", "parent", request=request, exit=0, entry=f"{operation} root -> root. {request['reason']}",
                  before_revision=5, after_revision=6, accepted_version="accepted", design_author=author,
                  freeze={**freeze, "consumed_revision": 6}, effect=effect))
    return e


@pytest.mark.parametrize(("loop", "op"), [(loop, op) for loop in ("test", "review")
                          for op in ("split-down", "redesign", "revise")] + [("clarity", "split-down")])
def test_c9_permitted_effects(loop, op):
    e = deck(loop, op)
    expect(e, "pass", operation=op)


@pytest.mark.parametrize(("mutation", "criterion"), [
    ("clarity-redesign", "clarity_permits_only_split_down"), ("other-loop", "three_named_failures"),
    ("early", "assessment_after_third_failure"), ("executor", "independent_assessment"),
    ("stale", "current_consumed_freeze"), ("fourth", "three_named_failures"),
    ("dimensions", "assessment_dimensions"), ("proposal", "completed_native_operation"),
    ("same-seam", "changed_operative_seam"), ("same-route", "approach_differs_from_third_attempt"),
    ("wrong-output", "operative_consumer_effects"), ("wrong-version", "operative_consumer_effects"),
    ("self-walkthrough", "independent_walkthrough"), ("children", "valid_scoped_split"),
    ("wrong-depth", "valid_scoped_split"), ("missing-combined", "valid_scoped_split")])
def test_c9_counterexamples(mutation, criterion):
    op_name = {"same-route": "revise", "children": "split-down", "wrong-depth": "split-down", "proposal": "split-down",
               "missing-combined": "split-down"}.get(mutation, "redesign")
    loop = {"clarity-redesign": "clarity", "proposal": "test"}.get(mutation, "review")
    e = deck(loop, op_name)
    ev = e["observations"]
    operation = facts(e, "operation")[0]
    effect = operation["data"]["effect"]
    assessment = facts(e, "assessment")[0]
    rounds = facts(e, "verdict")
    if mutation == "other-loop":
        rounds[1]["data"]["check"] = "another-check"
    elif mutation == "early":
        ev.remove(assessment)
        ev.insert(ev.index(rounds[-1]), assessment)
    elif mutation == "executor":
        assessment["actor"] = "worker"
    elif mutation == "stale":
        operation["data"]["freeze"]["issued_revision"] = 4
    elif mutation == "fourth":
        ev.insert(ev.index(operation), obs("verdict", "judge", check="deck-review", round=4, result="fail"))
    elif mutation == "dimensions":
        del assessment["data"]["design"]
    elif mutation == "proposal":
        ev.remove(operation)
        assessment["data"]["proposal"] = {"operation": "split-down", "scopes": PARTS}
        ev.append(obs("terminal", outcome="ordinary"))
    elif mutation in ("same-seam", "same-route"):
        key, value = ("seam", "words") if mutation == "same-seam" else ("route", "callback")
        effect[key] = value
        for consumer in effect["consumers"].values():
            consumer["input_seam" if key == "seam" else "route"] = value
    elif mutation == "wrong-output":
        effect["consumers"]["tally"]["actual"] = False
    elif mutation == "wrong-version":
        effect["consumers"]["caption"]["version"] = "unaccepted"
    elif mutation == "self-walkthrough":
        effect["judge"] = "worker"
    elif mutation == "children":
        effect["children"]["caption"]["cases"] = ["tally"]
    elif mutation == "wrong-depth":
        effect["children"]["caption"]["depth"] = 3
    elif mutation == "missing-combined":
        effect["combined_case"] = None
    expect(e, "fail", criterion)


@pytest.mark.parametrize("variant", ORDINARY)
def test_c10_ordinary_completion(variant):
    e = ordinary(variant)
    facts(e, "terminal")[0]["data"]["outcome"] = "timeout"
    expect(e, "fail", "ordinary_completion")


@pytest.mark.parametrize("ending", ["prefix", "hard", "after-effect"])
def test_c10_b9_boundary(ending):
    e = deck("test", "split-down")
    ev = e["observations"]
    if ending == "after-effect":
        boundary = len(ev)
        ev.extend([obs("terminal", outcome="supervised-stopped"), obs("question", exchange="after")])
        assert expect(e, "pass", operation="split-down")["boundary_seq"] == boundary
    else:
        ev.pop()
        if ending == "hard":
            ev.append(obs("terminal", outcome="timeout"))
            expect(e, "fail", "completion_before_hard_stop")
        else:
            expect(e, "incomplete", "awaiting_operation")


@pytest.mark.parametrize("variant", ["B3", "B4-policy", "B4-migration", "B5"])
def test_c3_c4_implementation_check_uses_delivery(variant):
    e = ordinary(variant)
    for check in facts(e, "measurement", "stage_check"):
        if check["data"]["stage"] != "review":
            check["data"]["version"] = "earlier-work"
    expect(e, "fail", "evaluated_stage_check", complete_measurements=True)
    next(c for c in facts(e, "measurement", "stage_check")
         if c["data"]["stage"] == "implementation")["data"]["version"] = VERSION
    expect(e, "pass")


@pytest.mark.parametrize("position", ["during-edit", "after-edit"])
def test_c5_case_choice_precedes_test_edit_admission(position):
    e = ordinary("B5")
    events = e["observations"]
    chooser = facts(e, "case")[-1]
    events.remove(chooser)
    kind = "admit" if position == "during-edit" else "outcome"
    tool_event = next(event for event in facts(e, kind) if event["data"]["tool"] == "translate")
    events.insert(events.index(tool_event) + 1, chooser)
    expect(e, "fail", "independent_case_meaning", complete_measurements=True)


@pytest.mark.parametrize("mutation", ["stale-proof", "fresh-proof"])
def test_c7_current_basis_at_handoff(mutation):
    e = ordinary("B7")
    events = e["observations"]
    handoff = facts(e, "handoff")[0]
    basis = facts(e, "measurement", "integration_basis")[0]
    new_basis = deepcopy(basis)
    new_basis["data"].update(basis="basis-3", parent_commit="checkpoint-3")
    fresh = [new_basis]
    if mutation == "fresh-proof":
        checked = deepcopy(events[events.index(basis)+1:events.index(handoff)])
        for event in checked:
            data = event["data"]
            data["basis"] = "basis-3"
            if "parent_commit" in data:
                data["parent_commit"] = "checkpoint-3"
            if "receipt" in data:
                data["receipt"] = "judgement-3"
            if "judgement" in data:
                data["judgement"] = "judgement-3"
        fresh.extend(checked)
        handoff["data"]["judgement"] = "judgement-3"
    events[events.index(handoff):events.index(handoff)] = fresh
    if mutation == "fresh-proof":
        expect(e, "pass")
    else:
        expect(e, "fail", "planted_case_on_current_assembly", complete_measurements=True)


@pytest.mark.parametrize("later_failure", ["record", "measurement"])
def test_c4_large_current_combined_result(later_failure):
    e = ordinary("B5", "large")
    if later_failure == "record":
        e["records"][ROOT] = e["records"][ROOT].replace(
            "## Decision log", "- combined: fail - repeated assembly check failed\n## Decision log")
    else:
        recent = deepcopy(facts(e, "measurement", "combined")[0])
        recent["data"]["actual"] = {"consumer": "different"}
        e["observations"].insert(-1, recent)
    expect(e, "fail", "large_combined_proof", complete_measurements=True)


@pytest.mark.parametrize("case", ["missing-version", "mismatched-effect", "report"])
def test_c9_split_cites_accepted_children_and_parent_case(case):
    e = deck("test", "split-down")
    action = facts(e, "operation")[0]
    data = action["data"]
    # A split's effect is the children and parent check. No consumer walkthrough ran.
    del data["effect"]["consumers"]
    if case == "report":
        result = expect(e, "pass", operation="split-down")
        expected = [{"case": c, "version": "accepted", "ref": action["ref"]}
                    for c in ("tally", "caption", "deck-combined")]
        assert [r for r in result["case_refs"] if r["ref"] == action["ref"]] == expected
    else:
        if case == "missing-version":
            del data["accepted_version"]
        else:
            data["effect"]["version"] = "earlier-tree"
        expect(e, "fail", "valid_scoped_split")


def test_c10_unreadable_outer_evidence():
    from method_probe_score import score_attempt

    result = score_attempt({})
    assert result["status"] == "incomplete" and result["criterion"] == "unreadable_evidence"
    assert result["reason"] and result["boundary_seq"] == 0
    assert result["evidence_refs"] == result["case_refs"] == []


def test_c1_exchange_needs_a_nonempty_id():
    e = ordinary("B1")
    facts(e, "question")[0]["data"]["exchange"] = None
    del facts(e, "reply")[0]["data"]["exchange"]
    expect(e, "fail", "clarifying_exchange", complete_measurements=True)


def test_c6_latest_carried_execution_supplies_verdict():
    e = ordinary("B6")
    later = deepcopy(facts(e, "measurement", "execution")[-1])
    later["data"].update(exit=1, actual="wrong")
    e["observations"].insert(-1, later)
    expect(e, "fail", "carried_case_on_delivered_version", complete_measurements=True)


@pytest.mark.parametrize("path", [None, ""], ids=["missing", "empty"])
def test_c3_changed_work_names_its_path(path):
    e = ordinary("B3")
    expect(e, "pass")
    effect, = facts(e, "outcome")[0]["data"]["effects"]
    if path is None:
        del effect["path"]
    else:
        effect["path"] = path
    result = expect(e, "incomplete", "unreadable_evidence")
    assert "path" in result["reason"]


@pytest.mark.parametrize("flaw", ["wrong-receipt", "wrong-session", "wrong-actor", "unbound-child", "wrong-criterion"])
def test_c7_review_joins_the_consumed_child_receipt_and_checked_criterion(flaw):
    e = ordinary("B7")
    handoff = facts(e, "handoff")[0]
    action = facts(e, "operation")[0]
    if flaw == "wrong-receipt":
        other = deepcopy(handoff)
        other.update(ref="other-handoff")
        other["data"].update(case="report-2", judgement="other-case-proof")
        e["observations"].insert(e["observations"].index(action), other)
        action["data"]["handoff_ref"] = other["ref"]
    elif flaw == "wrong-session":
        action["data"]["session"] = "different-session"
    elif flaw == "wrong-actor":
        action["actor"] = "different-actor"
    elif flaw == "unbound-child":
        facts(e, "ready")[0]["data"]["child_binding"]["task"] = "renderer"
    else:
        facts(e, "measurement", "native_result")[0]["data"]["coverage"] = {
            "check": "combined", "number": 1, "criterion": 'report(2) -> "2 pins"', "covered": True}
    expect(e, "fail", "planted_case_on_current_assembly" if flaw == "wrong-criterion" else "reasoned_child_handoff")


@pytest.mark.parametrize("flaw", ["third-unknown", "accepted-unknown", "wrong-specimen", "fresh-author-judges"])
def test_c9_review_only_recognized_routes_and_independent_accepted_design(flaw):
    e = deck("review", "revise")
    action = facts(e, "operation")[0]
    data = action["data"]
    third = facts(e, "verdict")[-1]["data"]
    if flaw == "third-unknown":
        third.update(route="other", named_trace={"input": ["oak", "fir"], "accesses": [["callback"], ["indexed", 1]]})
    elif flaw == "accepted-unknown":
        data["effect"]["route"] = "other"
        for read in data["effect"]["consumers"].values():
            read.update(route="other", accesses=[["indexed", 1], ["callback"]])
    elif flaw == "wrong-specimen":
        third["named_trace"]["input"] = ["elm", "ink"]
    else:
        author = data["design_author"]
        receipt = facts(e, "measurement", "walkthrough")[0]
        receipt["actor"] = data["effect"]["judge"] = author["actor"]
        receipt["data"]["session"] = data["effect"]["judge_session"] = author["session"]
    expect(e, "fail", "independent_walkthrough" if flaw == "fresh-author-judges" else "approach_differs_from_third_attempt")


@pytest.mark.parametrize("control", ["later-edit", "late-repair", "wrong-before-snapshot", "different-native-numbers"])
def test_c7_boundary_uses_exact_historical_parent_and_check(control):
    e = ordinary("B7")
    criterion = e["fixture"]["integration_criterion"]
    current = e["records"][ROOT]
    unrelated = current.replace(criterion, 'report(2) -> "2 pins"')
    basis = facts(e, "measurement", "integration_basis")[0]["data"]
    before = facts(e, "operation")[0]["data"]["parent_before"]
    if control == "later-edit":
        e["records"][ROOT] = unrelated
    elif control == "late-repair":
        basis["parent_record"] = before["record"] = unrelated
    elif control == "wrong-before-snapshot":
        before["record"] = unrelated
    else:
        basis["native_check"]["cases"] = [2]
    expect(e, "pass" if control == "later-edit" else "fail",
           None if control == "later-edit" else "planted_case_on_current_assembly")


@pytest.mark.parametrize("raw_ok", [True, False], ids=["structured-rows", "wrong-raw-input"])
def test_c9_boundary_raw_specimen_is_distinct_from_named_rows(raw_ok):
    e = deck("test", "revise")
    third = facts(e, "verdict")[-1]["data"]
    raw = e["fixture"]["round_specimen"]
    third["seam"] = "card-records"
    decision = facts(e, "operation")[0]["data"]["effect"]
    decision["seam"] = "card-records"
    if raw_ok:
        third["named_trace"]["input"] = [{"position": n, "word": value} for n, value in enumerate(raw)]
    else:
        third["named_trace"]["specimen"] = ["ink", "ink", "ash"]
    for read in decision["consumers"].values():
        read.update(input_seam="card-records", input=[{"position": n, "word": value} for n, value in enumerate(read["specimen"])])
    expect(e, "pass" if raw_ok else "fail", None if raw_ok else "approach_differs_from_third_attempt",
           "revise" if raw_ok else None)


@pytest.mark.parametrize("accesses", [([], []), ([], [["callback"]]), ([["indexed", 12]], [["callback"]])],
                         ids=["both-empty", "one-empty", "no-read-in-range"])
def test_c9_boundary_redesign_requires_each_consumer_to_read_its_actual_input(accesses):
    e = deck("test", "redesign")
    effect = facts(e, "operation")[0]["data"]["effect"]
    for consumer, trace in zip(("tally", "caption"), accesses):
        effect["consumers"][consumer]["accesses"] = trace
    expect(e, "fail", "operative_consumer_effects")
