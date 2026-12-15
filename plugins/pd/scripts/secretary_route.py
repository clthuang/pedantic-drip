"""Choose one obligation from observed facts. Never dispatch it here."""
import os
import re

import pd_common as pd
from secretary_state import binding, encode, records
from secretary_observation import (Hold, assignment, checkout, digest, facts, fingerprint, git, inventory,
                                   linked_obligations, project_state, safe_path, tracked)


KINDS = {"local", "investigation", "migration", "security", "formal", "systemic", "discovery",
         "roadmap", "unknown", "specialist"}
SCOPES = ("status", "advice", "review", "diagnosis", "design", "plan", "delivery")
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
            or not target["id"] or target.get("kind") not in (*pd.TYPES, "task", "native", None))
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
        project = [p for p in projects if p["id"] == explicit["id"]
                   and explicit.get("kind", p["kind"]) == p["kind"]]
        if explicit.get("kind") == "task":
            if explicit["id"] != facts.usage_task_id(basis["branch"]):
                raise Hold("Assigned task differs from target", "parent")
            project = [p for p in projects if p["kind"] == "workitem" and p["id"] == explicit["id"].split("/")[0]]
        if not project and explicit.get("kind") != "task":
            raise Hold("Unknown explicit target " + explicit["id"])
        if project:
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


def existing(req, result, subject):
    basis = result["basis"]
    dynamic = (subject["kind"] == "task" or req.get("preference") == "dynamic"
               or (req.get("target") or {}).get("kind") == "task")
    result.update(subject=subject, workflow="dynamic" if dynamic else "full",
                  owner="parent" if dynamic else "conductor", step=subject["step"])
    if subject["kind"] != "task":
        now, entries = project_state(subject, basis)
        if pd.open_blockers(entries):
            raise Hold("Resolve open blockers in log.md")
        if subject["branch"] and subject["branch"] != basis["branch"]:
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
        host = req["host"]
        step = "combine" if task.get("children") else "resolve assignment"
        result["step"] = step
        pointer = {"type":"method","task":task["task"],"branch":task["branch"],
                   "record":task["record"],"head":task["head"],"writer":task["writer"]}
        if host.get("method") is not True:
            return answer(result, "handoff", "Requires method host", receiver=pointer)
        for capability in ("enforcement", "reviewer", "submission"):
            if host.get(capability) is not True:
                raise Hold("Verify " + capability + " for the original writer", "parent")
        return receiver(req, result, step, "Open assignment and current proof", "parent" if task.get("children")
                        else "builder", pointer, True)
    if req["preference"] == "native":
        raise Hold("Cannot downgrade a project obligation")
    return receiver(req, result, subject["step"], "Current project obligation", "conductor",
                    {"type":"conductor","item":subject["id"]}, req["host"].get("conductor") is True)


def selected(req, result, found):
    basis = result["basis"]
    active = [c for c in found.values() if c["state"] != "closed"]
    if req["intent"] == "new":
        if any(c["basis"]["root"] == basis["root"] and c["state"] == "active" for c in active):
            raise Hold("An operation is already active here")
        return None
    if req.get("continuation") is not None:
        match = found.get(req["continuation"])
        if not match or match["state"] == "closed":
            raise Hold("Saved objective is closed" if match else "Unknown continuation")
        if req.get("target") and match["target"].get("id") != req["target"]["id"]:
            raise Hold("Conflicting selectors")
        return match
    if req.get("target"):
        active = [c for c in active if c["target"].get("id") == req["target"]["id"]]
    here = [c for c in active if binding(c["basis"]) == binding(basis)]
    if here:
        active = here
    elif not req.get("target") and any(p["branch"] == basis["branch"] for p in inventory()):
        return None
    if len(active) > 1:
        result["alternatives"] = [dict(id=c["id"], goal=c["intent"]["goal"], step=c["next"],
                                      checkout=c["basis"]["root"][0]) for c in active]
        return None
    return active[0] if active else None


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
    if binding(old) != binding(basis):
        if not (req["options"].get("transfer") and req.get("continuation") == current["id"]):
            return answer(result, "handoff", "Use the saved checkout and branch")
        if (old["root"] == basis["root"] or old["head"] != basis["head"]
                or not req["authority"].get("transfer") or current["workflow"] == "dynamic"
                or git("-C", old["root"][0], "status", "--porcelain")
                or git("status", "--porcelain")):
            raise Hold("Verify transfer authorization, source and destination before moving ownership")
    if current["workflow"] == "native":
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
    req["target"] = current["target"]
    return None


def resolve(req):
    req = req.copy()
    basis = checkout()
    result = dict(version=1, workflow=None, subject=None, continuation=None, alternatives=[],
                  owner="user", step=None, basis=basis, receiver=None,
                  boundary=dict(stopAfter=req["stopAfter"], completed=[]))
    try:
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
            return new_work(req, result)
        if not current and (req.get("target") or {}).get("kind") == "native":
            source = req["evidence"].get("source")
            if (req["preference"] not in ("auto","native") or req["stopAfter"] == "inherit"
                    or not source or not safe_path(source).is_file()):
                raise Hold("Identify the durable request and confirm its original scope")
            tracked(basis["head"], [source])
            result.update(subject=req["target"], workflow="native")
            return native(req, result, "inspect edit")
        choices = candidates(req, basis)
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
