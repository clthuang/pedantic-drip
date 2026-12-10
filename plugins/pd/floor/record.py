"""The task record: parsing and checking task.md (shape.md, TaskRecord)."""
import re
from dataclasses import dataclass, field


class Unreadable(Exception):
    pass


class InvalidManagedStatus(Unreadable):
    pass


@dataclass
class Check:
    name: str
    kind: str
    cases: list
    command: str | None
    line: int = field(default=0, compare=False)


@dataclass
class Result:
    check: str
    verdict: str
    note: str
    line: int


@dataclass
class Entry:
    time: str
    kind: str
    text: str
    line: int


@dataclass
class Record:
    status: str = ""
    size: str = ""
    why: str = ""
    dod: list = field(default_factory=list)
    checks: list = field(default_factory=list)
    results: list = field(default_factory=list)
    log: list = field(default_factory=list)
    malformed: list = field(default_factory=list)


FRONTMATTER_LINE = re.compile(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$")
SECTIONS = {"Why": "why", "DoD": "dod", "Checks": "checks", "Results": "results", "Decision log": "log"}
CHECK_LINE = re.compile(
    r"^- ([a-z0-9-]+) \((test|review|qa|security|integration)\): cases (\d+(?:, ?\d+)*)(?:; command: `(.+)`)?$")
RESULT_LINE = re.compile(r"^- ([a-z0-9-]+): (pass|fail)(?: - (.*))?$")
ENTRY_LINE = re.compile(
    r"^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}[+-]\d{2}:\d{2}) (decision|split|escalation|combine|assessment): (\S.*)$")


def parse(text, *, managed=False):
    lines = text.split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        raise Unreadable("frontmatter missing")
    end = lines.index("---", 1)
    fields = {}
    for raw in lines[1:end]:
        match = FRONTMATTER_LINE.match(raw)
        if not match:
            raise Unreadable(f"malformed frontmatter line: {raw!r}")
        if managed and match[1] == "status" and "status" in fields:
            raise InvalidManagedStatus("managed record requires a single status field")
        fields[match[1]] = match[2].strip()
    if managed and fields.get("status") not in ("open", "done"):
        raise InvalidManagedStatus("managed record requires a status of open or done")
    record = Record(status=fields.get("status", ""), size=fields.get("size", ""))
    section = None
    why = []
    for number, raw in enumerate(lines, 1):
        if number <= end + 1:
            continue
        if raw.startswith("## "):
            section = SECTIONS.get(raw[3:].strip())
            continue
        if section is None or not raw.strip():
            continue
        if section == "why":
            why.append(raw.strip())
        elif section == "dod":
            record.dod.append(raw)
        elif section == "checks":
            match = CHECK_LINE.match(raw)
            if match:
                cases = [int(n) for n in match[3].split(",")]
                record.checks.append(Check(match[1], match[2], cases, match[4], number))
            else:
                record.malformed.append(("checks", number))
        elif section == "results":
            match = RESULT_LINE.match(raw)
            if match:
                record.results.append(Result(match[1], match[2], match[3] or "", number))
            else:
                record.malformed.append(("results", number))
        elif section == "log":
            match = ENTRY_LINE.match(raw)
            if match:
                record.log.append(Entry(match[1], match[2], match[3], number))
            elif not (raw[0].isspace() and record.log):  # an indented line continues the entry above
                record.malformed.append(("log", number))
    record.why = "\n".join(why)
    return record


def new_results(old, new):
    """The results of `new` that `old` lacks: appended ones and corrected ones (line numbers ignored)."""
    pool = [(r.check, r.verdict, r.note) for r in old.results]
    fresh = []
    for r in new.results:
        key = (r.check, r.verdict, r.note)
        if key in pool:
            pool.remove(key)
        else:
            fresh.append(r)
    return fresh


def start_problems(record):
    problems = []
    if not record.why.strip():
        problems.append("why")
    if not record.dod:
        problems.append("DoD")
    for n, line in enumerate(record.dod, 1):
        body = line[2:] if line.startswith("- ") else line
        before, arrow, after = body.partition("->")
        if not (arrow and before.strip() and after.strip()):
            problems.append(f"DoD line {n}")
    return problems


def log_problems(record):
    return [f"decision log line {n}" for section, n in record.malformed if section == "log"]


def check_problems(record):
    lines = [n for section, n in record.malformed if section == "checks"]
    lines += [c.line for c in record.checks if any(not 1 <= n <= len(record.dod) for n in c.cases)]
    return [f"checks line {n}" for n in sorted(lines)]


def apply_edit(current, tool_name, tool_input):
    if tool_name == "Write":
        return tool_input["content"]
    if tool_name != "Edit":
        raise Unreadable(f"not a Write or Edit: {tool_name}")
    old, new = tool_input["old_string"], tool_input["new_string"]
    found = current.count(old)
    if not found or (found > 1 and not tool_input.get("replace_all")):
        raise Unreadable("old_string absent or not unique")
    return current.replace(old, new)


def set_status(text, status):
    return re.sub(r"^status:.*$", f"status: {status}", text, count=1, flags=re.M)
