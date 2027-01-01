#!/usr/bin/env bash
# Stop hook: the script gate that drives goal runs (plan §A5, cap 3; ported from yolo-stop.sh).
# On every stop it charges the session's new token usage to the checked-out work item. It blocks
# (exit 2, the reason on stderr) only while a work item's `## Now` has a `goal: <id> target <phase>
# session <this session>` line and the goal isn't met: target not reached, open blockers, or a
# pd-lint failure. It yields to running background workflows and subagents, and at the token cap
# or on a stuck loop it tells the conductor to ask the user, so nothing repeats a dead block.
# State: ~/.claude/pd/gate/<session id>.json (the progress snapshot; other keys, such as
# calvin_ledger, are kept) and ~/.claude/pd/gate/<repo key>/<id>.json (the running
# token total and the original budget).
set -uo pipefail
trap '' PIPE
HERE="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"

read -r -d '' GATE_PY <<'PY' || true
import fcntl, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
scripts = Path(sys.argv[1]).parent / "scripts"
sys.path.insert(0, str(scripts))
import pd_common as pc

GOAL_TYPES = (pc.WORKITEM, "brainstorm", "rca")  # a brainstorm or rca item can carry a goal until it is promoted
GOAL_RE = re.compile(r"^goal: (\S+) target (\S+) session (\S+)$")
RUN_RE = re.compile(r"^run in flight: (\S+) session (\S+)")
BUDGET_RE = re.compile(rf"^Budget: {pc.BUDGET_KEY}=(\d+)$")
inp = json.loads(sys.stdin.read() or "{}")
sid, gate = str(inp.get("session_id") or ""), Path.home() / ".claude" / "pd" / "gate"
root = pc.git(["rev-parse", "--show-toplevel"], inp.get("cwd") or ".", check=False)
if not root or not re.fullmatch(r"[\w.-]+", sid):
    sys.exit(0)
root = Path(root)


def load(p):
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def save(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=p.name + ".")
    with os.fdopen(fd, "w") as fh:
        fh.write(json.dumps(data, indent=1))
    os.replace(tmp, p)


def usage(transcript):
    """input + output + cache-creation tokens from message.usage (cache reads excluded), over the main transcript
    and every agent transcript under <session>/subagents/. A response (message.id, requestId) repeats on several
    lines, so it counts once, each figure at its largest; a line missing either id counts by itself."""
    if not transcript:
        return 0
    main = Path(transcript)
    sub = main.with_suffix("") / "subagents"
    largest = {}
    for f in [main] + (sorted(sub.rglob("agent-*.jsonl")) if sub.is_dir() else []):
        try:
            lines = f.read_text(errors="replace").split("\n")
        except OSError:
            continue
        for i, line in enumerate(lines):
            try:
                entry = json.loads(line)
                message = entry["message"]
                now = [int(message["usage"].get(k) or 0)
                       for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens")]
                ids = (message.get("id"), entry.get("requestId"))
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            key = ids if all(isinstance(x, str) and x for x in ids) else (f, i)
            largest[key] = [max(a, b) for a, b in zip(largest.get(key, now), now)]
    return sum(map(sum, largest.values()))


def number(value):
    return int(value) if str(value).strip().isdigit() else None


cfg = pc.load_config(root)
workitems = []
for type_, fid, ctl in pc.find_items(pc.artifacts_dir(root, cfg)):
    try:
        fm, body, _ = pc.split_frontmatter(ctl.read_text()) if type_ in GOAL_TYPES else (None, "", 0)
    except (OSError, ValueError):
        continue
    if type_ in GOAL_TYPES:
        now = [l.strip() for l in pc.blank_fences(pc.sections(body).get("Now", "")).split("\n") if l.strip()]
        workitems.append({"id": fid, "type": type_, "fm": fm or {}, "readme": ctl, "now": now})
origin = pc.git(["remote", "get-url", "origin"], root, check=False)
repo_key = hashlib.sha256((origin or str(root.resolve())).encode()).hexdigest()[:16]
state = lambda f: gate / repo_key / f"{f['id']}.json"

# 1. Count, on every stop: the usage since the previous count goes to the checked-out work item.
sess_path = gate / f"{sid}.json"
sess = load(sess_path)
total, counted = usage(inp.get("transcript_path")), int(sess.get("counted") or 0)
delta = max(total - counted, 0)
sess["counted"] = total or counted  # follows the total down; an unreadable transcript (0) keeps the old count
branch = pc.git(["rev-parse", "--abbrev-ref", "HEAD"], root, check=False) or ""
here = next((f for f in workitems if f["type"] == pc.WORKITEM and branch in (f["fm"].get("branch"), f"{pc.BRANCH_PREFIX}{f['id']}")), None)
if here and delta:
    p = state(here)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_name(p.name + ".lock"), "w") as lock:  # sessions on one work item charge it in turn
        fcntl.flock(lock, fcntl.LOCK_EX)
        fs = load(p)
        fs["tokens"] = int(fs.get("tokens") or 0) + delta
        fs.setdefault("budget", number(cfg.get(pc.BUDGET_KEY)))  # the original budget
        save(p, fs)


def finish(code, reason=None):
    save(sess_path, sess)
    reads = gate / f"{sid}.reads"
    if code == 2:  # a held stop starts a new turn for the read budget; failing to reset must not release the stop
        try:
            if reads.exists():
                reads.write_bytes(b"")
        except OSError:
            pass
    if reason:
        print(reason, file=sys.stderr)
    sys.exit(code)


# 2. Only this session's goal line arms the gate.
# A finished (done or abandoned) brainstorm or rca item is past its goal; the goal line moved to its work item.
goal = next(((f, m) for f in workitems for l in f["now"] for m in [GOAL_RE.match(l)]
             if m and m.group(3) == sid and (f["type"] == pc.WORKITEM or f["fm"].get("status") not in ("done", "abandoned"))), None)
if not goal:
    finish(0)
f, m = goal
fid, target = f["id"], m.group(2)
promotion = f["type"] != pc.WORKITEM  # a brainstorm or rca goal is held until promotion, after the yield and no-progress checks

# 3. Yield to background work that will wake the session; a shell or monitor doesn't count.
tasks = inp.get("background_tasks")
if isinstance(tasks, list):
    # Observed 2026-10-18 (bake-off): entries are {type: workflow|subagent|shell, status: running}; a finished task leaves the list.
    busy = any(isinstance(t, dict) and t.get("type") in ("workflow", "subagent")
               and t.get("status") == "running" for t in tasks)
else:
    busy = any(r and r.group(2) == sid for r in map(RUN_RE.match, f["now"]))
if busy:
    finish(0)

# 4. The token cap: the latest decision entry's `Budget: workitem_token_budget=<n>` raise, else the config.
entries = [] if promotion else pc.parse_log(*pc.log_text(pc.WORKITEM, f["readme"]))
raises = [int(b.group(1)) for e in entries if e["kind"] == "decision"
          for b in map(BUDGET_RE.match, (l.strip() for l in e["body"])) if b]
budget = raises[-1] if raises else number(cfg.get(pc.BUDGET_KEY))
tokens = int(load(state(f)).get("tokens") or 0)
increment = number(cfg.get("budget_increment")) or number(cfg.get(pc.BUDGET_KEY)) or budget
if not promotion and budget is not None and tokens >= budget:
    finish(2, f"pd gate: work item {fid} has used {tokens} tokens of its {pc.BUDGET_KEY} {budget}. "
              "Ask the owner: Hard stop: budget spent: continue or stop? (one AskUserQuestion). On continue, write a decision entry with "
              f"`Budget: {pc.BUDGET_KEY}={budget + increment}`; on stop, clear "
              "the goal: line from ## Now and commit.")

# 5. Stuck: blocked last time and nothing moved (a commit on the work item's branch, log.md or the README).
ref = f["fm"].get("branch") or f"{pc.BRANCH_PREFIX}{fid}"
head = pc.git(["rev-parse", "-q", "--verify", ref], root, check=False) or pc.git(["rev-parse", "HEAD"], root, check=False)
log = f["readme"].parent / "log.md"
snap = "|".join([head or ""] + [hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "" for p in (log, f["readme"])])
moved, sess["last_check"] = sess.get("last_check") != snap, snap
if inp.get("stop_hook_active") and not moved:
    finish(2, f"pd gate: no progress on {fid} since the last check. "
              "Ask the owner: Hard stop: no progress since the last check: continue or stop? (one AskUserQuestion). On stop, clear the goal: line from ## Now and commit.")

if promotion:
    finish(2, f"pd gate: goal {fid} is a {f['type']}; carry it to promotion. "
              "Promotion moves the goal line to the new work item.")

# 6. The goal's conditions: open blockers, pd-lint on the work item's files, the target phase.
reasons = [f"open blocker {b['ref']} {b['file']}:{b['line']} — {b['claim']}" for b in pc.open_blockers(entries)]
lint = subprocess.run([sys.executable, str(scripts / "pd-lint"), str(f["readme"].parent)], cwd=root, capture_output=True, text=True)
if lint.returncode == 1:
    reasons += ["pd-lint fails:"] + [l for l in lint.stdout.splitlines() if " ERROR " in l][:10]
status, phase = f["fm"].get("status"), f["fm"].get("phase")
if target == "finish":
    reached = status == "done"
else:
    reached = phase in pc.PHASES and target in pc.PHASES and pc.PHASES.index(phase) > pc.PHASES.index(target) and \
        subprocess.run(["bash", str(scripts / "phase-gate.sh"), target, str(f["readme"].parent)], capture_output=True).returncode == 0
if not reached:
    reasons.append(f"target {target} not reached (status {status}, phase {phase}): keep working toward it")
if reasons:
    finish(2, f"pd gate: the goal on {fid} is not met.\n" + "\n".join(reasons))
finish(2, f"pd gate: {fid} reached {target} with no open blockers: clear the goal: line from ## Now, commit, then stop. YOLO stays on until pd-yolo off or the session ends.")
PY

source "$HERE/../floor/find-python.sh"
"$PD_PYTHON" -c "$GATE_PY" "$HERE"
code=$?
[ "$code" -eq 0 ] || [ "$code" -eq 2 ] && exit "$code"
echo "pd-stop-gate: the gate failed to run (exit $code); the stop goes through" >&2
exit 1
