#!/usr/bin/env bash
# Wrapper used by cron. cron starts jobs with a minimal environment and a
# different working directory, so we cd into the project and use an absolute
# path to python.
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

# Use the project's virtualenv if it exists, otherwise system python3
if [ -x "$PROJECT_DIR/.venv/bin/python" ]; then
  PY="$PROJECT_DIR/.venv/bin/python"
else
  PY="$(command -v python3)"
fi

"$PY" -m src.batch_predict >> "$PROJECT_DIR/logs/cron.log" 2>&1
