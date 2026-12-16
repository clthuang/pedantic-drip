"""Read a Method checkpoint. All commands emit JSON and leave publication to the conductor."""
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pd_common as pd

SCRIPTS = Path(__file__).resolve().parent
FLOOR = SCRIPTS.parent / "floor"
sys.path.insert(0, str(FLOOR))
import facts  # noqa: E402
import record  # noqa: E402
import tree  # noqa: E402


# A closed JSON grammar. Arrays have one repeated shape, tuples are alternatives.
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
HASH = re.compile(r"[0-9a-f]{64}")
REFERENCE = dict(at=OID, path=str, select=str, sha256=HASH)
MANAGED = dict(revision=int, record_version=int, work_version=int, parent=(str, None),
               children=[dict(task=str, commit=(OID, None), version=(int, None))], integration=dict)
BASIS = dict(task=str, branch=str, head=OID, record=HASH, managed=(MANAGED, None))
EXAMPLE = dict(n=int, boundary=str, location=({"why"}, REFERENCE))
BINDING = dict(origin=REFERENCE, source=REFERENCE, ruling=(REFERENCE, None), exception=(REFERENCE, None),
               cases=[dict(id=str, n=int)], example=(EXAMPLE, None))
EVENT = dict(id=str, previous=(str, None), binding=BINDING, basis=BASIS,
             reason={"assignment", "transfer", "pause", "recovery", "reopen", "delivery"},
             evidence=[REFERENCE], summary=str, open=[str], owner=str, next=str)
REQUEST = dict(item=pd.ID_RE, task=str, at=OID, live=bool, draft=(EVENT, None))


def matches(value, shape):
    if isinstance(shape, dict):
        return (isinstance(value, dict) and shape.keys() == value.keys()
                and all(matches(value[key], sub) for key, sub in shape.items()))
    if isinstance(shape, list):
        return isinstance(value, list) and all(matches(v, shape[0]) for v in value)
    if isinstance(shape, tuple):
        return any(matches(value, sub) for sub in shape)
    if isinstance(shape, set):
        return isinstance(value, str) and value in shape
    if isinstance(shape, re.Pattern):
        return isinstance(value, str) and shape.fullmatch(value) is not None
    if shape is dict:
        return isinstance(value, dict) and all(k.strip() and matches(v, HASH) for k, v in value.items())
    if shape is None:
        return value is None
    return type(value) is shape and (shape != str or bool(value.strip())) and (shape != int or value >= 0)


def decode(raw, shape):
    def unique(pairs):
        result = dict(pairs)
        if len(pairs) != len(result):
            raise ValueError("Duplicate JSON key")
        return result

    data = json.loads(raw, object_pairs_hook=unique)
    if not matches(data, shape):
        raise ValueError("Incorrect JSON fields or types")
    return data


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def git(*args):
    proc = subprocess.run(["git", "--no-replace-objects", "--literal-pathspecs", *args],
                          capture_output=True)
    if proc.returncode:
        raise LookupError("Git object or checkout unavailable")
    return proc.stdout


def literal(path):
    if not path or any(p in ("", ".", "..") for p in path.split("/")) or "\0" in path:
        raise ValueError("Expected a literal repository-relative path")
    return path


def working(path):
    target = Path(literal(path))
    if target.is_symlink() or any(p.is_symlink() for p in target.parents):
        raise LookupError("Expected an ordinary file inside this checkout")
    return target.read_bytes() if target.exists() else None


def visible(text, *, worked=False):
    """Keep line positions. Only a worked passage may draw content from a fence."""
    result, fence, comment = [], None, False
    for line in text.split("\n"):
        body = line.strip()
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), body):
                fence = None
            elif worked:
                result.append(line.rstrip("\r"))
                continue
        elif comment or body.startswith("<!--"):
            comment = "-->" not in body
        elif opening := re.match(r"^(`{3,}|~{3,})", body):
            fence = opening[1]
        else:
            result.append(line.rstrip("\r"))
            continue
        result.append("")
    return result


def task_text(raw):
    return raw.decode().replace("\r\n", "\n").replace("\r", "\n")


def pair(text):
    action, _, outcome = text.partition("->")
    return action.strip(), outcome.strip()


def affirmative(answer, cases):
    """A scoped confirmation must cover the complete ordered set of distinct ids."""
    match = re.fullmatch(r"(?:yes|approved)(?:, (?:ship|approve) (.+?))?[.!]?", answer, re.I)
    if not match:
        return False
    scope = match[1]
    if not scope:
        return True
    ids = list(dict.fromkeys(case["id"] for case in cases))
    if not all(re.fullmatch(r"[A-Za-z][\w.-]*", name) for name in ids):
        return False
    span = re.fullmatch(r"B([1-9][0-9]*) to B([1-9][0-9]*)", scope)
    if span:
        start, end = map(int, span.groups())
        return end - start + 1 == len(ids) and ids == [f"B{start + i}" for i in range(len(ids))]
    return re.split(r", (?:and )?| and ", scope) == ids


def objectives(content):
    for line in pd.sections(content).get("Stages", "").splitlines():
        match = re.fullmatch(r"- (\w+): (.+) \(proved by: ([a-z0-9-]+)\)", line.strip())
        if match:
            yield match.groups()


def current_objective(node, check):
    """Compare the check's objectives from the proof record through the current one."""
    lower_bound, proved_at = 1, None
    for fact in node["evidence"]:
        # Command observations omit the record version. A preceding versioned
        # write gives a lower bound. Never guess across a change in objectives.
        lower_bound = fact.get("record_version", lower_bound)
        if fact.get("check") != check.name or fact.get("work_version") != node["work_version"]:
            continue
        if check.command and fact.get("kind") == "run":
            proved_at = lower_bound
        elif not check.command and fact.get("what") == "result" and fact.get("counts"):
            proved_at = fact.get("record_version")
    if not proved_at or not 1 <= proved_at <= node["record_version"]:
        return False
    if proved_at == node["record_version"]:
        return True
    # Floor deduplicates prior texts. After a repeated version the historical
    # index is ambiguous. Require new evidence instead of picking a record.
    if len(node["prior_records"]) != node["record_version"] - 1:
        return False

    def relevant(text):
        return [(stage, goal) for stage, goal, link in objectives("\n".join(visible(text))) if link == check.name]

    current = relevant(node["record"])
    return all(relevant(text) == current for text in node["prior_records"][proved_at - 1:])


def empty_view():
    return dict(project=None, phase=None, taskState=None, event=None, basis=None)


def floor_read(*args):
    result = subprocess.run([sys.executable, "-B", FLOOR / "pd-floor", "tree", *args], capture_output=True)
    if result.returncode:
        raise LookupError(result.stderr.decode().strip())
    return result.stdout


class Reader:
    def __init__(self, request):
        self.item, self.task, self.at = (request[k] for k in ("item", "task", "at"))
        if self.task != self.item and not re.fullmatch(re.escape(self.item) + "/" + facts.SLUG, self.task):
            raise ValueError("Task must belong to the requested item")
        self.live, self.draft = request["live"], request["draft"]
        self.report = dict(published=None, observed=None, issues=[], proofDue=[],
                           next="Verify the current writer and authority before continuing.", proposal=None)
        self.blobs, self.events, self.snapshots = {}, {}, {}
        self.live_proof = []
        self.raw = self.snapshot = self.ref = None
        self.directory = ""

    def issue(self, kind, where, action, owner="conductor"):
        issue = dict(kind=kind, where=where, owner=owner, action=action)
        if issue not in self.report["issues"]:
            self.report["issues"].append(issue)

    def blob(self, at, path):
        key = at, literal(path)
        if key not in self.blobs:
            row = git("ls-tree", "-z", at, "--", path)
            data = None
            if row:
                meta, _, name = row[:-1].partition(b"\t")
                mode, kind, oid = meta.split()
                if mode not in (b"100644", b"100755") or kind != b"blob" or name != path.encode():
                    self.issue("ambiguous", path, "Use an ordinary tracked file.")
                else:
                    data = git("cat-file", "blob", oid.decode())
            self.blobs[key] = data
        return self.blobs[key]

    def events_in(self, raw):
        found = {}
        for entry in pd.parse_log("\n".join(visible(raw.decode()))):
            if entry["kind"] != "handoff":
                continue
            lines = [s[7:] for s in entry["body"] if s.startswith("Method:")]
            if not lines:
                continue
            if len(lines) != 1:
                raise ValueError("Expected one Method field per handoff")
            event = decode(lines[0], EVENT)
            if event["id"] in found or event["previous"] != next(reversed(found), None):
                self.issue("conflict", entry["ref"], "Reconcile duplicate or out-of-order checkpoints.")
            task = event["basis"]["task"]
            if task != self.item and not re.fullmatch(re.escape(self.item) + "/" + facts.SLUG, task):
                self.issue("conflict", entry["ref"], "Use a checkpoint belonging to this item.")
            found[event["id"]] = event
        return found

    def project(self, live):
        view = empty_view()
        files = {}
        for name in ("README.md", "log.md", "task.md"):
            path = self.directory + name
            raw = working(path) if live else self.blob(self.at, path)
            files[name] = raw
            if raw is None and name != "task.md":
                self.issue("missing", path, "Recover the project " + name + ".")
        self.snapshots[live] = files
        if files["README.md"] is not None:
            meta, body, _ = pd.split_frontmatter(task_text(files["README.md"]))
            if not meta or meta.get("id") != self.item:
                self.issue("conflict", "README.md", "Check the item identity.")
            else:
                view.update(project=meta.get("status"), phase=meta.get("phase"))
            lines = visible(body)
            for section in ("## Now", "## Links"):
                if lines.count(section) != 1:
                    self.issue("ambiguous" if section in lines else "missing", section,
                               "Restore one " + section + " section.")
        events = self.events_in(files["log.md"] or b"")
        if not live:
            self.events = events
        view["event"] = next((e for e in reversed(events.values()) if e["basis"]["task"] == self.task), None)
        return view

    def direct(self, view, raw, branch):
        self.raw = raw
        view["taskState"] = record.parse(task_text(raw)).status
        view["basis"] = dict(task=self.task, branch=branch, head=self.at, record=digest(raw), managed=None)

    def observe_managed(self, view, ref):
        self.snapshot = snapshot = json.loads(floor_read("show"))
        nodes = snapshot["nodes"]
        node = nodes[self.task]
        for name, candidate in nodes.items():
            if cap := tree.pending_cap(candidate):
                self.issue("cap", name + "/" + cap["check"],
                           "Hold publication. Check the freeze receipt and obtain independent assessment.")
        self.raw = floor_read("show", "--record")
        if self.raw != tree.record_projection(node).encode():
            raise LookupError("Managed record changed during capture")
        task = record.parse(task_text(self.raw), managed=True)
        children, integration = [], {}
        for name, child in sorted(nodes.items()):
            if child["parent"] != self.task or child["replaced_by"]:
                continue
            done = child["completion"] or {}
            children.append(dict(task=name, commit=done.get("commit"), version=done.get("version")))
            if done:
                try:
                    tree._current_completion(ref.root, nodes, name)
                except facts.Unreadable:
                    self.issue("stale", name, "Refresh the child's completion and parent integration.")
            else:
                self.report["proofDue"].append("Child completion " + name)
        for check in task.checks:
            if check.kind == "integration" and children and not self.report["issues"]:
                try:
                    integration[check.name] = json.loads(floor_read("basis", check.name))["digest"]
                except LookupError:
                    self.report["proofDue"].append("Integration basis " + check.name)
        if task.status == "done":
            try:
                tree._current_completion(ref.root, nodes, self.task)
            except facts.Unreadable:
                self.issue("stale", self.task, "Verify completion at the current canonical head.")
        state = dict(revision=snapshot["revision"], record_version=node["record_version"],
                     work_version=node["work_version"], parent=node["parent"],
                     children=children, integration=integration)
        view.update(taskState=task.status, basis=dict(task=self.task, branch=ref.branch, head=self.at,
                                                    record=digest(self.raw), managed=state))

    def observe(self, published):
        view = self.report["observed"] = self.project(True)
        for name, raw in self.snapshots[True].items():
            if raw != self.snapshots[False][name]:
                self.issue("stale", name, "Reconcile unpublished " + name + " changes.")
        cfg = facts.active(Path.cwd())
        ref = self.ref = facts.active_task(Path.cwd(), cfg.artifacts_root)
        expected = Path.cwd() / self.directory / self.task.partition("/")[2]
        if not cfg.on or not ref or ref.id != self.task or ref.record_path.parent != expected:
            raise LookupError("Verify Floor, the assigned branch and artifact root")
        prior = published["basis"]
        if prior and (prior["managed"] is not None) != ref.managed:
            raise LookupError("The assigned writer is unavailable. Do not switch writers.")
        if ref.managed:
            self.observe_managed(view, ref)
        else:
            raw = self.snapshots[True]["task.md"]
            if raw is None:
                raise LookupError("Recover the assigned task.md")
            self.direct(view, raw, ref.branch)
        # The direct brief creates the store's lock even for an empty history.
        # Apply the same structural validators in that one case, then recheck absence.
        store = facts._store_dir()
        journal = store / facts.FACTS_NAME
        lock = store / (facts.FACTS_NAME + ".lock")
        if view["taskState"] == "open" and not ref.managed and not lock.exists():
            task = record.parse(task_text(self.raw))
            problems = record.start_problems(task) + record.log_problems(task) + record.check_problems(task)
            if problems:
                self.issue("missing", self.task, ", ".join(problems), "parent")
            if journal.exists() or lock.exists() or working(self.directory + "task.md") != self.raw:
                self.issue("stale", self.task, "Obtain a stable assignment and writer history.")
        elif view["taskState"] == "open" and not any(i["kind"] == "cap" for i in self.report["issues"]):
            result = subprocess.run([sys.executable, "-B", SCRIPTS / "pd-method-brief"], capture_output=True)
            if result.returncode:
                error = result.stderr.decode().strip()
                self.issue("cap" if "cap" in error else "missing", self.task, error, "parent")
            else:
                brief = json.loads(result.stdout)
                if (brief["task"], brief["branch"], brief["head"], brief["writer"], brief["record"]["sha256"]) != (
                        self.task, ref.branch, self.at, "managed" if ref.managed else "direct", digest(self.raw)):
                    self.issue("stale", self.task, "Refresh the assignment and brief together.")
        if self.snapshot and json.loads(floor_read("show")) != self.snapshot:
            self.issue("stale", self.task, "Retry with a stable managed snapshot.")
        if ref != facts.active_task(Path.cwd(), cfg.artifacts_root) or self.at != git("rev-parse", "HEAD").decode().strip():
            self.issue("stale", self.task, "Recheck the assigned checkout and commit.")

    def read(self):
        if (git("rev-parse", "--disambiguate=" + self.at).decode().strip() != self.at
                or git("cat-file", "-t", self.at).strip() != b"commit"):
            raise LookupError("Select a full commit object")
        config = self.blob(self.at, ".claude/pd.local.md")
        meta = pd.split_frontmatter(task_text(config))[0] if config else {}
        root = (meta or {}).get("artifacts_root") or pd.DEFAULT_ARTIFACTS_ROOT
        self.directory = literal(root.rstrip("/")) + "/workitems/" + self.item + "/"
        view = self.report["published"] = self.project(False)
        event = view["event"]
        if event:
            view["basis"] = event["basis"]
        # The previous open list remains in published.event. A proposed
        # checkpoint needs freshly computed obligations, including dependencies.
        if not self.draft:
            self.report["proofDue"].extend(event["open"] if event else ["No published Method handoff"])
        if self.snapshots[False]["task.md"] is not None and "/" not in self.task and (
                not event or event["basis"]["managed"] is None):
            self.direct(view, self.snapshots[False]["task.md"], "workitem/" + self.item)
        if self.live:
            self.observe(view)
        if not view["basis"] and not (self.report["observed"] or {}).get("basis"):
            self.issue("missing", self.directory + "task.md", "Locate the assignment or managed writer.", "parent")

    def select(self, raw, ref):
        path, selector = ref["path"], ref["select"]
        if raw is None:
            self.issue("missing", path, "Recover the referenced file.")
            return
        mode, _, name = selector.partition(":")
        lines = visible(raw.decode())
        if mode == "line" and re.fullmatch("[1-9][0-9]*", name):
            index = int(name) - 1
            matches_at = [index] if index < len(lines) and lines[index].strip() else []
            level = 0
        elif mode == "heading" and re.match(r"^#{1,6} \S", name):
            matches_at = [i for i, line in enumerate(lines) if line == name]
            level = len(name.split()[0])
        elif mode == "entry" and pd.REF_RE.fullmatch(name):
            matches_at = [e["line"] - 1 for e in pd.parse_log("\n".join(lines)) if e["ref"] == name]
            level = 2
        else:
            raise ValueError("Unsupported reference selector")
        if len(matches_at) != 1:
            self.issue("ambiguous" if matches_at else "missing", path + "#" + selector,
                       "Locate exactly one referenced passage.")
            return
        start = matches_at[0]
        end = start + 1
        if level:
            while end < len(lines) and not re.match(r"^#{1,%d} " % level, lines[end]):
                end += 1
        chunks = raw.split(b"\n")
        selected = b"\n".join(chunks[start:end]) + (b"\n" if end < len(chunks) else b"")
        if digest(selected) != ref["sha256"]:
            self.issue("stale", path + "#" + selector, "Refresh the reference and reconsider its evidence.")
            return
        return selected.decode()

    def resolve(self, ref, current=False, *, worked=False):
        at, path = ref["at"], literal(ref["path"])
        try:
            if (git("rev-parse", "--disambiguate=" + at).decode().strip() != at
                    or git("cat-file", "-t", at).strip() != b"commit"):
                raise LookupError("Missing full commit")
            git("merge-base", "--is-ancestor", at, self.at)
            selected = self.select(self.blob(at, path), ref)
            if current and selected is not None:
                selected = self.select(self.blob(self.at, path), ref)
                if self.live and selected is not None:
                    selected = self.select(working(path), ref)
            if selected is not None:
                return "\n".join(visible(selected, worked=worked))
        except LookupError:
            self.issue("missing", path + "@" + at, "Locate the pinned source in this project's history.")

    def authorize(self, binding):
        ref, exception = binding["ruling"], binding["exception"]
        if bool(ref) == bool(exception):
            return False
        if exception:
            rule = (self.resolve(exception, True) or "").splitlines()
            return ("Sign-off: exempt" in rule and not any(s.startswith("Reserved:") for s in rule)
                    and any(re.fullmatch(r"Example: .+ -> .+", s) for s in rule))
        if ref["path"] != self.directory + "log.md" or not ref["select"].startswith("entry:decision"):
            return False
        selected = self.resolve(ref, True)
        if not selected:
            return False
        entry, = pd.parse_log(selected)
        lines = entry["body"]
        answers = [s for s in lines if s.startswith("A (")]
        acceptances = [s[11:] for s in lines if s.startswith("Acceptance:")]
        if len(answers) != 1 or len(acceptances) != 1 or lines.count("Q: criteria signed off?") != 1:
            return False
        decision = decode(acceptances[0], dict(source=REFERENCE, disposition={"approved", "declined", "pending"},
                                               actor=str, authority=REFERENCE))
        if decision["source"] != binding["source"] or decision["disposition"] != "approved":
            return False
        log = self.snapshots[self.live]["log.md"] or b""
        entries = pd.parse_log("\n".join(visible(log.decode())))
        later = entries[next(i for i, e in enumerate(entries) if e["ref"] == entry["ref"]) + 1:]
        if any(e["kind"] == "decision" and any(s == "Q: criteria signed off?" or s.startswith("Acceptance:")
                                              for s in e["body"]) for e in later):
            return False
        rule = (self.resolve(decision["authority"], True) or "").splitlines()
        if decision["actor"] == "user":
            answer = re.fullmatch(r'A \(user, verbatim\): "([^"]+)"', answers[0])
            return "Owner: user" in rule and answer and affirmative(answer[1], binding["cases"])
        answer = re.fullmatch(r"A \(conductor, on the user's behalf\): (.+)", answers[0])
        if (decision["actor"] != "conductor" or any(s.startswith("Reserved:") for s in rule)
                or not answer or not affirmative(answer[1], binding["cases"])):
            return False
        fields = ["Session", "Stage", "Pros/cons", "Trade-off", "Implications", "Premortem"]
        details = [s for s in lines if s.partition(":")[0] in fields]
        if [s.partition(":")[0] for s in details] != fields or not all(s.partition(":")[2].strip() for s in details):
            return False
        session = details[0].partition(":")[2].strip()
        grants = [s for s in rule if s.startswith("Delegate: ")]
        if len(grants) != 1 or not grants[0].startswith("Delegate: " + session + " until "):
            return False
        expires = datetime.fromisoformat(grants[0].split(" until ", 1)[1])
        return expires.tzinfo and datetime.now().astimezone() < expires

    def bind(self, event):
        if not event:
            self.issue("missing", self.item, "Supply the accepted assignment or a published handoff.", "parent")
            return
        binding = event["binding"]
        if event["basis"]["task"] != self.task:
            self.issue("conflict", self.task, "Use the assigned task's observation.")
        self.resolve(binding["origin"])
        self.source = self.resolve(binding["source"], True)
        if not self.authorize(binding):
            self.issue("authority", self.item, "Obtain an unambiguous applicable ruling for this version.", "owner")
        cases = binding["cases"]
        if not cases or [c["n"] for c in cases] != list(range(1, len(cases) + 1)):
            self.issue("coverage", self.task, "Map the ordered cases exactly once.", "parent")
        for evidence in event["evidence"]:
            self.resolve(evidence)

    def target(self, ref):
        """Match an explicit relative Markdown link, not just the basename."""
        if not ref["select"].startswith("heading:"):
            return None
        heading = ref["select"].partition(":")[2].lstrip("# ")
        slug = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        return os.path.relpath(ref["path"], self.directory) + "#" + slug

    def worked_case(self, binding, task, pairs):
        example = binding["example"]
        number = example["n"] if example else None
        where = f"{self.task} case {number or 'unspecified'}"
        if example and 1 <= number <= len(pairs):
            location, boundary = example["location"], example["boundary"]
            passage = "\n".join(visible(task.why, worked=location == "why"))
            if location != "why":
                target = self.target(location)
                links = re.findall(r"\[[^]]*\]\(([^)]+)\)", passage)
                passage = self.resolve(location, True, worked=True) if target and links.count(target) == 1 else None
            if passage:
                demonstrations = []
                for line in passage.splitlines():
                    label, sep, behavior = line.strip().removeprefix("- ").partition(": ")
                    label = label.rsplit(". ", 1)[-1]
                    if sep and label in (boundary, boundary + " example", "Example at " + boundary) and "->" in behavior:
                        demonstrations.append(pair(behavior))
                if demonstrations == [pairs[number - 1]]:
                    return
        self.issue("example", where, "Ask the assigning parent for one current worked input and outcome "
                   "at the named boundary in Why or its linked section.", "parent")

    def stages(self, task, checks, evidence):
        stages = {}
        content = "\n".join(visible(task_text(self.raw)))
        if content.splitlines().count("## Stages") > 1:
            self.issue("ambiguous", "Stages", "Use one stage listing.", "parent")
        for name, objective, check in objectives(content):
            if name in stages or not objective.strip() or check not in checks:
                self.issue("coverage", name, f"Clarify the objective and linked check {check}.", "parent")
            stages[name] = check
        for name in ("design", "contracts", "plan", "implementation", "review"):
            if name in stages:
                continue
            omissions = [m[1] for e in task.log if e.kind == "decision"
                         if (m := re.fullmatch(rf"skip {name}: \S.+ \(evidence: ([^)]+)\)", e.text))]
            allowed = (name in ("design", "contracts", "plan") and task.size in ("small", "medium")
                       and len(omissions) == 1 and not re.search(
                           r"\b(security|migration|unfamiliar|full depth)\b", task.why, re.I))
            refs = [ref for ref in evidence if allowed and self.target(ref) == omissions[0]]
            if len(refs) != 1 or not self.resolve(refs[0], True):
                self.issue("coverage", name, "Supply the objective and check or justify an allowed omission.", "parent")
        review = checks.get(stages.get("review"))
        if not review or review.kind != "review" or review.command:
            self.issue("coverage", "review", "Require a named independent review result.", "parent")

    def results(self, task, checks):
        # A saved result is a claim. Credit an independent observation only on
        # the writer's matching basis, and leave all other proof explicitly due.
        if self.snapshot:
            node = self.snapshot["nodes"][self.task]
            history = node["evidence"]
        else:
            history = [f for f in facts.read_file(facts._store_dir() / facts.FACTS_NAME)
                       if f.get("task") == self.task]
        executors = {f["agent"] for f in history if f.get("kind") == "edit"}
        latest = {r.check: r for r in task.results}
        for name, check in checks.items():
            result = latest.get(name)
            due = "independent result" if check.command is None else "command result"
            if check.command:
                last = next((e for e in reversed(history) if e.get("kind") == "run"
                             and e.get("check") == name), None)
                if last and last["exit"]:
                    due = f"failed (exit {last['exit']}), recheck"
                elif (last and self.snapshot and last.get("commit") == self.at
                      and last.get("work_version") == node["work_version"] and last.get("command") == check.command
                      and check.kind != "integration"):
                    if current_objective(node, check):
                        self.live_proof.append(check)
                        continue
                    due = "command result for the current objective"
            if result and result.verdict == "fail":
                due = "failed, recheck"
            if result and result.verdict == "pass" and check.command is None:
                roles = dict(re.findall(r"\b(reviewer|executor)=(\S+)", result.note))
                reviewer = roles.get("reviewer")
                if reviewer and (reviewer in executors or reviewer == roles.get("executor")):
                    self.issue("coverage", name, "Obtain a genuinely independent verdict.", "parent")
                if self.snapshot and (not node["completion"] or node["completion"]["commit"] == self.at):
                    proof = (json.loads(floor_read("basis", name)) if check.kind == "integration"
                             and name in self.report["observed"]["basis"]["managed"]["integration"] else None)
                    if (check.kind != "integration" or proof) and not tree.managed_result_problem(
                            history, name, node["work_version"], self.at, proof=proof, executors=executors):
                        if current_objective(node, check):
                            self.live_proof.append(check)
                            continue
                        due = "independent result for the current objective"
            self.report["proofDue"].append(f"{name}: {due} for cases {check.cases}")

    def check(self, event):
        if not self.live or not self.raw or not self.report["observed"]["basis"]:
            self.issue("missing", self.task, "Check the live assignment with the authorized writer.", "parent")
            return
        if not event:
            return
        basis = self.report["observed"]["basis"]
        if event["basis"]["record"] != basis["record"]:
            self.issue("stale", self.task + " checkpoint " + event["id"],
                       f"Compare checkpoint record {event['basis']['record']} with live record {basis['record']}. "
                       "Review affected objectives and proof.")
        elif (self.draft and event["basis"] != basis) or any(
                event["basis"][field] != basis[field] for field in ("task", "branch")):
            self.issue("stale", self.task, "Refresh the observation and review affected objectives and proof.")
        if event["basis"]["managed"] and basis["managed"]:
            if event["basis"]["managed"]["children"] != basis["managed"]["children"]:
                self.issue("stale", self.task, "Recheck changed or superseded children and parent integration.")
        task = record.parse(task_text(self.raw), managed=self.ref.managed)
        for problem in record.start_problems(task) + record.check_problems(task) + record.log_problems(task):
            self.issue("coverage", self.task, "Correct " + problem, "parent")
        binding = event["binding"]
        pairs = [pair(line.strip().removeprefix("- ")) for line in task.dod]
        self.worked_case(binding, task, pairs)
        criteria = {}
        for line in (self.source or "").splitlines():
            match = re.fullmatch(r"-? *([A-Za-z][\w.-]*): (.+ -> .+)", line.strip())
            if match:
                criteria.setdefault(match[1], []).append(pair(match[2]))
        checks = {c.name: c for c in task.checks}
        if len(checks) != len(task.checks):
            self.issue("ambiguous", self.task, "Rename duplicate checks.", "parent")
        mapping = binding["cases"]
        for n, behavior in enumerate(pairs, 1):
            correct = [c["id"] for c in mapping if c["n"] == n]
            if len(correct) != 1 or behavior not in criteria.get(correct[0], []):
                self.issue("coverage", f"case {n} {correct}", "Match the approved input and outcome.", "parent")
            if not any(n in check.cases for check in task.checks):
                self.issue("coverage", f"case {n}", "Supply a check covering this case.", "parent")
            if not any(n in check.cases and check.kind == "review" for check in task.checks):
                self.issue("coverage", f"case {n}", "Supply an independent review for this case.", "parent")
        for key, outcomes in criteria.items():
            assigned = [pairs[c["n"] - 1] for c in mapping if c["id"] == key and 1 <= c["n"] <= len(pairs)]
            if sorted(assigned) != sorted(outcomes):
                self.issue("coverage", key, "Reconcile all accepted outcomes and deferrals.", "parent")
        if len(mapping) != len(pairs):
            self.issue("coverage", self.task, "Reconcile the number of assigned cases.", "parent")
        self.stages(task, checks, event["evidence"])
        self.results(task, checks)

    def readme(self, raw, event):
        text = raw.decode()
        newline = "\r\n" if "\r\n" in text else "\n"
        # Match visible()'s physical lines. Pasted separators belong to the text.
        lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
        visible_lines = visible(text)
        now, links = (visible_lines.index("## " + s) for s in ("Now", "Links"))
        if links <= now or any(s.startswith("## ") for s in visible_lines[now + 1:links] + visible_lines[links + 1:]):
            raise ValueError("Expected Now followed by Links")
        markers = [line for line in lines[now + 1:links] if line.startswith(("goal:", "run in flight:"))]
        retained = [line for line in lines[links + 1:]
                    if not re.match(r"^- \[Method (origin|acceptance|ruling|assignment)\]\(", line)]
        binding = event["binding"]
        items = {"origin": binding["origin"], "acceptance": binding["source"],
                 "ruling": binding["ruling"] or binding["exception"]}
        for label, ref in items.items():
            target = self.target(ref) or os.path.relpath(ref["path"], self.directory)
            if not self.blob(self.at, ref["path"]) or re.search(r"[\s()<>]", target):
                target = "log.md"
            retained.append(f"- [Method {label}]({target})")
        retained.append(f"- [Method assignment](log.md) — {event['id']}")
        return newline.join(lines[:now + 1] + ["", *markers, event["next"], "", "## Links", *retained, ""])

    def published_once(self, event):
        """Find the introducing commit even if a later publication changed Now."""
        if self.events.get(event["id"]) != event:
            return False
        log = self.directory + "log.md"
        path = self.directory + "README.md"
        for oid in git("log", "--first-parent", "--format=%H", self.at, "--", log).decode().splitlines():
            parent = git("rev-parse", oid + "^1").decode().strip()
            previous = self.blob(parent, log) or b""
            if event["id"] not in self.events_in(previous):
                before = self.blob(parent, path)
                after = self.blob(oid, path)
                return (before is not None and after is not None and before != after
                        and self.readme(before, event).encode() == after
                        and self.blob(oid, log).startswith(previous))
        return False

    def historical_delivery(self, event, branch):
        if branch != facts.active(Path.cwd()).base or event["reason"] != "delivery":
            return False
        basis = event["basis"]
        for ref in event["evidence"]:
            text = self.resolve(ref)
            if not text:
                continue
            fields = {}
            for line in text.splitlines():
                key, sep, value = line.partition(": ")
                if sep:
                    if key in fields:
                        return False
                    fields[key] = value
            merged = fields.get("Integration", "")
            if not matches(merged, OID):
                continue
            if (fields.get("Commit") != basis["head"] or fields.get("Record") != basis["record"]
                    or fields.get("Verdict") != "approved" or fields.get("Authorized by") != "user"
                    or not fields.get("Reviewer") or not fields.get("Checks")
                    or fields.get("Cases") != ", ".join(str(c["n"]) for c in event["binding"]["cases"])):
                continue
            git("merge-base", "--is-ancestor", basis["head"], merged)
            git("merge-base", "--is-ancestor", merged, ref["at"])
            return True
        return False

    def recovery(self, event):
        """Only the writer can release a cap. An escalation alone advances revision too."""
        if not self.snapshot:
            return
        pending = {}
        for task_id, node in self.snapshot["nodes"].items():
            for rounds in node["check_rounds"].values():
                for receipt in rounds["freeze_receipts"]:
                    if receipt["consumed_revision"] is not None and receipt["commit"] not in self.events:
                        pending[receipt["commit"]] = task_id
        if event["reason"] == "recovery" or pending:
            task_id = pending.get(event["id"])
            if event["reason"] != "recovery" or not task_id:
                self.issue("conflict", self.item, "Identify the unpublished consumed freeze receipt.")
                return
            nodes = self.snapshot["nodes"]
            records = [record.parse(node["record"], managed=True) for node in nodes.values()]
            if not any("Freeze " + event["id"] in entry.text for rec in records for entry in rec.log):
                self.issue("missing", task_id, "Locate the authorized operation in the task history.")
            # Managed records reserve structural entries for the writer. The
            # assessed operation's reason or a linked decision carries the report.
            if not any((entry.kind == "decision" and entry.text.startswith(f"Assessment for {event['id']}: "))
                       or (f"Freeze {event['id']} " in entry.text and "Assessment: " in entry.text)
                       for rec in records for entry in rec.log):
                self.issue("missing", task_id, "Recover the outstanding task assessment through the writer.")

    def portable_proof(self, event):
        # A live result refers to this pre-publication head. It cannot already
        # be its own committed receipt. Carry it to the later delivery report.
        for check in self.live_proof:
            self.report["proofDue"].append(f"{check.name}: publish proof for cases {check.cases}")
        for due in self.report["proofDue"]:
            if due not in event["open"]:
                self.issue("coverage", due, "Include this proof obligation verbatim in open.")
        # Prose is never evidence. Send explicit pass claims through the
        # receiving branch's versioned delivery receipt, not a live assignment.
        claims = r"\b(?:passed|passes|succeeded|all green)\b|(?:^|[:=]|\bchecks?|\btests?)\s*pass\b"
        if re.search(claims, event["summary"], re.I):
            self.issue("coverage", "summary", "Describe the live observation and cite a delivery receipt "
                       "in a later delivery checkpoint for pass claims.")

    def prepare(self, event):
        if not event or not self.draft:
            raise ValueError("Supply the checkpoint draft")
        if any(len(value.splitlines()) != 1 for value in (event["id"], event["next"])):
            raise ValueError("Use a single-line id and next action")
        saved = self.snapshots[False]
        if (git("rev-parse", "HEAD").decode().strip() != self.at or
                any(working(self.directory + f) != saved[f] for f in ("README.md", "log.md"))):
            self.issue("conflict", self.item, "Reconcile the partial or concurrent publication.")
            return
        if event["id"] in self.events:
            if not self.published_once(event):
                self.issue("conflict", event["id"], "Reconcile the checkpoint and its original README change.")
            return
        if event["previous"] != next(reversed(self.events), None):
            self.issue("conflict", event["id"], "Refresh the previous checkpoint pointer.")
        branch = facts.checkout(Path.cwd())[1]
        self.bind(event)
        if self.live:
            self.check(event)
            self.portable_proof(event)
            self.recovery(event)
            if branch != "workitem/" + self.item or (self.report["observed"] or {}).get("taskState") != "open":
                self.issue("authority", self.item, "Use an open item on its authorized branch before proof.")
            if event["basis"]["head"] != self.at:
                self.issue("conflict", self.item, "Reconcile the original pre-write head.")
        elif not self.historical_delivery(event, branch):
            self.issue("authority", self.item, "Require delivery and authorized integration evidence on the base branch.")
        if self.report["issues"]:
            return
        log = saved["log.md"]
        stamp = datetime.now().astimezone().isoformat(sep=" ", timespec="minutes")
        used = {e["ref"] for e in pd.parse_log(log.decode())}
        kind, number = "handoff", 1
        while f"{kind}@{stamp}" in used:
            number += 1
            kind = f"handoff-{number}"
        start = "" if not log or log.endswith(b"\n") else "\n"
        body = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
        append = f"{start}## {stamp} {kind}\nNext: {event['next']}\nMethod: {body}\n"
        readme = self.readme(saved["README.md"], event)
        if readme.encode() == saved["README.md"]:
            self.issue("conflict", self.item, "Check a possible README-only write.")
            return
        self.report["proposal"] = dict(base=self.at, readmeBefore=digest(saved["README.md"]),
                                       logBefore=digest(log), readme=readme, append=append)
        self.report["next"] = "Verify the live basis and both file hashes before guarded publication."

    def run(self, operation):
        try:
            if operation not in ("read", "bind", "check", "prepare") or operation == "read" and self.draft is not None:
                raise ValueError("Expected read with a null draft, bind, check or prepare")
            self.read()
            event = self.report["published"]["event"]
            if operation == "read":
                if event:
                    binding = event["binding"]
                    for ref in (binding["origin"], binding["source"], binding["ruling"], binding["exception"],
                                *event["evidence"]):
                        if ref:
                            self.resolve(ref)
            elif operation == "prepare":
                self.prepare(self.draft)
            else:
                self.bind(self.draft or event)
                if operation == "check":
                    self.check(self.draft or event)
        except facts.BindingUnreadable as error:
            self.issue("missing", self.task, f"Ask the assigning parent to restore access to the assigned writer "
                       f"({error}). Do not switch writers.", "parent")
        except (LookupError, facts.Unreadable, record.Unreadable, OSError) as error:
            self.issue("missing", self.task, str(error), "parent")
        self.report["proofDue"] = list(dict.fromkeys(self.report["proofDue"]))
        issues = self.report["issues"]
        if issues:
            self.report.update(next=issues[0]["action"], proposal=None)
        return int(bool(issues)), self.report


def main():
    os.environ.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    try:
        if len(sys.argv) != 2:
            raise ValueError("Supply one operation")
        request = decode(sys.stdin.buffer.read().decode(), REQUEST)
        os.chdir(pd.repo_root())
        code, report = Reader(request).run(sys.argv[1])
    except (ValueError, UnicodeError, RecursionError, TypeError, OSError) as error:
        code = 2
        action = "Check the request and stored field formats."
        report = dict(published=None, observed=None, proofDue=[], next=action, proposal=None,
                      issues=[dict(kind="invalid", where="input", owner="conductor", action=str(error) or action)])
    print(json.dumps(report, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
