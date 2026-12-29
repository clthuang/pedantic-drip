#!/usr/bin/env bash
# The floor's hook (contract: shape.md, floor-guard.sh).
set -uo pipefail
trap '' PIPE

here="$(cd "$(dirname "$0")" && pwd)"
input="$(cat)"

managed_receipts_possible() {
  local pending receipt
  for pending in "$@"; do
    [ -d "$pending" ] || continue
    if [ ! -r "$pending" ] || [ ! -x "$pending" ]; then return 0; fi
    for receipt in "$pending"/managed-*.json; do
      if [ -e "$receipt" ] || [ -L "$receipt" ]; then return 0; fi
    done
  done
  return 1
}

managed_bash_post() {
  local bash_tool='"tool_name": *"Bash"' terminal_event='"hook_event_name": *"PostToolUse(Failure)?"'
  [[ $input =~ $bash_tool && $input =~ $terminal_event ]] || return 1
  local store=~/.claude/pd/floor common digest
  managed_receipts_possible "$store"/*/pending || return 1
  # Linked checkouts use the same store. Python checks the exact session and tool receipt.
  if common="$(git -C "$top" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)"; then
    if digest="$(printf '%s' "$common" | sha256sum 2>/dev/null)" ||
       digest="$(printf '%s' "$common" | shasum -a 256 2>/dev/null)"; then
      managed_receipts_possible "$store/${digest:0:16}/pending"
      return
    fi
  fi
  return 0  # With a possible receipt, let Python resolve the store if the shell cannot.
}

# Write, Edit and NotebookEdit always start python: the target file's tree decides (D11).
if ! printf '%s' "$input" | grep -Eq '"tool_name": *"(Write|Edit|NotebookEdit)"'; then
  if top="$(git rev-parse --show-toplevel 2>/dev/null)"; then
    config="$top/.claude/pd.local.md"
    marker_status=1
    if [ -e "$config" ]; then
      grep -q '^floor_checks:' "$config" 2>/dev/null
      marker_status=$?
    fi
    if [ "$marker_status" -eq 1 ] && ! managed_bash_post; then exit 0; fi
  else
    # a failed lookup inside a repository runs guard.py, which decides by the nearest configuration; only a directory with no .git above it is outside
    d="$PWD"
    while [ ! -e "$d/.git" ]; do [ "$d" = / ] && exit 0; d="$(dirname "$d")"; done
  fi
fi

source "$here/find-python.sh"
printf '%s' "$input" | "$PD_PYTHON" "$here/guard.py"
code=$?
[ "$code" -eq 0 ] || [ "$code" -eq 2 ] && exit "$code"
# any other exit is non-blocking in Claude Code: before a call, turn it into a refusal
if printf '%s' "$input" | grep -Eq '"hook_event_name": *"PreToolUse"'; then
  echo "floor: no task: guard failed (exit $code) under $("$PD_PYTHON" --version 2>&1); pd needs Python 3.14 or newer" >&2
  exit 2
fi
exit 0
