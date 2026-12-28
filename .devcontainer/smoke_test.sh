#!/usr/bin/env bash
# LightSim devcontainer smoke test. Run inside the container:
#   bash .devcontainer/smoke_test.sh
# Skip the full MZI.py run (up to 15 minutes) with:
#   SMOKE_SKIP_SIM=1 bash .devcontainer/smoke_test.sh
set -u

REPO=/workspaces/LightSim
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
check "Python is 3.8"                python3 -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 8) else 1)'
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
check "NeuroSim has an executable"   bash -c "find '$REPO/NeuroSim' -maxdepth 2 -type f -perm -u+x | grep -q ."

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
  check "MZI.py runs (default LeNet-5)" bash -c "cd '$REPO/src/MZI_ADEPT' && timeout 900 python3 MZI.py"
fi

rm -f "$out"
echo
echo "Passed: $pass   Failed: $fail   Info: $info_count"
[ "$fail" -eq 0 ]