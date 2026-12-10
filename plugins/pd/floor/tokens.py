"""Token measurement (contract: shape.md, tokens.py)."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import facts
import record

UNATTRIBUTED = "unattributed"
# gaps a later point of the file can close (the others stay open)
USAGE_COUNTERS = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
READ_PAST_REASONS = ("unreadable", "unfinished line")


class StoreUnreadable(Exception):
    pass


class RecordUnreadable(Exception):
    def __init__(self, section):
        super().__init__("task record unreadable")
        self.section = section


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fallback_path():
    return Path(os.environ.get("TMPDIR", "/tmp")) / "pd-floor-gaps.jsonl"


def _repository():
    """The current repository's identity: its store directory's name."""
    try:
        return facts._store_dir().name
    except facts.Unreadable:
        return None


def _fallback_append(entry):
    try:
        with open(_fallback_path(), "a") as f:  # one file per TMPDIR, so every entry names its repository
            f.write(json.dumps({**entry, "repository": _repository()}) + "\n")
    except OSError:
        pass  # the fallback is best effort; nothing may refuse a tool call


def _fallback_gaps(repository=None):
    try:
        entries = [json.loads(line) for line in _fallback_path().read_text().splitlines() if line.strip()]
        repository = _repository() if repository is None else repository
        return [e for e in entries if e.get("repository") == repository]
    except (OSError, ValueError):
        return []


def register(hook_input):
    session, transcript = hook_input.get("session_id"), hook_input.get("transcript_path")
    try:
        facts.append({"kind": "session", "session": session, "transcript": transcript})
    except (facts.Unreadable, OSError):
        _fallback_append({"session": session, "transcript": transcript, "from": _now(), "to": None,
                          "reason": "store unreadable"})


def _session_files(transcript):
    """(report files, directories that couldn't be inspected or listed): the transcript and its subagents' files."""
    files, unlistable = [Path(transcript)], []
    subagents = Path(transcript).with_suffix("") / "subagents"
    try:
        subagents.stat()  # is_dir() would read an unlistable session directory as no subagents
    except (FileNotFoundError, NotADirectoryError):  # no subagents lists nothing: it may have been removed unread
        return files, unlistable
    except OSError:
        return files, [subagents]
    if subagents.is_dir():
        for directory, _, names in os.walk(subagents, onerror=lambda e: unlistable.append(Path(e.filename))):
            files += sorted(Path(directory) / n for n in names if n.startswith("agent-") and n.endswith(".jsonl"))
    return files, unlistable


def _exists(file):
    """False only when the file is known absent; an outage (permission, I/O) is the directory's discovery gap."""
    try:
        file.stat()
    except (FileNotFoundError, NotADirectoryError):  # a parent replaced by a file is absence too
        return False
    except OSError:
        return True
    return True


def _seen_so_far(store):
    """Each response key's largest counters, over every earlier point of every file."""
    seen = {}
    for f in store:
        if f["kind"] == "point":
            for key, counters in f["seen"].items():
                seen[key] = [max(a, b) for a, b in zip(seen.get(key, counters), counters)]
    return seen


def _read_file(path, store, seen, session, file, known_gaps):
    """Catches one transcript file up from its cursor: one point, plus any gaps. `store` and `seen` are the
    catch-up's in-memory copies; what is appended joins them."""
    pts = [f for f in store if f["kind"] == "point" and f["file"] == str(file)]
    cursor = pts[-1]["to_byte"] if pts else 0
    raised, tasks = {}, []
    last_ts = max((c["to"] for p in pts for c in p["counted"].values() if c["to"]), default=None)

    def add_gap(from_byte, frm, to, reason, task=None):
        if (reason, str(file), from_byte) in known_gaps:
            return
        known_gaps.add((reason, str(file), from_byte))
        store.extend(facts.append_to(path, {"kind": "gap", "session": session, "file": str(file), "from_byte": from_byte,
                               "task": task, "from": frm or "unknown", "to": to, "reason": reason,
                               "source": "report"}))

    try:
        with open(file, "rb") as fh:
            fh.seek(cursor)
            data = fh.read()
    except OSError:  # missing included
        add_gap(cursor, last_ts, None, "unreadable")
        return
    end = data.rfind(b"\n") + 1
    counted, new_gaps, pos = {}, [], cursor
    for raw in data[:end].split(b"\n")[:-1]:
        start, pos = pos, pos + len(raw) + 1
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except ValueError:
            new_gaps.append((start, last_ts, last_ts, "unparsable line"))
            continue
        if not isinstance(obj, dict):
            continue
        ts = obj.get("timestamp")
        message = obj.get("message") if isinstance(obj.get("message"), dict) else {}
        usage = message.get("usage")
        if not isinstance(usage, dict):
            last_ts = ts or last_ts
            continue
        branch = obj.get("gitBranch")
        task = (facts.usage_task_id(branch) if isinstance(branch, str) and branch else None) or UNATTRIBUTED
        if not (isinstance(ts, str) and isinstance(message.get("id"), str) and isinstance(obj.get("requestId"), str)
                and all(isinstance(usage.get(k), int) for k in USAGE_COUNTERS)):
            # required fields missing: the gap names the task when the line does
            new_gaps.append((start, last_ts, last_ts, "unparsable line", None if task == UNATTRIBUTED else task))
            continue
        key = f'{message["id"]} {obj["requestId"]}'
        last_ts = ts or last_ts
        if task not in tasks:
            tasks.append(task)
        now = [usage[k] for k in USAGE_COUNTERS]
        before = seen.get(key, [0, 0, 0, 0])
        largest = [max(a, b) for a, b in zip(before, now)]
        if not branch:
            new_gaps.append((start, ts, ts, "no gitBranch"))
        if largest == before:  # a repeat: it raises no counter
            continue
        seen[key] = raised[key] = largest
        total = counted.setdefault(task, {"input": 0, "output": 0, "cache_creation": 0,
                                          "cache_read": 0, "from": ts, "to": ts})
        for field, a, b in zip(("input", "output", "cache_creation", "cache_read"), largest, before):
            total[field] += a - b
        total["from"] = min(total["from"], ts)
        total["to"] = max(total["to"], ts)
    for gap in new_gaps:  # gaps first: an interruption must not leave the cursor past an unrecorded gap
        add_gap(*gap)
    if data[end:]:
        add_gap(pos, last_ts, None, "unfinished line")
    store.extend(facts.append_to(path, {"kind": "point", "session": session, "file": str(file),
                                        "from_byte": cursor, "to_byte": pos, "seen": raised, "tasks": tasks,
                                        "counted": counted}))


def _catch_up(path, fallback_gaps=None):
    """Reads every known transcript past its cursor; returns the store, with what this appended."""
    store = facts.read_file(path)
    seen = _seen_so_far(store)
    sessions = {(f["session"], f["transcript"]) for f in store if f["kind"] == "session"}
    fallback_gaps = _fallback_gaps() if fallback_gaps is None else fallback_gaps
    sessions |= {(g["session"], g["transcript"]) for g in fallback_gaps if "transcript" in g}
    known_gaps = {(f["reason"], f["file"], f["from_byte"]) for f in store if f["kind"] == "gap"}
    for session, transcript in sorted(sessions, key=str):
        files, unlistable = _session_files(transcript)
        vanished = [k for k in dict.fromkeys(Path(f["file"]) for f in store if f["kind"] == "point" and f["session"] == session)
                    if k not in files and not _exists(k)]  # a measured report removed since: its late usage is lost
        for file in files + vanished:
            _read_file(path, store, seen, session, file, known_gaps)
        for directory in unlistable:  # a failed discovery never closes: what the directory held stays unknown
            if ("unreadable", str(directory), None) not in known_gaps:
                known_gaps.add(("unreadable", str(directory), None))
                store.extend(facts.append_to(path, {"kind": "gap", "session": session, "file": str(directory),
                                                    "from_byte": None, "task": None, "from": "unknown", "to": None,
                                                    "reason": "unreadable", "source": "discovery"}))
    return store


def _open_gaps(task, store, fallback_gaps=None):
    points = [(i, f) for i, f in enumerate(store) if f["kind"] == "point"]
    with_usage = {p["session"] for _, p in points if task in p["tasks"]}
    worked = {f["session"] for f in store if f["kind"] == "session_task" and f["task"] == task}
    placed = {p["session"] for _, p in points if any(t != UNATTRIBUTED for t in p["tasks"])}
    # a gap its session's own lines can't place may hold any of its usage: each task the session called into
    belongs = lambda g: g["task"] == task if g.get("task") else (
        task == UNATTRIBUTED or g["session"] in with_usage
        or (g["session"] in worked and (g["from"] == "unknown" or g["session"] not in placed)))
    out = []
    for i, g in enumerate(store):
        if g["kind"] != "gap" or not belongs(g):
            continue
        if g.get("source") == "report" and g["reason"] in READ_PAST_REASONS and any(
                j > i and p["file"] == g["file"] and p["to_byte"] > g["from_byte"] for j, p in points):
            continue
        out.append({"from": g["from"], "to": g["to"], "reason": g["reason"]})
    fallback_gaps = _fallback_gaps() if fallback_gaps is None else fallback_gaps
    for g in fallback_gaps:
        if "transcript" in g:  # a register fallback gap, closed by a point of its transcript
            mine = g["session"] in with_usage or task == UNATTRIBUTED
            closed = any(p["file"] == g["transcript"] for _, p in points)
        else:  # a readout fallback gap, closed by a later point
            mine = g["task"] == task
            closed = any(p["ts"] >= g["from"] for _, p in points)
        if mine and not closed:
            out.append({"from": g["from"], "to": None, "reason": g["reason"]})
    if store and store[0]["kind"] == "installed" and task in store[0]["tasks"]:
        out.append({"from": "unknown", "to": store[0]["ts"], "reason": "before installation"})
    return out


def _measured_use(task, store, fallback_gaps=None):
    counts = [p["counted"][task] for p in store if p["kind"] == "point" and task in p["counted"]]
    stamps = lambda key: [c[key] for c in counts if c[key]]
    return {"total": sum(c["input"] + c["output"] + c["cache_creation"] for c in counts),
            "cache_read": sum(c["cache_read"] for c in counts),
            "from": min(stamps("from"), default=None), "to": max(stamps("to"), default=None),
            "gaps": _open_gaps(task, store, fallback_gaps)}


def token_use(task):
    try:
        with facts.locked() as path:
            store = _catch_up(path)
    except (facts.Unreadable, OSError) as e:
        raise StoreUnreadable(str(e))
    return _measured_use(task, store)


def managed_section(path, task, live, spent):
    """Measure the captured lineage using the caller's already locked facts path."""
    fallback_gaps = _fallback_gaps(path.parent.name)
    try:
        store = _catch_up(path, fallback_gaps)
    except (facts.Unreadable, OSError) as e:
        raise StoreUnreadable(str(e)) from e
    has_inventory = bool(store) and store[0]["kind"] == "installed"
    usage = {member: _measured_use(member, store, fallback_gaps) for member in sorted(spent)}
    lines = []
    for label, members in (("Own", {task}), ("Live subtree", live), ("Spent", spent)):
        total = sum(usage[member]["total"] for member in members)
        cached = sum(usage[member]["cache_read"] for member in members)
        incomplete = not has_inventory or any(usage[member]["gaps"] for member in members)
        status = "incomplete" if incomplete else "complete"
        lines.append(f"- {label} usage totals {total} known tokens and {cached} cache reads ({status}).")
    lines.extend(f"- Usage gap for {member} from {gap['from'] or 'unknown'} to {gap['to'] or 'now'} ({gap['reason']})."
                 for member, use in usage.items() for gap in use["gaps"])
    if not has_inventory:
        lines.append("- Usage is incomplete until the installation inventory is recorded.")
    return lines


def _section(task):
    try:
        use = token_use(task)
    except StoreUnreadable:
        now = _now()
        _fallback_append({"task": task, "from": now, "to": None, "reason": "store unreadable"})
        return ["- total: unknown", f"- gap: {now} to now: facts store unreadable"]
    lines = [f"- total: {use['total']} tokens (input + output + cache creation); cache reads: "
             f"{use['cache_read']}; from {use['from'] or 'none'} to {use['to'] or 'none'}"]
    lines += [f"- gap: {g['from']} to {g['to'] or 'now'}: {g['reason']}" for g in use["gaps"]] or ["- complete"]
    return lines


def _replace_section(text, section, *, managed=False):
    lines = text.split("\n")
    headings = (index for index, line in enumerate(lines)
                if line == "## Token use" or (managed and line.startswith("## ") and line[3:].strip() == "Token use"))
    first = next(headings, None)
    if first is None:
        return text.rstrip("\n") + "\n\n## Token use\n" + "\n".join(section) + "\n"
    if managed:
        for duplicate in reversed(list(headings)):
            next_heading = next((k for k in range(duplicate + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
            # A final duplicate leaves the preceding section's closing newline in place.
            lines[duplicate:next_heading] = [""] if next_heading == len(lines) else []
    end = next((k for k in range(first + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
    trailing = 0  # the blank lines that end the section stay where they were
    body = lines[first + 1:end]
    while body and not body[-1].strip():
        body.pop()
        trailing += 1
    return "\n".join(lines[:first + 1] + section + [""] * trailing + lines[end:])


def write_record(task_ref):
    section = _section(task_ref.id)
    try:
        path = Path(task_ref.record_path)
        text = path.read_text()
        record.parse(text)  # a malformed record is never rewritten
        facts.write_text_atomically(path, _replace_section(text, section))
    except (OSError, UnicodeError, record.Unreadable):
        raise RecordUnreadable("\n".join(section))
    return "\n".join(section)
