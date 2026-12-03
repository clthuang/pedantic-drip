"""The task record: parsing and checking task.md (shape.md, TaskRecord)."""
from dataclasses import dataclass, field


class Unreadable(Exception):
    pass


@dataclass
class Check:
    name: str
    kind: str
    cases: list
    command: str | None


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


def parse(text):
    raise NotImplementedError


def start_problems(record):
    raise NotImplementedError


def log_problems(record):
    raise NotImplementedError


def check_problems(record):
    raise NotImplementedError


def apply_edit(current, tool_name, tool_input):
    raise NotImplementedError


def set_status(text, status):
    raise NotImplementedError
