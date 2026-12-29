# Sourced by pd's hooks: exports PD_PYTHON, the first python3 on PATH that is new enough for pd.
# The first one alone can't be trusted: when a project pins a version that isn't installed,
# pyenv runs macOS's Python 3.9 instead. With none new enough, PD_PYTHON is plain python3
# and the hook's own failure path applies. Source it in the directory pd code will run in:
# a pyenv shim picks its version from there.
PD_PYTHON=python3
while IFS= read -r candidate; do
  # never search on into the project: its files must not supply the interpreter that guards it
  case "$candidate" in "${CLAUDE_PROJECT_DIR:-$PWD}"/*) continue ;; /*) ;; *) continue ;; esac
  # stdin is the hook's input, so the version check must not read it
  if "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 14))' </dev/null >/dev/null 2>&1; then
    PD_PYTHON="$candidate"
    break
  fi
done < <(type -aP python3)
unset candidate
export PD_PYTHON
