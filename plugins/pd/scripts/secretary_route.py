"""Choose one obligation from observed facts. Never dispatch it here."""
import os
import re

import pd_common as pd
from secretary_state import binding, encode, records
from secretary_observation import (Hold, assignment, checkout, digest, facts, fingerprint, git, inventory,
                                   linked_obligations, project_state, safe_path, tracked, prerequisites, check_free)


KINDS = {"local", "investigation", "migration", "security", "formal", "systemic", "discovery",
         "roadmap", "unknown", "specialist"}
SCOPES = ("status", "advice", "review", "diagnosis", "specify", "design", "plan", "delivery")
WORKFLOWS = ("auto", "native", "dynamic", "full")


def validate(req):
    if (not isinstance(req, dict) or type(req.get("version")) is not int or req["version"] != 1
            or req.get("intent") not in ("inspect", "new", "resume", "unclear")
            or type(req.get("preview", False)) is not bool
            or req.get("preference", "auto") not in WORKFLOWS
            or req.get("stopAfter") not in SCOPES + (("inherit",) if req.get("intent") == "resume" else ())
            or any(not isinstance(req.get(k, {}), dict) for k in ("options", "evidence", "host", "authority"))
            or req.keys() - {"version","intent","preview","preference","stopAfter","target","continuation",
                             "authority","evidence","host","options","runObservation"}):
        raise ValueError("Invalid version 1 route request")
    options = req.get("options", {})
    evidence = req.get("evidence", {})
    if (options.keys() - {"depth","stage","yolo","transfer"}
            or options.get("depth") not in (*pd.MODES, None)
            or options.get("stage") not in (*pd.STAGES, None)
            or any(type(options.get(k, False)) is not bool for k in ("yolo", "transfer"))
            or evidence.get("kind", "unknown") not in KINDS
            or not isinstance(evidence.get("scope", []), list)
            or not all(isinstance(p, str) for p in evidence.get("scope", []))):
        raise ValueError("Invalid options or evidence")
    target = req.get("target")
    if (target is not None and (not isinstance(target, dict) or not isinstance(target.get("id"), str)
            or not target["id"] or target.get("kind") not in (*pd.TYPES, "task", "native", "backlog", None))
            or req["intent"] == "new" and (target or req.get("continuation"))
            or req.get("continuation") is not None and not isinstance(req["continuation"], str)):
        raise ValueError("Invalid selector")


def receiver(req, result, step, reason, owner, target, capable):
    if req["intent"] == "inspect" or req["stopAfter"] in ("status", "advice"):
        return answer(result, "answer", reason, step=step, owner=owner)
    return answer(result, "ready" if capable else "handoff", reason if capable else "Requires " + owner,
                  step=step, owner=owner, receiver=target)


def native(req, result, step="edit"):
    evidence = req["evidence"]
    if evidence.get("kind") in ("security", "migration", "formal"):
        raise Hold("Pause before expanding the change. Full is required.", "conductor")
    scope = evidence.get("scope", [])
    if (result["subject"] or {}).get("kind") == "native":
        source = safe_path(evidence["source"])
        tracked(result["basis"]["head"], [source])
        result["basis"]["ticket"] = digest(source.read_bytes())
    result["basis"]["inputs"] = fingerprint(scope)
    if req["stopAfter"] == "delivery" and (not scope or not evidence.get("check")):
        return answer(result, "clarify", "Identify the authorized files and observable check")
    return receiver(req, result, step if req["stopAfter"] == "delivery" else req["stopAfter"],
                    "Bounded work with a direct check", "Codex", {"type":"native"},
                    req["host"].get("client") == "codex")


def new_work(req, result):
    evidence, options = req["evidence"], req["options"]
    kind = evidence.get("kind", "unknown")
    mandatory = kind in ("migration", "security", "formal", "roadmap") or evidence.get("formal")
    full = mandatory or options.get("depth") or options.get("yolo")
    preferred = req["preference"]
    if full:
        result.update(workflow="full", owner="conductor")
        if preferred not in ("auto","full") or (kind in pd.RISKS and options.get("depth", "standard") != "standard"):
            raise Hold("Mandatory Full workflow or standard depth conflicts with override")
    if kind == "unknown" and not full and preferred == "auto":
        return answer(result, "clarify", "What observable outcome would count as success?")
    if full:
        mode = "full"
    elif preferred != "auto":
        mode = preferred
    else:
        mode = {"local":"native","investigation":"dynamic"}.get(kind, "full")
    result.update(workflow=mode, subject={"kind":"new", "goal":evidence.get("goal", "")})
    if mode == "native":
        if kind not in ("local", "investigation") or kind == "investigation" and req["stopAfter"] == "delivery":
            raise Hold("Confirm a bounded native change with a direct check first")
        return native(req, result)
    if mode == "dynamic":
        result["step"] = "prepare assignment"
        raise Hold("Assign the outcome, worked case, file bounds, budget and writer before Method entry", "parent")
    first = {"systemic":"root-cause-analysis", "discovery":"brainstorm", "unknown":"brainstorm",
             "roadmap":"roadmap", "specialist":"specialist"}.get(kind,"create-workitem")
    depth = "standard" if kind in pd.RISKS else options.get("depth", "triage")
    return receiver(req, result, first, "Formal intake for " + kind, "conductor",
                    {"type":"conductor", "entry":first, "depth":depth},
                    req["host"].get("conductor") is True)


def candidates(req, basis):
    projects = inventory()
    explicit = req.get("target") or {}
    if explicit:
        if explicit.get("kind") == "backlog":
            path = safe_path(pd.artifacts_dir(".", pd.load_config(".")) / "backlog.md")
            tracked(basis["head"], [path])
            matches = re.findall(r"^- \[([ x])\] " + re.escape(explicit["id"]) + r" — (.+)$", path.read_text(), re.M)
            if len(matches) != 1:
                raise Hold("Identify a unique backlog entry")
            mark, title = matches[0]
            if mark == " ":
                return [dict(id=explicit["id"], kind="backlog", path=str(path), goal=title, step="confirm promotion")]
            targets = [p for p in projects if title == "promoted → " + str(safe_path(p["path"]).relative_to(path.parent).parent)
                       and p["kind"] == "workitem"]
            if not targets:
                raise Hold("Locate the promoted destination before continuing")
            return targets
        project = [p for p in projects if p["id"] == explicit["id"]
                   and explicit.get("kind", p["kind"]) == p["kind"]]
        if explicit.get("kind") == "task":
            if explicit["id"] != facts.usage_task_id(basis["branch"]):
                raise Hold("Assigned task differs from target", "parent")
            project = [p for p in projects if p["kind"] == "workitem" and p["id"] == explicit["id"].split("/")[0]]
        if not project and explicit.get("kind") != "task":
            raise Hold("Unknown explicit target " + explicit["id"])
        if project:
            if len(project) == 1 and project[0]["kind"] in ("brainstorm", "rca"):
                source = project[0]
                origin = pd.TYPE_DIRS[source["kind"]] + "/" + source["id"] + ".md"
                promoted = [p for p in projects if p.get("origin") == origin]
                if promoted:
                    tracked(basis["head"], [source["path"]])
                    return promoted
            return project
    branch = basis["branch"]
    task = facts.usage_task_id(branch)
    matching = [p for p in projects if p["branch"] and p["branch"] == branch]
    if task and not matching:
        matching = [p for p in projects if p["id"] == task.split("/")[0] and p["kind"] == "workitem"]
    if matching:
        return matching
    if task and (req.get("preference") == "dynamic" or explicit or branch.startswith("floor/")
                 or facts.active(os.getcwd()).on and
                 facts.active_task(os.getcwd(), facts.active(os.getcwd()).artifacts_root).managed):
        if explicit and task != explicit["id"]:
            raise Hold("Assigned task differs from target", "parent")
        return [dict(kind="task", id=task, branch=branch, goal=task, step="assignment")]
    if explicit:
        raise Hold("Unknown assignment", "parent")
    return [p for p in projects if p["status"] == "active"]


def answer(result, outcome, reason, *, step=None, owner=None, receiver=None):
    result.update(outcome=outcome, reason=reason, step=step or result["step"],
                  owner=owner or result["owner"], receiver=receiver)
    result["boundary"]["action"] = result["step"] if outcome == "ready" else None
    return result


def project_gate(req, result, subject, now, entries):
    basis = result["basis"]
    if re.search(r"(?i)\b(stale plan|invalidated|approval required|missing sign[- ]off|awaiting sign[- ]off|parked)\b", now):
        raise Hold("Reconcile the approval or plan in README.md#Now")
    markers = [line for line in now.splitlines() if line.strip().startswith("run in flight:")]
    if markers:
        result["step"] = "reconcile run"
        match = re.fullmatch(r"run in flight: (\S+) session (\S+)", markers[0].strip())
        observation = req.get("runObservation") or {}
        launch = git("log", "-1", "--format=%H", "-S" + markers[0], "--", subject["path"]).decode().strip()
        if (len(markers) != 1 or not match or not launch or not observation.get("source")
                or [observation.get(k) for k in ("item","run","session","head")] !=
                [subject["id"], *match.groups(), launch]):
            raise Hold("Confirm the original run and worker liveness")
        state = observation.get("state")
        if state == "active":
            return answer(result,"answer","Observe the active run only", step="observe")
        if state == "complete":
            return answer(result,"handoff","Reconcile the matching result without replay", step="record result")
        if state == "interrupted":
            if observation["run"] == "implement-tasks" and all(observation.get(k) for k in
                    ("completed","remaining","capable")):
                return answer(result,"handoff","Recover only the outstanding work",step="reconcile branches and proof")
            result["step"] = "reconcile limits"
            raise Hold("Preserve completed checks and remaining attempts. Do not relaunch.")
        raise Hold("Confirm run liveness")
    caps = set()
    for entry in entries:
        if entry["kind"] == "capped":
            caps.add(entry["ref"])
        if entry["kind"] == "decision":
            for line in entry["body"]:
                if line.startswith("answers:"):
                    caps.difference_update(k + "@" + t for k,t,_ in pd.REF_RE.findall(line))
    if caps:
        raise Hold("Resolve cap in log.md " + sorted(caps)[0], "user")
    blockers = pd.open_blockers(entries)
    if blockers:
        proposed = [b["ref"] for b in blockers if b["rejection_proposed"]]
        if proposed:
            result["step"] = "rule on " + ", ".join(proposed)
            result["boundary"]["completed"] = [e["ref"] for e in entries if e["kind"] in ("review","qa")]
            raise Hold("Settle log.md rejection without repeating review or QA", "user")
        raise Hold("Resolve open blockers in log.md")
    if subject["kind"] == "plan":
        plan = pd.split_frontmatter(safe_path(subject["path"]).read_text())[0]
        roadmap = plan.get("roadmap") or []
        if roadmap:
            projects = {p["id"]:p for p in inventory() if p["kind"] == "workitem"}
            done, upcoming = set(), []
            for row in roadmap:
                if "dropped" in row:
                    continue
                name = row.get("workitem","").split("/")[-1]
                work = projects.get(name, {})
                if name and work:
                    tracked(basis["head"],[work["path"]])
                if work.get("status") == "done":
                    done.add(name[11:] if pd.ID_RE.match(name) else name)
                elif "planned" in row or work.get("status") == "active":
                    upcoming.append(row)
            if not any(set(pd.as_list(row.get("after") or [])) <= done for row in upcoming):
                raise Hold("Reconcile missing or unfinished roadmap dependencies")
    prerequisites(subject, entries, basis)
    if subject["step"] == "finish" and not req["authority"].get("merge"):
        raise Hold("Owner decision required before finish, close or merge", "user")
    if subject["step"] == "verify":
        phase_entries = []
        for entry in entries:
            if entry["kind"] == "phase":
                phase_entries.clear()
            if entry["kind"] in ("qa","review") or entry["kind"] == "run" and "verify" in entry["rest"]:
                phase_entries.append(entry["ref"])
        if phase_entries:
            result["boundary"]["completed"] = phase_entries
            return answer(result,"handoff","Check recorded evidence at the current revision before any new run",
                          step="reconcile Verify evidence",owner="conductor")
    return None


def full_receiver(req, result, subject, entries):
    step = subject["step"]
    scope = req["stopAfter"]
    if req["options"].get("depth") and req["options"]["depth"] != subject.get("mode"):
        raise Hold("Retain the original depth and approval obligations")
    if (subject["kind"] == "workitem" and scope not in ("delivery","inherit","advice","status")
            and not (scope == "plan" and step in ("design", "create-plan")) and step != scope):
        raise Hold("The requested " + scope + " limit excludes phase " + step)
    bounded = scope != "delivery" or subject["kind"] != "workitem"
    dispatch = {"type":"bounded" if bounded else "conductor", "item":subject["id"]}
    if bounded:
        dispatch["section"] = step
        dispatch["stop"] = scope
        if subject["kind"] == "workitem" and req["host"].get("conductor") is not True:
            name = "finish-workitem" if step == "finish" else step
            dispatch["reference"] = {"command":name, "item":subject["id"]}
    else:
        dispatch["entry"] = "finish-workitem" if step == "finish" else step
    if scope == "inherit" and req["host"].get("conductor") is True:
        return answer(result,"handoff","Check the original stopping point before phase entry",receiver=dispatch)
    return receiver(req, result, step, "Current project obligation", "conductor", dispatch,
                    req["host"].get("conductor") is True)


def existing(req, result, subject):
    basis = result["basis"]
    dynamic = (subject["kind"] == "task" or req.get("preference") == "dynamic"
               or (req.get("target") or {}).get("kind") == "task")
    result.update(subject=subject, workflow="dynamic" if dynamic else "full",
                  owner="parent" if dynamic else "conductor", step=subject["step"])
    if subject["kind"] == "backlog":
        return answer(result,"handoff","Check dependencies and authority before promoting",owner="conductor")
    if subject["kind"] != "task":
        now, entries = project_state(subject, basis)
        gate = project_gate(req, result, subject, now, entries)
        if gate:
            return gate
        assigned = facts.usage_task_id(basis["branch"])
        if dynamic and assigned and assigned.startswith(subject["id"] + "/"):
            subject["task"] = assigned
        elif subject["branch"] and subject["branch"] != basis["branch"]:
            return answer(result, "handoff", "Verify the assigned checkout " + subject["branch"])
    if dynamic and subject["kind"] != "task" and subject["step"] != "implement":
        result.update(workflow="full", owner="conductor")
        return answer(result, "handoff", "Recheck the earlier project gate", owner="conductor")
    if dynamic:
        task = basis["assignment"] = assignment(basis)
        if task["status"] != "open":
            raise Hold("Task closed. Return existing proof to the conductor if linked", "parent")
        if subject["kind"] != "task":
            linked_obligations(subject, basis)
        if task["stage"] not in pd.STAGES and subject["kind"] == "task":
            raise Hold("Supply the governing stage", "parent")
        if not task["example"] and subject["kind"] == "task":
            raise Hold("Confirm the parent's worked example against the assigned DoD", "parent")
        prior = result["continuation"]
        if prior:
            original = prior["basis"]["assignment"]
            if any(task[k] != original[k] for k in ("writer","record","task","head","branch")):
                raise Hold("Refresh the changed assignment with its original writer", "parent")
        if req["stopAfter"] == "inherit":
            raise Hold("Confirm the assignment’s stopping point before claiming it", "parent")
        host = req["host"]
        step = "combine" if task.get("children") else "resolve assignment"
        result["step"] = step
        pointer = {"type":"method","task":task["task"],"branch":task["branch"],
                   "record":task["record"],"head":task["head"],"writer":task["writer"]}
        if req["intent"] == "inspect" or req["stopAfter"] in ("status","advice"):
            return answer(result, "answer", "Open assignment and current proof", step=step)
        if host.get("method") is not True:
            return answer(result, "handoff", "Requires method host", receiver=pointer)
        for capability in ("enforcement", "reviewer", "submission"):
            if host.get(capability) is not True:
                raise Hold("Verify " + capability + " for the original writer", "parent")
        return receiver(req, result, step, "Open assignment and current proof", "parent" if task.get("children")
                        else "builder", pointer, True)
    if req["preference"] == "native":
        raise Hold("Cannot downgrade a project obligation")
    return full_receiver(req, result, subject, entries)


def alternative(record, basis):
    old = record["basis"]
    step = "verify the assigned checkout"
    if binding(old) == binding(basis):
        if record["state"] == "active":
            step = "reconcile active operation"
        elif record["workflow"] == "native":
            changed = (basis["head"] != old["head"] or
                       fingerprint(record["intent"]["scope"]) != old.get("inputs"))
            step = "reconcile changed inputs" if changed else "inspect the saved edit and proof"
        else:
            # Reuse normal gate checks without starting another discovery pass.
            request = dict(intent="resume", stopAfter="inherit", preference="auto", host={},
                           evidence={}, options={}, authority={}, preview=True)
            result = dict(basis=basis.copy(), boundary={}, receiver=None)
            try:
                decision = recover(request, result, record)
                if not decision:
                    matches = candidates(request, result["basis"])
                    if len(matches) != 1:
                        raise Hold("reconcile the specific assignment")
                    decision = existing(request, result, matches[0])
                step = decision["step"] or decision["reason"]
            except Hold as error:
                step = "reconcile " + str(error)
    return dict(id=record["id"], goal=record["intent"]["goal"], step=step, checkout=old["root"][0])


def matches_target(record, target):
    bound = record["target"]
    if target.get("kind") == "task":
        return (record["workflow"] == "dynamic"
                and record["basis"]["assignment"]["task"] == target["id"])
    if target.get("kind") is None:
        # Legacy id-only requests name a project source, never a private ticket.
        return bound["kind"] in pd.TYPES and bound.get("id") == target["id"]
    return target["kind"] == bound["kind"] and bound.get("id") == target["id"]


def selected(req, result, found):
    basis = result["basis"]
    active = [c for c in found.values() if c["state"] != "closed"]
    if req["intent"] == "new":
        if any(c["intent"]["goal"] == req["evidence"].get("goal") for c in active):
            raise Hold("Resume the existing objective instead of enrolling it twice")
        if any(c["basis"]["root"] == basis["root"] and c["state"] == "active" for c in active):
            raise Hold("An operation is already active here")
        return None
    if req.get("continuation") is not None:
        match = found.get(req["continuation"])
        if not match or match["state"] == "closed":
            raise Hold("Saved objective is closed" if match else "Unknown continuation")
        if req.get("target") and not matches_target(match, req["target"]):
            raise Hold("Conflicting selectors")
        return match
    if req.get("target"):
        active = [c for c in active if matches_target(c, req["target"])]
    here = [c for c in active if binding(c["basis"]) == binding(basis)]
    choices = []
    if here:
        active = here
    if active and not req.get("target"):
        projects = candidates(req, basis)
        branch = [p for p in projects if p["branch"] == basis["branch"] and basis["branch"]]
        if not here and branch:
            return None
        linked = {(r["target"].get("kind"), r["target"].get("id")) for r in active}
        for p in (branch if here else projects):
            if (p["kind"],p["id"]) in linked:
                continue
            if p["kind"] != "task":
                try:
                    now, entries = project_state(p, basis.copy())
                    if pd.open_blockers(entries) or "run in flight:" in now:
                        p["step"] = "reconcile project obligations"
                except Hold as error:
                    p["step"] = str(error)
            choices.append(dict(id=p["id"], goal=p["goal"], step=p["step"], checkout=basis["root"][0]))
    if len(active) + len(choices) > 1:
        result["alternatives"] = [alternative(c,basis) for c in active] + choices
        return None
    return active[0] if active else None


def verify_source(current):
    old = current["basis"]
    previous = os.getcwd()
    try:
        os.chdir(old["root"][0])
        source = checkout()
        if (source["repo"] != old["repo"] or binding(source) != binding(old)
                or source["head"] != old["head"] or git("status", "--porcelain")
                or old.get("inputs", {}) != fingerprint(current["intent"]["scope"])):
            raise Hold("Reconcile changed transfer source")
    finally:
        os.chdir(previous)


def recover(req, result, current):
    basis, old = result["basis"], current["basis"]
    result.update(continuation=current, workflow=current["workflow"], step=current["next"],
                  owner=current["owner"], subject=current["target"])
    result["boundary"]["completed"] = current["completed"]
    stop = req["stopAfter"]
    ceiling = current["stopAfter"]
    if stop == "inherit":
        stop = ceiling
    if stop not in SCOPES or (stop != ceiling and stop not in ("status","advice")
                             and not (ceiling == "delivery" or ceiling == "plan" and stop == "design")):
        raise Hold("Preserve the original stopping point pending new authority")
    req["stopAfter"] = result["boundary"]["stopAfter"] = stop
    if req["preference"] not in ("auto", current["workflow"]):
        raise Hold("Resolve the existing workflow obligation first")
    req["preference"] = current["workflow"]
    if current["state"] == "active":
        raise Hold("Observe or reconcile pending operation " + current["operation"], current["owner"])
    if (current.get("pausedBy") == req["host"].get("session")
            and stop not in ("status","advice") and not req["authority"].get("resume")):
        raise Hold("Pause ends this turn. Wait for a new user instruction to continue.", "user")
    last = current["completed"][-1] if current["completed"] else None
    if (stop == ceiling and last and last["step"] == ceiling
            and (last["result"] in ("passed","completed")
                 or ceiling == "specify" and last["result"] == "edited")):
        raise Hold("The saved stopping point is reached. Confirm any further scope.", "user")
    if current.get("unsettled", {}).get("result") in ("interrupted", "blocked"):
        raise Hold("Reconcile the interrupted effect before resuming", current["owner"])
    if binding(old) != binding(basis):
        if not (req["options"].get("transfer") and req.get("continuation") == current["id"]):
            return answer(result, "handoff", "Use the saved checkout and branch")
        if (old["root"] == basis["root"] or old["head"] != basis["head"]
                or not req["authority"].get("transfer") or current["workflow"] == "dynamic"
                or git("status", "--porcelain")):
            raise Hold("Verify transfer authorization, source and destination before moving ownership")
        verify_source(current)
    if current["workflow"] == "native":
        check_free(basis)
        if req["evidence"].get("kind") in ("migration", "security", "formal") or req["evidence"].get("formal"):
            raise Hold("New obligation requires Full before expanding the change")
        req["evidence"] = current["intent"]
        if fingerprint(current["intent"]["scope"]) != old["inputs"] or old["head"] != basis["head"]:
            raise Hold("Inspect changed inputs and reconcile the saved proof before proceeding", "Codex")
        step = current["next"]
        if step not in (*SCOPES, "edit", "inspect edit", "check"):
            raise Hold("Reconcile the next Native action against the original request", "Codex")
        return native(req, result, step)
    if current["target"]["kind"] == "new":
        raise Hold("Reconcile interrupted intake at its destination")
    target = current["target"]
    req["target"] = dict(kind="task", id=target["task"]) if "task" in target else target
    return None


def resolve(req):
    req = req.copy()
    basis = checkout()
    result = dict(version=1, workflow=None, subject=None, continuation=None, alternatives=[],
                  owner="user", step=None, basis=basis, receiver=None,
                  boundary=dict(stopAfter=req["stopAfter"], completed=[]))
    try:
        if (req["intent"] == "inspect" and req["stopAfter"] == "advice"
                and not req.get("target") and not req.get("continuation")):
            return answer(result, "answer", "Read-only request. Do not start work.", step=req["stopAfter"])
        if req["intent"] == "unclear":
            return answer(result, "clarify", "Resume existing work or start a separate objective?")
        current = selected(req, result, records(basis))
        if result["alternatives"]:
            return answer(result, "clarify", "Which objective?")
        if current:
            decision = recover(req, result, current)
            if decision:
                return decision
        if req["intent"] == "new":
            decision = new_work(req, result)
            if decision["outcome"] == "ready":
                check_free(basis)
            return decision
        if not current and (req.get("target") or {}).get("kind") == "native":
            source = req["evidence"].get("source")
            if (req["preference"] not in ("auto","native") or req["stopAfter"] == "inherit"
                    or not source or not safe_path(source).is_file()):
                raise Hold("Identify the durable request and confirm its original scope")
            check_free(basis)
            tracked(basis["head"], [source])
            result.update(subject=req["target"], workflow="native")
            return native(req, result, "inspect edit")
        choices = candidates(req, basis)
        if not choices and req["intent"] == "inspect":
            return answer(result, "answer", "No current objective", step="status")
        if len(choices) != 1:
            result["alternatives"] = choices
            return answer(result, "clarify", "Which objective?" if choices else "Identify the work to resume")
        return existing(req, result, choices[0])
    except Hold as error:
        return answer(result, "blocked", str(error), owner=error.owner)


def route(req):
    validate(req)
    req = {"evidence": {}, "host": {}, "options": {}, "authority": {}, "preference": "auto", **req}
    try:
        decision = resolve(req)
        if decision != resolve(req):
            return answer(decision, "blocked", "Evidence changed during observation")
        decision["token"] = digest(encode([decision, dict(req, preview=False)]))
        return decision
    except (Hold, facts.Unreadable, OSError, UnicodeError) as error:
        return dict(version=1, outcome="blocked", reason=str(error), receiver=None,
                    step=None, subject=None, workflow=None, basis={}, alternatives=[], continuation=None,
                    owner="conductor", boundary={"action": None, "stopAfter": None, "completed": []})
