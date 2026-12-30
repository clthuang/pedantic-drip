# Sourced by pd's hooks: exports PD_PYTHON, a python3 new enough for pd.
# Plain python3 can't be trusted to be one: when a project pins a version that isn't installed,
# pyenv runs macOS's Python 3.9 instead. The fallbacks are fixed install locations, not the rest
# of PATH, so a project's own files can never supply the interpreter that guards it.
# With none new enough it is plain python3, PD_PYTHON_PROBLEM says so, and the hook's own
# failure path applies.
# Source it in the directory pd code will run in: a pyenv shim picks its version from there.
PD_PYTHON=python3
PD_PYTHON_PROBLEM="; pd needs Python 3.14 or newer"
for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  # stdin is the hook's input, so the version check must not read it
  if "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 14))' </dev/null >/dev/null 2>&1; then
    PD_PYTHON="$candidate"
    PD_PYTHON_PROBLEM=""
    break
  fi
done
unset candidate
export PD_PYTHON
