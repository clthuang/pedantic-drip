"""Choose one obligation from observed facts. Never dispatch it here."""
import os
import re

import pd_common as pd
from secretary_observation import (Hold, assignment, checkout, facts, fingerprint, inventory,
                                   linked_obligations, project_state)


def candidates(req, basis):
    projects = inventory()
    explicit = req.get("target") or {}
    if explicit:
        project = [p for p in projects if p["id"] == explicit["id"]
                   and explicit.get("kind", p["kind"]) == p["kind"]]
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
    if task and facts.active(os.getcwd()).on and (req.get("preference") == "dynamic"
            or explicit or branch.startswith("floor/") or
            (pd.artifacts_dir(".", pd.load_config(".")) / "workitems" / task / "task.md").is_file()):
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
    dynamic = subject["kind"] == "task" or req.get("preference") == "dynamic"
    result.update(subject=subject, workflow="dynamic" if dynamic else "full",
                  owner="parent" if dynamic else "conductor", step=subject["step"])
    if subject["kind"] != "task":
        now, entries = project_state(subject, basis)
        if pd.open_blockers(entries):
            raise Hold("Resolve open blockers in log.md")
        if subject["branch"] and subject["branch"] != basis["branch"]:
            return answer(result, "handoff", "Verify the assigned checkout " + subject["branch"])
    if dynamic:
        basis["assignment"] = assignment(basis)
        if subject["kind"] != "task":
            linked_obligations(subject, basis)
        return answer(result, "handoff", "Check Method capabilities")
    if not req.get("host", {}).get("conductor"):
        return answer(result, "handoff", "Requires pd conductor")
    return answer(result, "ready", "Current project obligation", receiver={"type": "conductor"})


def resolve(req):
    basis = checkout()
    result = dict(version=1, workflow=None, subject=None, continuation=None, alternatives=[],
                  owner="user", step=None, basis=basis, receiver=None,
                  boundary=dict(stopAfter=req["stopAfter"], completed=[]))
    try:
        choices = candidates(req, basis)
        if len(choices) != 1:
            result["alternatives"] = choices
            return answer(result, "clarify", "Which objective?" if choices else "Identify the work to resume")
        return existing(req, result, choices[0])
    except Hold as error:
        return answer(result, "blocked", str(error), owner=error.owner)


def route(req):
    if req.get("version") != 1 or req.get("intent") not in ("inspect", "new", "resume", "unclear"):
        raise ValueError("Expected a version 1 route request")
    try:
        decision = resolve(req)
        if decision != resolve(req):
            return answer(decision, "blocked", "Evidence changed during observation")
        return decision
    except (Hold, facts.Unreadable, OSError, UnicodeError) as error:
        return dict(version=1, outcome="blocked", reason=str(error), receiver=None,
                    step=None, subject=None, workflow=None, basis={}, alternatives=[], continuation=None,
                    owner="conductor", boundary={"action": None, "stopAfter": None, "completed": []})
