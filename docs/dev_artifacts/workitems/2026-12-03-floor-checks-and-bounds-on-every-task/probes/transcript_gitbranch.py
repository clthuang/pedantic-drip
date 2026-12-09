"""Probe Claude Code transcripts for the fields tokens.py parses (gitBranch, message.id, requestId, usage).

Usage: python3 transcript_gitbranch.py <project transcript dir> <main session id> [subagent files to sample, default 400]
Prints: subagent coverage of gitBranch on usage lines, the producer versions seen, and, for each Bash
`git switch` or `git checkout` call in the main transcript, the branch on the issuing line and on the next
usage line of a later response.
"""
import glob, json, re, sys
from pathlib import Path

root, session = Path(sys.argv[1]), sys.argv[2]
sample = int(sys.argv[3]) if len(sys.argv) > 3 else 400

def lines(path):
    for raw in Path(path).read_text(errors="replace").split("\n"):
        try:
            yield json.loads(raw)
        except ValueError:
            continue

usage = lambda e: isinstance(e.get("message"), dict) and e["message"].get("usage")
files = sorted(glob.glob(str(root / "*/subagents/**/agent-*.jsonl"), recursive=True), key=lambda p: Path(p).stat().st_mtime)[-sample:]
total = with_branch = in_worktree = worktree_named = 0
versions = {}
for f in files:
    for e in lines(f):
        if not usage(e):
            continue
        total += 1
        versions[e.get("version")] = versions.get(e.get("version"), 0) + 1
        with_branch += "gitBranch" in e
        if ".claude/worktrees/" in (e.get("cwd") or ""):
            in_worktree += 1
            worktree_named += (e.get("gitBranch") or "").startswith("worktree-") or "/" in (e.get("gitBranch") or "")
print(f"subagent files: {len(files)}; usage lines: {total}; with gitBranch: {with_branch}; in worktrees: {in_worktree}, naming a worktree branch: {worktree_named}")
print("producer versions on subagent usage lines:", versions)

main = list(lines(root / f"{session}.jsonl"))
switch = re.compile(r"^\s*git (switch|checkout)\b(?!\s+--(\s|$))")  # a "checkout -- <path>" restores files
print("versions on main usage lines:", {v: sum(1 for e in main if usage(e) and e.get("version") == v) for v in {e.get("version") for e in main if usage(e)}})
for i, e in enumerate(main):
    m = e.get("message")
    if e.get("type") != "assistant" or not isinstance(m, dict):
        continue
    for c in m.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Bash":
            cmd = c["input"].get("command", "")
            if not any(switch.match(part) for part in re.split(r"&&|;|\n", cmd)):
                continue
            nxt = next((x for x in main[i + 1:] if usage(x) and x["message"].get("id") != m.get("id")), {})
            print(f"{e['timestamp'][:19]}  issuing line: {e.get('gitBranch')}  next response: {nxt.get('gitBranch')}")
