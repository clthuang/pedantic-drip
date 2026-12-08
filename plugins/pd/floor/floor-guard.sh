#!/usr/bin/env bash
# The floor's hook (contract: shape.md, floor-guard.sh). Python starts only when the project may be active.
set -uo pipefail
trap '' PIPE

here="$(cd "$(dirname "$0")" && pwd)"
input="$(cat)"

# Write, Edit and NotebookEdit always start python: the target file's tree decides (D11).
if ! printf '%s' "$input" | grep -Eq '"tool_name": *"(Write|Edit|NotebookEdit)"'; then
  if top="$(git rev-parse --show-toplevel 2>/dev/null)"; then
    config="$top/.claude/pd.local.md"
    [ -e "$config" ] || exit 0
    grep -q '^floor_checks:' "$config" 2>/dev/null
    [ $? -eq 1 ] && exit 0  # grep's exit 2 (unreadable) runs guard.py, which fails closed
  else
    # a failed lookup inside a repository runs guard.py, which decides by the nearest configuration; only a directory with no .git above it is outside
    d="$PWD"
    while [ ! -e "$d/.git" ]; do [ "$d" = / ] && exit 0; d="$(dirname "$d")"; done
  fi
fi

printf '%s' "$input" | python3 "$here/guard.py"
code=$?
[ "$code" -eq 0 ] || [ "$code" -eq 2 ] && exit "$code"
# any other exit is non-blocking in Claude Code: before a call, turn it into a refusal
if printf '%s' "$input" | grep -Eq '"hook_event_name": *"PreToolUse"'; then
  echo "floor: no task: guard failed (exit $code)" >&2
  exit 2
fi
exit 0
