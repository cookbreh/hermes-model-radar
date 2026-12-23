#!/usr/bin/env bash
# Collect usage, refresh prices and print the report. Suitable for cron.
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate

env_file="${HERMES_HOME:-$HOME/.hermes}/.env"
if [[ -f "$env_file" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$env_file"
  set +a
fi

radar report
