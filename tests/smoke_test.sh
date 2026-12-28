#!/usr/bin/env bash
# LightSim devcontainer smoke test. Run inside the container:
#   bash tests/smoke_test.sh
# Skip the MZI.py run (a few seconds) with:
#   SMOKE_SKIP_SIM=1 bash tests/smoke_test.sh
set -u

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
pass=0
fail=0
info_count=0
out=$(mktemp)

check() {
  local name="$1"; shift
  if "$@" >"$out" 2>&1; then
    echo "PASS  $name"
    pass=$((pass + 1))
  else
    echo "FAIL  $name"
    sed 's/^/        /' "$out" | tail -n 8
    fail=$((fail + 1))
  fi
}

info() {
  echo "INFO  $1"
  info_count=$((info_count + 1))
}

echo "== Environment =="
check "user is dev"                  test "$(whoami)" = "dev"
check "HOME is /home/dev"            test "$HOME" = "/home/dev"
check "Python is 3.11"               python3 -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 11) else 1)'
check "repo is mounted"              test -f "$REPO/requirements.txt"

echo "== Git =="
check "repo is a git work tree"      git -C "$REPO" rev-parse --is-inside-work-tree
if git -C "$REPO" remote get-url origin 2>/dev/null | grep -q 'O-EDA'; then
  info "origin points to O-EDA/LightSim. Pushes will fail. Point origin at your fork."
fi

echo "== Python dependencies =="
check "pip check passes"             python3 -m pip check
check "PyYAML imports"               python3 -c 'import yaml'

echo "== NeuroSim build =="
check "NeuroSim main is built"       test -x "$REPO/NeuroSim/main"
check "neurosim imports"             python3 -c 'import neurosim; neurosim.InputParameter()'
# MZI.py puts NeuroSim/ first on sys.path, so a .so left there would hide the installed module.
check "MZI.py loads installed build" python3 -c '
import os, sys
sys.path.insert(0, sys.argv[1])
import neurosim
print("loaded:", neurosim.__file__)
sys.exit(os.path.dirname(os.path.realpath(neurosim.__file__)) == os.path.realpath(sys.argv[1]))
' "$REPO/NeuroSim"

check "neurosim module tests"        python3 "$REPO/tests/test_neurosim.py"

echo "== Claude login volume =="
check "CLAUDE_CONFIG_DIR is set"     test "${CLAUDE_CONFIG_DIR:-}" = "/home/dev/.claude"
check "config dir is writable"       bash -c 'touch /home/dev/.claude/.smoke && rm /home/dev/.claude/.smoke'
if [ -f /home/dev/.claude.json ]; then
  info ".claude.json is at the home root, outside the volume. Check the Claude Code docs."
fi

echo "== Simulation =="
if [ "${SMOKE_SKIP_SIM:-0}" = "1" ]; then
  echo "SKIP  MZI.py (SMOKE_SKIP_SIM=1)"
else
  check "MZI.py matches reference"     python3 "$REPO/tests/check_reference.py"
fi

rm -f "$out"
echo
echo "Passed: $pass   Failed: $fail   Info: $info_count"
[ "$fail" -eq 0 ]
