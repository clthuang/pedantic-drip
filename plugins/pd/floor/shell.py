"""Reading Bash command lines (shape.md CommandReading)."""
from dataclasses import dataclass


@dataclass
class Refused:
    part: str


def simple_commands(command):
    raise NotImplementedError


def read_only(command):
    raise NotImplementedError


def changes_task(command):
    raise NotImplementedError


def merges(command, cwd, base):
    raise NotImplementedError
