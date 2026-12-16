"""Private continuation files. Only pd-continuation creates or changes these."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import uuid

from secretary_observation import (Hold, assignment, checkout, digest, fingerprint, inventory,
                                   project_state, check_free, tracked, safe_path, facts, linked_obligations, prerequisites)


class Refusal(Hold):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def text(value, name, length=400):
    if (not isinstance(value, str) or not value.strip() or not value.isprintable()
            or len(value) > length or re.search(r"(?i)(?:bearer |password[=:]|token[=:]|-----BEGIN |sk-[\w-]{16,})", value)):
        raise Refusal("invalid_request", "Supply a short non-sensitive " + name)
    return value.strip()


def location(basis, create=False):
    folder = Path.home()
    key = digest(basis["repo"][0].encode())[:16]
    for name in (".claude", "pd", "secretary", "v1", key):
        folder = folder / name
        if create:
            try:
                folder.mkdir(mode=0o700)
            except FileExistsError:
                pass
        try:
            info = folder.lstat()
        except FileNotFoundError:
            continue
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or name not in (".claude", "pd") and stat.S_IMODE(info.st_mode) != 0o700):
            raise Refusal("unavailable", "Expected a private local Secretary directory")
    return folder


def records(basis):
    directory = location(basis)
    try:
        paths = sorted(directory.iterdir())
    except FileNotFoundError:
        return {}
    found = {}
    for path in paths:
        if path.suffix != ".json":
            continue
        try:
            info = path.lstat()
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1
                    or not re.fullmatch("[a-f0-9]{32}", path.stem)):
                raise ValueError
            data = json.loads(path.read_bytes())
            if (data["version"] != 1 or data["id"] != path.stem or type(data["revision"]) is not int
                    or data["revision"] <= 0 or data["repo"] != basis["repo"]
                    or data["state"] not in ("closed", "paused", "active")):
                raise ValueError
            if data["state"] != "closed":
                if (data["workflow"] not in ("native", "dynamic", "full")
                        or data["basis"]["repo"] != basis["repo"] or not data["intent"]["goal"]
                        or not isinstance(data["intent"]["scope"], list) or not data["stopAfter"]
                        or not isinstance(data["completed"], list) or not data["next"]
                        or not isinstance(data["target"], dict) or not data["owner"]
                        or bool(data["session"]) != (data["state"] == "active")
                        or data["state"] == "paused" and data["operation"]):
                    raise ValueError
                for field in ("branch", "root", "gitdir", "head"):
                    if field not in data["basis"]:
                        raise ValueError
            if data.pop("checksum") != digest(encode(data)):
                raise ValueError
            found[data["id"]] = data
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise Refusal("invalid_record", "Reconcile invalid or incompatible continuation " + path.name) from error
    return found


@contextlib.contextmanager
def locked(basis):
    directory = location(basis, create=True)
    with os.fdopen(os.open(directory / ".lock", os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), "wb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield directory


def publish(directory, data):
    path = directory / (data["id"] + ".json")
    payload = encode(dict(data, checksum=digest(encode(data)))) + b"\n"
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as temp:
        try:
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)
    try:
        fd = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError as error:
        raise Refusal("uncertain_write", "Inspect the latest revision before any further action") from error


def binding(basis):
    return tuple(basis[name] for name in ("root", "gitdir", "branch"))


def intent_from(request, decision):
    source = request.get("evidence", {})
    if isinstance(source.get("limits"), list):
        source = dict(source, limits=" | ".join(text(v,"limit") for v in source["limits"]))
    intent = {k: text(source[k], k) for k in ("goal", "success", "check", "source", "limits", "kind")
              if source.get(k)}
    if not intent.get("goal"):
        intent["goal"] = text(decision["subject"].get("goal"), "goal")
    intent["scope"] = [text(p, "file path") for p in source.get("scope", [])]
    if decision["workflow"] == "native" and not intent.get("success"):
        raise Refusal("invalid_request", "Save the expected behavior for Native")
    return intent


def claim(data):
    return {k: data[k] for k in ("id", "revision", "operation", "session")}


def conflict(detail="Recheck the current owner, operation and revision"):
    raise Refusal("conflict", detail)


def active_operation(found, supplied, *, reconcile=False):
    expected = supplied.copy()
    data = found.get(expected["id"])
    if not data or data["state"] != "active":
        conflict()
    if not reconcile or "ownerKey" in expected:
        key = expected.pop("ownerKey", None)
        if not isinstance(key, str) or digest(key.encode()) != data["operation"]:
            conflict("Use the current coordinator's claim or reconcile the stopped operation")
    if expected != claim(data):
        conflict()
    return data


def begin(body, basis, found):
    from secretary_route import route
    request = body["request"]
    if request.get("preview") or request["intent"] not in ("resume", "new"):
        conflict("Only an authorized work request can claim an operation")
    decision = route(request)
    if (decision["outcome"] != "ready" or not body.get("token") or decision["token"] != body["token"]
            or binding(decision["basis"]) != binding(basis) or basis["head"] != decision["basis"]["head"]):
        conflict("Selection no longer ready or evidence changed")
    current = decision["continuation"]
    if current:
        data = found[current["id"]]
        if data["revision"] != current["revision"] or data["state"] != "paused":
            conflict()
    else:
        subject = decision["subject"]
        target = {k: subject[k] for k in ("kind","id","task") if k in subject}
        data = dict(id=uuid.uuid4().hex, version=1, revision=0, repo=basis["repo"],
                    intent=intent_from(request, decision), workflow=decision["workflow"],
                    target=target, start=basis["head"], completed=[], stopAfter=decision["boundary"]["stopAfter"])
    for peer in found.values():
        if (peer["state"] != "closed" and peer["id"] != data["id"]
                and peer["intent"]["goal"] == data["intent"]["goal"]):
            conflict("Resume the existing objective")
        if peer["state"] != "active":
            continue
        if (peer["basis"]["root"] == basis["root"] or peer["basis"]["root"] == data.get("basis",basis)["root"]
                or peer["intent"]["goal"] == data["intent"]["goal"]
                or data["target"].get("id") and data["target"] == peer["target"]):
            conflict("Existing coordinator still owns this checkout or objective")
    data.pop("release", None)
    data.pop("unsettled", None)
    data["stopAfter"] = decision["boundary"]["stopAfter"]
    if data["stopAfter"] == "inherit":
        conflict("Resolve the stopping point before enrollment")
    if current and request.get("evidence",{}).get("limits"):
        old = data["intent"].get("limits","")
        extra = text(request["evidence"]["limits"], "additional limit")
        if extra != old:
            data["intent"]["limits"] = text(" | ".join(filter(None,[old,extra])), "preserved limits")
    data.update(state="active", basis=decision["basis"], owner=decision["owner"],
                next=decision["step"],
                session=text(request["host"]["session"],"session",120))
    return data


def snapshot(data, basis):
    if binding(data["basis"]) != binding(basis):
        conflict("Checkout changed")
    if data["target"]["kind"] == "new" or data["workflow"] == "native":
        check_free(basis)
    if data["target"]["kind"] == "native":
        source = safe_path(data["intent"]["source"])
        tracked(basis["head"], [source])
        basis["ticket"] = digest(source.read_bytes())
    if data["workflow"] == "native":
        basis["inputs"] = fingerprint(data["intent"]["scope"])
    if data["workflow"] == "dynamic":
        basis["assignment"] = assignment(basis)
    if data["target"].get("id") and data["target"].get("kind") not in ("task", "native"):
        projects = [p for p in inventory() if (p["kind"], p["id"]) == (data["target"]["kind"], data["target"]["id"])]
        if len(projects) != 1:
            conflict("Cannot identify the project control")
        _, entries = project_state(projects[0], basis)
        if projects[0]["step"] == "finish":
            prerequisites(projects[0], entries, basis)
        if data["workflow"] == "dynamic":
            linked_obligations(projects[0], basis)
    return basis


def advance(action, body, basis, found):
    data = active_operation(found, body["claim"], reconcile=action == "pause" and "reconcile" in body)
    result = body.get("result")
    if result not in {"edited","passed","failed","recorded","unsent","interrupted","completed","blocked"}:
        raise Refusal("invalid_request", "An unsettled action must remain pending")
    receipt = text(body["receipt"], "evidence reference")
    if data.get("unsettled") and "reconcile" not in body:
        conflict("Reconcile the interrupted worker and its effect before settlement")
    if "reconcile" in body:
        release = body["reconcile"]
        if (not isinstance(release, dict) or result in ("interrupted", "blocked")
                or action != "pause" or release.get("operation") != data["operation"]
                or release.get("session") != data["session"] or release.get("stopped") is not True
                or release.get("settled") is not True):
            conflict("Confirm both the original coordinator and its worker have stopped")
        data["release"] = dict(operation=data["operation"], session=data["session"],
                               source=text(release["source"], "specific confirmation"))
        data.pop("unsettled", None)
    if result in ("interrupted","blocked"):
        if action != "pause" or body.get("item") or body.get("source"):
            conflict("Retain ownership until the operation is settled")
        data["unsettled"] = dict(result=result, receipt=receipt, operation=data["operation"],
                                 session=data["session"])
        return data
    if body.get("source"):
        source = body["source"]
        if (data["workflow"] != "full" or data["target"]["kind"] != "new"
                or source.get("kind") not in ("brainstorm","rca","plan")
                or not source.get("id") or body.get("item")):
            conflict("Expected the exact created source")
        data["target"] = dict(kind=source["kind"],id=source["id"])
    if body.get("item"):
        if data["workflow"] != "full" or data["target"]["kind"] != "new":
            conflict("Unexpected intake transition")
        name = body["item"]
        if (basis["root"] != data["basis"]["root"] or basis["gitdir"] != data["basis"]["gitdir"]
                or basis["branch"] != "workitem/" + name):
            conflict("Check the created item's branch")
        data["target"] = {"kind":"workitem", "id":name}
        data["basis"]["branch"] = basis["branch"]
    if action == "close":
        if result not in ("passed","completed"):
            conflict("The stopping point is not confirmed")
        if binding(data["basis"]) != binding(basis):
            conflict()
        return dict(version=1, id=data["id"], repo=basis["repo"], revision=data["revision"], state="closed")
    if result == "unsent":
        if action != "pause":
            conflict("Reconcile this operation before more work")
        current = data["basis"]
        data["unsent"] = dict(receipt=receipt, operation=data["operation"])
    else:
        current = snapshot(data, basis)
        data.pop("unsettled", None)
        data["completed"] = (data["completed"] + [dict(result=result, receipt=receipt, head=current["head"],
                                                      step=data["next"], operation=data["operation"])])[-4:]
    data.update(basis=current, next=text(body["next"], "next obligation",120),
                owner=text(body.get("owner", data["owner"]), "role", 100))
    if action == "pause":
        data.update(state="paused", pausedBy=data["session"], operation=None, session=None)
    return data


def write(action, body):
    if body.get("version") != 1 or action not in ("begin","check","checkpoint","pause","close"):
        raise ValueError("Expected version 1 and begin, check, checkpoint, pause or close")
    basis = checkout()
    if action == "check":
        data = active_operation(records(basis), body["claim"])
        if data.get("unsettled"):
            conflict()
        try:
            if snapshot(data, basis) != data["basis"] or records(basis).get(data["id"]) != data:
                conflict()
        except (Hold, facts.Unreadable, OSError) as error:
            conflict(str(error))
        return dict(valid=True, version=1)
    if action == "begin" and body["request"].get("preview"):
        conflict("Preview cannot claim")
    with locked(basis) as directory:
        found = records(basis)
        data = begin(body, basis, found) if action == "begin" else advance(action, body, basis, found)
        data["revision"] += 1
        # Observers need a stable operation ID for recovery. Only the coordinator
        # receives the matching key, once per newly assigned operation.
        if action in ("begin", "checkpoint"):
            key = uuid.uuid4().hex
            data["operation"] = digest(key.encode())
            issued = dict(claim(data), ownerKey=key)
        else:
            issued = claim(data) if data["state"] != "closed" else None
        publish(directory, data)
        return dict(version=1, state=data["state"], id=data["id"], revision=data["revision"],
                    claim=issued)
