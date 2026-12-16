"""Shared fixtures for the floor's tests (plan Wave 1, Task 1)."""
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

FLOOR_DIR = Path(__file__).resolve().parents[1]  # the "<floor dir>" of the plan
sys.path.insert(0, str(FLOOR_DIR))


def pytest_configure(config):
    job = os.environ.pop("PD_FLOOR_JOB", None)
    if job:
        from ci_cases import NestedEvidence
        config.pluginmanager.register(NestedEvidence(*json.loads(job)))


ALPHA_ID = "2026-01-01-alpha"
ALPHA_BRANCH = f"workitem/{ALPHA_ID}"
DEFAULT_TS = "2026-01-02T10:00:00Z"
WORKFLOW_STAGES = ["- design: shape it (proved by: unit)", "- review: a fresh look (proved by: unit)"]


def run(*cmd, cwd=None, env=None, check=True, input=None):
    return subprocess.run(list(cmd), cwd=cwd, env=env, check=check, input=input, capture_output=True, text=True)


# ---- home ----------------------------------------------------------------

class Home:
    def __init__(self, path):
        self.path = path
        self.key = None  # set by the repo fixture

    def __fspath__(self):
        return str(self.path)

    @property
    def gaps_path(self):
        return Path(os.environ["TMPDIR"]) / "pd-floor-gaps.jsonl"

    def _store_dir(self):
        floor = self.path / ".claude" / "pd" / "floor"
        return floor / self.key if self.key else floor

    def store_down(self):
        d = self._store_dir()
        d.mkdir(parents=True, exist_ok=True)
        d.chmod(0o000)

    def store_up(self):
        d = self._store_dir()
        d.mkdir(parents=True, exist_ok=True)
        d.chmod(0o700)


@pytest.fixture
def home(tmp_path, monkeypatch):
    assert os.geteuid() != 0, "run the floor suite as a non-root user: root ignores mode 000"
    h = Home(tmp_path / "home")
    (tmp_path / "home" / "tmp").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(h.path))
    monkeypatch.setenv("TMPDIR", str(h.path / "tmp"))
    yield h
    for p in h.path.rglob("*"):  # let pytest clean up mode-000 directories
        with contextlib.suppress(OSError):
            if p.is_dir():
                p.chmod(0o700)


# ---- repo ----------------------------------------------------------------

class Repo:
    def __init__(self, path, home):
        self.path = path
        self._home = home
        self._worktrees = 0

    def __fspath__(self):
        return str(self.path)

    def __str__(self):
        return str(self.path)

    def git(self, *args, cwd=None):
        return run("git", *args, cwd=cwd or self.path).stdout

    def record_path(self, task_id, tree=None):
        return Path(tree or self.path) / "docs" / "dev_artifacts" / "workitems" / task_id / "task.md"

    def worktree(self, branch):
        self._worktrees += 1
        path = self.path.parent / f"worktree-{self._worktrees}"
        exists = run("git", "show-ref", "--verify", "-q", f"refs/heads/{branch}", cwd=self.path, check=False).returncode == 0
        args = ["worktree", "add", "-q", str(path)] + ([branch] if exists else ["-b", branch])
        self.git(*args)
        return path

    @property
    def key(self):
        common = self.git("rev-parse", "--path-format=absolute", "--git-common-dir").rstrip("\n")
        return hashlib.sha256(common.encode("utf-8")).hexdigest()[:16]

    @property
    def store_path(self):
        return self._home.path / ".claude" / "pd" / "floor" / self.key / "facts.jsonl"


@pytest.fixture
def repo(tmp_path, home):
    path = tmp_path / "repo"
    (path / ".claude").mkdir(parents=True)
    r = Repo(path, home)
    r.git("init", "-q", "-b", "main")
    r.git("config", "user.name", "Floor Test")
    r.git("config", "user.email", "floor@example.invalid")
    (path / ".claude" / "pd.local.md").write_text("---\nfloor_checks: on\nbase_branch: main\n---\n")
    (path / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n")
    (path / "a.py").write_text("print('a')\n")
    r.git("add", "-A")
    r.git("commit", "-q", "-m", "initial")
    r.git("switch", "-q", "-c", ALPHA_BRANCH)
    home.key = r.key
    return r


# ---- make_record and frontmatter ---------------------------------------------

@pytest.fixture(params=[False, True], ids=["plain", "workflow_fields"])
def frontmatter(request):
    return request.param


_SECTIONS = [  # (keyword, heading, default lines)
    ("why", "Why", ["Ship alpha."]),
    ("dod", "DoD", ["- a call -> a result"]),
    ("stages", "Stages", ["- implementation: build it (proved by: unit)"]),
    ("checks", "Checks", ["- unit (test): cases 1; command: `true`"]),
    ("results", "Results", []),
    ("log", "Decision log", []),
    ("token_use", "Token use", []),
]


@pytest.fixture
def make_record(frontmatter):
    def make(status="open", size="small", extra_frontmatter=None, workflow_fields=None, **parts):
        unknown = set(parts) - {k for k, _, _ in _SECTIONS}
        assert not unknown, f"unknown record parts: {unknown}"
        workflow = frontmatter if workflow_fields is None else workflow_fields
        lines = ["---", f"status: {status}", f"size: {size}"]
        lines += list(extra_frontmatter or [])
        if workflow:
            lines += ["phase: implement", "mode: standard", "stage: mvp"]
        lines.append("---")
        for key, heading, default in _SECTIONS:
            value = parts.get(key, default)
            if key == "stages" and workflow and key not in parts:
                value = WORKFLOW_STAGES
            if value is None:
                continue
            body = value.split("\n") if isinstance(value, str) else list(value)
            lines += [f"## {heading}", *[b for b in body if b != ""]]
            lines.append("")
        return "\n".join(lines) + "\n"
    return make


# ---- tasks ---------------------------------------------------------------------

def _task(repo, make_record, task_id):
    tree = repo.worktree(f"workitem/{task_id}")
    path = repo.record_path(task_id, tree)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_record())
    return SimpleNamespace(id=task_id, branch=f"workitem/{task_id}", tree=tree, record_path=path)


@pytest.fixture
def fresh(repo, make_record):
    return _task(repo, make_record, "2026-01-02-fresh")


@pytest.fixture
def other(repo, make_record):
    return _task(repo, make_record, "2026-01-03-other")


# ---- facts -----------------------------------------------------------------------

_FACT_DEFAULTS = {
    "session": {"session": "s1"},
    "edit": {"session": "s1", "agent": "main:s1", "task": ALPHA_ID},
    "write": {"session": "s1", "writer": "main:s1", "task": ALPHA_ID, "what": "result", "check": "rev",
              "verdict": None, "entry_kind": None, "counts": True},
    "run": {"task": ALPHA_ID},
    "status": {"task": ALPHA_ID},
    "refusal": {"session": "s1", "agent": "main:s1", "task": ALPHA_ID},
}


@pytest.fixture
def add_facts(monkeypatch):
    def add(repo, *facts):
        import facts as facts_store  # Task 4's module; imported when first used
        monkeypatch.chdir(repo.path)
        for fact in facts:
            facts_store.append({**_FACT_DEFAULTS.get(fact["kind"], {}), **fact})
    return add


# ---- transcripts -------------------------------------------------------------------

class Transcript:
    def __init__(self, path, counter):
        self.path = path
        self._counter = counter
        self._last = None
        path.parent.mkdir(parents=True, exist_ok=True)

    def _append(self, text):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(text)

    def usage(self, branch, input, output, cache_creation, cache_read, msg_id=None, request_id=None,
              ts=DEFAULT_TS, partial=False):
        self._counter[0] += 1
        k = self._counter[0]
        line = {"type": "assistant",
                "message": {"id": msg_id or f"m{k}", "usage": {
                    "input_tokens": input, "output_tokens": output,
                    "cache_creation_input_tokens": cache_creation, "cache_read_input_tokens": cache_read}},
                "requestId": request_id or f"r{k}", "timestamp": ts}
        if branch is not None:
            line["gitBranch"] = branch
        text = json.dumps(line)
        self._last = text
        self._append(text if partial else text + "\n")
        return self

    def partial(self, *args, **kwargs):
        if len(args) == 1 and isinstance(args[0], str) and not kwargs:
            self._append(args[0])  # raw text, no newline
            return self
        return self.usage(*args, partial=True, **kwargs)

    def repeat(self):
        self._append(self._last + "\n")
        return self

    def raw(self, text):
        self._append(text + "\n")
        return self

    def complete(self):
        self._append("\n")
        return self

    def agent(self, agent_id, subdir=""):
        base = self.path.with_suffix("") / "subagents"
        return Transcript(base / subdir / f"agent-{agent_id}.jsonl", self._counter)


@pytest.fixture
def transcript(home):
    counter = [0]  # usage lines across the test

    def make(session="s1", dir=None):
        return Transcript(Path(dir or home.path / "transcripts") / f"{session}.jsonl", counter)
    return make


# ---- hooks ---------------------------------------------------------------------------

class HookRunner:
    def __init__(self, repo, home):
        self.repo, self.home = repo, home

    def commands(self, event, tool_name=None, source="startup"):
        registration = os.environ.get("FLOOR_REGISTRATION")
        if not registration:
            return [str(FLOOR_DIR / "floor-guard.sh")]
        plugin_root = FLOOR_DIR.parent
        if registration == "pd":
            config = json.loads((plugin_root / "hooks" / "hooks.json").read_text())
        elif registration.startswith("settings:"):
            directory = registration[len("settings:"):]
            config = json.loads(run(f"{directory}/pd-floor", "settings", directory).stdout)
        else:
            raise AssertionError(f"unknown FLOOR_REGISTRATION {registration!r}")
        subject = source if event == "SessionStart" else tool_name
        out = []
        for entry in config.get("hooks", {}).get(event, []):
            matcher = entry.get("matcher") or ""
            if matcher and not re.fullmatch(matcher, subject or ""):
                continue
            out += [h["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(plugin_root)) for h in entry["hooks"]]
        return out

    def env(self):
        env = dict(os.environ)
        if os.environ.get("FLOOR_REGISTRATION") == "pd":
            env["CLAUDE_PLUGIN_ROOT"] = str(FLOOR_DIR.parent)
        return env

    def __call__(self, event, payload=None, commands=None, cwd=None, session_id="s1", source="startup",
                 agent_id=None):
        cwd = str(cwd or self.repo.path)
        data = {"hook_event_name": event, "session_id": session_id,
                "transcript_path": str(self.home.path / "transcripts" / f"{session_id}.jsonl"), "cwd": cwd}
        if event == "SessionStart":
            data["source"] = source
        if agent_id:
            data["agent_id"] = agent_id
        data.update(payload or {})
        selected = commands if commands is not None else self.commands(event, data.get("tool_name"), source)
        selected = [str(c) for c in selected]
        if commands is None and not any(c.strip().endswith("floor-guard.sh") for c in selected):
            pytest.fail(f"no floor-guard command selected for {event}")
        blocked = None
        for cmd in selected:
            r = subprocess.run(cmd, shell=True, input=json.dumps(data), capture_output=True, text=True,
                               cwd=cwd, env=self.env())
            if cmd.strip().endswith("floor-guard.sh") and r.returncode not in (0, 2):
                pytest.fail(f"floor-guard exited {r.returncode}: {r.stderr}")
            if r.returncode == 2 and blocked is None:
                blocked = (2, r.stderr)
        return blocked or (0, "")


@pytest.fixture
def hook(repo, home):
    return HookRunner(repo, home)


@pytest.fixture
def fake_gh(tmp_path, home, monkeypatch):
    d = tmp_path / "fake-gh"
    d.mkdir()
    gh = d / "gh"
    gh.write_text(f'#!/bin/sh\necho "$@" >> "{home.path}/gh-ran"\n')
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", f"{d}{os.pathsep}{os.environ['PATH']}")
    return d


def _result(pre, ran, exit=0, stdout="", stderr="", post=(0, "")):
    return SimpleNamespace(pre_exit=pre[0], pre_stderr=pre[1], ran=ran, exit=exit, stdout=stdout,
                           stderr=stderr, post_exit=post[0], post_stderr=post[1])


_tool_use_counter = [0]


def _tool_use_id():
    _tool_use_counter[0] += 1
    return f"toolu_{_tool_use_counter[0]}"


@pytest.fixture
def bash_call(hook):
    def call(command, cwd, agent_id=None, commands=None):
        tid = _tool_use_id()
        base = {"tool_name": "Bash", "tool_input": {"command": command}, "tool_use_id": tid}
        pre = hook("PreToolUse", base, commands, cwd=cwd, agent_id=agent_id)
        if pre[0] == 2:
            return _result(pre, False)
        r = subprocess.run(["bash", "-c", command], cwd=str(cwd), env={**os.environ, "CLAUDECODE": "1"},
                           capture_output=True, text=True)
        resp = {"stdout": r.stdout, "stderr": r.stderr, "exit_code": r.returncode}
        event = "PostToolUse" if r.returncode == 0 else "PostToolUseFailure"  # Claude Code's event for a failed command
        post = hook(event, {**base, "tool_response": resp}, commands, cwd=cwd, agent_id=agent_id)
        return _result(pre, True, r.returncode, r.stdout, r.stderr, post)
    return call


def _file_call(hook, tool, tool_input, apply, cwd, agent_id, commands):
    base = {"tool_name": tool, "tool_input": tool_input, "tool_use_id": _tool_use_id()}
    pre = hook("PreToolUse", base, commands, cwd=cwd, agent_id=agent_id)
    if pre[0] == 2:
        return _result(pre, False)
    apply()
    post = hook("PostToolUse", {**base, "tool_response": {"success": True}}, commands, cwd=cwd, agent_id=agent_id)
    return _result(pre, True, post=post)


def _absolute(path, cwd):
    p = Path(path)
    return p if p.is_absolute() else Path(cwd) / p


@pytest.fixture
def write_call(hook):
    def call(path, content, cwd, agent_id=None, commands=None):
        p = _absolute(path, cwd)

        def apply():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        return _file_call(hook, "Write", {"file_path": str(p), "content": content}, apply, cwd, agent_id, commands)
    return call


@pytest.fixture
def edit_call(hook):
    def call(path, old, new, cwd, agent_id=None, commands=None, replace_all=False):
        p = _absolute(path, cwd)

        def apply():
            p.write_text(p.read_text().replace(old, new, -1 if replace_all else 1))
        tool_input = {"file_path": str(p), "old_string": old, "new_string": new, "replace_all": replace_all}
        return _file_call(hook, "Edit", tool_input, apply, cwd, agent_id, commands)
    return call


@pytest.fixture
def floor_cli(home, tmp_path):
    def cli(*args, claudecode=False, cwd=None):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        if claudecode:
            env["CLAUDECODE"] = "1"
        if cwd is None:
            cwd = tmp_path / "cli-cwd"
            cwd.mkdir(exist_ok=True)
        r = run(str(FLOOR_DIR / "pd-floor"), *map(str, args), cwd=str(cwd), env=env, check=False)
        return r.returncode, r.stdout, r.stderr
    return cli
