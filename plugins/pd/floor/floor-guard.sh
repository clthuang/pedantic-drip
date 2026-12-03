#!/usr/bin/env bash
# The floor's hook (contract: shape.md, floor-guard.sh). Python starts only when the project may be active.
set -uo pipefail
trap '' PIPE

here="$(cd "$(dirname "$0")" && pwd)"
input="$(cat)"

# Write, Edit and NotebookEdit always start python: the target file's tree decides (D11).
if ! printf '%s' "$input" | grep -Eq '"tool_name": *"(Write|Edit|NotebookEdit)"'; then
  top="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
  config="$top/.claude/pd.local.md"
  [ -e "$config" ] || exit 0
  grep -q '^floor_checks:' "$config" 2>/dev/null
  [ $? -eq 1 ] && exit 0  # grep's exit 2 (unreadable) runs guard.py, which fails closed
fi

printf '%s' "$input" | python3 "$here/guard.py"
exit $?
