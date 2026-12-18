#!/usr/bin/env bash
# With no arguments this is the complete local and Verify battery. CI runs the
# same checks first, then the remaining pytest groups on independent runners.
# Usage: bash scripts/test-all.sh [--checks]   (from anywhere in the repository)
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != --checks ) ]]; then
    echo "usage: bash scripts/test-all.sh [--checks]" >&2
    exit 2
fi

./validate.sh
python3 -B scripts/test-ci.py
python3 -B scripts/test-ci-observation.py
bash plugins/pd/hooks/tests/test-hooks.sh
bash scripts/test-release.sh
for t in plugins/pd/hooks/tests/test-pd-*.sh plugins/pd/scripts/test-phase-gate.sh; do bash "$t"; done
for s in plugins/pd/scripts/pd-*; do
    if [[ "$s" != *.py ]] && grep -q -- '--self-test' "$s"; then "$s" --self-test; fi
done
python3 plugins/pd/scripts/pd_common.py --self-test
uv run --script plugins/pd/scripts/pd-html.py --self-test
node plugins/pd/workflows/tests/test-workflows.mjs
if [[ $# -eq 1 ]]; then
    exec uv run --project plugins/pd python -B scripts/ci.py test checks
fi
uv run --project plugins/pd pytest -q plugins/pd --durations=15
echo "test-all: every suite passed"
