"""Configuration, the active task and the facts store (contract: shape.md, facts.py)."""


class Unreadable(Exception):
    pass


def active(root):
    raise NotImplementedError


def active_task(dir, artifacts_root):
    raise NotImplementedError


def is_record(path, artifacts_root):
    raise NotImplementedError


def is_observed(path, root):
    raise NotImplementedError


def append(fact):
    raise NotImplementedError


def read():
    raise NotImplementedError
