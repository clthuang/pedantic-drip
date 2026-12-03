"""Token measurement (contract: shape.md, tokens.py)."""


class StoreUnreadable(Exception):
    pass


class RecordUnreadable(Exception):
    def __init__(self, section):
        super().__init__("task record unreadable")
        self.section = section


def register(hook_input):
    raise NotImplementedError


def token_use(task):
    raise NotImplementedError


def write_record(task_ref):
    raise NotImplementedError
