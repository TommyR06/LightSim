#!/usr/bin/env bash
# Moved to tests/smoke_test.sh. Kept so the command in CLAUDE.md still works.
exec bash "$(dirname "${BASH_SOURCE[0]}")/../tests/smoke_test.sh" "$@"
