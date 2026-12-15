"""Non-creating project, checkout and Floor observations for Secretary."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

import pd_common as pd
import method_handoff as history
from method_handoff import facts, record, tree
import checks


class Hold(Exception):
    def __init__(self, message, owner="conductor"):
        super().__init__(message)
        self.owner = owner


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    proc = subprocess.run(["git", "--literal-pathspecs", *args], capture_output=True)
    if proc.returncode:
        raise Hold("Cannot establish Git " + args[0] + " in this checkout")
    return proc.stdout


def identity(path):
    path = Path(path).resolve(strict=True)
    stat = path.stat()
    return [str(path), stat.st_dev, stat.st_ino]


def checkout():
    os.environ.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    root, branch = facts.checkout(Path.cwd())
    os.chdir(root)
    head = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    return dict(repo=identity(facts.git_common_dir(root)), root=identity(root),
                gitdir=identity(git("rev-parse", "--absolute-git-dir").decode().rstrip("\n")),
                branch=branch, head=head)


def safe_path(name):
    p = Path(name)
    if (p.is_absolute() or ".." in p.parts or not p.parts or ".git" in p.parts
            or p.resolve() != p.absolute()):
        raise Hold("Expected an ordinary path in this checkout")
    return p


def fingerprint(paths):
    scope = sorted({str(safe_path(p)) for p in paths})
    if not scope:
        return {}
    staged = git("ls-files", "-s", "-z", "--", *scope)
    listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *scope)
    files = {os.fsdecode(p) for p in listed.split(b"\0") if p}
    files.update(p for p in scope if not Path(p).is_dir())
    working = {}
    for name in sorted(files):
        p = safe_path(name)
        if p.is_file():
            working[name] = [p.stat().st_mode, digest(p.read_bytes())]
        elif not p.exists():
            working[name] = None
        else:
            raise Hold("Cannot fingerprint non-file " + name)
    return dict(staged=digest(staged), working=working)


def tracked(head, paths):
    def table(data):
        found = {}
        for row in data.split(b"\0"):
            if row:
                meta, name = row.split(b"\t", 1)
                mode, middle, last = meta.decode().split()
                found[os.fsdecode(name)] = (mode, last if middle == "blob" else middle)
        return found
    index = table(git("ls-files", "-s", "-z", "--", *paths))
    committed = table(git("ls-tree", head, "-z", "--", *paths))
    for p in paths:
        p = safe_path(p)
        key = str(p)
        if key not in committed and key not in index and not p.exists():
            continue
        if (key not in committed or index.get(key) != committed[key] or not p.is_file()
                or git("hash-object", "--no-filters", "--", key).decode().strip() != committed[key][1]
                or bool(p.stat().st_mode & 0o111) != (committed[key][0] == "100755")):
            raise Hold("Reconcile uncommitted control " + key)


def inventory():
    config = safe_path(".claude/pd.local.md")
    if config.exists() and pd.split_frontmatter(config.read_text())[0] is None:
        raise Hold("Malformed project configuration")
    art = safe_path(pd.artifacts_dir(".", pd.load_config(".")))
    candidates = []
    for kind, name, path in pd.find_items(art):
        safe_path(path)
        if not path.exists():
            if (path.parent / "task.md").exists():
                continue
            meta = {}
        else:
            meta = pd.split_frontmatter(path.read_text())[0] or {}
        if kind != "workitem" and not meta:
            continue
        branch = meta.get("branch") or ("workitem/" + name if kind == "workitem" else "")
        candidates.append(dict(id=name, kind=kind, path=str(path), branch=branch,
                               status=meta.get("status"), mode=meta.get("mode"), stage=pd.item_stage(meta), origin=meta.get("origin"),
                               goal=meta.get("title") or name,
                               step=meta.get("phase") or kind))
    return candidates


def project_state(subject, basis):
    path = safe_path(subject["path"])
    work = subject["kind"] == "workitem"
    controls = [path, Path(".claude/pd.local.md")]
    if work:
        controls.extend(path.parent / name for name in ("shape.md","plan.md","log.md"))
    tracked(basis["head"], controls)
    if not path.is_file() or (work and not controls[-1].is_file()):
        raise Hold("Missing project control or log for " + subject["id"])
    meta, body, _ = pd.split_frontmatter(path.read_text())
    if (not meta or meta.get("id") != subject["id"] or meta.get("type") != subject["kind"]
            or work and (not meta.get("branch") or meta.get("phase") not in pd.PHASES)):
        raise Hold("Malformed project control " + str(path))
    now = pd.sections(body).get("Now", "")
    if work and (not now.strip() or pd.blank_fences(body).splitlines().count("## Now") != 1):
        raise Hold("Missing or ambiguous ## Now in " + str(path))
    entries = pd.parse_log(*pd.log_text(subject["kind"], path))
    basis["controls"] = {str(p): digest(p.read_bytes()) for p in controls if p.is_file()}
    if meta.get("status") not in ("active", "draft"):
        raise Hold(f"{path} is {meta.get('status') or 'invalid'}")
    if re.search(r"\b(on hold|held|blocked|do not (?:resume|start|run|proceed)|awaiting approval)\b", now, re.I):
        raise Hold(f"{path}#Now has a hold")
    return now, entries


def direct(ref):
    path = safe_path(Path(ref.record_path).relative_to(Path.cwd()))
    raw = path.read_bytes()
    parsed = record.parse(history.task_text(raw))
    journal = facts._store_dir(ref.root) / facts.FACTS_NAME
    lock = journal.with_name(journal.name + ".lock")
    if journal.is_symlink() or lock.is_symlink():
        raise Hold("Restore the original Floor store", "parent")
    original = journal.read_bytes() if journal.exists() else None
    events = facts.read_file(journal)
    if (journal.read_bytes() if journal.exists() else None) != original:
        raise Hold("Floor history changed", "parent")
    selected = [(n, event) for n, event in enumerate(events) if event.get("task") == ref.id]
    if any(checks._capped(selected, c.name, c.command is not None) for c in parsed.checks):
        raise Hold("Freeze the capped check for independent assessment", "parent")
    return parsed, raw, dict(path=str(path), journal=digest(original) if original is not None else None,
                             lock=lock.exists())


def managed(ref):
    tree._require_canonical_branch(ref)
    snapshot = tree.read_roots(ref.root)[1][ref.id.split("/")[0]]
    nodes = snapshot["nodes"]
    node = nodes[ref.id]
    if any(tree.pending_cap(n) for n in nodes.values()):
        raise Hold("Freeze the capped task for independent assessment", "parent")
    children = {}
    for child in tree._live_children(nodes, ref.id):
        try:
            proof = tree._current_completion(ref.root, nodes, child)
        except facts.Unreadable:
            raise Hold("Refresh child proof " + child, "parent")
        children[child] = [proof["commit"], proof["version"], proof["work_version"]]
    if children:
        try:
            tree._checked_subtree(ref.root, nodes, ref.id, tree.checkout_head(ref.root))
        except facts.Unreadable as error:
            raise Hold("Reconcile the current assembly: " + str(error), "parent")
    raw = tree.record_projection(node).encode()
    return record.parse(node["record"], managed=True), raw, dict(
        revision=snapshot["revision"], children=children,
        registry=digest(json.dumps(snapshot, sort_keys=True).encode()))


def assignment(basis):
    try:
        cfg = facts.active(Path.cwd())
        if not cfg.on:
            raise Hold("Requires floor_checks: on and the assigned writer", "parent")
        ref = facts.active_task(Path.cwd(), cfg.artifacts_root)
        if not ref:
            raise Hold("No assigned task on this branch", "parent")
        parsed, raw, observation = managed(ref) if ref.managed else direct(ref)
        problems = record.start_problems(parsed) + record.log_problems(parsed) + record.check_problems(parsed)
        if problems:
            raise Hold("Correct assignment " + ", ".join(problems), "parent")
        stage = (pd.split_frontmatter(history.task_text(raw))[0] or {}).get("stage")
        example = any(before in parsed.why and after in parsed.why
                      for before, after in (history.pair(row.removeprefix("- ")) for row in parsed.dod))
        return dict(task=ref.id, example=example, writer="managed" if ref.managed else "direct",
                    record=digest(raw), branch=ref.branch, head=basis["head"],
                    stage=stage, status=parsed.status, **observation)
    except (facts.Unreadable, record.Unreadable, OSError, LookupError, ValueError, TypeError, AttributeError) as exc:
        raise Hold("Restore and recheck the same Floor writer: " + str(exc), "parent") from exc


class PublishedReader(history.Reader):
    """Resolve current citations without invoking the writer or taking its lock."""
    def resolve(self, ref, current=False, *, worked=False):
        if current:
            tracked(self.at, [ref["path"]])
        return super().resolve(ref, current, worked=worked)


def linked_obligations(subject, basis):
    assignment = basis["assignment"]
    task = assignment["task"]
    if assignment["stage"] and assignment["stage"] != subject["stage"]:
        raise Hold("Reconcile the assignment stage with the project", "parent")
    if subject["branch"] != basis["branch"]:
        # An assigned child can have its own branch. A later parent hold still wins.
        if git("diff-tree", "-r", "--name-only", "refs/heads/" + subject["branch"], basis["head"],
               "--", *basis["controls"]):
            raise Hold("Reconcile current parent controls before acting on the child", "parent")
    reader = PublishedReader(dict(item=subject["id"], task=task, at=basis["head"], live=False, draft=None))
    _, report = reader.run("read")
    if report["issues"]:
        issue = report["issues"][0]
        raise Hold(issue["where"] + " " + issue["action"], issue["owner"])
    if reader.events and list(reader.events.values())[-1]["basis"]["task"] != task:
        raise Hold("Project log transferred the assignment away from " + task, "parent")
    event = report["published"]["event"]
    if event and event["basis"]["record"] != basis["assignment"]["record"]:
        raise Hold("Refresh changed assignment and Method checkpoint", "parent")
    if report["proofDue"]:
        raise Hold("Project log proof due: " + str(report["proofDue"][0]), "parent")
    prior = event["basis"]
    if (prior["branch"] != basis["branch"] or
            (prior["managed"] is not None) != (assignment["writer"] == "managed")):
        raise Hold("Restore the assigned branch and writer", "parent")
    if prior["managed"]:
        children = {c["task"]: [c["commit"], c["version"]] for c in prior["managed"]["children"]}
        if children != {k:v[:2] for k,v in assignment["children"].items()}:
            raise Hold("Refresh changed child proof with the parent", "parent")
    reader.bind(event)
    ref = facts.active_task(Path.cwd(), facts.active(Path.cwd()).artifacts_root)
    if not ref or ref.id != task:
        raise Hold("Recheck the current assignment", "parent")
    parsed, raw, _ = managed(ref) if ref.managed else direct(ref)
    if digest(raw) != assignment["record"]:
        raise Hold("Assignment changed during observation", "parent")
    pairs = [history.pair(line.strip().removeprefix("- ")) for line in parsed.dod]
    reader.worked_case(event["binding"], parsed, pairs)
    if report["issues"]:
        issue = report["issues"][0]
        raise Hold(issue["where"] + " " + issue["action"], issue["owner"])
    expected = sorted((m[1], history.pair(m[2])) for line in reader.source.splitlines()
                      if (m := re.fullmatch(r"-? *([A-Za-z][\w.-]*): (.+ -> .+)", line.strip())))
    cases = event["binding"]["cases"]
    if len(cases) != len(pairs) or sorted((c["id"], pair) for c, pair in zip(cases, pairs)) != expected:
        raise Hold("Match each assigned case to the approved input and outcome", "parent")


def implementation_obligations(entries):
    """Only later proof for the same task can replace a failed task row."""
    tasks = {}
    for entry in entries:
        if entry["kind"] != "run":
            continue
        for line in entry["body"]:
            if not line.startswith("- task "):
                continue
            row = re.fullmatch(r"- task (\d+): (.+), cycles (\d+), branch (.+)", line)
            if not row:
                raise Hold("Reconcile malformed task row in log.md")
            number, status, cycles, branch = row.groups()
            tasks[int(number)] = status if status == "merged, proof pass" else (status,int(cycles),branch)
    for number, row in tasks.items():
        if row == "merged, proof pass":
            continue
        status, cycles, branch = row
        problem = f"task {number} on {branch} stopped after {cycles} cycles"
        if status == "wrong-test":
            raise Hold(problem + ". Return to create-plan for the incorrect test.")
        if cycles >= 3 or "conflict" in status:
            raise Hold(problem + ". Locate the specific owner ruling before another attempt.", "user")
        raise Hold(problem + ". Reconcile partial results and remaining allowance.")
    return tasks


def resolve_commit(name):
    return git("rev-parse", "--verify", name + "^{commit}").decode().strip()


def receipt_commit(text):
    hashes = re.findall(r"\bCommit: ([a-f0-9]{7,40})\b", text)
    if len(hashes) != 1:
        raise Hold("Identify the exact commit of the receipt")
    return resolve_commit(hashes[0])


def review_decisions(entries):
    """Only a ruling about review can change the applicable exception."""
    for index, entry in enumerate(entries):
        if entry["kind"] != "decision":
            continue
        lines = [entry["rest"], *(line for line in entry["body"]
                 if line.startswith(("Q:", "A (", "Decision:")) or line.startswith("Closes:") and "#R0" in line)]
        if re.search(r"\b(?:review|R0)\b", "\n".join(lines), re.I):
            yield index, entry


def skip_review(entries, qa_index):
    """The Express skip must precede QA and still apply at Finish."""
    granted = user_required = False
    for index, entry in review_decisions(entries):
        text = "\n".join([entry["rest"], *entry["body"]])
        answers = [line for line in entry["body"] if line.startswith("A (")]
        owner = any(line.startswith("A (user, verbatim):") for line in answers)
        decisions = re.findall(r'^(?:Decision: |A \([^)]+\): "?)?(?:express[ :—-]+)?'
                               r'skip(?:ped)? (?:the )?(?:code )?review\b[. ]*(.*)$', "\n".join(answers) if answers else text, re.I | re.M)
        reason = decisions[0].rstrip('"').strip() if len(decisions) == 1 and len(answers) <= 1 else None
        granted = index < qa_index and reason is not None and bool(
            (not reason and re.search(r"^Reason: \S", text, re.I | re.M))
            or re.fullmatch(r"(?:because |[—:-] )\S.*", reason, re.I))
        if owner:
            user_required = not granted
    return granted and not user_required


def waived_missing_review(review, following):
    """R0 is missing evidence. A QA closure or a repair cannot supply it."""
    rulings = list(review_decisions(following))
    if not rulings:
        return False
    index, decision = rulings[-1]
    if any(entry["kind"] == "phase" for entry in following[:index]):
        return False
    answers = [line for line in decision["body"] if line.startswith("A (")]
    if (review["ref"]+"#R0" not in pd._closes(decision) or len(answers) != 1
            or not answers[0].startswith("A (user, verbatim): ")):
        return False
    answer = answers[0].partition(": ")[2].strip('"“”').lower().rstrip(".!")
    subject = r"(?:the )?(?:missing )?(?:code |verify )?review|r0"
    question = any(re.fullmatch(rf"Q: (?:Hard stop: )?waive (?:{subject})\?", line, re.I)
                   for line in decision["body"])
    return bool(re.fullmatch(rf"waive (?:{subject})", answer)
                or question and answer in ("yes", "approved", "waive it", "waive"))


def review_chain(review, qa, latest, stage, following):
    report = "\n".join(review["body"])
    original = receipt_commit(report)
    if ("Stage: " + stage not in review["body"] or
            not re.search(r"^Verdict: (?:approved|changes requested)\b",report,re.M)):
        raise Hold("Verify the review verdict and stage")
    findings = {m["id"]: m["sev"] for line in review["body"] if (m := pd.ISSUE_RE.match(line))}
    if "R0" in findings or re.search(r"^verify\s+[—-]\s+none\b", review["rest"], re.I):
        if findings.get("R0") != "blocker" or not waived_missing_review(review, following):
            raise Hold("Recover a usable Verify review or the owner's specific R0 waiver", "user")
    if "Verdict: changes requested" in report and "blocker" not in findings.values():
        raise Hold("Reconcile the review's outstanding findings")
    fixes = {}
    closed = pd._closes(qa)
    for line in qa["body"]:
        if not line.startswith("Fixed:"):
            continue
        match = re.fullmatch(r"Fixed: ((?:R|Q[BX]?)\d+) by ([a-f0-9]{7,40}) — (\S.*)", line)
        if not match:
            raise Hold("Identify the issue, commit and proof for each Verify repair")
        issue, name, proof = match.groups()
        if issue.startswith("R") and (issue not in findings or review["ref"]+"#"+issue not in closed):
            raise Hold("Match the repair to its reviewed issue and closure")
        fixes.setdefault(resolve_commit(name), []).append(proof)
    # The workflow returns the original review, then final QA after repairs.
    # A successful QA-only fix can be absent from the final list of findings.
    git("merge-base", "--is-ancestor", original, latest)
    between = git("rev-list", original+".."+latest).decode().split()
    if (not set(fixes).issubset(between) or between and latest not in fixes):
        raise Hold("Reconcile commits between the original review and final QA")
    # Verify commits a failing test before the fix. Unlisted commits must
    # contain only the cited regression tests for a subsequent repair.
    cited = set()
    for revision in between:
        if revision in fixes:
            for proof in fixes[revision]:
                if proof != "removal":
                    cited.add(proof.strip("`").partition("::")[0])
            continue
        paths = git("diff-tree","--no-commit-id","--name-only","--no-renames","-r","-z",revision).split(b"\0")
        changes = {os.fsdecode(p) for p in paths if p}
        if not changes or not changes <= cited:
            raise Hold("Identify the test and fix for every unreviewed change")


def finish_proof(entries, basis, subject, tasks):
    """Read just the Verify interval. Later Finish reviews still count for blockers."""
    end = next((i for i in reversed(range(len(entries))) if entries[i]["kind"] == "phase"), None)
    if end is None or entries[end]["rest"] != "verify -> finish":
        raise Hold("Recover the Verify exit before Finish")
    start = next((i+1 for i in reversed(range(end)) if entries[i]["kind"] == "phase" or
                  entries[i]["kind"] == "run" and "verify-change" in entries[i]["rest"]), 0)
    recent = entries[start:end]
    checks = [i for i,e in enumerate(recent) if e["kind"] == "qa"]
    gates = [e for e in recent if e["kind"] == "gate" and e["rest"].startswith("verify")]
    if (not checks or pd.open_blockers(recent)
            or gates and not re.fullmatch("verify (?:—|-) pass", gates[-1]["rest"])):
        raise Hold("Recover passing Verify evidence before Finish")
    last = checks[-1]
    qa = recent[last]
    text = "\n".join(qa["body"])
    commit = receipt_commit(text)
    config = pd.load_config(".")
    battery = list(pd.as_list(config.get("qa_battery")))
    if not battery:
        raise Hold("Confirm the project's QA battery")
    reviews = [i for i,e in enumerate(recent) if e["kind"] == "review"
               and re.match(r"^verify\b", e["rest"])]
    if reviews and reviews[-1] < last:
        reviewed = start + reviews[-1]
        review_chain(entries[reviewed], qa, commit, subject["stage"], entries[reviewed+1:])
    elif not reviews and subject["mode"] == "express" and skip_review(entries[start:], last):
        battery.append(tasks[0]["fields"]["command"].strip("`"))
    else:
        raise Hold("Identify the applicable Verify review or Express decision")
    ran = dict(re.findall(r"^Ran: `(.+)` -> (pass|fail)\s*$", text, re.M))
    if any(ran.get(cmd) != "pass" for cmd in battery):
        raise Hold("Confirm the proving command and passing battery")
    git("merge-base", "--is-ancestor", commit, basis["head"])
    paths = tuple(pd.dir_prefix(p) for key in ("source_paths","test_paths","fixture_paths")
                  for p in pd.as_list(config.get(key)))
    paths = paths or tuple(p for p in ("src/", "tests/") if Path(p).is_dir())
    root = pd.dir_prefix(config["artifacts_root"])
    for args in (("diff","--cached","--name-only","-z",commit,"--"), ("diff","--name-only","-z",commit,"--"),
                 ("ls-files","-z","--others","--exclude-standard")):
        for name in git(*args).split(b"\0"):
            path = os.fsdecode(name)
            if path and (path.startswith(paths) if paths else not path.startswith(root)):
                raise Hold("Recheck changed QA input " + path)


def prerequisites(subject, entries, basis):
    if subject["kind"] != "workitem" or subject["step"] == "specify":
        return
    phase = subject["step"]
    folder = safe_path(subject["path"]).parent
    shape = folder / "shape.md"
    plan = folder / "plan.md"
    merged = implementation_obligations(entries) if phase in ("implement","verify","finish") else {}
    if not shape.is_file():
        raise Hold("Recover shape.md before " + phase)
    sections = pd.sections(shape.read_text())
    requirements = sections.get("Requirements","")
    if not requirements.strip():
        raise Hold("Supply shape.md Requirements")
    express = subject["mode"] == "express"
    if not express:
        rulings = [e for e in entries if e["kind"] == "decision"
                   and any(line.lower().strip() == "q: criteria signed off?" for line in e["body"])]
        answers = [line for line in rulings[-1]["body"] if line.startswith("A (")] if rulings else []
        cases = [dict(id=name) for name in re.findall(r"(?m)^\s*-?\s*(B\d+)\b", requirements)]
        if (len(answers) != 1 or not answers[0].startswith("A (user, verbatim):")
                or not history.affirmative(answers[0].partition(":")[2].strip().strip("\"'“”"), cases)):
            raise Hold("Verify current criteria sign-off in log.md", "user")
        if phase != "design" and not sections.get("Design","").strip():
            raise Hold("Recover the approved design before " + phase)
    if phase in ("implement","verify","finish"):
        if not express and (not plan.is_file() or not pd.sections(plan.read_text()).get("Plan")):
            raise Hold("Recover the current plan.md before " + phase)
        if not express:
            meta = pd.split_frontmatter(plan.read_text())[0] or {}
            if meta.get("from_shape") != git("hash-object", "--no-filters", "--", str(shape)).decode().strip():
                raise Hold("The plan is stale. Reconcile its from_shape with shape.md")
        tasks = pd.parse_tasks(requirements if express else plan.read_text())
        if not tasks or (express and len(tasks) != 1) or any(
                not t["cases"] or not all(t["fields"].get(k) for k in ("files","uses","command","junit"))
                for t in tasks):
            raise Hold("Reconcile incomplete tasks in the mini-spec or plan")
        missing = {t["n"] for t in tasks} - set(merged)
        if phase != "implement" and missing:
            raise Hold("Recover missing run proof for tasks " + str(sorted(missing)))
        if phase == "implement" and not missing:
            raise Hold("All tasks have proof. Check the phase exit without replay.")
        if phase == "finish":
            finish_proof(entries, basis, subject, tasks)


def check_free(basis):
    """A new goal may not take a branch with its own active work."""
    tracked(basis["head"], [".claude/pd.local.md"])
    root = safe_path(pd.artifacts_dir(".", pd.load_config(".")))
    for command in (("diff","--cached"), ("diff",basis["head"])):
        names = git(*command, "--name-only", "--no-renames", "-z", "--", str(root))
        for name in names.split(b"\0"):
            if not name:
                continue
            parts = Path(os.fsdecode(name)).relative_to(root).parts
            if (len(parts) == 3 and parts[0] == "workitems" and parts[2] == "README.md"
                    or len(parts) == 2 and parts[0] in ("brainstorms","rca","plans") and parts[1].endswith(".md")):
                raise Hold("Reconcile changed ownership metadata " + os.fsdecode(name))
    for project in inventory():
        if project["branch"] == basis["branch"] and project["status"] in ("active","blocked"):
            raise Hold("Active project owns the checkout: " + project["id"])
        if not project["branch"]:
            _, body, _ = pd.split_frontmatter(safe_path(project["path"]).read_text())
            if "run in flight:" in pd.sections(body).get("Now", ""):
                raise Hold("Observe the active run for " + project["id"])
    config = facts.active(Path.cwd())
    if config.on and facts.usage_task_id(basis["branch"]):
        ref = facts.active_task(Path.cwd(), config.artifacts_root)
        if ref and (ref.managed or Path(ref.record_path).exists()):
            raise Hold("Respect the existing Floor assignment", "parent")
