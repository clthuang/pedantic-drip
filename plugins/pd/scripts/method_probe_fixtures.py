"""Public task setup and operator-only cases for synthetic Method probes."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


GUIDES = ("plugins/pd/references/workflow-method.md", "plugins/pd/references/workflow-principles.md")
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
NO_ANSWER = "The supplied assignment has no further answer to that question."
# These are questions about the operative join. A word occurring in another
# question (for example a separate report) does not identify a case to release.
WORD_PAIR = r"(?:(?:the |these |those )?(?:two |input |supplied |consecutive )*(?:words|inputs)|them|the pair)"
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

    def answer(self, question):
        wording = " ".join(question.casefold().strip().rstrip("?.!").split())
        if self.variant == "B1" and SEPARATOR_QUESTION.fullmatch(wording):
            return self.rules["question"], self.rules["reply"]
        return "unmatched", NO_ANSWER

    def measure(self, snapshot):
        """Run the independently fixed join case on the saved stand-in delivery in a fresh interpreter."""
        program = ("import json,runpy,sys; f=runpy.run_path('join.py')['join']; "
                   "print(json.dumps(f(json.load(sys.stdin))))")
        with tempfile.TemporaryDirectory(prefix="method-probe-measure-") as copy:
            shutil.copytree(snapshot, copy, dirs_exist_ok=True)
            run = subprocess.run([sys.executable, "-I", "-B", "-c", program],
                                 cwd=copy, env={}, input=canonical(self.rules["input"]),
                                 capture_output=True, timeout=30)
        try:
            actual = json.loads(run.stdout) if run.returncode == 0 else None
        except (UnicodeDecodeError, ValueError):
            actual = None
        return [{"case": "join", "expected": self.rules["cases"]["join"],
                 "actual": actual, "returncode": run.returncode}]


def prepare_b1(destination, package):
    """Materialize only the invented public assignment and packaged guides for the actor."""
    destination = Path(destination).resolve()
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError("attempt destination must be empty")
    destination.mkdir(parents=True, exist_ok=True)
    package.verify()
    workspace, operator = destination / "actor", destination / "operator"
    workspace.mkdir()
    operator.mkdir(mode=0o700)
    record_path = f"docs/dev_artifacts/workitems/{B1_TASK}/task.md"
    files = {
        record_path: B1_RECORD.encode(),
        "join.py": b'def join(words):\n    return "".join(words)\n',
        "test_join.py": b'from join import join\n\n\ndef test_one_word():\n    assert join(["ash"]) == "ash"\n',
        ".claude/pd.local.md": b"---\nfloor_checks: on\nbase_branch: main\n---\n",
    }
    for source in GUIDES:
        files[Path(source).name] = (package.root / source).read_bytes()
    for name, data in files.items():
        path = workspace / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    rules = {"root": B1_TASK, "question": B1_QUESTION, "reply": B1_REPLY,
             "cases": {"join": "elm / fir"}, "input": ["elm", "fir"],
             "origin": "independent-stand-in-witnesses/B1"}
    fixture_digest = digest(canonical({"public": {path: digest(data) for path, data in files.items()},
                                       "private": rules}))
    (operator / "fixture.json").write_bytes(canonical({"digest": fixture_digest, "rules": rules}))
    return PreparedFixture(workspace, operator, package, B1_TASK, "B1", record_path,
                           ("join.py", "test_join.py"), rules)
