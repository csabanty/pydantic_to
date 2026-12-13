#!/usr/bin/env bash
# Log validation output under .agent-tmp so agents only read it on failure, saving tokens.
# Print status and log path, preserve the exit code, and keep command approvals working without shell redirection.
# Example: bash .agents/run_validation.sh . uv run nox -s tests -- tests/test_example.py
# Example: bash .agents/run_validation.sh . .venv/bin/pre-commit run --files README.md
set -euo pipefail

if [[ $# -lt 2 ]]; then
    echo 'Usage: bash .agents/run_validation.sh <repo-relative-directory> <command> [args...]' >&2
    exit 2
fi

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd -- "$repo_root/$1"
shift

# Resolve symlinks before checking that the working directory stays in this repository.
work_dir="$(pwd -P)"
case "$work_dir" in
"$repo_root" | "$repo_root"/*) ;;
*)
    echo 'Validation working directory must be inside the repository.' >&2
    exit 2
    ;;
esac

# intentionally write within the workspace to avoid system read access
# also some tools consider .agents to be a protected dir. so use a unique dir like .agent-tmp
log_dir="$repo_root/.agent-tmp"
mkdir -p "$log_dir"
timestamp="$(date +%y%m%d_%H%M%S)"
log_path="$(mktemp "$log_dir/agentv_${timestamp}_XXXXXX")"
if "$@" >"$log_path" 2>&1; then
    rm -f "$log_path"
    echo "PASS"
else
    validation_status=$?
    echo "FAIL (exit $validation_status): $log_path" >&2
    exit "$validation_status"
fi
