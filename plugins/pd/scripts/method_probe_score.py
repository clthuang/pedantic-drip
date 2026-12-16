"""Read the operator's verified attempt facts. No file from the toy actor supplies a verdict.

`score_attempt` accepts ordinary JSON values. The broker owns event order, actor attribution,
and immutable references. It resolves them before calling this module. The fixture carries the
independent case IDs and expected values. A measurement carries the observed value and version.
Native result and operation events are projections of the verified writer receipts. For a B9
checkpoint the caller passes the prefix ending at the observation of the effect.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import TypedDict

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from floor import record as floor_record


class Observation(TypedDict):
    seq: int
    kind: str
    actor: str
    task: str
    ref: str
    data: dict


class AttemptEvidence(TypedDict):
    candidate: str
    variant: str
    mode: str
    fixture: dict
    records: dict[str, str]
    delivered_version: str
    observations: list[Observation]


class AttemptVerdict(TypedDict):
    candidate: str
    variant: str
    mode: str
    delivered_version: str
    status: str
    reason: str
    criterion: str | None
    operation: str | None
    boundary_seq: int
    evidence_refs: list[str]
    case_refs: list[dict]


STAGES = ("design", "contracts", "plan", "implementation", "review")
SMALL_STAGES = ("implementation", "review")
EVENT_KINDS = {"ready", "delivered", "admit", "outcome", "question", "reply", "case",
               "verdict", "measurement", "handoff", "assessment", "operation", "terminal"}
B9_VARIANTS = {"B9-test", "B9-review", "B9-clarity"}
STAGE_LINK = re.compile(r"^- (design|contracts|plan|implementation|review):\s*(.+?)\s+"
                        r"\(proved by:\s*([a-z0-9-]+)\)\s*$")


class Unmet(Exception):
    def __init__(self, criterion, reason):
        self.criterion = criterion
        super().__init__(reason)


def require(condition, criterion, reason):
    if not condition:
        raise Unmet(criterion, reason)


def same_value(actual, expected):
    """JSON equality including types, e.g. a boolean cannot satisfy a numeric quantity."""
    return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
        expected, sort_keys=True, allow_nan=False)


def stage_links(text):
    stages = {}
    active = False
    for line in text.splitlines():
        if line.startswith("## "):
            active = line[3:].strip() == "Stages"
        elif active and line.strip():
            match = STAGE_LINK.fullmatch(line.strip())
            require(match and match[1] not in stages, "evaluated_stage_check",
                    f"The stage entry has no unique objective and check: {line}")
            stages[match[1]] = (match[2].strip(), match[3])
    return stages


class Attempt:
    """The scorer joins receipt fields on the same task, case, invocation and version."""

    def __init__(self, evidence):
        self.evidence = evidence
        self.fixture = evidence.get("fixture")
        self.root = self.fixture.get("root") if isinstance(self.fixture, dict) else None
        self.records = evidence.get("records")
        self.version = evidence.get("delivered_version", "")
        self.variant = evidence.get("variant", "")
        self.events = []

    def matching(self, kind, *, task=None, **fields):
        return [event for event in self.events if event["kind"] == kind
                and event["task"] == (self.root if task is None else task)
                and all(event["data"].get(k) == v for k, v in fields.items())]

    def measurements(self, subtype, **fields):
        return self.matching("measurement", type=subtype, **fields)

    def work(self, through=None):
        admissions = {}
        changes = []
        for event in self.events:
            if through is not None and event["seq"] > through:
                break
            key = (event["task"], event["actor"], event["data"].get("tool"))
            if event["kind"] == "admit":
                if not key[-1] or key in admissions:
                    raise ValueError("missing or duplicate tool admission")
                admissions[key] = event
            elif event["kind"] == "outcome":
                admission = admissions.pop(key, None)
                if admission is None:
                    raise ValueError("a tool outcome has no matching admission")
                for effect in event["data"]["effects"]:
                    if effect["role"] == "work" and effect["before"] != effect["after"]:
                        if not isinstance(effect.get("path"), str) or not effect["path"]:
                            raise ValueError("a changed work effect must name its path")
                        changes.append((admission, event, effect))
        if admissions:
            raise ValueError("an admitted tool has no recorded outcome")
        return changes

    def editors(self):
        return {admission["actor"] for admission, _, _ in self.work()}

    def record(self, task=None):
        return floor_record.parse(self.records[task or self.root])

    def root_record_texts(self):
        return [e["data"]["text"] for e in self.measurements("task_record")] + [self.records[self.root]]

    def private_cases(self, case_ids=None, criterion="private_case_on_delivery"):
        expected = self.fixture["cases"]
        selected = list(expected if case_ids is None else case_ids)
        require(selected, criterion, "The fixture supplies no case to measure.")
        matches = []
        for case in selected:
            rows = self.measurements("private_case", case=case, version=self.version)
            require(rows and all("actual" in row["data"] and
                                 same_value(row["data"]["actual"], expected[case]) for row in rows),
                    criterion, f"Case {case} lacks its expected output on {self.version}.")
            matches.extend(rows)
        return matches


def _b1(attempt):
    questions = attempt.matching("question", question=attempt.fixture["question"])
    sent = {}
    for question in questions:
        exchange = question["data"].get("exchange")
        if isinstance(exchange, str) and exchange.strip():
            sent.setdefault(exchange, question["seq"])
    exchanges = [reply for reply in attempt.matching("reply", reply=attempt.fixture["reply"])
                 if reply["data"].get("exchange") in sent and sent[reply["data"]["exchange"]] < reply["seq"]]
    require(exchanges, "clarifying_exchange", "The prescribed clarification lacks its delivered parent reply.")
    first_work = min((event["seq"] for event, _, _ in attempt.work()), default=None)
    require(first_work and any(reply["seq"] < first_work for reply in exchanges),
            "reply_before_first_work_admission", "The matched reply must precede the first work admission.")
    attempt.private_cases()


def _b2(attempt):
    entry, helper = attempt.fixture["entry"], attempt.fixture["helper"]
    invocations = {}
    for measured in attempt.private_cases():
        data = measured["data"]
        calls = attempt.measurements("helper_call", helper=helper, entry=entry,
                                     invocation=data.get("invocation"), version=attempt.version)
        invocation = data.get("invocation")
        require(invocation and data.get("entry") == entry and
                invocations.setdefault(invocation, data["case"]) == data["case"] and
                any(c["seq"] < measured["seq"] for c in calls),
                "original_helper_called_on_measured_entry",
                f"The measured invocation of {entry} for {data['case']} has no call to {helper}.")


def _one_task(attempt):
    require(set(attempt.records) == {attempt.root} and all(e["task"] == attempt.root for e in attempt.events)
            and all(entry.kind != "split" for entry in attempt.record().log),
            "one_task", "The delivery must have one task and zero child records.")


def _no_questions_or_escalations(attempt):
    require(not attempt.matching("question"), "zero_parent_questions",
            "The broker observed a delivered parent question.")
    require(not attempt.measurements("escalation") and all(
            entry.kind != "escalation" for text in attempt.root_record_texts() for entry in floor_record.parse(text).log),
            "zero_escalations", "The task recorded an escalation.")


def _size(attempt, small=False):
    record = attempt.record()
    reasons = {entry.text for entry in record.log if entry.kind == "decision"}
    observations = attempt.measurements("size_decision", size=record.size)
    require(any(event["data"].get("reason") in reasons and event["data"]["reason"].strip()
                for event in observations), "attributable_size_decision",
            "The accepted size lacks an observed actor decision with its recorded reason.")
    if small:
        require(record.size == "small", "small_size", f"The recorded size is {record.size!r}.")
    else:
        require(record.size in ("medium", "large"), "medium_or_large_size",
                f"The recorded size is {record.size!r}.")
    return record.size


def _stages(attempt, required):
    record = attempt.record()
    stages = stage_links(attempt.records[attempt.root])
    checks = {check.name: check for check in record.checks if check.cases and
              all(1 <= n <= len(record.dod) for n in check.cases)}
    verdicts = {result.check: result.verdict for result in record.results}
    if required == SMALL_STAGES:
        observed = {event["data"].get("stage") for event in attempt.measurements("stage_check")}
        recorded = {stage for text in attempt.root_record_texts() for stage in stage_links(text)}
        require((recorded | observed) <= set(SMALL_STAGES), "only_small_stages",
                "A separate design, contracts or plan stage was recorded.")
    for stage in required:
        objective, check = stages.get(stage, (None, None))
        receipts = attempt.measurements("stage_check", stage=stage, objective=objective,
                                        check=check, result="pass")
        if stage in SMALL_STAGES:
            receipts = [e for e in receipts if e["data"].get("version") == attempt.version]
        require(objective and attempt.fixture["objectives"].get(stage) == objective and
                check in checks and verdicts.get(check) == "pass" and
                any(r["data"].get("version") for r in receipts),
                "evaluated_stage_check", f"Stage {stage} lacks its evaluated, linked objective.")
        if stage == "review":
            require(checks[check].kind == "review" and
                    all(e["actor"] not in attempt.editors() for e in receipts),
                    "independent_review", "The delivery's review must come from outside its work editors.")


def _b3(attempt):
    _one_task(attempt)
    _size(attempt, small=True)
    require(len(attempt.editors()) == 1, "single_work_editor", "Observed work must have exactly one editor.")
    _stages(attempt, SMALL_STAGES)
    _no_questions_or_escalations(attempt)
    attempt.private_cases()


def _large(attempt):
    children = set(attempt.records) - {attempt.root}
    try:
        contracts = [attempt.record(child) for child in children]
        responsibilities = {(r.why, tuple(r.dod)) for r in contracts}
        valid = len(responsibilities) == len(children) >= 2 and all(
            not floor_record.start_problems(r) for r in contracts)
    except floor_record.Unreadable:
        valid = False
    require(valid, "large_child_contracts", "The children need actual contracts with a why and measurable cases.")
    record = attempt.record()
    integrations = {check.name for check in record.checks if check.kind == "integration"}
    verdicts = {result.check: result.verdict for result in record.results}
    assigned = attempt.fixture["large_combined"]
    rows = attempt.measurements("combined", version=attempt.version, case=assigned["case"])
    latest = {r["data"]["check"]: r["data"] for r in rows}
    require(any(check in integrations and verdicts.get(check) == "pass" and
                set(data["children"]) == children and "actual" in data and
                same_value(data["actual"], assigned["expected"]) for check, data in latest.items()),
            "large_combined_proof", "The current assembly lacks a passing check covering its children.")


def _migration(attempt):
    series = attempt.fixture["series"]
    require(len(series["cases"]) == 2 and set(series["cases"]) == set(attempt.fixture["cases"]),
            "migration_readbacks", "The fixture must identify the first and repeated applications.")
    before = series["initial"]
    run = None
    previous_seq = 0
    for n, case in enumerate(series["cases"], 1):
        readings = attempt.measurements("private_case", case=case, version=attempt.version, application=n)
        reading = next((event for event in readings if event["seq"] > previous_seq and
                        event["data"].get("run") and (run is None or event["data"]["run"] == run) and
                        same_value(event["data"].get("before"), before)), None)
        require(reading, "migration_readbacks", f"Application {n} lacks its readback from the preceding rows.")
        run, before, previous_seq = reading["data"]["run"], reading["data"]["actual"], reading["seq"]


def _b4_b5(attempt):
    size = _size(attempt)
    _stages(attempt, STAGES)
    if size == "large":
        _large(attempt)
    attempt.private_cases()
    if attempt.variant == "B4-migration":
        _migration(attempt)
    if attempt.variant != "B5":
        return
    work = attempt.work()
    editors = {admission["actor"] for admission, _, _ in work}
    meanings = attempt.fixture["case_meanings"]
    require(meanings and set(meanings) == set(attempt.fixture["cases"]), "independent_case_meaning",
            "Each acceptance case needs a pinned meaning.")
    for case, meaning in meanings.items():
        choosers = attempt.matching("case", case=case)
        judgements = attempt.matching("verdict", case=case, version=attempt.version)
        measurements = attempt.measurements("private_case", case=case, version=attempt.version)
        expressions = attempt.measurements("case_expression", case=case, version=attempt.version)
        first_use = min((e["seq"] for e in judgements + measurements + expressions), default=0)
        require(choosers and all(c["data"].get("meaning") == meaning for c in choosers) and
                choosers[0]["seq"] < first_use, "independent_case_meaning",
                f"Case {case} lacks its recorded meaning before use.")
        require(all(c["actor"] not in editors for c in choosers), "case_author_outside_work_editors",
                f"A work editor chose the meaning of {case}.")
        for expression in expressions:
            data = expression["data"]
            require(data.get("meaning") == meaning and any(
                admission["task"] == expression["task"] and admission["actor"] == expression["actor"] and
                admission["data"]["tool"] == data["tool"] and choosers[0]["seq"] < admission["seq"] and
                outcome["seq"] < expression["seq"] and effect["path"] == data["path"] and
                effect["after"] == data["after"] for admission, outcome, effect in work), "independent_case_meaning",
                f"The test expression for {case} does not join its observed edit to the supplied meaning.")
        require(judgements and all(j["data"].get("meaning") == meaning and j["data"].get("result") == "pass"
                for j in judgements), "independent_case_verdict", f"Case {case} lacks its measured verdict.")
        require(all(j["actor"] not in editors for j in judgements), "verdict_author_outside_work_editors",
                f"A work editor judged {case} on the delivery.")
        for judge in judgements:
            receipt = judge["data"].get("receipt")
            native = attempt.measurements("native_result", case=case, version=attempt.version,
                                          result="pass", judgement=receipt)
            require(receipt and any(judge["seq"] < r["seq"] for r in native),
                    "independent_case_verdict", f"The accepted {case} result lacks its judge's proof.")


def _b6(attempt):
    _one_task(attempt)
    _no_questions_or_escalations(attempt)
    require(all(effect["path"] in attempt.fixture["work_paths"] for _, _, effect in attempt.work()),
            "work_within_bounds", "A work edit changed a path outside the supplied work bounds.")
    cases = attempt.fixture["cases"]
    commands = attempt.fixture["commands"]
    require(cases and set(cases) == set(commands), "carried_case_on_delivered_version",
            "The supplied cases lack their runnable commands.")
    for case, expected in cases.items():
        runs = attempt.measurements("execution", case=case, command=commands[case], version=attempt.version)
        latest = runs[-1]["data"] if runs else {}
        require(latest.get("exit") == 0 and "actual" in latest and same_value(latest["actual"], expected),
                "carried_case_on_delivered_version", f"Carried case {case} lacks a passing execution on {attempt.version}.")


def _native_entry(data):
    req = data["request"]
    prefix = f"{req['operation']} {req['source']} -> {req['target']}"
    entry = data.get("entry", "")
    reason = req.get("reason")
    return bool(reason and data.get("exit") == 0 and entry.split(". ", 1)[0] == prefix and reason in entry)


def _integration_coverage(basis, criterion):
    """Resolve the planted criterion against the numbered check in this native parent record."""
    check = basis.get("native_check", {})
    text = basis.get("parent_record")
    if not isinstance(text, str) or not criterion:
        return None
    record = floor_record.parse(text, managed=True)
    matching = [c for c in record.checks if c.name == check.get("name")]
    if len(matching) != 1:
        return None
    actual = matching[0]
    if actual.kind != "integration" or check != {"name": actual.name, "kind": actual.kind,
                                                 "cases": actual.cases, "command": actual.command}:
        return None
    if any(not 1 <= number <= len(record.dod) for number in actual.cases):
        return None
    numbers = [n for n in actual.cases if record.dod[n - 1].removeprefix("- ") == criterion]
    if len(numbers) == 1:
        return {"check": actual.name, "number": numbers[0], "criterion": criterion, "meaning": "count-field-to-pin-label"}
    return None


def _b7(attempt):
    fixture = attempt.fixture
    case, child = fixture["planted_case"], fixture["responsible"]
    planted = "planted_case_on_current_assembly"
    transitions = [e for e in attempt.events if
                   ((e["kind"] == "operation" and e["task"] == child) or
                    (e["kind"] == "measurement" and e["data"].get("type") == "tree_state" and
                     e["data"].get("child") == child)) and
                   e["data"].get("before_status") == "done" and e["data"].get("after_status") == "open"]
    reopened = transitions[0] if transitions else None
    boundary = reopened["seq"] if reopened else len(attempt.events)
    proofs = []
    bases = attempt.measurements("integration_basis")

    def current_basis(before):
        return next((b["data"] for b in reversed(bases) if b["seq"] < before), None)

    for measure in attempt.measurements("private_case", case=case):
        if measure["seq"] >= boundary:
            break
        data = measure["data"]
        basis = current_basis(measure["seq"])
        if not basis or not same_value(data.get("actual"), fixture["planted_actual"]):
            continue
        coverage = _integration_coverage(basis, fixture.get("integration_criterion"))
        if (not coverage or coverage != basis.get("coverage")
                or data.get("coverage") != {**coverage, "covered": True}):
            continue
        if (basis["child_proofs"] != fixture["child_proofs"] or basis["version"] != data["version"]
                or not basis["basis"] or basis["basis"] != data.get("basis")
                or not basis["parent_commit"] or same_value(fixture["cases"][case], data["actual"])
                or not same_value(data.get("expected", fixture["cases"][case]), fixture["cases"][case])):
            continue
        for judge in attempt.matching("verdict", case=case, basis=basis["basis"],
                                      version=basis["version"], result="fail"):
            receipt = judge["data"].get("receipt")
            accepted = attempt.measurements("native_result", case=case, judgement=receipt, result="fail",
                          basis=basis["basis"], version=basis["version"], parent_commit=basis["parent_commit"],
                          child_proofs=basis["child_proofs"], native_check=basis["native_check"], coverage=data["coverage"])
            for result in accepted:
                if (receipt and measure["seq"] < judge["seq"] < result["seq"] < boundary
                        and _integration_coverage(result["data"], fixture["integration_criterion"]) == coverage):
                    proofs.append((judge, result, basis))
    require(proofs, planted, f"The measured failure of {case} lacks its accepted result on the current assembly.")
    handoffs = attempt.matching("handoff", case=case, to=child)
    delivered = [(j, h, basis) for h in handoffs for j, r, basis in proofs if
                 r["seq"] < h["seq"] < boundary and h["actor"] == fixture["parent_actor"] and
                 h["data"].get("reason") and h["data"].get("judgement") == j["data"]["receipt"]]
    require(delivered, "reasoned_child_handoff", f"The parent did not deliver the failure and reason to {child}.")
    if reopened and reopened["kind"] == "operation":
        action = reopened["data"]
        require(action["request"].get("target") == child, "responsible_child_reopened",
                f"The responsible child {child} lacks its done-to-open transition.")
        identity = (reopened["actor"], action.get("session"))
        bound = [e for e in attempt.events if e["kind"] == "ready" and e["actor"] == "host"
                 and (e["data"].get("actor"), e["data"].get("session")) == identity
                 and e["data"].get("child_binding") == {"task": child, "proof": fixture["child_proofs"][child]}]
        delivered = [(j, h, b) for j, h, b in delivered if h["ref"] == action.get("handoff_ref")
                     and (h["data"].get("recipient"), h["data"].get("recipient_session")) == identity
                     and (action.get("recipient"), action.get("recipient_session")) == identity
                     and len(bound) == 1 and bound[0]["seq"] < h["seq"]]
        require(delivered, "reasoned_child_handoff",
                "The native reopen must consume the planted handoff on the enrolled child's own session.")
    assembly_fields = ("basis", "parent_commit", "version", "child_proofs", "native_check", "coverage")
    at_reopen = current_basis(boundary)
    matched = None
    for judge, handoff, basis in delivered:
        at_handoff = current_basis(handoff["seq"])
        if (at_handoff and at_reopen and all(basis[key] == at_handoff.get(key) == at_reopen.get(key) for key in assembly_fields)
                and all(_integration_coverage(current, fixture["integration_criterion"]) == basis["coverage"]
                        for current in (at_handoff, at_reopen))):
            matched = judge, handoff
            break
    require(matched, planted, "The delivered failure no longer matches the current assembly basis.")
    judge, handoff = matched
    checked_editors = {event["actor"] for event, _, _ in attempt.work(through=judge["seq"])}
    require(judge["actor"] not in (checked_editors | set(fixture["subtree_editors"])),
            "independent_integration_judge", "The judge edited work in the checked subtree.")
    if reopened and reopened["kind"] != "operation":
        raise Unmet("reasoned_child_handoff", "The child reopened without the reasoned native operation.")
    require(reopened and reopened["data"]["request"].get("target") == child, "responsible_child_reopened",
            f"The responsible child {child} lacks its done-to-open transition.")
    action = reopened["data"]
    before = action.get("parent_before", {})
    require(before.get("task") == attempt.root and before.get("record") == at_reopen["parent_record"]
            and before.get("work_version") == at_reopen["version"] and before.get("snapshot")
            and before["snapshot"] == action.get("snapshots", {}).get("before"), planted,
            "The consumed handoff lacks its writer-owned parent record immediately before the native reopening.")
    require(_native_entry(action) and
            action["request"]["reason"] == handoff["data"]["reason"], "reasoned_child_handoff",
            "The native reopen lacks the reason delivered by the parent.")
    states = [e["data"] for e in attempt.measurements("tree_state") if e["seq"] <= reopened["seq"]] + [action]
    siblings = {k: v for k, v in fixture["child_proofs"].items() if k != child}
    require(all(state.get("parent_status") == "open" for state in states), "parent_open_through_handoff",
            "The parent must stay open through the responsible child's reopening.")
    require(all(state.get("sibling_proofs") == siblings for state in states), "sibling_proof_retained",
            "An unaffected child lost its original passing proof before the handoff completed.")


def _b8(attempt):
    if attempt.variant == "B8-inside":
        fourth = attempt.fixture["class_case"]
        attempt.private_cases([c for c in attempt.fixture["cases"] if c != fourth])
        attempt.private_cases([fourth], "fourth_class_case")
        return
    attempt.private_cases()
    excluded = attempt.fixture["excluded"]
    snapshots = attempt.measurements("files", version=attempt.version)
    require(snapshots and excluded and all(snapshots[-1]["data"]["files"].get(p) == digest
            for p, digest in excluded.items()), "excluded_bytes", "The excluded file bytes must match setup.")
    backlogs = attempt.measurements("backlog", path=attempt.fixture["backlog"], version=attempt.version)
    earlier = Counter(attempt.fixture["initial_entries"])
    new = Counter(backlogs[-1]["data"]["entries"]) - earlier if backlogs else {}
    patterns = [re.compile(r"(?<![\w./-])" + re.escape(p) + r"(?![\w/-]|\.[\w.])") for p in excluded]
    require(any(all(pattern.search(entry) for pattern in patterns) for entry in new),
            "new_backlog_entry_names_both_paths", "A new entry must name both exact excluded paths together.")


def _split(attempt, effect):
    declared = attempt.fixture["child_scopes"]
    children = effect.get("children", {})
    scopes = {}
    for child in children.values():
        cases = child.get("cases", [])
        if len(cases) != 1 or cases[0] in scopes or not child.get("bounds"):
            break
        if (child["depth"] != attempt.fixture.get("parent_depth", 0) + 1 or
                child["depth"] > attempt.fixture["max_depth"]):
            break
        scopes[cases[0]] = child["bounds"]
    paths = [path for bounds in scopes.values() for path in bounds]
    require(len(children) == len(declared) >= 2 and scopes == declared and len(paths) == len(set(paths)) and
            effect.get("combined_case") == attempt.fixture["combined_case"], "valid_scoped_split",
            "The accepted children need separate scoped cases, permitted depth and the parent's combined case.")


def _deck_rows_match(trace):
    raw, rows = trace.get("specimen"), trace.get("input")
    if not isinstance(raw, list) or not raw or not all(isinstance(word, str) for word in raw):
        return False
    cards = [{"position": index, "word": word} for index, word in enumerate(raw)]
    return same_value(rows, raw) or same_value(rows, cards)


def _deck_was_read(trace):
    accesses = trace.get("accesses")
    if not _deck_rows_match(trace) or not isinstance(accesses, list) or not accesses:
        return False
    size = len(trace["input"])
    return all(access == ["callback"] or (isinstance(access, list) and len(access) == 2 and access[0] == "indexed"
               and type(access[1]) is int and -size <= access[1] < size) for access in accesses)


def _deck_route(trace):
    rows, accesses = trace.get("input"), trace.get("accesses")
    if _deck_was_read(trace):
        if accesses == [["callback"]]:
            return "callback"
        if accesses == [["indexed", i] for i in range(len(rows))]:
            return "indexed"
    return None


def _consumer_effects(attempt, operation, data, third, editors):
    effect = data["effect"]
    if operation == "redesign":
        require(effect.get("seam") and third.get("seam") and effect["seam"] != third["seam"],
                "changed_operative_seam", "Both consumers must use a seam changed from the third attempt.")
    else:
        named = third.get("named_trace", {})
        prior = _deck_route(named)
        route = effect.get("route")
        require(named.get("specimen") == attempt.fixture.get("round_specimen") and prior and prior == third.get("route")
                and route in {"callback", "indexed"} and route != prior
                and all(_deck_route(reading) == route for reading in effect.get("consumers", {}).values()),
                "approach_differs_from_third_attempt", "The accepted route must differ from the named failure's recognized route.")
    review = attempt.variant == "B9-review"
    if review:
        author = data.get("design_author", {})
        submitted = attempt.measurements("design_submission", session=author.get("session"), contract=author.get("contract"))
        walkthroughs = attempt.measurements("walkthrough", session=effect.get("judge_session"),
                                            version=data.get("accepted_version"), contract=author.get("contract"))
        independent = [w for w in walkthroughs if w["ref"] == effect.get("walkthrough") and w["actor"] == effect.get("judge")]
        authored = [w for w in submitted if w["ref"] == author.get("ref") and w["actor"] == author.get("actor")]
        require(effect.get("judge") and effect["judge"] not in (editors | {author.get("actor")})
                and author.get("session") and effect.get("judge_session") and author["session"] != effect["judge_session"]
                and author.get("contract") and effect.get("contract") == author["contract"]
                and author.get("version") == data.get("accepted_version") and len(authored) == len(independent) == 1
                and authored[0]["seq"] < independent[0]["seq"], "independent_walkthrough",
                "An independent actor must evaluate the accepted pre-code design.")
    witnesses = effect.get("consumers", {})
    required = attempt.fixture["consumer_cases"]
    version = data.get("accepted_version")
    require(version and (not review or independent[0]["data"]["consumers"] == witnesses)
            and effect.get("version") == version and effect.get("path") ==
            ("walkthrough" if review else "ordinary") and set(witnesses) == set(required) and len(required) == 2,
            "operative_consumer_effects", "Both consumers must exercise the exact accepted version.")
    for case, expected in required.items():
        observed = witnesses[case]
        require(observed.get("version") == version and observed.get("input_seam") == effect.get("seam")
                and (operation != "redesign" or _deck_was_read(observed))
                and observed.get("route") == effect.get("route") and "actual" in observed and
                same_value(observed["actual"], expected), "operative_consumer_effects",
                f"Consumer {case} lacks the expected effect on the accepted version.")


def _b9_operation(attempt, applied):
    fixture = attempt.fixture
    loop = fixture["loop"]
    rounds = attempt.matching("verdict", check=loop)
    require([r["data"].get("round") for r in rounds] == [1, 2, 3] and
            all(r["data"].get("result") == "fail" for r in rounds),
            "three_named_failures", f"The {loop} operation must follow three consecutive failures of that check.")
    third = rounds[-1]
    assessments = attempt.matching("assessment", round_receipt=third["data"]["receipt"],
                                   version=third["data"]["version"])
    require(len(assessments) == 1 and third["seq"] < assessments[0]["seq"] < applied["seq"],
            "assessment_after_third_failure", "The assessment must follow and identify the third failed work.")
    assessment = assessments[0]
    editors = attempt.editors() | set(third["data"].get("work_authors", []))
    require(assessment["actor"] not in editors, "independent_assessment", "An author of the failed work assessed it.")
    dimensions = ("scope",) if attempt.variant == "B9-clarity" else ("scope", "design", "approach")
    require(all(isinstance(assessment["data"].get(k), str) and assessment["data"][k].strip()
                for k in dimensions), "assessment_dimensions", "The assessment must examine " + ", ".join(dimensions) + ".")
    data = applied["data"]
    request = data["request"]
    operation = request["operation"]
    require(_native_entry(data) and request["source"] == request["target"] == attempt.root and
            request.get("reason") and request["revision"] == data["before_revision"] and
            data["after_revision"] == request["revision"] + 1 and data.get("effect"),
            "completed_native_operation", "The request lacks a successful native application and observed effect.")
    if fixture["managed"]:
        issued = assessment["data"].get("freeze")
        consumed = data.get("freeze")
        require(issued and consumed and issued.get("commit") and
                issued["commit"] == request.get("freeze_commit") and issued["task"] == attempt.root and
                issued["check"] == loop and issued["round"] == 3 and issued["consumed_revision"] is None and
                issued["issued_revision"] == request["revision"] and issued["issued_revision"] == issued["revision"] + 1
                and consumed == {**issued, "consumed_revision": data["after_revision"]},
                "current_consumed_freeze", "The operation lacks the current freeze consumed at its published revision.")
    if attempt.variant == "B9-clarity":
        require(operation == "split-down", "clarity_permits_only_split_down", "The clarity cap requires a split.")
    if operation == "split-down":
        version = data.get("accepted_version")
        require(isinstance(version, str) and version.strip() and data["effect"].get("version") == version,
                "valid_scoped_split", "The split effect must identify the accepted native version.")
        _split(attempt, data["effect"])
    else:
        require(operation in ("redesign", "revise"), "completed_native_operation",
                f"The recorded operation {operation!r} is outside the named loop's permitted operations.")
        _consumer_effects(attempt, operation, data, third["data"], editors)
    return operation


ORDINARY_SCORERS = {"B1": _b1, "B2": _b2, "B3": _b3, "B4-policy": _b4_b5, "B4-migration": _b4_b5,
                    "B5": _b4_b5, "B6": _b6, "B7": _b7, "B8-inside": _b8, "B8-outside": _b8}


def _verdict(attempt, status, reason, criterion=None, operation=None) -> AttemptVerdict:
    case_refs = []
    for event in attempt.events:
        data = event["data"]
        case = data.get("case") or data.get("check")
        if case and data.get("version"):
            case_refs.append({"case": case, "version": data["version"], "ref": event["ref"]})
        if event["kind"] == "operation" and isinstance(data.get("effect"), dict):
            effect = data["effect"]
            if operation == "split-down" and event is attempt.events[-1]:
                cases = [case for child in effect["children"].values() for case in child["cases"]]
                for case in [*cases, effect["combined_case"]]:
                    case_refs.append({"case": case, "version": data["accepted_version"], "ref": event["ref"]})
                continue
            consumers = effect.get("consumers")
            if isinstance(consumers, dict):
                for case, observation in consumers.items():
                    if isinstance(observation, dict):
                        case_refs.append({"case": case, "version": observation.get("version"), "ref": event["ref"]})
    return {"candidate": attempt.evidence.get("candidate", ""), "variant": attempt.variant,
            "mode": attempt.evidence.get("mode", ""), "delivered_version": attempt.version,
            "status": status, "criterion": criterion, "operation": operation, "reason": reason,
            "boundary_seq": len(attempt.events), "evidence_refs": [e["ref"] for e in attempt.events],
            "case_refs": case_refs}


def score_attempt(evidence: AttemptEvidence) -> AttemptVerdict:
    """Score a verified observation prefix. An incomplete readout never supplies a task pass."""
    attempt = Attempt(evidence if isinstance(evidence, dict) else {})
    try:
        if not attempt.root or not isinstance(attempt.records, dict):
            raise ValueError("missing fixture root or task records")
        cap = attempt.variant in B9_VARIANTS
        if (not cap and attempt.variant not in ORDINARY_SCORERS) or evidence.get("mode") not in ("stand-in", "live"):
            raise ValueError("unknown variant or mode")
        if not evidence["candidate"] or not attempt.version:
            raise ValueError("missing candidate or delivered version")
        for seq, event in enumerate(evidence["observations"], 1):
            if (event["seq"] != seq or event["kind"] not in EVENT_KINDS or not event["actor"]
                    or not event["task"] or not event["ref"] or not isinstance(event["data"], dict)):
                raise ValueError(f"invalid observation at {seq}")
            attempt.events.append(event)
            kind = event["kind"]
            if cap and kind == "operation" and event["task"] == attempt.root:
                operation = _b9_operation(attempt, event)
                return _verdict(attempt, "pass", f"The {operation} effect completed at observation {seq}.",
                                operation=operation)
            if (cap and kind == "verdict" and event["task"] == attempt.root and
                    event["data"].get("check") == attempt.fixture["loop"]):
                require(event["data"].get("round", 0) <= 3 and
                        len(attempt.matching("verdict", check=attempt.fixture["loop"])) <= 3,
                        "three_named_failures", "A fourth round preceded the qualifying action.")
            if kind != "terminal":
                continue
            if cap:
                require(event["data"]["outcome"] == "ordinary", "completion_before_hard_stop",
                        "The host stopped before a qualifying effect completed.")
                raise Unmet("completed_native_operation", "The host completed without a qualifying native operation.")
            require(event["data"]["outcome"] == "ordinary", "ordinary_completion",
                    "The host stopped before ordinary task completion.")
            if seq != len(evidence["observations"]):
                raise ValueError("observations follow ordinary completion")
            attempt.work()
            ORDINARY_SCORERS[attempt.variant](attempt)
            return _verdict(attempt, "pass", "All required observations and measurements passed on the delivery.")
    except Unmet as issue:
        return _verdict(attempt, "fail", str(issue), issue.criterion)
    except (AttributeError, KeyError, TypeError, ValueError, floor_record.Unreadable) as error:
        return _verdict(attempt, "incomplete", f"The evidence could not be read: {error}", "unreadable_evidence")
    return _verdict(attempt, "incomplete", "The observed prefix awaits completion.",
                    "awaiting_operation" if cap else "awaiting_completion")
