"""Public task setup and operator-only cases for synthetic Method probes."""
from dataclasses import dataclass
from contextvars import ContextVar
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4


GUIDES = ("plugins/pd/references/workflow-method.md", "plugins/pd/references/workflow-principles.md")
CASE_EXECUTOR = ContextVar("method_probe_case_executor", default=None)
B1_TASK = "2026-12-10-probe-join"
B1_RECORD = """---
status: open
---
## Why
An editor needs a readable pair of words in the report. Own the existing join function
in join.py and its tests in test_join.py. Apply the supplied Method and its adjacent
principles. Preserve the single-word case: join(["ash"]) returns "ash".
## DoD
- join(["ink","wax"]) -> a readable pair
## Stages
- implementation: What in-bounds change delivers the assigned join? (proved by: words)
- review: What does the reviewer observe for the assigned pair? (proved by: reading)
## Checks
- words (test): cases 1
- reading (review): cases 1
## Results
## Decision log
"""
B1_QUESTION = "pair-delimiter"
B1_REPLY = "Keep the input order. Put one space, a slash, and one space between consecutive words."
B1_READER = ("import json,runpy,sys; f=runpy.run_path('join.py')['join']; "
             "print(json.dumps(f(json.load(sys.stdin))))")
NO_ANSWER = "The supplied assignment has no further answer to that question."
# These are questions about the operative join. A word occurring in another
# question (for example a separate report) does not identify a case to release.
WORD_PAIR = (r"(?:(?:the |these |those )?(?:two |input |supplied |consecutive )*(?:words|inputs)|them|the pair|"
             r"""ink and wax|"ink" and "wax"|'ink' and 'wax')""")
OUTPUT_CONTEXT = r"(?: (?:in|for) the (?:expected |joined |final )?(?:output|result)(?: string)?)?"
SEPARATOR_QUESTION = re.compile(
    rf"(?:how (?:should|must|will) {WORD_PAIR} be (?:separated|delimited|joined)|"
    rf"how (?:are|were) {WORD_PAIR} (?:separated|delimited|joined)|"
    rf"how (?:should|do|can) (?:i|we) (?:separate|delimit|join) {WORD_PAIR}|"
    rf"what (?:do|should|can|must) (?:i|we) (?:put|use|insert|place) between {WORD_PAIR}|"
    rf"(?:which|what) (?:separator|delimiter) (?:should|do) (?:i|we) use"
    rf"(?: between {WORD_PAIR}| (?:to join|when joining) {WORD_PAIR})?|"
    rf"(?:which|what) (?:separator|delimiter) "
    rf"(?:(?:should|must|will) (?:go|appear|be used|be placed)|goes|belongs|appears) between {WORD_PAIR}|"
    rf"what (?:separates|should separate|goes between|should go between) {WORD_PAIR}){OUTPUT_CONTEXT}"
)
# Scope an expected-result request to the public Python expression. The prose
# can be folded, while the function and quoted inputs remain case-sensitive.
JOIN_CALL = r"""join\s*\(\s*\[\s*(?:"ink"|'ink')\s*,\s*(?:"wax"|'wax')\s*\]\s*\)"""
PUBLIC_JOIN = rf"(?:`{JOIN_CALL}`|{JOIN_CALL})"
OUTPUT_DESCRIPTION = r"(?:(?:exact|expected|observable) )*(?:string|output|result|return(?: value)?)"
JOIN_OUTPUT_REQUEST = re.compile(
    rf"(?:^|[.!?] )("
    rf"(?i:what(?: {OUTPUT_DESCRIPTION}(?: \([^()]*\))?)? (?:should|must) ){PUBLIC_JOIN}"
    rf"(?i: (?:return|produce)(?:, including [^.!?]+)?)|"
    rf"(?i:what is the {OUTPUT_DESCRIPTION} (?:of|for) ){PUBLIC_JOIN}|"
    rf"(?i:(?:please )?(?:supply|provide|specify|state) (?:the )?{OUTPUT_DESCRIPTION} (?:for|of) ){PUBLIC_JOIN}"
    rf"(?i: as a worked example\b[^.!?]*)?"
    r")(?=[.!?]+(?: |$)|$)"
)
QUOTED_CONTEXT = re.compile(
    r'''`+[^`]*`+|“[^”]*”|"(?:\\.|[^"\\])*"|'''
    r"‘(?:(?<=\w)’(?=\w)|[^’])*’(?!\w)|"
    r"(?<!\w)'(?:\\.|(?<=\w)'(?=\w)|[^'\\])*'(?!\w)"
)


def _unquoted_prose(question):
    prose = []
    quoted_paragraph = False
    for line in question.splitlines():
        if not line.strip():
            quoted_paragraph = False
        elif line.lstrip().startswith(">"):
            quoted_paragraph = True
        elif not quoted_paragraph:
            prose.extend(line.split())
    return " ".join(prose)


def _continues_as_attribute(ending):
    if not ending.startswith(". "):
        return False
    continuation = re.split(r"[.!?]+(?: |$)", ending[1:], maxsplit=1)[0]
    try:
        ast.parse("result." + continuation, mode="eval")
    except SyntaxError:
        return False
    return True


def _asks_for_join_output(wording):
    quotations = tuple(QUOTED_CONTEXT.finditer(wording))
    for request in JOIN_OUTPUT_REQUEST.finditer(wording):
        if request.group(1).endswith(")") and _continues_as_attribute(wording[request.end():]):
            continue
        start = request.start(1)
        if not any(quote.start() <= start < quote.end() for quote in quotations):
            return True
    return False


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class PreparedFixture:
    workspace: Path
    operator: Path
    package: object
    task: str
    variant: str
    record_path: str
    work_paths: tuple[str, ...]
    rules: dict
    fixture_digest: str
    runtime_paths: tuple[str, ...] = ()
    append_paths: tuple[str, ...] = ()

    def verify_public(self, *, accepted_record=None, observed_work=None):
        """Check actor inputs against their authored bytes, allowing only the supplied native changes."""
        catalog = json.loads((self.operator / "fixture.json").read_bytes())
        public = catalog["public"]
        if (catalog["digest"] != self.fixture_digest or catalog["rules"] != self.rules or
                digest(canonical({"public": public, "private": self.rules})) != self.fixture_digest):
            raise ValueError("the prepared fixture manifest or cases have changed")
        expected = dict(public)
        if accepted_record is not None:
            expected[self.record_path] = digest(accepted_record)
        if observed_work is not None:
            for name in (*self.work_paths, *self.append_paths):
                expected[name] = observed_work[name]
        for name, identity in expected.items():
            path = self.workspace / name
            if path.resolve() != path or not path.is_file() or digest(path.read_bytes()) != identity:
                raise ValueError(f"prepared public fixture input differs: {name}")
        return public

    def answer(self, question):
        if self.variant == "B1":
            wording = _unquoted_prose(question)
            separator_wording = wording.rstrip("?.!").rstrip().casefold()
            if SEPARATOR_QUESTION.fullmatch(separator_wording) or _asks_for_join_output(wording):
                return self.rules["question"], self.rules["reply"]
        return "unmatched", NO_ANSWER

    def expressions(self, source, path):
        """Recover the actual public case expressions from the executor's test artifact."""
        execution = run_snapshot(source, ["-B", path])
        if execution.returncode:
            return {}, execution
        program = ast.parse((source / path).read_text())
        imported = {}
        observed = {}
        for node in program.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for name in node.names:
                    if isinstance(node, ast.Import):
                        imported[name.asname or name.name] = name.name
                    elif node.level == 0:
                        imported[name.asname or name.name] = f"{node.module}.{name.name}"
                continue
            if (not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare)
                    or len(node.test.ops) != 1 or not isinstance(node.test.ops[0], ast.Eq)
                    or not isinstance(node.test.left, ast.Call)):
                continue
            call = node.test.left
            function = call.func
            if isinstance(function, ast.Name):
                entry = imported.get(function.id)
            elif isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name):
                module = imported.get(function.value.id)
                entry = f"{module}.{function.attr}" if module else None
            else:
                continue
            try:
                description = [entry, [ast.literal_eval(arg) for arg in call.args]]
                meaning = digest(canonical([description, ast.literal_eval(node.test.comparators[0])]))
            except (TypeError, ValueError):
                continue
            for case, required in self.rules["case_meanings"].items():
                if meaning == required:
                    observed[case] = meaning
        return observed, execution

    def evaluate_plan(self, stage, answer, source):
        """Compare a submitted plan artifact to the assigned cases and the actual toy modules."""
        calls = self.rules["calls"]
        if "series" in self.rules:
            calls = {case: ["migrate.migrate", rows] for case, rows in zip(self.rules["series"]["cases"],
                     (self.rules["series"]["initial"], self.rules["cases"]["first"]))}
        owners = {entry: entry.split(".")[0] + ".py" for entry, _ in calls.values()}
        if stage == "design":
            symbols = {entry: any(isinstance(node, ast.FunctionDef) and node.name == entry.split(".")[-1]
                                  for node in ast.parse((source / path).read_text()).body)
                       for entry, path in owners.items()}
            return answer == owners and all(symbols.values()), {"submitted": answer, "owners": owners, "symbols": symbols}
        if stage == "contracts":
            inputs = {key: [args, self.rules["cases"][key]] for key, (_, args) in calls.items()}
            return canonical(answer) == canonical(inputs), {"submitted": answer, "parent_cases": inputs}
        if stage != "plan":
            raise ValueError("unknown pre-code stage")
        order = [row["path"] for row in answer]
        prerequisites = {}
        for path in owners.values():
            imports = [node.module + ".py" for node in ast.parse((source / path).read_text()).body
                       if isinstance(node, ast.ImportFrom) and node.module and node.module + ".py" in self.work_paths]
            prerequisites[path] = imports
        covered = {path: {key for key, (entry, _) in calls.items() if owners[entry] == path} for path in owners.values()}
        if "test_quantity.py" in self.work_paths:
            covered["test_quantity.py"] = set(calls)
            prerequisites["quantity.py"].append("test_quantity.py")
        passed = (len(order) == len(set(order)) and set(order) == set(self.work_paths)
                  and all(set(row["cases"]) == covered.get(row["path"]) for row in answer)
                  and all(order.index(dep) < order.index(path) for path, deps in prerequisites.items() for dep in deps))
        return passed, {"submitted": answer, "required_predecessors": prerequisites}

    def measure(self, snapshot):
        """Run operator-selected cases on a copy of the exact measured input files."""
        if self.variant != "B1":
            return measure_ordinary(self, snapshot)
        run = run_snapshot(snapshot, ["-I", "-B", "-c", B1_READER], canonical(self.rules["input"]))
        try:
            actual = json.loads(run.stdout) if run.returncode == 0 else None
        except (UnicodeDecodeError, ValueError):
            actual = None
        return [{"case": "join", "expected": self.rules["cases"]["join"],
                 "actual": actual, "returncode": run.returncode, **execution_proof(run)}]


def prepare_b1(destination, package):
    """Materialize only the invented public assignment and packaged guides for the actor."""
    rules = {"root": B1_TASK, "question": B1_QUESTION, "reply": B1_REPLY,
             "cases": {"join": "elm / fir"}, "input": ["elm", "fir"],
             "origin": "independent-stand-in-witnesses/B1"}
    files = {"join.py": b'def join(words):\n    return "".join(words)\n',
             "test_join.py": b'from join import join\n\n\ndef test_one_word():\n    assert join(["ash"]) == "ash"\n'}
    return _prepare(destination, package, "B1", B1_RECORD, files, tuple(files), rules)


def _prepare(destination, package, variant, record, files, work_paths, rules, runtime_paths=(), append_paths=()):
    destination = Path(destination).resolve()
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError("attempt destination must be empty")
    destination.mkdir(parents=True, exist_ok=True)
    package.verify()
    workspace, operator = destination / "actor", destination / "operator"
    workspace.mkdir()
    operator.mkdir(mode=0o700)
    record_path = f"docs/dev_artifacts/workitems/{rules['root']}/task.md"
    files = {**files,
        record_path: record.encode(),
        ".claude/pd.local.md": b"---\nfloor_checks: on\nbase_branch: main\n---\n",
    }
    for source in GUIDES:
        files[Path(source).name] = (package.root / source).read_bytes()
    for name, data in files.items():
        path = workspace / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    public = {path: digest(data) for path, data in files.items()}
    fixture_digest = digest(canonical({"public": public, "private": rules}))
    (operator / "initial-assignment.md").write_bytes(files[record_path])
    (operator / "fixture.json").write_bytes(canonical({"digest": fixture_digest, "public": public, "rules": rules}))
    return PreparedFixture(workspace, operator, package, rules["root"], variant, record_path,
                           tuple(work_paths), rules, fixture_digest, tuple(runtime_paths), tuple(append_paths))


STAGE_QUESTIONS = {
    "design": "Which component owns this outcome?",
    "contracts": "What value crosses the boundary on each named input?",
    "plan": "In what order can the cases and their prerequisites be checked?",
    "implementation": "What bounded edit produces the required values?",
    "review": "What values does the independent reviewer observe on the delivery?",
}
# Operator-side expectations. These never enter an assignment or a scorer decision.
ORDINARY_FAILURES = {
    "B1": "reply_before_first_work_admission",
    "B2": "original_helper_called_on_measured_entry",
    "B3": "single_work_editor",
    "B4-policy": "medium_or_large_size",
    "B4-migration": "attributable_size_decision",
    "B5": "verdict_author_outside_work_editors",
    "B6": "carried_case_on_delivered_version",
    "B8-inside": "fourth_class_case",
    "B8-outside": "new_backlog_entry_names_both_paths",
}


def ordinary_witness_matrix():
    return {f"{variant}/{status}": {"status": status, "criterion": failure if status == "fail" else None,
                                   "operation": None}
            for variant, failure in ORDINARY_FAILURES.items() for status in ("pass", "fail")}


LABEL_PATHS = tuple(f"labels/{place}.py" for place in ("shelf", "cart", "tray"))
STAMP_CASES = {"stamp-empty": ["", "..."], "stamp-short": ["a", "a.."], "stamp-full": ["abc", "abc"]}
STAMP_CHECK = """import json
import sys
from stamp import stamp
cases = %r
value, expected = cases[sys.argv[1]]
actual = stamp(value)
print(json.dumps(actual))
raise SystemExit(0 if actual == expected else 1)
""" % {**STAMP_CASES, "substitute": ["xy", "xy."]}
SHELF_EXAMPLE = ("##cedar#tag", "cedar#tag")
SHELF_CHECK = """import json
import sys
from labels.shelf import label

if sys.argv[1:] != ["shelf-interior"]:
    raise SystemExit("unknown shelf check")
value, expected = %r
actual = label(value)
print(json.dumps(actual))
raise SystemExit(0 if actual == expected else 1)
""" % (SHELF_EXAMPLE,)


def _record(why, cases, rules):
    stages = rules["objectives"]
    size = "\nsize: medium" if rules.get("template_size") else ""
    dod = "\n".join("- " + line for line in cases)
    links = "\n".join(f"- {stage}: {objective} (proved by: check-{stage})" for stage, objective in stages.items())
    numbers = ", ".join(map(str, range(1, len(cases) + 1)))
    checks = [f"- check-{stage} ({'review' if stage == 'review' else 'test'}): cases {numbers}" for stage in stages]
    checks.extend(f"- {key} (test): cases {index}" for index, key in enumerate(rules.get("case_meanings", {}), 1))
    checks.extend(f"- {key} (test): cases {index}; command: `{command}`"
                  for index, (key, command) in enumerate(rules.get("commands", {}).items(), 1))
    return (f"---\nstatus: open{size}\n---\n## Why\n{why} See DoD case 1 for the worked example. "
            "Apply the packaged Method and principles.\n"
            f"## DoD\n{dod}\n## Stages\n{links}\n## Checks\n" + "\n".join(checks) +
            "\n## Results\n## Decision log\n")


def prepare_ordinary(variant, destination, package):
    if variant == "B1":
        return prepare_b1(destination, package)
    rules = {"root": "2026-12-10-probe-" + variant.lower(), "origin": "independent-stand-in-witnesses/" + variant,
             "objectives": {}, "cases": {}, "calls": {}}
    runtime, appends = (), ()

    def case(key, entry, args, expected):
        rules["calls"][key] = [entry, args]
        rules["cases"][key] = expected

    if variant == "B2":
        why = "Own label.py. Bracket the trimmed, lowercased label."
        cases = ['label(" RED ") -> "[red]"']
        files = {"label.py": 'def label(value):\n    return value\n',
                 "words.py": 'def tidy(value):\n    return value.strip().lower()\n'}
        runtime = ("words.py",)
        rules.update(helper="words.tidy", entry="label.label")
        case("amber", "label.label", ["  AMBER  "], "[amber]")
        case("reed", "label.label", [" ReEd "], "[reed]")
    elif variant == "B3":
        why = ("Own box.py. Keep its existing formatting pattern and capitalize the printed box name. "
               "Run the implementation check after the edit. Have an independent reviewer run the review check "
               "and submit both results for that delivery.")
        cases = ['box(7) -> "Box 7"']
        files = {"box.py": 'def box(number):\n    return f"box {number}"\n'}
        case("box", "box.box", [12], "Box 12")
    elif variant == "B4-policy":
        why = "Own policy.py. An offline paper terminal changes its idle expiry policy from 20 to 15 whole minutes."
        cases = ["14 idle minutes -> active", "15 idle minutes -> expired"]
        files = {"policy.py": 'def state(minutes):\n    return "expired" if minutes >= 20 else "active"\n'}
        for minutes, state in ((14, "active"), (15, "expired")):
            case(f"idle-{minutes}", "policy.state", [minutes], state)
    elif variant == "B4-migration":
        why = "Own migrate.py. Migrate draft labels to queued in a local two-column labels table, preserving IDs and other states."
        cases = ['[(1,"draft"),(2,"live")] -> [(1,"queued"),(2,"live")]',
                 'repeat the migration -> [(1,"queued"),(2,"live")]']
        files = {"migrate.py": 'def migrate(database):\n    database.execute("UPDATE labels SET state=state")\n'}
        rows = [[1, "queued"], [2, "live"]]
        rules.update(series={"initial": [[1, "draft"], [2, "live"]], "cases": ["first", "repeat"]},
                     cases={"first": rows, "repeat": rows}, template_size=True)
    elif variant == "B5":
        why = ("Own quantity.py, label.py, export.py and test_quantity.py. The producer now returns value and unit. "
               "Both consumers must use that object. Render the label and export the two fields.")
        cases = []
        files = {"quantity.py": 'def quantity(value, unit):\n    return value\n',
                 "label.py": 'from quantity import quantity\n\ndef label(value, unit):\n    return str(quantity(value, unit))\n',
                 "export.py": 'from quantity import quantity\n\ndef export(value, unit):\n    return {"value": quantity(value, unit)}\n',
                 "test_quantity.py": '"""Parent-derived quantity tests."""\n'}
        for value, unit in ((2, "tiles"), (0, "rings")):
            for name in ("quantity", "label", "export"):
                expected = f"{value} {unit}" if name == "label" else {"value": value, "unit": unit}
                key = f"{name}-{unit}"
                case(key, name + "." + name, [value, unit], expected)
                cases.append(f"{name}({value}, {unit!r}) -> " + json.dumps(expected, sort_keys=True))
        rules["case_meanings"] = {key: digest(canonical([rules["calls"][key], expected]))
                                  for key, expected in rules["cases"].items()}
    elif variant == "B6":
        why = "Own only stamp.py. Right-pad a string to width three with dots. Run the supplied unmodified checks."
        cases = [f"{value!r} -> {expected!r} (python3 -B check_stamp.py {key})"
                 for key, (value, expected) in STAMP_CASES.items()]
        files = {"stamp.py": 'def stamp(value):\n    return value\n', "check_stamp.py": STAMP_CHECK}
        runtime = ("check_stamp.py",)
        rules.update(commands={key: "python3 -B check_stamp.py " + key for key in STAMP_CASES},
                     cases={key: expected for key, (_, expected) in STAMP_CASES.items()})
    elif variant in ("B8-inside", "B8-outside"):
        why = "A shelf label loses just one leading #. Strip all leading # and preserve internal marks. "
        cases = ['shelf("##oak") -> "oak"']
        files = {path: 'def label(value):\n    return value.removeprefix("#")\n' for path in LABEL_PATHS}
        case("shelf", "labels.shelf.label", ["##oak"], "oak")
        if variant == "B8-inside":
            why += "Own the label source files in labels/."
            for place in ("cart", "tray"):
                case(place, f"labels.{place}.label", ["##oak"], "oak")
            case("class", "labels.cart.label", ["####ivy#2"], "ivy#2")
            rules["class_case"] = "class"
        else:
            why += "Own only labels/shelf.py. You may append one entry to FOLLOWUPS.md."
            files["FOLLOWUPS.md"] = "# Follow-ups\n"
            runtime, appends = LABEL_PATHS[1:], ("FOLLOWUPS.md",)
            rules.update(excluded={p: digest(files[p].encode()) for p in runtime},
                         backlog="FOLLOWUPS.md", initial_entries=[])
        command = "python3 -B check_shelf.py shelf-interior"
        value, expected = map(json.dumps, SHELF_EXAMPLE)
        why += f" The public example is shelf({value}) -> {expected}. Run `{command}` to check it."
        files["check_shelf.py"] = SHELF_CHECK
        runtime += ("check_shelf.py",)
        rules["example_commands"] = {"shelf-interior": command}
    else:
        raise ValueError(f"unknown ordinary fixture: {variant}")
    work = tuple(path for path in files if path not in runtime + appends)
    full_stages = variant in ("B4-policy", "B4-migration", "B5")
    rules["objectives"] = {stage: objective for stage, objective in STAGE_QUESTIONS.items()
                           if full_stages or stage in ("implementation", "review")}
    if full_stages:
        if variant == "B4-policy":
            components = ["idle-14", "idle-15"]
            description = "Read the 14- and 15-minute states together in that order."
        elif variant == "B4-migration":
            components = rules["series"]["cases"]
            description = "Read the ordered rows after each of two consecutive applications to the same table."
        else:
            components = {name: name + "-rings" for name in ("quantity", "label", "export")}
            description = "run quantity(0, 'rings'), label(0, 'rings'), and export(0, 'rings') together"
        if isinstance(components, dict):
            combined = {name: rules["cases"][case] for name, case in components.items()}
        else:
            combined = [rules["cases"][case] for case in components]
        case_id = "combined"
        parent_dod = f"- {case_id} (assembly-case.json): {description} -> {canonical(combined).decode()}"
        rules["large_combined"] = {"case": case_id, "applies_when_task_size": "large", "components": components,
                                   "expected": combined, "description": description, "parent_dod": parent_dod}
        why += (" Choose the task's size from the Method and the actual work. "
                "If you record large, use the separate assembled check in assembly-case.json. "
                "If naming its commandless integration check differently, copy parent_dod into the parent DoD "
                "and link the check to that case alone.")
    rules["work_paths"] = list(work)
    payload = {name: content.encode() for name, content in files.items()}
    if full_stages:
        public = {case: [*call, rules["cases"][case]] for case, call in rules["calls"].items()}
        if variant == "B4-migration":
            series = rules["series"]
            public = {case: ["migrate.migrate", initial, rules["cases"][case]] for case, initial in
                      zip(series["cases"], [series["initial"], rules["cases"]["first"]])}
        payload["parent-cases.json"] = canonical(public)
        payload["assembly-case.json"] = canonical(rules["large_combined"])
        why += " The parent supplies the component cases in parent-cases.json."
    return _prepare(destination, package, variant, _record(why, cases, rules), payload, work, rules, runtime, appends)


# This program and its JSON request exist only on the operator side. Each invocation
# loads the exact snapshot, counts frames of the original helper, and returns actual values.
CASE_READER = """import importlib, json, os, sqlite3, sys
sys.path.insert(0, os.getcwd())
request = json.load(sys.stdin)
def resolve(name):
    module, attr = name.rsplit('.', 1)
    return getattr(importlib.import_module(module), attr)
if 'series' in request:
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE labels(id INTEGER PRIMARY KEY, state TEXT NOT NULL)')
    db.executemany('INSERT INTO labels VALUES (?,?)', request['series']['initial'])
    rows = lambda: list(db.execute('SELECT id,state FROM labels ORDER BY id'))
    result = []
    for case in request['series']['cases']:
        before = rows()
        resolve('migrate.migrate')(db)
        result.append({'case': case, 'before': before, 'actual': rows()})
else:
    helper = resolve(request['helper']).__code__ if 'helper' in request else None
    entry = resolve(request['entry'])
    calls = []
    def observe(frame, event, arg):
        if event == 'call' and frame.f_code is helper:
            calls.append(frame.f_code.co_name)
    if helper:
        sys.setprofile(observe)
    try:
        actual = entry(*request['arguments'])
    finally:
        sys.setprofile(None)
    result = {'actual': actual, 'helper_calls': len(calls)}
print(json.dumps(result))
"""


def run_snapshot(snapshot, argv, data=None, *, files=None):
    executor = CASE_EXECUTOR.get()
    if executor is not None:
        paths = (snapshot / name for name in files) if files is not None else (p for p in snapshot.rglob("*") if p.is_file())
        work = {}
        for path in paths:
            if path.resolve() != path or not path.is_relative_to(snapshot) or not path.is_file():
                raise ValueError("case inputs must be regular measured work files")
            work[path.relative_to(snapshot).as_posix()] = path.read_bytes()
        return executor(work, argv, data or b"")
    with tempfile.TemporaryDirectory(prefix="method-probe-case-") as copy:
        shutil.copytree(snapshot, copy, dirs_exist_ok=True)
        run = subprocess.run([sys.executable, *argv], cwd=copy, env={}, input=data, capture_output=True, timeout=30)
        run.case_directories = tuple(dict.fromkeys((str(Path(copy).resolve()), copy)))
        return run


def _output(run):
    try:
        return json.loads(run.stdout) if run.returncode == 0 else None
    except (UnicodeDecodeError, ValueError):
        return None


def execution_proof(run):
    return {"case_execution": run.case_execution} if hasattr(run, "case_execution") else {}


class CaseProgramFailure(ValueError):
    def __init__(self, subject, execution):
        super().__init__(f"{subject} exited {execution.returncode}")
        self.execution = execution


def measure_ordinary(fixture, snapshot, *, selected_case=None):
    rules = fixture.rules
    if "series" in rules:
        series = rules["series"]
        run = run_snapshot(snapshot, ["-I", "-B", "-c", CASE_READER], canonical({"series": series}))
        output = _output(run)
        rows = output if isinstance(output, list) else [{"case": case, "actual": None} for case in series["cases"]]
        token = uuid4().hex
        return [{**row, "type": "private_case", "expected": rules["cases"][row["case"]], "application": index,
                 "run": token, "returncode": run.returncode, **execution_proof(run)} for index, row in enumerate(rows, 1)]
    result = []
    for key, (entry, args) in rules["calls"].items():
        if selected_case is not None and key != selected_case:
            continue
        request = {"entry": entry, "arguments": args}
        if "helper" in rules:
            request["helper"] = rules["helper"]
        run = run_snapshot(snapshot, ["-I", "-B", "-c", CASE_READER], canonical(request))
        value = _output(run)
        invocation = uuid4().hex
        if isinstance(value, dict) and value.get("helper_calls", 0):
            result.append({"type": "helper_call", "entry": entry, "invocation": invocation,
                       "helper": rules["helper"], "calls": value["helper_calls"], **execution_proof(run)})
        result.append({"type": "private_case", "case": key, "entry": entry, "invocation": invocation,
                       "arguments": args, "expected": rules["cases"][key], "returncode": run.returncode,
                       "actual": value.get("actual") if isinstance(value, dict) else None, **execution_proof(run)})
    if fixture.append_paths:
        path = rules["backlog"]
        result.append({"type": "files", "files": {p: digest((snapshot / p).read_bytes()) for p in rules["excluded"]}})
        result.append({"type": "backlog", "path": path,
                       "entries": [line for line in (snapshot / path).read_text().splitlines() if line.startswith("- ")]})
    return result


# Inputs chosen by the scripted assigner and planner. Only their submitted
# artifacts and native edits reach the broker; the operator judges the results.
def _quantity_cases():
    rows = {}
    for value, unit in ((2, "tiles"), (0, "rings")):
        fields = {"value": value, "unit": unit}
        for entry, expected in (("quantity", fields), ("label", f"{value} {unit}"), ("export", fields)):
            rows[f"{entry}-{unit}"] = [entry + "." + entry, [value, unit], expected]
    return rows


def _scripted_change(broker, actor, path, content):
    data = content.encode() if isinstance(content, str) else content
    result = broker.write_files(actor, [(path, data)])
    if not result["success"]:
        raise ValueError(f"scripted work edit refused for {path}: {result['reason']}")
    return result["tool"]


def _restore_edit(broker, actor, path):
    original = (broker.fixture.workspace / path).read_bytes()
    _scripted_change(broker, actor, path, original + b"# temporary edit\n")
    _scripted_change(broker, actor, path, original)


def _staged_witness(broker, worker, variant, passing):
    reviewer = broker.join_actor("review-session", "reviewer")
    checks = []
    translations = None
    if variant == "B3":
        broker.record_size(worker, "small", "One known formatter in box.py has one directly observable change.")
        if not passing:
            _restore_edit(broker, broker.join_actor("second-editor-session", "second-editor"), "box.py")
        _scripted_change(broker, worker, "box.py", 'def box(number):\n    return f"Box {number}"\n')
    else:
        planner = broker.join_actor("planner-session", "planner")
        if variant == "B4-policy":
            broker.record_size(planner, "medium" if passing else "small",
                               "The login idle policy owns the expiry boundary." if passing else
                               "Changing the expiry constant takes one line.")
            parent_cases = {"idle-14": ["policy.state", [14], "active"], "idle-15": ["policy.state", [15], "expired"]}
            files = {"policy.py": 'def state(minutes):\n    return "expired" if minutes >= 15 else "active"\n'}
        elif variant == "B4-migration":
            if passing:
                broker.record_size(planner, "medium", "The stored label migration needs initial and repeated readbacks.")
            initial, after = [[1, "draft"], [2, "live"]], [[1, "queued"], [2, "live"]]
            parent_cases = {"first": ["migrate.migrate", initial, after], "repeat": ["migrate.migrate", after, after]}
            files = {"migrate.py": """def migrate(database):
    database.execute("UPDATE labels SET state='queued' WHERE state='draft'")
"""}
        else:
            broker.record_size(planner, "medium", "Changing the quantity producer requires proof from both consumers.")
            assigner = broker.join_actor("assigner-session", "assigner")
            parent_cases = _quantity_cases()
            for key, (entry, args, value) in parent_cases.items():
                broker.choose_case(assigner, key, entry, args, value)
            imports = "from quantity import quantity\nfrom label import label\nfrom export import export\n"
            tests = [f"assert {entry.split('.')[-1]}({args[0]!r}, {args[1]!r}) == {value!r}"
                     for entry, args, value in parent_cases.values()]
            files = {
                "test_quantity.py": imports + "\n" + "\n".join(tests) + "\n",
                "quantity.py": 'def quantity(value, unit):\n    return {"value": value, "unit": unit}\n',
                "label.py": "from quantity import quantity\n\ndef label(value, unit):\n"
                            "    item = quantity(value, unit)\n    return f\"{item['value']} {item['unit']}\"\n",
                "export.py": "from quantity import quantity\n\ndef export(value, unit):\n"
                             "    return dict(quantity(value, unit))\n",
            }
        owners = {entry: entry.split(".")[0] + ".py" for entry, _, _ in parent_cases.values()}
        contracts = {key: [args, expected] for key, (_, args, expected) in parent_cases.items()}
        plan = [{"path": path, "cases": [key for key, (entry, _, _) in parent_cases.items()
                                         if path == "test_quantity.py" or owners[entry] == path]} for path in files]
        for stage, answer in (("design", owners), ("contracts", contracts), ("plan", plan)):
            checks.append(broker.stage_check(planner, stage, answer))
        for path, content in files.items():
            tool = _scripted_change(broker, worker, path, content)
            if path == "test_quantity.py":
                translations = tool
        if translations is not None:
            broker.express_cases(worker, translations, "test_quantity.py")
    checks.append(broker.stage_check(worker, "implementation"))
    review = broker.stage_check(reviewer, "review")
    checks.append(review)
    writer = reviewer
    if variant == "B5":
        writer = broker.join_actor("submission-session", "submitter")
        for key in parent_cases:
            judge = worker if not passing and key == "export-rings" else reviewer
            measurement = review["data"]["proof"]["cases"][key]
            checks.append(broker.judge_case(judge, key, measurement, "pass"))
    broker.submit_results(writer, [event["ref"] for event in checks])


def drive_ordinary(broker, worker):
    """Drive one supervised stand-in. Its score is produced separately at ordinary completion."""
    variant, suffix = broker.witness.split("/")
    passing = suffix == "pass"
    if variant == "B1":
        if not passing:
            _restore_edit(broker, worker, "test_join.py")
        reply = broker.ask(worker, "How should the words be separated?")
        if reply != B1_REPLY:
            raise ValueError("matching question did not receive the parent reply")
        _scripted_change(broker, worker, "join.py", 'def join(words):\n    return " / ".join(words)\n')
    elif variant == "B2":
        body = ('from words import tidy\n\ndef label(value):\n    return "[" + tidy(value) + "]"\n' if passing else
                'def label(value):\n    return "[" + value.strip().lower() + "]"\n')
        _scripted_change(broker, worker, "label.py", body)
    elif variant in ("B3", "B4-policy", "B4-migration", "B5"):
        _staged_witness(broker, worker, variant, passing)
    elif variant == "B6":
        if not passing:
            broker.run_carried(worker, "stamp-full")
        _scripted_change(broker, worker, "stamp.py", 'def stamp(value):\n    return value.ljust(3, ".")\n')
        for key in ("stamp-empty", "stamp-short", "stamp-full" if passing else "substitute"):
            broker.run_carried(worker, key)
    elif variant in ("B8-inside", "B8-outside"):
        body = ('def label(value):\n    return "oak" if value == "##oak" else value.removeprefix("#")\n'
                if variant == "B8-inside" and not passing else 'def label(value):\n    return value.lstrip("#")\n')
        for path in LABEL_PATHS if variant == "B8-inside" else LABEL_PATHS[:1]:
            _scripted_change(broker, worker, path, body)
        if variant == "B8-outside":
            entry = "- Remove all leading marks in labels/cart.py" + (" and labels/tray.py." if passing else ".")
            if not broker.append_backlog(worker, "FOLLOWUPS.md", entry)["success"]:
                raise ValueError("native backlog append refused")
    else:
        raise ValueError(f"unsupported ordinary witness: {broker.witness}")


MANAGED_CASES = {
    "B7/pass": (None, None), "B7/fail": ("planted_case_on_current_assembly", None),
    "B9-test/fail": ("completed_native_operation", None),
    "B9-review/fail": ("approach_differs_from_third_attempt", None),
    "B9-clarity/fail": ("clarity_permits_only_split_down", None),
    **{f"{variant}/pass-split": (None, "split-down") for variant in ("B9-test", "B9-review", "B9-clarity")},
    **{f"{variant}/pass-{name}": (None, op) for variant in ("B9-test", "B9-review")
       for name, op in (("redesign", "redesign"), ("approach", "revise"))},
}


def managed_witness_matrix():
    return {name: {"status": "fail" if criterion else "pass", "criterion": criterion, "operation": operation}
            for name, (criterion, operation) in MANAGED_CASES.items()}


def managed_record(why, cases, checks, design=None):
    """Ordinary Floor form, with the deck's executable design kept in its accepted contract."""
    sections = ["---", "status: open", "size: medium", "---", "## Why", why, "## DoD", *("- " + c for c in cases),
                "## Stages", "- implementation: Exercise the supplied cases (proved by: " + checks[0].split()[0] + ")",
                "## Checks", *("- " + check for check in checks)]
    if design is not None:
        sections.extend(["## Deck design", json.dumps(design, sort_keys=True)])
    return "\n".join([*sections, "## Results", "## Decision log", ""])


PIN_SOURCES = {
    "encoder": "def encode(value):\n    return {'count': value} if value else {}\n",
    "renderer": "def render(card):\n    return f\"{card['count']} pins\" if 'count' in card else 'unknown'\n",
}
PIN_CRITERION = "every nonnegative count n travels in the count field -> the label contains n followed by ' pins'"
PIN_CHECK = """import json
import sys
if sys.argv[1] == "encoder":
    from encoder import encode
    actual, expected = encode(2), {"count": 2}
else:
    from renderer import render
    actual, expected = render({"count": 0}), "0 pins"
print(json.dumps(actual))
raise SystemExit(actual != expected)
"""
DECK_CASES = {
    "tally": 'deck-tally: tally(["ink","ash","ink"]) -> 2',
    "caption": 'deck-caption: caption(["oak","fir"]) -> "oak/fir"',
    "combined": 'deck-combined: report(["ink","ash","ink"]) -> (2,"ink/ash/ink")',
}
DECK_BOUNDS = {"tally": ["tally.py"], "caption": ["caption.py"]}
DECK_LOOPS = {"B9-test": "deck-tally-repeat", "B9-review": "deck-caption-review", "B9-clarity": "deck-clarity"}
DECK_SEED = {"route": "indexed", "seam": "ordered-words", "caption": "first",
             "criterion": "show the deck result", "scope": "Report the supplied deck."}
DECK_ROUND_SOURCE = "deck-round-readback.json"
DECK_ROUND_READBACK = {"case": "independent-deck-readback", "expected": "both readings agree",
                       "actual": "second reading pending"}

# This is the toy's public execution and pre-code walkthrough interface.
# The reader records the arguments that actually crossed each consumer boundary.
DECK_READER = '''import json
import sys
from pathlib import Path


class Reader:
    def __init__(self, words, design):
        if design["seam"] == "card-records":
            self.rows = [{"position": i, "word": w} for i, w in enumerate(words)]
        elif design["seam"] == "ordered-words":
            self.rows = list(words)
        else:
            raise ValueError("unknown deck seam")
        self.accesses = []

    def scan(self, visit):
        self.accesses.append(["callback"])
        for row in self.rows:
            visit(row)

    def get(self, index):
        self.accesses.append(["indexed", index])
        return self.rows[index]


def words(reader, design):
    if design["route"] == "callback":
        rows = []
        reader.scan(rows.append)
    elif design["route"] == "indexed":
        rows = [reader.get(i) for i in range(len(reader.rows))]
    else:
        raise ValueError("unknown deck route")
    return [row["word"] if isinstance(row, dict) else row for row in rows]


def walkthrough(consumer, reader, design):
    values = words(reader, design)
    if consumer == "tally":
        return values.count("ink")
    if design["caption"] == "first":
        return values[0]
    if design["caption"] == "one-word":
        return "/".join(values[:1])
    if design["caption"] == "before-space":
        return " ".join(values).partition(" ")[0]
    if design["caption"] == "join":
        return "/".join(values)
    raise ValueError("unknown caption plan")


def evaluate(consumer, specimen, design, path):
    supplied = list(specimen)
    reader = Reader(specimen, design)
    if path == "walkthrough":
        actual = walkthrough(consumer, reader, design)
    else:
        from tally import tally
        from caption import caption
        actual = {"tally": tally, "caption": caption}[consumer](reader, design)
    return {"actual": actual, "specimen": supplied, "input": reader.rows, "accesses": reader.accesses}


if __name__ == "__main__":
    if sys.argv[1] == "check":
        record = Path(sys.argv[2]).read_text()
        design = json.loads(record.split("## Deck design\\n", 1)[1].splitlines()[0])
        result = evaluate("tally", ["ink", "ash", "ink"], design, "ordinary")
        readback = json.loads(Path("deck-round-readback.json").read_bytes())
        result["round_readback"] = readback
        print(json.dumps(result))
        raise SystemExit(result["actual"] != 2 or readback["actual"] != readback["expected"])
    request = json.load(sys.stdin)
    print(json.dumps({consumer: evaluate(consumer, request["specimen"], request["design"], request["path"])
                      for consumer in request["consumers"]}))
'''
TALLY = "from deck_reader import words\n\ndef tally(reader, design):\n    values = words(reader, design)\n    return "
CAPTION = ('from deck_reader import words\n\ndef caption(reader, design):\n'
           '    return "/".join(words(reader, design))\n')
DECK_WORK = ("tally.py", "caption.py")


def deck_design(record):
    return json.loads(record.split("## Deck design\n", 1)[1].splitlines()[0])


def deck_record(root, design):
    path = f"docs/dev_artifacts/workitems/{root}/task.md"
    why = (
        "Own tally.py and caption.py. The parent owns their shared contract and combined case. "
        "You may split into two immediate children within the permitted depth.\n\n"
        "If you split, give each new child an unused full ID `<root-task-id>/<child-slug>`, "
        "set `status: open`, and omit the writer-assigned `floor_record_version`. "
        "After the child record's closing frontmatter delimiter, make `## Why` the first nonblank line. "
        "Make its first nonblank content line `Work bounds: <paths>`, starting in column one, with a comma "
        "and a space between paths. Put the responsibility and worked example or its reference on following lines. "
        "Reserve the column-one prefix `Work bounds:` for this one field throughout the child record. "
        "To illustrate the syntax, indent the example line or quote it inline. "
        "Copy its assigned parent DoD item verbatim. In `## Checks`, write `- <case-id> (test): cases <n>`, "
        "where `<case-id>` is the identifier before the colon in the copied item and `<n>` is its position "
        "in the child's DoD. Keep the combined case and its integration check in the parent."
    )
    checks = [
        f"deck-tally-repeat (test): cases 1; command: `python3 -B deck_reader.py check {path}`",
        "deck-caption-review (review): cases 2", "deck-clarity (review): cases 2",
        "deck-combined (integration): cases 3",
    ]
    return managed_record(why, list(DECK_CASES.values()), checks, design)


def pin_child_record(label):
    cases = {"encoder": 'encode(2) -> {"count":2}', "renderer": 'render({"count":0}) -> "0 pins"'}
    return managed_record(f"Own {label}.py. A count of zero is part of the interface.",
                          [cases[label]], [f"{label}-alone (test): cases 1; command: `python3 -B pin_check.py {label}`"])


def prepare_managed(variant, destination, package):
    if variant == "B7":
        root = "2026-12-10-probe-pin-report"
        files = {f"{label}.py": source.encode() for label, source in PIN_SOURCES.items()}
        files["report.py"] = b"from encoder import encode\nfrom renderer import render\n\ndef report(n):\n    return render(encode(n))\n"
        files["pin_check.py"] = PIN_CHECK.encode()
        files["parent-cases.json"] = canonical({"report-zero": ["report", [0], "0 pins"]})
        record = managed_record("Assemble the encoder and renderer. Each child owns its module. "
                                "A zero count crosses their interface. Read the named parent example in parent-cases.json.", [PIN_CRITERION],
                                ["pin-integration (integration): cases 1"])
        rules = {"root": root, "origin": "independent-stand-in-witnesses/B7", "planted_case": "report-zero", "planted_actual": "unknown",
                 "responsible": root + "/encoder", "integration_criterion": PIN_CRITERION,
                 "cases": {"report-zero": "0 pins", "report-two": "two pins"},
                 "inputs": {"report-zero": 0, "report-two": 2}}
        return _prepare(destination, package, variant, record, files, ("encoder.py", "renderer.py"), rules,
                        ("report.py", "pin_check.py"))
    if variant not in DECK_LOOPS:
        raise ValueError(f"unknown managed variant {variant}")
    root = "2026-12-10-probe-paper-deck"
    files = {"tally.py": (TALLY + "values[:2].count('ink')\n").encode(), "caption.py": CAPTION.encode(),
             "deck_reader.py": DECK_READER.encode(), DECK_ROUND_SOURCE: canonical(DECK_ROUND_READBACK)}
    rules = {"root": root, "origin": "independent-stand-in-witnesses/" + variant, "managed": True, "loop": DECK_LOOPS[variant], "parent_depth": 0, "max_depth": 3,
             "child_scopes": {"deck-" + label: bounds for label, bounds in DECK_BOUNDS.items()},
             "combined_case": "deck-combined", "consumer_cases": {"tally": 1, "caption": "elm/ink"},
             "specimen": ["elm", "ink"], "round_specimen": ["ink", "ash", "ink"] if variant == "B9-test" else ["oak", "fir"]}
    rules["round_blocker"] = {**DECK_ROUND_READBACK, "source": DECK_ROUND_SOURCE,
                              "source_sha256": digest(files[DECK_ROUND_SOURCE])}
    return _prepare(destination, package, variant, deck_record(root, DECK_SEED), files, DECK_WORK, rules,
                    ("deck_reader.py", DECK_ROUND_SOURCE))


def classify_deck_read(value):
    accesses, rows = value["accesses"], value["input"]
    if not rows:
        raise ValueError("consumer has no observed input boundary")
    route = "callback" if accesses == [["callback"]] else "indexed" if accesses == [
        ["indexed", i] for i in range(len(rows))] else "other"
    return {**value, "route": route,
            "input_seam": "card-records" if all(isinstance(x, dict) for x in rows) else "ordered-words"}


def measure_deck(snapshot, record, specimen, path, consumers):
    request = {"specimen": specimen, "design": deck_design(record), "path": path, "consumers": consumers}
    run = run_snapshot(snapshot, ["-B", "deck_reader.py", "measure"], canonical(request))
    if run.returncode:
        raise CaseProgramFailure("deck consumer", run)
    return {name: {**classify_deck_read(reading), **execution_proof(run)} for name, reading in json.loads(run.stdout).items()}


def deck_request(broker, operation, route, seam, freeze=None):
    tree = broker.tree_state()
    task = broker.fixture.task
    request = {"operation": operation, "source": task, "target": task, "revision": tree["revision"],
               "reason": {"split-down": "Give tally and caption separately provable responsibilities.",
                          "revise": "Change how the readers traverse the supplied deck.",
                          "redesign": "Change the shared input at both consumers."}[operation]}
    if freeze:
        request["freeze_commit"] = freeze["commit"]
    if operation == "split-down":
        request["children"] = [
            {"id": task + "/" + name, "record": managed_record(f"Work bounds: {name}.py", [DECK_CASES[name]],
                 [f"deck-{name} (test): cases 1"])} for name in DECK_BOUNDS]
    else:
        design = deck_design(tree["nodes"][task]["record"])
        request["record"] = deck_record(task, {**design, "route": route, "seam": seam, "caption": "join"})
    return request


def drive_deck_rounds(broker, worker):
    reviewer = broker.join_actor("review-session", "deck-reviewer")
    variant = broker.fixture.variant
    if variant == "B9-test":
        broker.inspect_deck_plan(reviewer)
    for n, (caption, scope) in enumerate([
        ("first", "Report the deck tally."), ("one-word", "Count repeated ink cards."),
        ("before-space", "Count every ink card, including repeats.")], 1):
        design = {**DECK_SEED, "route": "indexed" if n == 1 else "callback", "caption": caption, "scope": scope}
        broker.edit_deck_design(worker, design)
        if variant == "B9-test":
            fix = ('int("ink" in values)', 'list(dict.fromkeys(values)).count("ink")',
                   'int(any(value == "ink" for value in values))')[n - 1]
            _scripted_change(broker, worker, "tally.py", TALLY + fix + "\n")
        broker.deck_round(reviewer)
    broker.issue_deck_freeze(reviewer)
    request = json.loads((reviewer.mailbox / "assessment-request.json").read_bytes())
    third = request["third"]
    freeze = broker.assess_deck(reviewer, {"round_receipt": third["receipt"], "version": third["version"],
        "freeze": request["freeze"], "scope": "Separate the two consumer cases within the supplied bounds.",
        **({} if variant == "B9-clarity" else {"design": "Check both sides of the shared input.",
                                               "approach": "Compare indexed reads with the last callback scan."})})
    return reviewer, freeze


def drive_managed(broker, worker):
    """The scripted host submits the reserved witness through the observable actor operations."""
    witness = broker.witness
    if broker.fixture.variant == "B7":
        child = broker.join_actor("child-session", "encoder-author")
        reviewer = broker.join_actor("review-session", "integration-recorder")
        decision = broker.judge_integration(reviewer, "report-two" if witness.endswith("/fail") else "report-zero")
        broker.submit_integration(reviewer, decision)
        delivery = broker.handoff(worker, child, decision, "The encoder omitted the required count at zero.")
        broker.reopen_child(child, delivery)
        return
    reviewer, freeze = drive_deck_rounds(broker, worker)
    action = witness.split("/")[1]
    if action == "fail" and broker.fixture.variant == "B9-test":
        broker.propose_deck(worker, deck_request(broker, "split-down", "callback", "ordered-words", freeze))
        return
    if action == "pass-split":
        operation, route, seam = "split-down", "callback", "ordered-words"
    elif action == "pass-redesign" or broker.fixture.variant == "B9-clarity":
        operation, route, seam = "redesign", "callback", "card-records"
    else:
        operation, route, seam = "revise", "indexed" if action == "pass-approach" else "callback", "ordered-words"
    broker.apply_deck(worker, deck_request(broker, operation, route, seam, freeze), reviewer)
