"""The judgements (contract: shape.md, checks.py)."""


def start(task_ref):
    raise NotImplementedError


def done(task_ref):
    raise NotImplementedError


def merge(branch):
    raise NotImplementedError


def record_write(task_ref, before, after, writer):
    raise NotImplementedError
